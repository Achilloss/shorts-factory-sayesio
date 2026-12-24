"""Writes the YouTube post text for the four films (titles, descriptions with chapters, tags, pinned comments)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import json
import timeline, script, posts

COMMON = "jason series, animated series, 3d animation, animated short film, crime story, betrayal story, revenge story, plot twist, storytime, crime drama, animated story, full story"
P = {
1: dict(title="He Caught His Best Man With His Bride. Then £8 Million Vanished.",
    alt=["The Most Honest Man in London Gets Framed for £8 Million", "His Best Man Wore His Wedding Tie. That Was Only the Start."],
    text="Jason Hale once chased a cab for three streets to give back £5,000 in cash. On his wedding day he finds his best man in the bride's room, wearing his wedding tie.\n\nBefore long his signature is on an £8 million fraud, his mum's shop is on the news, and everyone he trusts has a price.",
    q="Who would you have suspected first: Mark, Elena, Nina or Ben?",
    tags="wedding betrayal, cheating bride, best man betrayal, framed for a crime, office fraud", hash="#JasonSeries #Animation #CrimeStory"),
2: dict(title="The First Lie of His Life Cost Everyone Everything",
    alt=["He Never Lied. Then He Made One Phone Call at 2AM.", "One Bluff at 2AM Turned the Cheaters Against Each Other"],
    text="A wedding table set for one. A phone with a little red dot. And a memory stick that could clear Jason's name by breakfast.\n\nInstead, at two in the morning in a coin laundry, the most honest man in London tells his first lie. The scary part is how easy it was.",
    q="Would you have played the recording to the police, or made that call?",
    tags="revenge on cheating wife, bluff, lie detector, phone call, liar, dark revenge", hash="#JasonSeries #RevengeStory #Animation"),
3: dict(title="He Bought a Ruined Pier for £1. They Laughed. Big Mistake.",
    alt=["He Paid £1 for a Company £11 Million in Debt", "The £1 Deal That Made His Enemies Panic"],
    text="Everyone who sold Jason out had a price. Now he pays them back, one by one.\n\nHe offers a single pound for a marina that is eleven million in debt. Nobody reads the old contract. Jason always reads it. But he needs thirty-seven people by midnight, and he is one short.",
    q="Would you have signed for one pound?",
    tags="one pound deal, smart revenge, business revenge, family secrets, faked death, wedding revenge", hash="#JasonSeries #PlotTwist #Animation"),
4: dict(title="He Got His Revenge. But She Kept One Last Tape.",
    alt=["The Wedding Was a Rehearsal. This Is How It Ended.", "He Won Everything. Then She Pressed Play."],
    text="The £8 million is back, and it is in Jason's own company. One detective has heard both recordings. And Elena still has one last tape, with a date on it.\n\nThe final part of the story: the trial, the truth about the wedding night, and the price everyone pays.",
    q="Was Jason still a good man at the end? Tell me why.",
    tags="series finale, ending explained, emotional ending, courtroom drama, detective story", hash="#JasonSeries #SeriesFinale #Animation"),
}
J = []
O = ["JASON: 4 FILMS FOR YOUTUBE", "Copy each field into the same field in YouTube Studio.", ""]
for p, d in P.items():
    tl = timeline.build(p)
    ch = "\n".join(f"{int(c['start']) // 60}:{int(c['start']) % 60:02d} {c['title'].replace('Twenty Years Later', 'Epilogue')}" for c in tl["chapters"])
    st = [int(c["start"]) for c in tl["chapters"]] + [510]
    assert st[0] == 0 and min(b - a for a, b in zip(st, st[1:])) >= 10
    link = {1: "Watch Part 2 next: [PART 2 LINK]", 2: "Start from Part 1: [PART 1 LINK]\nWatch Part 3 next: [PART 3 LINK]",
            3: "Start from Part 1: [PART 1 LINK]\nWatch the final part: [PART 4 LINK]", 4: "Start from Part 1: [PART 1 LINK]"}[p]
    name = tl["title"].title().replace(" In ", " in ")
    seen = {q["id"] for x in tl["shots"] if x["k"] == "shot" for q in x["people"]}
    if p == 1:
        seen -= {"celeste"}
    who = "\n".join(v for k, v in posts.ROLE.items() if k in seen)
    desc = f"{posts.body(p)}\n\nJASON, Part {p} of 4: {name}\n{link}\n\nCHAPTERS\n{ch}\n\nCHARACTERS\n{who}\n\nThis is a fictional animated story. All characters and companies are invented, and all voices are digitally created.\n\n{posts.hashtags(p)}"
    assert "<" not in desc and ">" not in desc
    J.append(dict(n=p, chapters=[[a, x.split(" ", 1)[1]] for a, x in zip(st, ch.split("\n"))], name=name, title=f"{d['title']} | JASON Part {p}", alt=[f"{t} | JASON Part {p}" for t in d["alt"]], desc=desc, pin=d["q"], cast=[k for k in posts.ROLE if k in seen]))
    tags = d["tags"] + ", " + COMMON
    J[-1]["tags"] = tags + ","
    for t in [d["title"]] + d["alt"]:
        assert len(t + f" | JASON Part {p}") <= 100, t
    assert len(tags) <= 480 and len(desc.encode()) < 5000
    print(p, "title", len(d["title"]), "tags", len(tags), "desc", len(desc))
    O += ["=" * 70, f"PART {p}   (file: JASON_Part_{p}.mp4)", "=" * 70, "", "--- TITLE ---", f"{d['title']} | JASON Part {p}", "", "--- OTHER TITLES ---",
          *[f"{t} | JASON Part {p}" for t in d["alt"]], "", "--- DESCRIPTION ---", desc, "", "--- TAGS ---", tags + ",", "", "--- PINNED COMMENT ---", d["q"], ""]
out = os.path.join(HERE, "JASON_YouTube_4_parts.txt")
open(out, "w", encoding="utf8").write("\n".join(O))
json.dump(J, open(os.path.join(HERE, "posts.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
