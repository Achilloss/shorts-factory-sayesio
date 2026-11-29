#!/usr/bin/env python3
"""Set a cover on an ALREADY uploaded YouTube video (no re-upload).

    python -m publish.set_thumbnail <slug>

Builds the cover from the topic's #1 (or hook) photo, then calls thumbnails.set for the
video id stored in published/<slug>.json. Secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from PIL import Image  # noqa: E402
from engine import images, cover  # noqa: E402
from publish import youtube  # noqa: E402


def main():
    slug = sys.argv[1]
    topic = json.load(open(os.path.join(ROOT, "topics", f"{slug}.json")))
    rec = json.load(open(os.path.join(ROOT, "published", f"{slug}.json")))["youtube"]
    first = next((i for i in topic["items"] if i["rank"] == 1 and i.get("photos")), None)
    titles = (first or topic["hook"]).get("photos") or topic["hook"].get("photos")
    got = images.fetch_titles(titles[:1])
    if not got:
        sys.exit("no photo for the cover")
    out = os.path.join(ROOT, "out", slug)
    os.makedirs(out, exist_ok=True)
    cover.make(Image.open(got[0]["path"]).convert("RGB"), topic, out)
    res = youtube.set_thumbnail(youtube._access_token(), rec["id"], os.path.join(out, "cover.jpg"))
    print(f"thumbnail for {rec['url']}: {res}")
    sys.exit(0 if res == "ok" else 1)


if __name__ == "__main__":
    main()
