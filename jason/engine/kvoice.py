"""Kokoro (open-source neural TTS, Apache-2.0) voices: more natural than Edge for the episodes that use it.

Kokoro gives no word timings, so each clause is synthesised on its own: clause boundaries are exact,
and words inside a clause get time in proportion to their length (vowel groups + letters).
"""
import os, re
import numpy as np

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "cache", "kokoro")
KSR = 24000
EPISODES = set(range(1, 32))   # every episode is voiced with Kokoro

# character -> (voice blend, speed, language). Blends give each character a timbre of their own.
CAST = {
    "jason":    ({"bm_fable": 0.7, "bm_george": 0.3}, 1.04, "en-gb"),      # part 1; see JASON_ARC
    "ruth":     ({"bf_alice": 0.6, "bf_lily": 0.4}, 0.92, "en-gb"),
    "ben":      ({"bm_lewis": 0.7, "bm_daniel": 0.3}, 1.0, "en-gb"),
    "mark":     ({"am_puck": 0.6, "am_michael": 0.4}, 1.08, "en-us"),
    "elena":    ({"bf_emma": 0.8, "bf_isabella": 0.2}, 1.0, "en-gb"),
    "victor":   ({"am_michael": 0.5, "am_onyx": 0.5}, 0.86, "en-us"),
    "nina":     ({"af_bella": 0.7, "af_sarah": 0.3}, 1.04, "en-us"),
    "leo":      ({"am_liam": 0.7, "am_eric": 0.3}, 1.0, "en-us"),
    "frank":    ({"am_fenrir": 0.6, "am_onyx": 0.4}, 0.88, "en-us"),
    "arthur":   ({"bm_daniel": 0.5, "am_onyx": 0.5}, 0.9, "en-gb"),
    "ellis":    ({"bm_daniel": 0.6, "am_eric": 0.4}, 0.97, "en-gb"),
    "celeste":  ({"bf_isabella": 0.6, "af_kore": 0.4}, 0.94, "en-gb"),
    "planner":  ({"af_heart": 1.0}, 1.08, "en-us"),
    "guard":    ({"am_echo": 0.7, "am_fenrir": 0.3}, 0.96, "en-us"),
    "reporter": ({"af_nova": 0.7, "af_sky": 0.3}, 1.06, "en-us"),
    "anchor":   ({"af_sarah": 0.7, "af_alloy": 0.3}, 1.0, "en-us"),
    "clerk":    ({"af_jessica": 0.7, "af_river": 0.3}, 1.0, "en-us"),
    "officer":  ({"am_eric": 0.7, "am_echo": 0.3}, 1.0, "en-us"),
    "dispatch": ({"af_river": 0.6, "af_aoede": 0.4}, 1.06, "en-us"),
    "auditor":  ({"am_liam": 0.5, "am_echo": 0.5}, 0.98, "en-us"),
    "malta":    ({"am_adam": 0.5, "am_eric": 0.5}, 0.96, "en-us"),
    "cabbie":   ({"bm_lewis": 0.4, "bm_fable": 0.3, "am_liam": 0.3}, 1.06, "en-gb"),
}
# Jason's voice darkens and slows with his arc: lighter and quick at first, low and slow at the end
JASON_ARC = {1: ({"bm_fable": 0.7, "bm_george": 0.3}, 1.04), 2: ({"bm_fable": 0.55, "bm_george": 0.45}, 1.0),
             3: ({"bm_fable": 0.35, "bm_george": 0.65}, 0.94), 4: ({"bm_fable": 0.3, "bm_george": 0.7}, 0.97)}


def cast(who, ep):
    if who == "jason":
        from draw import ep_part
        b, sp = JASON_ARC[4 if ep >= 31 else ep_part(ep)]
        return b, sp, "en-gb"
    return CAST[who]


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


# spoken spellings for names the model reads oddly (captions keep the real spelling)
SAY = {r"\bElena\b": "Elaina"}


def _say(t):
    for k, v in SAY.items():
        t = re.sub(k, v, t)
    return t


def _weight(w):
    core = re.sub(r"[^A-Za-z0-9']", "", w)
    return 1.0 + len(re.findall(r"[aeiouy]+", core.lower())) * 1.2 + len(core) * 0.12


def synth(who, text, flags, ep=1):
    """-> (mono float32 @24k, words[{text,start,end}])"""
    blend, speed, lang = cast(who, ep)
    if "whisper" in flags:
        speed *= 0.94
    if "vo" in flags:
        speed *= 0.97
    style = _voice(blend)
    # one pass per sentence: intonation runs naturally through commas, sentence edges are exact
    sents = [p.strip() for p in re.findall(r"[^.!?]+[.!?]*", text) if p.strip()]
    out, words, t = [], [], 0.0
    for si, snt in enumerate(sents):
        a, sr = _model().create(_say(snt), voice=style, speed=speed, lang=lang)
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
