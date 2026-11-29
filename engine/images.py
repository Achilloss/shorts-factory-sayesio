"""Fetch freely-licensed photos from Wikimedia Commons, with attribution."""
import hashlib, html, json, os, re, time
import requests
from PIL import Image

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "ShortsFactory/1.0 (football list video generator; open-source hobby project)"}
OK_LICENSE = re.compile(r"^(cc[ -]?by(?!.*nc)(?!.*nd)|cc0|public domain|pd|attribution)", re.I)
BAD_TITLE = re.compile(r"army black knights|movie night|logo|flag|signature|map|stamp|banner|crest|badge|coat of arms|\.svg|\.gif|\.tif|\.webp", re.I)
CACHE = os.path.join(os.path.dirname(__file__), "..", "cache", "img")
os.makedirs(CACHE, exist_ok=True)


_last = [0.0]
MAX_WAIT = int(os.environ.get("WIKI_MAX_WAIT", "90"))   # CI sets this high: waiting is cheap there


def _get(url, **kw):
    """Polite GET: spaced requests, backoff on 429/5xx honouring Retry-After."""
    for attempt in range(6):
        wait = 1.3 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        r = requests.get(url, headers=UA, timeout=kw.pop("timeout", 90), **kw)
        if r.status_code in (429, 500, 502, 503, 504):
            ra = r.headers.get("Retry-After")
            if ra and ra.isdigit() and int(ra) > MAX_WAIT:
                raise RuntimeError(f"rate-limited for {ra}s by Wikimedia")
            if ra and ra.isdigit() and int(ra) > 60:
                print(f"  … Wikimedia asked us to wait {ra}s, waiting")
                time.sleep(int(ra))
                continue
            time.sleep(min(float(ra) if ra and ra.isdigit() else 4 * 2 ** attempt, 60))
            continue
        r.raise_for_status()
        return r
    raise RuntimeError(f"gave up on {url[:90]}")


def _strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def _search(query, limit=25):
    p = dict(action="query", format="json", generator="search", gsrnamespace=6,
             gsrsearch=f"{query} filetype:bitmap", gsrlimit=limit, prop="imageinfo",
             iiprop="url|size|mime|extmetadata")
    r = _get(API, params=p, timeout=30)
    pages = (r.json().get("query") or {}).get("pages") or {}
    return sorted(pages.values(), key=lambda x: x.get("index", 99))


def _candidate(page, must, exclude=(), prefer=(), exclude_title=(), min_w=900, min_h=700):
    info = (page.get("imageinfo") or [{}])[0]
    meta = info.get("extmetadata") or {}
    title = page.get("title", "")
    lic = _strip((meta.get("LicenseShortName") or {}).get("value"))
    if not lic or not OK_LICENSE.search(lic) or BAD_TITLE.search(title):
        return None
    if info.get("mime") not in ("image/jpeg", "image/png"):
        return None
    w, h, size = info.get("width", 0), info.get("height", 0), info.get("size", 0)
    if w < min_w or h < min_h or size > 30_000_000:
        return None
    blob = (title + " " + _strip((meta.get("ImageDescription") or {}).get("value"))).lower()
    if must and not any(m.lower() in blob for m in must):
        return None
    if any(x.lower() in blob for x in exclude):
        return None
    if any(x.lower() in title.lower() for x in exclude_title):    # e.g. match words, file name only
        return None
    score = (3 if h >= w else 0) + min(w, 3000) / 1000 - (2 if w / h > 2 else 0)
    score += 6 * sum(1 for p in prefer if p.lower() in blob)   # e.g. gala / award / ballon d'or
    # one person, face visible: penalise group shots, team photos and "X and Y" titles
    tl = title.lower()
    if any(k in tl for k in (" and ", " & ", " y ", " et ", " und ", " with ", " vs", " v ")) or tl.count(",") >= 1:
        score -= 5
    if any(k in tl for k in ("team", "players", "squad", "plantel", "équipe", "elftal", "group")):
        score -= 8
    if any(k in tl for k in ("portrait", "porträt", "(cropped)", "headshot", "face")):
        score += 3
    return dict(score=score, url=info["url"], title=title, license=lic,
                artist=_strip((meta.get("Artist") or {}).get("value"))[:80] or "Unknown",
                page=info.get("descriptionurl", ""), w=w, h=h)


