"""Openverse (api.openverse.org): CC-licensed images from Flickr, government archives, museums...
Only licences that allow commercial use and modification (cc0, pdm, by, by-sa)."""
import hashlib, os, time
import requests
from PIL import Image

API = "https://api.openverse.org/v1/images/"
UA = {"User-Agent": "ShortsFactory/1.0 (football list video generator)"}
OK = {"cc0", "pdm", "by", "by-sa"}
CACHE = os.path.join(os.path.dirname(__file__), "..", "cache", "img")
os.makedirs(CACHE, exist_ok=True)


def _get(url, **kw):
    for attempt in range(3 if "/thumb/" in url else 5):
        r = requests.get(url, headers=UA, timeout=60, **kw)
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(5 * 2 ** attempt)
            continue
        r.raise_for_status()
        return r
    raise RuntimeError(f"gave up on {url[:90]}")


def search(q, pages=2):
    res = []
    for page in range(1, pages + 1):          # anonymous clients: page_size <= 20
        try:
            r = _get(API, params=dict(q=q, license="cc0,pdm,by,by-sa", page_size=20, page=page))
        except Exception as e:
            print("  openverse", q, page, e)
            break
        res += r.json().get("results", [])
        time.sleep(1)
    out = []
    for x in res:
        if (x.get("license") or "").lower() not in OK:
            continue
        out.append(x)
    return out


def info(oid):
    return _get(f"{API}{oid}/").json()


def _lic(x):
    l = (x.get("license") or "").lower()
    v = x.get("license_version") or ""
    return {"cc0": "CC0", "pdm": "Public domain"}.get(l, f"CC {l.upper()} {v}".strip())


def fetch(oid):
    """Download a pinned Openverse image ('ov:<id>'). Returns a candidate dict like images.fetch_titles."""
    x = info(oid)
    if (x.get("license") or "").lower() not in OK:
        print(f"  ! openverse {oid}: licence {x.get('license')} not allowed")
        return None
    url = x["url"]
    path = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest() + ".jpg")
    if not os.path.exists(path):
        r = _get(url)
        tmp = path + ".tmp"
        open(tmp, "wb").write(r.content)
        im = Image.open(tmp).convert("RGB")
        im.thumbnail((2600, 2600))
        im.save(path, quality=92)
        os.remove(tmp)
    creator = (x.get("creator") or "Unknown")[:80]
    return dict(title=f"ov:{oid}", path=path, artist=creator, license=_lic(x),
                page=x.get("foreign_landing_url") or "", credit=f"{creator} / {_lic(x)}",
                w=x.get("width") or 0, h=x.get("height") or 0, url=url)
