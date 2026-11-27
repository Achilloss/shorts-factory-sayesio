"""Free neural TTS (Microsoft Edge voices via edge-tts) with word timings."""
import asyncio, hashlib, json, os, subprocess
import numpy as np
import edge_tts

CACHE = os.path.join(os.path.dirname(__file__), "..", "cache", "tts")
os.makedirs(CACHE, exist_ok=True)
SR = 44100


async def _synth(text, voice, rate, pitch, mp3_path):
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary", proxy=proxy)
    words = []
    with open(mp3_path, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append(dict(text=ch["text"], start=ch["offset"] / 1e7,
                                  end=(ch["offset"] + ch["duration"]) / 1e7))
    return words


# "Broadcast" voice chain: clean lows, warm body, presence lift, firm compression, soft saturation.
PUNCH = ("highpass=f=80,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=4,"
         "equalizer=f=8000:t=h:w=1:g=2,"
         "acompressor=threshold=-20dB:ratio=4:attack=5:release=120:makeup=4,asoftclip=type=tanh")


def speak(text, voice, rate, pitch="+0Hz"):
    """Returns (float32 mono audio @44.1k, words[{text,start,end}])."""
    key = hashlib.md5(f"{voice}|{rate}|{pitch}|{text}".encode()).hexdigest()
    mp3, js = os.path.join(CACHE, key + ".mp3"), os.path.join(CACHE, key + ".json")
    if not (os.path.exists(mp3) and os.path.exists(js)):
        for attempt in range(4):
            try:
                words = asyncio.run(_synth(text, voice, rate, pitch, mp3))
                if os.path.getsize(mp3) > 1000 and words:
                    json.dump(words, open(js, "w"))
                    break
            except Exception as e:
                print(f"  ! tts retry {attempt}: {e}")
        else:
            raise RuntimeError("Edge TTS failed (check network / proxy).")
    words = json.load(open(js))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-af", PUNCH, "-f", "f32le", "-ac", "1",
                          "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    idx = np.where(np.abs(a) > 0.012)[0]          # trim leading/trailing silence
    if len(idx):
        i0, i1 = max(idx[0] - int(0.04 * SR), 0), min(idx[-1] + int(0.08 * SR), len(a))
        off = i0 / SR
        a = a[i0:i1]
        words = [dict(w, start=max(w["start"] - off, 0), end=max(w["end"] - off, 0)) for w in words]
    return a, words
