#!/usr/bin/env python3
"""Publish a rendered topic to the platforms whose credentials are present.

    python -m publish.run <slug> [--platforms instagram,youtube,tiktok] [--dry-run]

Each successful post is recorded in published/<slug>.json, so a topic is never posted
twice to the same platform (re-runs are safe).
"""
import argparse, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from publish import caption  # noqa: E402

AVAILABLE = {
    "instagram": ("IG_ACCESS_TOKEN", "IG_USER_ID"),
    "youtube": ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"),
    "tiktok": ("TT_CLIENT_KEY", "TT_CLIENT_SECRET", "TT_REFRESH_TOKEN"),   # uploads to DRAFTS
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--platforms", default="instagram,youtube")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    topic = json.load(open(os.path.join(ROOT, "topics", f"{a.slug}.json")))
    video = os.path.join(ROOT, "out", a.slug, "video.mp4")
    rec_path = os.path.join(ROOT, "published", f"{a.slug}.json")
    rec = json.load(open(rec_path)) if os.path.exists(rec_path) else {}
    text = caption.build(topic)
    failed = False
    rep = os.path.join(ROOT, "out", a.slug, "report.json")
    missing = json.load(open(rep)).get("missing_photos") if os.path.exists(rep) else ["(no report)"]
    if missing:
        print(f"BLOCKED: photos missing for {missing}; not publishing an incomplete video.")
        sys.exit(1)

    for p in [x.strip() for x in a.platforms.split(",") if x.strip()]:
        if p in rec:
            print(f"{p}: already published -> {rec[p].get('url')}")
            continue
        need = AVAILABLE.get(p)
        if not need:
            print(f"{p}: not implemented yet, skipping")
            continue
        if not all(os.environ.get(k) for k in need):
            print(f"{p}: credentials missing ({', '.join(need)}), skipping")
            continue
        if a.dry_run:
            print(f"{p}: DRY RUN, would post {video}\n--- caption ---\n{text}\n---")
            continue
        try:
            if p == "instagram":
                from publish import instagram
                rec[p] = instagram.publish_reel(video, text)
            elif p == "tiktok":
                from publish import tiktok
                rec[p] = tiktok.upload_draft(video)
            elif p == "youtube":
                from publish import youtube
                rec[p] = youtube.publish_short(
                    video, caption.youtube_title(topic), text, caption.youtube_tags(topic),
                    privacy=os.environ.get("YT_PRIVACY", "public"),
                    thumbnail=os.path.join(ROOT, "out", a.slug, "cover.jpg"))
            print(f"{p}: published -> {rec[p].get('url')}" + (f" (thumbnail: {rec[p]['thumbnail']})" if 'thumbnail' in rec[p] else ""))
            json.dump(rec, open(rec_path, "w"), indent=2)
        except Exception as e:  # keep going with the other platforms
            failed = True
            print(f"{p}: FAILED: {e}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
