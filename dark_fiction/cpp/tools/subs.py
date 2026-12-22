"""Burned-in captions for an episode: hook (big word + text), speaker + line captions, end title card.
usage: python3 tools/subs.py epNN  -> epNN/build/subs.ass"""
import json, os, sys
CPP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ep = sys.argv[1]; D = os.path.join(CPP, ep); os.makedirs(os.path.join(D, "build"), exist_ok=True)
E = json.load(open(os.path.join(D, "ep.json")))
L = json.load(open(os.path.join(CPP, "..", E["src"], "build", "lines.json")))
def ts(x): return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
def bgr(h): h = h.lstrip("#"); return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}&"
acc = E.get("accent", "e02a2a")
hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,5,2,2,80,80,330,1
Style: Who,DejaVu Sans,34,&H0040D8FF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,4,0,1,4,1,2,80,80,410,1
Style: Big,DejaVu Sans,{E.get('hook', {}).get('bigSize', 300)},{bgr(acc)},&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,10,0,5,40,40,0,1
Style: Hook,DejaVu Sans,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,6,2,8,60,60,230,1
Style: Title,DejaVu Serif,{E.get('titleSize', 120)},&H00F0F0F0,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,10,0,1,0,0,5,40,40,0,1
Style: Tag,DejaVu Sans,36,&H008A8A8A,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,8,0,1,0,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
H = E.get("hook", {})
if H.get("big"):
    b0, b1 = H.get("bigAt", [0.12, 1.3])
    ev.append(f"Dialogue: 2,{ts(b0)},{ts(b1)},Big,,0,0,0,,{{\\fad(0,150)\\t(0,200,\\fscx115\\fscy115)\\t(200,550,\\fscx100\\fscy100)}}{H['big']}")
if H.get("text"):
    h0, h1 = H.get("at", [1.3, 3.4])
    lines = H["text"].split("|")
    txt = "\\N".join(lines[:-1] + [f"{{\\c{bgr(acc)}}}" + lines[-1]]) if len(lines) > 1 else lines[0]
    ev.append(f"Dialogue: 1,{ts(h0)},{ts(h1)},Hook,,0,0,0,,{{\\fad(120,200)}}{txt}")
names = E["names"]
for k, c in E["cues"].items():
    d = L[k]["dur"]; e = c + d + 0.35
    nxt = [t for t in E["cues"].values() if t > c]
    if nxt: e = min(e, min(nxt) - 0.02)
    who = names.get(L[k]['who'], L[k]['who'].upper())   # one event, so the name always sits above the text however it wraps
    ev.append(f"Dialogue: 0,{ts(c)},{ts(e)},Cap,,0,0,0,,{{\\rWho}}{who}\\N{{\\r}}{L[k]['text']}")
B = E["black"]; END = E["end"]
ev.append(f"Dialogue: 0,{ts(B + 0.2)},{ts(END)},Title,,0,0,0,,{{\\fad(300,200)\\pos(540,900)}}{E['title']}")
ev.append(f"Dialogue: 0,{ts(B + 0.5)},{ts(END)},Tag,,0,0,0,,{{\\fad(300,200)\\pos(540,1040)}}DARK FICTION · EP {E['num']}")
if E.get("outro"): ev.append(f"Dialogue: 0,{ts(B + 0.8)},{ts(END)},Tag,,0,0,0,,{{\\fad(300,200)\\pos(540,1120)\\c&H40D8FF&}}{E['outro']}")
open(os.path.join(D, "build", "subs.ass"), "w").write(hdr + "\n".join(ev) + "\n")
print("subs ok")
