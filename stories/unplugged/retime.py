"""Apply a changed speaking tempo to lines that were already checked, without listening to them again.
  python retime.py ep1"""
import glob
import importlib
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import dsl
import voicefx


def main():
    todo = []
    for sc in importlib.import_module(sys.argv[1]).EP["scenes"]:
        for b in sc["beats"]:
            for ln in b["lines"]:
                k = os.path.join(dsl.voice_dir(), dsl.line_key(ln))
                j = json.load(open(k + ".json"))
                want = voicefx.TEMPO.get(ln["who"], 1.0) * ln.get("speed", 1.0)
                if abs(j.get("tempo", 1.0) - want) > 1e-3:
                    todo.append((ln, k, j))

    def do(a):
        ln, k, j = a
        o = j.get("tempo", 1.0)
        res = []
        for r in sorted(glob.glob(k + "*.raw.wav")):
            off = voicefx.one(r, None)[1]
            res.append((1.0, [(w, x * o + off, y * o + off) for w, x, y in j["words"]], r, ""))
        voicefx.finish(ln, res, k)
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(do, todo))
    print("retimed", len(todo))


main()
