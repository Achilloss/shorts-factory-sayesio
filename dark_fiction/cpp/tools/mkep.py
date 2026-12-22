"""Generate meta.hpp and lines.hpp for an episode from its ep.json and the episode's voice build.
usage: python3 tools/mkep.py epNN"""
import json, os, sys
CPP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ep = sys.argv[1]; D = os.path.join(CPP, ep)
E = json.load(open(os.path.join(D, "ep.json")))
L = json.load(open(os.path.join(CPP, "..", E["src"], "build", "lines.json")))
o = ["#pragma once", "struct LineData { const char* key; float dur; int n; const float* env; };"]
for k, v in L.items():
    o.append(f"static const float ENV_{k}[] = {{{','.join(str(x) for x in v['env'])}}};")
o.append("static const LineData LINES[] = {" + ",".join(f'{{"{k}",{v["dur"]}f,{len(v["env"])},ENV_{k}}}' for k, v in L.items()) + "};")
open(os.path.join(D, "lines.hpp"), "w").write("\n".join(o) + "\n")
m = ["#pragma once", "struct CueDef { const char* key; float t; };",
     "static const CueDef CUES[] = {" + ",".join(f'{{"{k}",{t}f}}' for k, t in E["cues"].items()) + "};",
     f"static const int NCUES = {len(E['cues'])};",
     f"static const float END = {E['end']}f, BLACK = {E['black']}f, FADE = {E.get('fade', E['black'] - 0.5)}f;"]
open(os.path.join(D, "meta.hpp"), "w").write("\n".join(m) + "\n")
# sanity: cue overlaps
cs = sorted((t, k) for k, t in E["cues"].items())
for (t0, k0), (t1, k1) in zip(cs, cs[1:]):
    if t0 + L[k0]["dur"] > t1 - 0.05: print(f"WARNING {k0} ends {t0 + L[k0]['dur']:.2f} after {k1} starts {t1}")
print("ok", ep, {k: round(L[k]["dur"], 2) for k in E["cues"]})
