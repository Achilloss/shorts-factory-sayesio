"""Dialogue: Edge neural TTS per character (cached) + per-flag processing (phone, recording, V.O.)."""
import asyncio, hashlib, json, os, subprocess
import numpy as np
import edge_tts
from draw import CHARS, ep_part

SR = 48000
CACHE = os.path.join(os.path.dirname(__file__), "..", "..", "cache", "jason_tts")
os.makedirs(CACHE, exist_ok=True)


def _pct(s):
    return int(s.replace("%", ""))


def _hz(s):
    return int(s.replace("Hz", ""))


# newer, more natural Edge voices (edge-tts 7.4), tried episode by episode: who -> (voice, rate, pitch)
EDGE_V2_EPISODES = set()   # ep01 went back to Kokoro
EDGE_V2 = {
    "jason":   ("en-GB-RyanNeural", "+2%", "+0Hz"),
    "elena":   ("en-GB-SoniaNeural", "-2%", "+0Hz"),
    "mark":    ("en-US-BrianMultilingualNeural", "+6%", "+0Hz"),
    "victor":  ("en-US-AndrewMultilingualNeural", "-10%", "-6Hz"),
    "planner": ("en-US-AvaMultilingualNeural", "+4%", "+0Hz"),
}


def voice_for(who, ep, flags):
    v = CHARS[who]["voice"]
    if ep in EDGE_V2_EPISODES and who in EDGE_V2:
        v = dict(id=EDGE_V2[who][0], rate=EDGE_V2[who][1], pitch=EDGE_V2[who][2])
    if "parts" in v:
        rate, pitch = v["parts"]["4" if ep >= 31 and "4" in v["parts"] else str(ep_part(ep))]
    else:
        rate, pitch = v["rate"], v["pitch"]
    r, p = _pct(rate), _hz(pitch)
    if "vo" in flags:
        r -= 4
        p -= 1
    if "whisper" in flags:
        r -= 8
    return v["id"], f"{r:+d}%", f"{p:+d}Hz"


async def _synth(text, voice, rate, pitch, path):
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    com = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary", proxy=proxy)
    words = []
    with open(path, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append(dict(text=ch["text"], start=ch["offset"] / 1e7, end=(ch["offset"] + ch["duration"]) / 1e7))
    return words


CHAINS = {
    "base": "highpass=f=75,equalizer=f=200:t=q:w=1:g=1.5,equalizer=f=3000:t=q:w=1.4:g=2.5,"
            "acompressor=threshold=-22dB:ratio=3:attack=6:release=150:makeup=3",
    "vo": "highpass=f=70,equalizer=f=160:t=q:w=1:g=3,equalizer=f=2600:t=q:w=1.4:g=1.5,lowpass=f=11000,"
          "acompressor=threshold=-24dB:ratio=3.5:attack=5:release=160:makeup=4",
    "phone": "highpass=f=380,lowpass=f=3300,equalizer=f=1500:t=q:w=1:g=5,acompressor=threshold=-26dB:ratio=6:makeup=6,"
             "asoftclip=type=atan",
    "rec": "highpass=f=220,lowpass=f=5200,equalizer=f=1200:t=q:w=1:g=3,acompressor=threshold=-24dB:ratio=5:makeup=5",
}


def speak(who, text, ep, flags):
    """-> (mono float32 @48k, words[{text,start,end}])"""
    import kvoice
    if kvoice.available(who, ep):                       # open-source Kokoro voice for this episode
        cfg = kvoice.cast(who, ep)
        key = hashlib.md5(f"kokoro5|{cfg}|{sorted(f for f in flags if f in ('vo', 'whisper'))}|{text}".encode()).hexdigest()
        mp3, js = os.path.join(CACHE, key + ".wav"), os.path.join(CACHE, key + ".json")
        if not (os.path.exists(mp3) and os.path.exists(js)):
            import soundfile as sf
            a_, words_ = kvoice.synth(who, text, flags, ep)
            sf.write(mp3, a_, kvoice.KSR)
            json.dump(words_, open(js, "w"))
    else:
        voice, rate, pitch = voice_for(who, ep, flags)
        key = hashlib.md5(f"{voice}|{rate}|{pitch}|{text}".encode()).hexdigest()
        mp3, js = os.path.join(CACHE, key + ".mp3"), os.path.join(CACHE, key + ".json")
    if not (os.path.exists(mp3) and os.path.exists(js)):
        for attempt in range(5):
            try:
                words = asyncio.run(_synth(text, voice, rate, pitch, mp3))
                if os.path.getsize(mp3) > 800 and words:
                    json.dump(words, open(js, "w"))
                    break
            except Exception as e:  # network hiccup
                print("  tts retry", attempt, e)
        else:
            raise RuntimeError(f"TTS failed for {who}: {text}")
    words = json.load(open(js))
    chain = CHAINS["vo" if "vo" in flags else "phone" if "phone" in flags else "rec" if "rec" in flags else "base"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-af", chain, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    idx = np.where(np.abs(a) > 0.01)[0]
    if len(idx):
        i0, i1 = max(idx[0] - int(0.03 * SR), 0), min(idx[-1] + int(0.09 * SR), len(a))
        off = i0 / SR
        a = a[i0:i1]
        words = [dict(w, start=max(w["start"] - off, 0), end=max(w["end"] - off, 0)) for w in words]
    if "whisper" in flags:
        a *= 0.75
    a /= max(1e-6, np.percentile(np.abs(a), 99.5))
    a *= 0.5
    return a, words
