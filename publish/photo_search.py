"""Search Commons and build a numbered contact sheet of candidate photos (for checking by eye).

usage: python -m publish.photo_search out.jpg "query one" "query two" ...
Writes out.jpg (sheet) and out.txt (number -> file title, size, licence).
"""
import sys, time
from PIL import Image, ImageDraw
from engine import images
from engine.render import font

out, queries = sys.argv[1], sys.argv[2:]
seen, cands = set(), []
import os
if os.environ.get("SOURCE") == "openverse":
    from engine import openverse
    for q in queries:
        try:
            res = openverse.search(q)
        except Exception as e:
            print("search failed", q, e); res = []
        for x in res:
            if x["id"] in seen or (x.get("width") or 9999) < 600:
                continue
            seen.add(x["id"])
            cands.append(dict(title="ov:" + x["id"], w=x.get("width") or 0, h=x.get("height") or 0,
                              lic=openverse._lic(x), thumb=x.get("thumbnail") or x["url"], url=x["url"],
                              desc=f"{(x.get('title') or '')[:70]} | {x.get('source')} | {(x.get('creator') or '')[:30]}"))
        time.sleep(1)
for q in (queries if os.environ.get("SOURCE") != "openverse" else []):
    for p in images._search(q, limit=30):
        t = p.get("title", "")
        info = (p.get("imageinfo") or [{}])[0]
        if t in seen or info.get("width", 0) < 600:
            continue
        lic = images._strip(((info.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value"))
        if not lic or not images.OK_LICENSE.search(lic):
            continue
        seen.add(t)
        cands.append(dict(title=t, w=info["width"], h=info["height"], lic=lic))
    time.sleep(2)
cands = cands[:int(os.environ.get("MAXN", "40"))]
tiles = []
for i, c in enumerate(cands):
    p = dict(action="query", format="json", titles=c["title"], prop="imageinfo", iiprop="url", iiurlwidth=500)
    try:
        import io
        if "thumb" in c:
            try:
                im = Image.open(io.BytesIO(openverse._get(c["thumb"]).content)).convert("RGB")
            except Exception:
                im = Image.open(io.BytesIO(openverse._get(c["url"]).content)).convert("RGB")
        else:
            u = next(iter(images._get(images.API, params=p, timeout=30).json()["query"]["pages"].values()))["imageinfo"][0]["thumburl"]
            im = Image.open(io.BytesIO(images._get(u).content)).convert("RGB")
    except Exception as e:
        print("fail", c["title"], e); continue
    im.thumbnail((360, 360))
    tile = Image.new("RGB", (380, 420), (30, 30, 30))
    tile.paste(im, ((380 - im.width) // 2, 10))
    d = ImageDraw.Draw(tile)
    d.text((10, 380), f"{i}", font=font("a", 34), fill=(255, 204, 0))
    tiles.append(tile)
    c["n"] = i
    time.sleep(1)
cols = 6
rows = max(1, (len(tiles) + cols - 1) // cols)
sheet = Image.new("RGB", (cols * 380, rows * 420), (0, 0, 0))
for k, t in enumerate(tiles):
    sheet.paste(t, ((k % cols) * 380, (k // cols) * 420))
sheet.save(out, quality=85)
with open(out.rsplit(".", 1)[0] + ".txt", "w") as f:
    for c in cands:
        if "n" in c:
            f.write(f"{c['n']}\t{c['title']}\t{c['w']}x{c['h']}\t{c['lic']}\t{c.get('desc', '')}\n")
print("ok", len(tiles))