def fetch(queries, must, want=2, exclude=(), prefer=(), avoid=(), exclude_title=()):
    """Return up to `want` dicts: {path, credit, ...}. Never raises on empty results."""
    found, seen = [], set()
    for q in queries:
        try:
            pages = _search(q)
        except Exception as e:  # network hiccup: keep going with what we have
            print(f"  ! search failed for {q!r}: {e}")
            continue
        cands = [c for c in (_candidate(p, must, exclude, prefer, exclude_title) for p in pages)
                 if c and c["title"] not in avoid]          # never reuse a photo from another video
        cands.sort(key=lambda c: -c["score"])
        for c in cands[:4]:                 # at most 4 download attempts per query
            if c["url"] in seen:
                continue
            seen.add(c["url"])
            path = _download(c)
            if path:
                c["path"] = path
                c["credit"] = f"{c['artist']} / {c['license']}"
                found.append(c)
            if len(found) >= want:
                return found
    return found


def _split_crop(t):
    """'File:X.jpg#crop=0.1,0.0,0.5,0.8' -> ('File:X.jpg', (0.1, 0.0, 0.5, 0.8)): show one person
    out of a group photo. Fractions of width/height: left, top, right, bottom."""
    if "#crop=" in t:
        base, c = t.split("#crop=", 1)
        return base, tuple(float(v) for v in c.split(","))
    return t, None


def _apply_crop(c, box):
    im = Image.open(c["path"]).convert("RGB")
    W, H = im.size
    im = im.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)))
    path = c["path"].rsplit(".", 1)[0] + "_c" + hashlib.md5(str(box).encode()).hexdigest()[:8] + ".jpg"
    im.save(path, quality=93)
    return dict(c, path=path)


def fetch_titles(titles, tries=3):
    """Download exact, pre-approved Commons files (pinned in the topic JSON). Retries, because a
    pinned photo that silently fails would otherwise be replaced by a random search result."""
    if any("#crop=" in t for t in titles):
        out = []
        for t in titles:
            base, box = _split_crop(t)
            got = fetch_titles([base], tries)
            if got:
                g = _apply_crop(got[0], box) if box else got[0]
                g["title"] = t
                out.append(g)
        return out
    for k in range(tries):
        got = _fetch_titles_once(titles)
        if len(got) == len(titles) or k == tries - 1:
            return got
        print(f"  … pinned photos incomplete ({len(got)}/{len(titles)}), retrying in 60s")
        time.sleep(60)


def _fetch_titles_once(titles):
    found = []
    if not titles:
        return found
    if any(t.startswith("ov:") for t in titles):        # Openverse pins, keep the given order
        from engine import openverse
        for t in titles:
            try:
                c = openverse.fetch(t[3:]) if t.startswith("ov:") else (_fetch_titles_once([t]) or [None])[0]
            except Exception as e:
                print(f"  ! pinned photo failed {t}: {e}")
                c = None
            if c:
                found.append(c)
        return found
    p = dict(action="query", format="json", titles="|".join(titles), prop="imageinfo",
             iiprop="url|size|mime|extmetadata")
    try:
        pages = (_get(API, params=p, timeout=30).json().get("query") or {}).get("pages") or {}
    except Exception as e:
        print(f"  ! pinned lookup failed: {e}")
        return found
    by_title = {pg.get("title"): pg for pg in pages.values()}
    for t in titles:
        pg = by_title.get(t)
        c = _candidate(pg, (), min_w=600, min_h=600) if pg else None   # pinned = checked by eye
        if not c:
            print(f"  ! pinned photo unavailable or licence changed: {t}")
            continue
        path = _download(c)
        if path:
            c["path"] = path
            c["credit"] = f"{c['artist']} / {c['license']}"
            found.append(c)
    return found


STEPS = (500, 960, 1280, 1920, 3840)   # Wikimedia standard thumbnail widths (w.wiki/GHai); originals are throttled for bots


def _thumb_url(c):
    """Smallest standard thumbnail tall enough for a 1920 px vertical crop."""
    fits = [s for s in STEPS if s <= c["w"]]
    if not fits:
        return c["url"]
    width = next((s for s in fits if s * c["h"] / c["w"] >= 1900), fits[-1])
    p = dict(action="query", format="json", titles=c["title"], prop="imageinfo",
             iiprop="url", iiurlwidth=width)
    pages = _get(API, params=p, timeout=30).json()["query"]["pages"]
    return next(iter(pages.values()))["imageinfo"][0].get("thumburl") or c["url"]


def _download(c):
    url = c["url"]
    ext = ".png" if url.lower().endswith(".png") else ".jpg"
    path = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest() + ext)
    if os.path.exists(path):
        return path
    try:
        r = _get(_thumb_url(c))
        tmp = path + ".tmp"
        with open(tmp, "wb") as f:
            f.write(r.content)
        im = Image.open(tmp).convert("RGB")
        im.thumbnail((2600, 2600))          # keep memory & render time sane
        im.save(path, quality=92)
        os.remove(tmp)
        return path
    except Exception as e:
        print(f"  ! download failed {url}: {e}")
        return None
