"""Kokoro (open-source neural TTS, Apache-2.0) voices: more natural than Edge for the episodes that use it.

Kokoro gives no word timings, so each clause is synthesised on its own: clause boundaries are exact,
and words inside a clause get time in proportion to their length (vowel groups + letters).
"""
import os, re
import numpy as np

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "cache", "kokoro")
KSR = 24000
EPISODES = set()      # Kokoro test for ep01 done; ep01 now uses the newer Edge voices                 # episodes voiced with Kokoro

# character -> (voice blend, speed, language). Blends give each character a timbre of their own.
CAST = {
    "jason":   ({"bm_fable": 0.7, "bm_george": 0.3}, 1.04, "en-gb"),
    "elena":   ({"bf_emma": 0.8, "bf_isabella": 0.2}, 1.0, "en-gb"),
    "mark":    ({"am_puck": 0.6, "am_michael": 0.4}, 1.08, "en-us"),
    "victor":  ({"am_michael": 0.5, "am_onyx": 0.5}, 0.86, "en-us"),
    "planner": ({"af_heart": 1.0}, 1.08, "en-us"),
}

_k = None


def available(who, ep):
    return ep in EPISODES and who in CAST and os.path.exists(os.path.join(ROOT, "kokoro-v1.0.onnx"))


def _model():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.path.join(ROOT, "kokoro-v1.0.onnx"), os.path.join(ROOT, "voices-v1.0.bin"))
    return _k


def _voice(blend):
    k = _model()
    return sum(k.get_voice_style(v) * w for v, w in blend.items())


def _weight(w):
    core = re.sub(r"[^A-Za-z0-9']", "", w)
    return 1.0 + len(re.findall(r"[aeiouy]+", core.lower())) * 1.2 + len(core) * 0.12


def synth(who, text, flags):
    """-> (mono float32 @24k, words[{text,start,end}])"""
    blend, speed, lang = CAST[who]
    if "whisper" in flags:
        speed *= 0.94
    if "vo" in flags:
        speed *= 0.97
    style = _voice(blend)
    # one pass per sentence: intonation runs naturally through commas, sentence edges are exact
    sents = [p.strip() for p in re.findall(r"[^.!?]+[.!?]*", text) if p.strip()]
    out, words, t = [], [], 0.0
    for si, snt in enumerate(sents):
        a, sr = _model().create(snt, voice=style, speed=speed, lang=lang)
        a = np.asarray(a, dtype=np.float32)
        nz = np.where(np.abs(a) > 0.008)[0]
        if len(nz):
            a = a[max(nz[0] - int(0.02 * sr), 0): nz[-1] + int(0.07 * sr)]
        d = len(a) / sr
        parts = [p.strip() for p in re.findall(r"[^,;:\u2014]+[,;:\u2014]*", snt) if p.strip()]
        spans = [(0.0, d)]
        if len(parts) > 1:                       # place the clauses on the real pauses when they are clear
            hop = sr // 100
            en = np.array([np.sqrt(np.mean(a[j:j + hop] ** 2)) for j in range(0, len(a) - hop, hop)])
            act = en > max(0.004, 0.08 * np.percentile(en, 95))
            gaps, j = [], 0
            while j < len(act):
                if not act[j]:
                    k = j
                    while k < len(act) and not act[k]:
                        k += 1
                    if k - j >= 6 and j > 0 and k < len(act):
                        gaps.append((j / 100, k / 100))
                    j = k
                else:
                    j += 1
            if len(gaps) == len(parts) - 1:
                spans, t0 = [], 0.0
                for g in gaps:
                    spans.append((t0, g[0]))
                    t0 = g[1]
                spans.append((t0, d))
            else:
                parts = [snt]
        else:
            parts = [snt]
        for p, (s0, s1) in zip(parts, spans):
            toks = p.split()
            ws = [_weight(w) for w in toks]
            tot = sum(ws)
            tt = s0
            for w, wt in zip(toks, ws):
                dd = (s1 - s0) * wt / tot
                words.append(dict(text=re.sub(r"[^\w'£$%-]", "", w) or w, start=t + tt, end=t + tt + dd * 0.92))
                tt += dd
        out.append(a)
        t += d
        if si < len(sents) - 1:
            out.append(np.zeros(int(0.22 * sr), np.float32))
            t += 0.22
    return np.concatenate(out), words
