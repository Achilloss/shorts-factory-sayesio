#!/usr/bin/env python3
"""Make only the cover images for topics (no video, no posting).

    python -m publish.make_cover slug [slug...]

Uses topic["cover_photo"] (exact Commons title); if that is missing or fails, searches
topic["cover_query"] with topic["cover_must"], skipping every photo already used anywhere.
"""
import glob, json, os, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import images, cover  # noqa: E402


def used_photos():
    used = set()
    for f in glob.glob(os.path.join(ROOT, "topics", "*.json")):
        t = json.load(open(f))
        for d in [t["hook"], t["outro"]] + t["items"]:
            used.update(d.get("photos", []))
    return used


def main():
    used = used_photos()
    for slug in sys.argv[1:]:
        t = json.load(open(os.path.join(ROOT, "topics", f"{slug}.json")))
        got = images.fetch_titles([t["cover_photo"]]) if t.get("cover_photo") else []
        if not got and t.get("cover_query"):
            got = images.fetch([t["cover_query"]], t.get("cover_must", []), want=1, avoid=used,
                               exclude=["statue", "wax", "mural", "museum", "baseball", "lccn", "new york al"])
        if not got:
            print(f"{slug}: no cover photo found"); continue
        out = os.path.join(ROOT, "out", slug)
        os.makedirs(out, exist_ok=True)
        cover.make(Image.open(got[0]["path"]).convert("RGB"), t, out)
        print(f"{slug}: cover from {got[0]['title']}")


if __name__ == "__main__":
    main()
