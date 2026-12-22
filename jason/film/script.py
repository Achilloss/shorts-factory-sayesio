"""Parser for the long-form script (script.txt). parse() -> {part: {"title", "chapters": [{"ep","title","items": [...]}]}}"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))


def _kv(s):
    return {m[1]: (m[2] if m[2] is not None else m[3]) for m in re.finditer(r'(\w+)=(?:"([^"]*)"|(\S+))', s)}


def parse(path=None):
    parts, part, ch, mood = {}, None, None, "calm"
    for n, raw in enumerate(open(path or os.path.join(HERE, "script.txt"), encoding="utf8"), 1):
        ln = raw.strip()
        if not ln:
            continue
        m = re.match(r"# PART (\d+) \| (.+)", ln)
        if m:
            part = parts[int(m[1])] = {"title": m[2], "chapters": []}
            continue
        if part is None:
            continue
        m = re.match(r"## (\d+) \| (.+)", ln)
        if m:
            ch = {"ep": int(m[1]), "title": m[2], "items": []}
            part["chapters"].append(ch)
            continue
        it = {"line": n}
        if ln[0] == "@":
            loc, who, cam = (x.strip() for x in ln[1:].split("|"))
            loc, _, var = loc.partition("/")
            people = []
            for p in who.split(","):
                m = re.match(r"(\w+):([LCR])=(\w+)((?:\+\w+)*)$", p.strip())
                if not m:
                    raise ValueError(f"line {n}: {p!r}")
                people.append({"id": m[1], "pos": m[2], "expr": m[3], "flags": [f for f in m[4].split("+") if f]})
            cam = cam.split()
            it.update(k="shot", loc=loc, var=var, people=people, size=cam[0], move=cam[1] if len(cam) > 1 else "drift")
        elif ln[0] == "!":
            name, _, rest = ln[1:].strip().partition(" ")
            it.update(k="insert", name=name, args=_kv(rest))
        elif ln[0] == "~":
            w = ln[1:].split()
            if w[0] in ("beat", "tense"):
                it.update(k="hold", tense=w[0] == "tense", d=float(w[1]))
            elif w[0] == "music":
                it.update(k="music", mood=w[1])
                mood = w[1]
            else:
                it.update(k="sfx", name=w[0])
        elif ln.startswith("VO:"):
            it.update(k="say", who="jason", vo=True, expr="vo", flags=[], text=ln[3:].strip())
        else:
            m = re.match(r"(\w+) \((\w+)\)(?: \[([\w, ]+)\])?: (.+)", ln)
            if not m:
                raise ValueError(f"line {n}: {ln!r}")
            it.update(k="say", who=m[1], vo=False, expr=m[2], text=m[4],
                      flags=[f.strip() for f in (m[3] or "").split(",") if f.strip()])
        if it["k"] == "say":
            it["mood"] = mood
        ch["items"].append(it)
    return parts


if __name__ == "__main__":
    for k, p in parse().items():
        its = [i for c in p["chapters"] for i in c["items"]]
        say = [i for i in its if i["k"] == "say"]
        words = sum(len(i["text"].split()) for i in say)
        hold = sum(i["d"] for i in its if i["k"] == "hold")
        print(k, p["title"], "shots", sum(i["k"] in ("shot", "insert") for i in its), "lines", len(say), "words", words,
              "holds", round(hold), "~s", round(words / 2.75 + hold + len(say) * .35))
