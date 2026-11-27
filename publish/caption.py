"""Platform captions built from a topic JSON."""

CREDIT = ("Photos: Wikimedia Commons (CC BY / CC BY-SA / public domain); "
          "author and licence shown on screen for each photo.")


def build(topic, limit=2200, max_tags=8):
    tags = " ".join(topic.get("hashtags", [])[:max_tags])
    text = (f"{topic['title']} ⚽\n\n"
            f"Counting down from #10 to #1. Did your favourite make the list? "
            f"Tell us your #1 in the comments \U0001F447\n\n"
            f"{tags}\n\n{CREDIT}")
    return text[:limit]


def youtube_title(topic):
    t = f"{topic['title']} #shorts"
    return t[:100]
