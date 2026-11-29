#!/usr/bin/env python3
"""Pick the next topic that has not been posted to YouTube yet.

Writes `slug=<name>` to $GITHUB_OUTPUT (empty when nothing to do).
Skips topics that are published, marked failed (published/<slug>.failed), and stops when
MAX_PER_DAY uploads already happened in the last 24 hours (YouTube API quota: ~6 per day).
"""
import glob, json, os, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_PER_DAY = int(os.environ.get("MAX_PER_DAY", "5"))


def main():
    now = dt.datetime.now(dt.timezone.utc)
    recent = 0
    for f in glob.glob(os.path.join(ROOT, "published", "*.json")):
        at = json.load(open(f)).get("youtube", {}).get("at")
        if at and now - dt.datetime.fromisoformat(at) < dt.timedelta(hours=24):
            recent += 1
    slug = ""
    if recent >= MAX_PER_DAY:
        print(f"Daily cap reached ({recent}/{MAX_PER_DAY} in the last 24h); nothing to do.")
    else:
        for t in sorted(glob.glob(os.path.join(ROOT, "topics", "*.json"))):
            s = os.path.basename(t)[:-5]
            rec = os.path.join(ROOT, "published", f"{s}.json")
            if os.path.exists(os.path.join(ROOT, "published", f"{s}.failed")):
                continue
            if json.load(open(t)).get("hold"):          # prepared but not released for posting yet
                continue
            if os.path.exists(rec) and "youtube" in json.load(open(rec)):
                continue
            slug = s
            break
        print(f"Next topic: {slug or 'none left'}")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        open(out, "a").write(f"slug={slug}\n")


if __name__ == "__main__":
    main()
