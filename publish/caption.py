"""Platform captions built from a topic JSON (hook, full list for search, comment CTA, hashtags)."""

CREDIT = ("Photos: Wikimedia Commons (CC BY / CC BY-SA / public domain); "
          "author and licence shown on screen for each photo.")


def build(topic, limit=4900, max_tags=8):
    """Spoiler-free: no names, numbers or list from the video, only a curiosity hook."""
    tags = " ".join(topic.get("hashtags", [])[:max_tags])
    hook = topic.get("yt_desc") or (topic["hook"].get("show") or topic["hook"]["say"])
    cta = topic.get("cta", "Who is your #1? Tell us in the comments 👇")
    text = (f"{hook}\n\n"
            f"{cta}\n"
            f"🔔 New football Top 10 every day, follow so you never miss one!\n\n"
            f"{tags}\n\n{CREDIT}")
    return text[:limit]


def youtube_title(topic):
    t = topic.get("yt_title") or f"{topic['title']} ⚽"
    if "#shorts" not in t.lower():
        t += " #shorts"
    return t[:100]


def youtube_tags(topic):
    names = [i["name"] for i in sorted(topic["items"], key=lambda i: i["rank"])[:3]]
    base = ["football top 10", "soccer top 10", "football facts", "football records", "shorts"]
    return [t.lstrip("#") for t in topic.get("hashtags", [])] + names + base
