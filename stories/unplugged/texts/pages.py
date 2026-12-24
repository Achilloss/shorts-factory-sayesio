"""One library page for the four episodes (videos, texts, characters) -> deliver/unplugged/page/
  python pages.py <folder with p/ and c/ pictures> [media.json]"""
import json
import os
import re
import shutil
import sys

import long_en as EN
import long_tr as TR
from people import GROUPS, PEOPLE
from make import BASE

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "..", "deliver", "unplugged", "page")

FIRST = "roblox, minecraft, animation, robloxstory, minecraftstory, robloxanimation, minecraftanimation, robloxmovie, minecraftmovie, robloxseries, minecraftseries, unplugged, ai, scifi, shortfilm"
MORE = """robloxanimated, robloxcinematic, robloxcinema, robloxepisode, robloxseason1, robloxdrama, robloxcomedy, robloxfunny, robloxscifi, robloxmystery, robloxthriller, robloxaction, robloxhero, robloxfriends, robloxfriendship, robloxcity, robloxrobot, robloxrobots, robloxai, robloxfuture, robloxstorytime, robloxstorytelling, robloxlongvideo, robloxtrend, robloxviral, robloxplayer, robloxplayers, robloxlover, robloxgaming, robloxgames, robloxgame, robloxcreator, robloxanimator, robloxinspired, robloxrealistic, robloxgraphics, robloxblender, roblox3d, robloxrender,
minecraftanimated, minecraftcinematic, minecraftcinema, minecraftepisode, minecraftdrama, minecraftcomedy, minecraftfunny, minecraftscifi, minecraftmystery, minecraftthriller, minecraftaction, minecrafthero, minecraftfriends, minecraftfriendship, minecraftcity, minecraftrobot, minecraftrobots, minecraftai, minecraftfuture, minecraftstorytime, minecraftstorytelling, minecraftlongvideo, minecrafttrend, minecraftviral, minecraftplayer, minecraftplayers, minecraftlover, minecraftgaming, minecraftgames, minecraftgame, minecraftcreator, minecraftanimator, minecraftinspired, minecraftrealistic, minecraftgraphics, minecraftblender, minecraft3d, minecraftrender,
blender, blender3d, blenderanimation, cgi, 3dart, 3dmovie, cinematic, animatedseries, animatedshortfilm, animationmovie, indieanimation, indiefilm, originalstory, originalseries, webseries, miniseries, longform, fullepisode, robots, technology, futuretech, futurestory, aitakeover, aivshuman, humanvsai, freedom, freewill, bigbrother, resistance, friendship, love, emotional, inspiring, deepstory, moralstory, lifelessons, thoughtprovoking, stayhuman, behuman""".replace("\n", " ")


def split(s):
    return [t.strip() for t in s.replace("\n", " ").split(",") if t.strip()]


def uniq(xs):
    out = []
    for x in xs:
        assert re.fullmatch(r"[a-z0-9]+", x), x
        if x not in out:
            out.append(x)
    return out


def fmt(xs):
    return " ".join(f"#{x}," for x in xs)


def secs(t):
    m, s = t.split(":")
    return int(m) * 60 + int(s)


def texts(n):
    e, t = EN.EP[n], TR.EP[n]
    ts = [secs(a) for a, _ in e["chapters"]] + [secs(e["length"])]
    assert ts[0] == 0 and all(b - a >= 10 for a, b in zip(ts, ts[1:])), (n, [(a, b) for a, b in zip(ts, ts[1:]) if b - a < 10])
    assert len(t["chapters"]) == len(e["chapters"]), (n, len(t["chapters"]), len(e["chapters"]))

    def body(src, d, names, heads, rows):
        return "\n\n".join([d["text"], heads[0] + "\n" + "\n".join(f"{a} {b}" for (a, _), b in zip(e["chapters"], names)),
                            heads[1] + "\n" + "\n".join(src.CAST[c] for c in rows), src.SERIES, d["ask"], src.LIKE, d["next"], src.NOTE])
    en = body(EN, e, [b for _, b in e["chapters"]], ("CHAPTERS", "CAST"), e["cast"])
    tr = body(TR, t, t["chapters"], ("SAHNELER", "KADRO"), e["cast"])
    pool = uniq(split(FIRST) + split(e["theme"]) + split(BASE) + split(MORE))
    k = 0
    while k < 58 and len((en + "\n\n" + fmt(pool[:k + 1])).encode()) <= 4950:
        k += 1
    en += "\n\n" + fmt(pool[:k])
    box, size = [], 0
    for x in uniq(split(FIRST) + split(e["theme"])[:4] + split(BASE)):
        if size + len(x) + 3 <= 495:
            box.append(x)
            size += len(x) + 3
    tik = e["tiktok"] + "\n\n#roblox #minecraft #robloxstory #animation #ai"
    for s in e["titles"] + [t["title"]]:
        assert len(s) <= 100, (len(s), s)
    assert len(tr.encode()) <= 5000 or len(tr) <= 5000
    for s in (en, tr):
        assert "<" not in s and ">" not in s
    return dict(titles=e["titles"], desc=en, k=k, box=fmt(box), nbox=len(box), pool=fmt(pool), npool=len(pool), tik=tik, trt=t["title"], trd=tr)


PIN = {1: "Coffee or tea? And who chose that: you, or your phone? 👇", 2: "Would you have pressed the green button? Be honest. 👇",
       3: "Nine tricks. Which one was the best? And can you think of a tenth? 👇", 4: "If you could pull one plug in your life today, which one would it be? 👇"}


def check_quotes():
    """every quote on the page must be a line that is really spoken in that episode"""
    sys.path.insert(0, os.path.join(HERE, ".."))
    import importlib
    import dsl
    said = {n: " ".join(dsl.caption(l["text"]) for s in importlib.import_module(f"ep{n}").EP["scenes"] for b in s["beats"] for l in b["lines"]) for n in EN.EP}
    for p in PEOPLE:
        for part in re.split(r"(?<=[.!?]) (?=[A-Z])", p[9]):
            assert part.lower().rstrip(".") in said[p[10]].lower(), (p[1], part)


def main(art, media=None):
    check_quotes()
    media = json.load(open(media)) if media else {str(n): dict(watch="", mb=0, parts=[]) for n in EN.EP}
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    eps = []
    for n, e in EN.EP.items():
        x = texts(n)
        eps.append(dict(n=n, name=e["name"], tr=TR.EP[n]["name"], len=e["length"], file=f"Roblox-Dizi-Bolum-{n}.mp4", pin=PIN[n], **media[str(n)], **x))
        print(n, "titles", [len(s) for s in x["titles"]], "desc", len(x["desc"]), "tags in it", x["k"], "| box", len(x["box"]), "| pool", x["npool"], "| tiktok", len(x["tik"]), "| tr", len(x["trt"]), len(x["trd"]))
    keys = "id name g role eps look wear nature story line lineEp".split()
    cast = [dict(zip(keys, p)) for p in PEOPLE]
    for c in cast:
        c["eps"] = [int(i) for i in c["eps"]]
    data = json.dumps(dict(eps=eps, cast=cast, groups=GROUPS), ensure_ascii=False).replace("<", "\\u003c")
    open(os.path.join(OUT, "index.html"), "w").write(open(os.path.join(HERE, "page.html")).read().replace("__DATA__", data))
    for d in ("c", "p"):
        shutil.copytree(os.path.join(art, d), os.path.join(OUT, d))
    assert {p[0] + ".jpg" for p in PEOPLE} == set(os.listdir(os.path.join(OUT, "c")))


if __name__ == "__main__":
    main(*sys.argv[1:])
