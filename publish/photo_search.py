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
for q in queries:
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
cands = cands[:40]
tiles = []
for i, c in enumerate(cands):
    p = dict(action="query", format="json", titles=c["title"], prop="imageinfo", iiprop="url", iiurlwidth=500)
    try:
        u = next(iter(images._get(images.API, params=p, timeout=30).json()["query"]["pages"].values()))["imageinfo"][0]["thumburl"]
        import io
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
            f.write(f"{c['n']}\t{c['title']}\t{c['w']}x{c['h']}\t{c['lic']}\n")
print("ok", len(tiles))
