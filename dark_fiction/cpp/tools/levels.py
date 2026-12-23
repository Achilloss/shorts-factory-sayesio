"""Loudness check of a finished mix: speech, music under speech and music between the lines. usage: python3 tools/levels.py epNN"""
import json, sys, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
for ep in sys.argv[1:]:
    E = json.load(open(f"{ep}/ep.json")); L = json.load(open(f"../{E['src']}/build/lines.json"))
    sr, a = wavfile.read(f"{ep}/build/mix.wav"); a = a / 32768; x = sosfilt(butter(2, 250, btype="high", fs=sr, output="sos"), a.mean(1))   # what a phone speaker can play
    n = sr // 10; r = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x) - n, n)]); t = np.arange(len(r)) / 10
    sp = np.zeros(len(r), bool); near = sp.copy()
    for k, c in E["cues"].items(): sp |= (t >= c) & (t < c + L[k]["dur"]); near |= (t >= c - .3) & (t < c + L[k]["dur"] + .5)
    g = r[~near & (t < E["black"])]; d = lambda v: 20 * np.log10(np.sqrt(np.mean(v ** 2)) + 1e-9)
    print(ep, f"speech {d(r[sp]):.1f} dB  between lines {d(g):.1f} dB  quietest 5% {20*np.log10(np.percentile(g,5)+1e-9):.1f} dB")
