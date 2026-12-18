"""Parser for episodes/script.txt -> list of episode dicts."""
import os, re, shlex

HERE = os.path.dirname(__file__)
LINE_RE = re.compile(r"^(\w+)\s*(?:\((\w+)\))?\s*(?:\[([\w, ]+)\])?\s*:\s*(.+)$")


def _kv(rest):
    out = {}
    for tok in shlex.split(rest):
        if "=" in tok:
            k, v = tok.split("=", 1)
            out[k] = v
        else:
            out[tok] = "1"
    return out


def parse(path=None):
    path = path or os.path.join(HERE, "..", "episodes", "script.txt")
    eps, ep, shot, act = [], None, None, None
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n").strip()
        if not line:
            continue
        if line.startswith("# ") and "|" in line and re.match(r"# \d\d \|", line):
            num, title, secs = [x.strip() for x in line[2:].split("|")]
            ep = dict(num=int(num), title=title, target=float(secs), shots=[])
            eps.append(ep)
            shot = None
            continue
        if line.startswith("#") or ep is None:
            continue
        if line.startswith("=="):
            act = line[2:].strip()
            continue
        if line.startswith("@"):
            loc, cast, cam = [x.strip() for x in (line[1:].split("|") + ["", ""])[:3]]
            members = []
            for m in [c.strip() for c in cast.split(",") if c.strip()]:
                cid, rest = m.split(":")
                pos, _, ex = rest.partition("=")
                flags = ex.split("+")
                members.append(dict(id=cid, pos=pos, expr=flags[0] or "neutral", flags=flags[1:]))
            camw = cam.split()
            loc, _, variant = loc.partition("/")
            shot = dict(kind="scene", loc=loc, variant=variant, cast=members, cam=camw[0] if camw else "wide",
                        push="push" in camw, act=act, items=[])
            ep["shots"].append(shot)
            continue
        if line.startswith("!"):
            parts = line[1:].strip().split(None, 1)
            shot = dict(kind="insert", insert=parts[0], args=_kv(parts[1]) if len(parts) > 1 else {},
                        act=act, items=[], cast=[])
            ep["shots"].append(shot)
            continue
        if shot is None:
            raise ValueError(f"ep {ep['num']}: content before first shot: {line}")
        if line.startswith("~"):
            parts = line[1:].split()
            shot["items"].append(dict(type="sfx", name=parts[0], arg=float(parts[1]) if len(parts) > 1 else None))
            continue
        if line.startswith("VO:"):
            shot["items"].append(dict(type="line", who="jason", expr=None, flags=["vo"], text=line[3:].strip()))
            continue
        m = LINE_RE.match(line)
        if not m:
            raise ValueError(f"ep {ep['num']}: cannot parse: {line}")
        who, expr, flags, text = m.groups()
        shot["items"].append(dict(type="line", who=who, expr=expr,
                                  flags=[f.strip() for f in (flags or "").split(",") if f.strip()], text=text))
    return eps


if __name__ == "__main__":
    import json, sys
    eps = parse()
    for e in eps:
        words = sum(len(i["text"].split()) for s in e["shots"] for i in s["items"] if i["type"] == "line")
        print(f"{e['num']:02d} {e['title']:<32} target {e['target']:.0f}s  shots {len(e['shots']):2d}  words {words}")
