#!/usr/bin/env python3
"""Pick the next topic to post to YouTube, following a randomised daily schedule.

Every YouTube quota day (midnight Pacific = 11:00 Istanbul) gets 6 posting slots: one random minute inside each window
below, re-shuffled every day from the date. The windows target the English-speaking audience
abroad (US prime time, European lunch / after-work / prime time). The workflow runs every
15 minutes; a topic is picked only when a slot has passed that has not been used yet, and at
least MIN_GAP_MIN after the previous upload. At most MAX_PER_DAY uploads per day.

Writes `slug=<name>` to $GITHUB_OUTPUT (empty when nothing to do).
Skips topics that are published, on hold ("hold": true), or failed (published/<slug>.failed).
"""
import glob, hashlib, json, os, random, datetime as dt
from zoneinfo import ZoneInfo

LOCAL = dt.timezone(dt.timedelta(hours=3))   # Istanbul
QUOTA_TZ = ZoneInfo("America/Los_Angeles")    # YouTube API quota resets at midnight Pacific
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_PER_DAY = int(os.environ.get("MAX_PER_DAY", "6"))   # API quota: 10,000 units / 1,600 per upload
MIN_GAP_MIN = int(os.environ.get("MIN_GAP_MIN", "60"))

# Slots belong to the YouTube quota day (midnight Pacific = 11:00 Istanbul). Each entry:
# (days after the quota day's Istanbul date, start, end) in Istanbul time, minutes after midnight.
WINDOWS = [
    (0, 13 * 60, 14 * 60 + 30),       # 13:00-14:30  Europe lunch
    (0, 16 * 60, 17 * 60 + 30),       # 16:00-17:30  Europe afternoon, US morning
    (0, 19 * 60, 20 * 60 + 30),       # 19:00-20:30  Europe after work, US East noon
    (0, 21 * 60 + 30, 23 * 60),       # 21:30-23:00  Europe prime time, US East afternoon
    (1, 0 * 60, 2 * 60),              # 00:00-02:00  US East after work (17-19)
    (1, 3 * 60 + 30, 5 * 60 + 30),    # 03:30-05:30  US prime time (East 19:30-21:30, West 16:30-18:30)
]


OVERRIDE = os.path.join(ROOT, "publish", "schedule_override.json")   # {"YYYY-MM-DD": [[day_offset, "HH:MM"], ...]}


def slots_for(qday):
    """Random slot times for one YouTube quota day (re-shuffled every day from the date).
    publish/schedule_override.json can replace the slots of a given quota day (owner's request)."""
    if os.path.exists(OVERRIDE):
        ov = json.load(open(OVERRIDE)).get(qday.isoformat())
        if ov:
            return sorted(dt.datetime.combine(qday + dt.timedelta(days=o), dt.time(*map(int, t.split(":"))),
                                              tzinfo=LOCAL) for o, t in ov)
    rnd = random.Random(hashlib.sha256(f"shorts-schedule-{qday.isoformat()}".encode()).hexdigest())
    out = []
    for off, a, b in WINDOWS:
        m = rnd.randint(a, b - 1)
        d = qday + dt.timedelta(days=off)
        out.append(dt.datetime.combine(d, dt.time(m // 60, m % 60), tzinfo=LOCAL))
    return sorted(out)


def uploads():
    res = []
    for f in glob.glob(os.path.join(ROOT, "published", "*.json")):
        at = json.load(open(f)).get("youtube", {}).get("at")
        if at:
            res.append(dt.datetime.fromisoformat(at))
    return res


def main():
    now = dt.datetime.now(dt.timezone.utc).astimezone(LOCAL)
    qday = now.astimezone(QUOTA_TZ).date()          # YouTube quota day
    slots = slots_for(qday)
    print(f"Slots for quota day {qday} (Istanbul):", ", ".join(s.strftime("%d.%m %H:%M") for s in slots))
    ups = uploads()
    posted_today = sum(1 for u in ups if u.astimezone(QUOTA_TZ).date() == qday)
    due = sum(1 for s in slots if s <= now)
    last = max(ups) if ups else None
    slug = ""
    if posted_today >= MAX_PER_DAY:
        print(f"Daily cap reached ({posted_today}/{MAX_PER_DAY} this quota day); nothing to do.")
    elif posted_today >= due:
        nxt = next((s for s in slots if s > now), None)
        print(f"No slot due ({posted_today} posted, {due} slots passed). Next slot: "
              f"{nxt.strftime('%H:%M') if nxt else 'tomorrow'}")
    elif last and now - last < dt.timedelta(minutes=MIN_GAP_MIN):
        print(f"Slot due, but last upload was {int((now - last).total_seconds() // 60)} min ago; waiting.")
    else:
        files = sorted(glob.glob(os.path.join(ROOT, "topics", "*.json")))
        files.sort(key=lambda f: json.load(open(f)).get("queue", 999))   # explicit posting order
        for t in files:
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
