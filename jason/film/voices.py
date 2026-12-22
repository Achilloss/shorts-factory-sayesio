"""Directed voices for the film: VoxCPM2 (Apache-2.0). Each character has one designed reference voice;
every line is spoken by that voice with a written acting direction, checked with speech recognition, and
re-taken with another seed when a word is unclear.

usage: python voices.py refs            design the reference voices
       python voices.py part N [ep..]   voice the lines of a part
"""
import hashlib, json, os, re, sys, time, difflib
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
OUT = os.path.join(ROOT, "cache", "film", "voice")
MODEL = os.environ.get("VOXCPM", "/home/user/tts/vox")
ASR = os.path.join(ROOT, "cache", "asr", "sherpa-onnx-whisper-small.en")
sys.path.insert(0, HERE)
import script  # noqa: E402

# id -> (voice description, reference passage, expected median pitch range in Hz)
CAST = {
    "jason": ("A young British man, twenty-nine, friendly down-to-earth voice, a bit nervous, northern English accent",
              "Hang on, hang on, it's all there. I counted it twice, honest. Have a lovely day, yeah?", (100, 185)),   # the user's pick, no. 3
    "elena": ("A British woman, twenty-eight, smooth slightly husky voice, guarded and elegant, natural conversational delivery",
              "I was going to tell you, I swear. I just needed the right moment, and it never came.", (150, 250)),
    "ruth": ("An Irish woman in her sixties, gentle, warm, slightly tired motherly voice, soft Irish accent",
             "My boy counts his change and hands it back. That's how I raised him.", (140, 250)),
    "ben": ("An Irish man in his mid thirties, friendly easy voice, Cork accent, a little rough",
            "Course I have it, little brother. I'll bring it in. Don't you worry about a thing.", (85, 170)),
    "mark": ("A young British man, thirty-one, quick charming salesman voice, bright and slick, London accent",
             "Last page just says you received it. Sign and go, mate, you'll be late.", (95, 180)),
    "victor": ("A British man in his late fifties, very deep, slow, quiet, commanding upper-class voice, menacing calm",
               "Sit down. I have just one question for you, and I will only ask it once.", (65, 125)),
    "nina": ("A British woman, thirty-six, crisp confident lawyer voice, smooth and controlled, mid-low pitch",
             "It's a clerical error, that's all. I'm going to fix it. I promise you that.", (150, 250)),
    "leo": ("An Australian man in his early thirties, relaxed laid-back voice, slightly nasal",
            "Yeah, course, mate. I'll bring it down tonight. Not one frame missing.", (90, 180)),
    "frank": ("A West African British man in his sixties, deep gravelly dignified voice, slow and steady",
              "Thirty-seven families, son. Every name is in there, and I know every one of them.", (65, 135)),
    "arthur": ("A cockney man in his sixties, raspy smoker's voice, sly and amused, streetwise",
               "Easy, son. My daughter described you very well. Very well indeed.", (70, 150)),
    "ellis": ("A Scottish man in his mid forties, dry, measured police detective voice, calm and precise",
              "I've read your statement twice. Then I read it again. Something doesn't add up.", (75, 150)),
    "celeste": ("A British woman in her fifties, rich velvety elegant voice, slow, amused, sophisticated",
                "This man has never told a lie in his life. That's what I told them, anyway.", (135, 230)),
    "planner": ("A British woman of forty, kind flustered event planner, quick breathy voice",
                "I'm so sorry about this. I really don't know what to tell you.", (160, 280)),
    "guard": ("A middle-aged British security guard, deep flat heavy voice", "That stays in the building. Those are my orders.", (65, 135)),
    "reporter": ("A young British woman, sharp energetic television reporter voice", "Channel Six. Quick question for you, if you have a moment.", (160, 280)),
    "anchor": ("A British woman, forty-five, composed authoritative television news anchor voice", "Good evening. Our top story tonight comes from the London docks.", (150, 260)),
    "clerk": ("A soft-spoken young British Asian woman, polite bank clerk voice", "I'm so sorry, sir. There's really nothing I can do from here.", (160, 290)),
    "officer": ("A British police officer, forty, firm blunt northern English male voice", "Stay where you are, please, and keep your hands where I can see them.", (80, 170)),
    "dispatch": ("A British woman, emergency telephone operator, brisk calm clear voice", "You're through to the operator. Please stay on the line.", (160, 270)),
    "auditor": ("A bored young British male official, flat nasal voice", "Next in line, please. Have your card ready.", (85, 180)),
    "malta": ("A polite Maltese man in his forties, light Mediterranean accent, hotel staff voice", "Good afternoon, sir. I hope you are enjoying the sunshine.", (80, 180)),
    "cabbie": ("A young London cab driver, twenty-four, eager breathless cheerful cockney voice", "I've been looking all over for you! You left this in the back.", (95, 200)),
}
MOOD = {
    "vo": "quiet inner monologue, close to the microphone, reflective and full of feeling, unhurried",
    "neutral": "natural, conversational", "smile": "warm, with a smile in the voice", "worry": "anxious, unsure, slightly breathless",
    "fear": "frightened, trembling, short of breath", "shock": "stunned, almost speechless", "sad": "heartbroken, quiet, heavy",
    "cry": "voice breaking, holding back tears", "angry": "furious, raised voice, raw", "cold": "cold, low, controlled, deliberate",
    "smirk": "sly, amused, self-satisfied", "tender": "tender, soft, loving", "grin": "gleeful, chuckling",
}
# the narrator hardens as the story goes on
ARC = {1: "innocent and open", 2: "bruised, bitter", 3: "darker, lower, colder, slower", 4: "weary, dark, calm"}
# Jason tells the story the way you tell a mate: the scene colours the voice, never a "narrator" tone
TELL = {"calm": "chatty and lively, telling a mate a story", "warm": "chatty, fond, with a smile", "sad": "talking to a close friend, hurt, honest",
        "tense": "quick and nervous, telling a friend what happened next", "dark": "talking to a friend, dry humour, bitter edge"}
SAY = {r"\bElena\b": "Elaina", r"\bD\.I\.": "Dee Eye", r"\bOi\b": "Oy", r"£(\d+)": r"\1 pounds"}


def spoken(t):
    for a, b in SAY.items():
        t = re.sub(a, b, t)
    return t


def direction(it, part, ep):
    d = MOOD[it["expr"]]
    if it["who"] == "jason":
        d = TELL[it.get("mood", "calm")] if it["vo"] else d + ", natural everyday speech"
        if ep == 31:
            d += ", older, at peace"
    if "whisper" in it["flags"]:
        d = "whispering, barely audible, " + d
    return d


def key(it, part, ep):
    return hashlib.sha1(json.dumps([it["who"], it["text"], direction(it, part, ep), "v3" if it["who"] == "jason" else "v1"]).encode()).hexdigest()[:16]


def path(it, part, ep):
    return os.path.join(OUT, key(it, part, ep) + ".wav")


NUM = dict(zip("0 1 2 3 4 5 6 7 8 9 10 11 14 20 26 37 40".split(),
               "zero one two three four five six seven eight nine ten eleven fourteen twenty twentysix thirtyseven forty".split()))


def norm(s):
    s = s.lower().replace("%", " percent").replace("twenty-six", "twentysix").replace("thirty-seven", "thirtyseven")
    s = re.sub(r"\bmum\b", "mom", s).replace("mum's", "mom's").replace("elaina", "elena")
    return [NUM.get(w, w) for w in re.sub(r"[^a-z0-9 ]", "", s.replace("-", " ").replace("...", " ").replace(".", " ")).split()]


def wer(a, b):
    a, b = norm(a), norm(b)
    ops = difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes()
    return sum(max(i2 - i1, j2 - j1) for o, i1, i2, j1, j2 in ops if o != "equal") / max(1, len(a))


def f0(x, sr):
    import librosa
    y = librosa.resample(x, orig_sr=sr, target_sr=16000)
    f, v, _ = librosa.pyin(y, fmin=55, fmax=420, sr=16000, frame_length=1024)
    f = f[v]
    return float(np.median(f)) if len(f) > 5 else 0.


def spread(x, sr):
    """liveliness: standard deviation of the melody in semitones"""
    import librosa
    y = librosa.resample(x, orig_sr=sr, target_sr=16000)
    f, v, _ = librosa.pyin(y, fmin=60, fmax=420, sr=16000, frame_length=1024)
    f = f[v]
    return float(np.std(12 * np.log2(f / np.median(f)))) if len(f) > 8 else 0.


class Studio:
    def __init__(self):
        import torch, sherpa_onnx
        torch.set_num_threads(int(os.environ.get("THREADS", 4)))
        if not hasattr(torch.jit, "script"):
            torch.jit.script = lambda f, *a, **k: f
        from voxcpm import VoxCPM
        self.torch = torch
        self.m = VoxCPM(voxcpm_model_path=MODEL, enable_denoiser=False, zipenhancer_model_path=None, optimize=False, device="cpu")
        self.sr = self.m.tts_model.sample_rate
        f = lambda n: os.path.join(ASR, "small.en-" + n)
        self.rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f("encoder.int8.onnx"), decoder=f("decoder.int8.onnx"),
                                                              tokens=f("tokens.txt"), language="en", task="transcribe", num_threads=4)

    def hear(self, x):
        import librosa
        s = self.rec.create_stream()
        s.accept_waveform(16000, librosa.resample(x, orig_sr=self.sr, target_sr=16000))
        self.rec.decode_stream(s)
        return s.result.text.strip()

    def take(self, text, direct, seed, ref=None, steps=9, cfg=2.0):
        self.torch.manual_seed(seed)
        w = self.m.generate(text=f"({direct}){spoken(text)}", reference_wav_path=ref, cfg_value=cfg,
                            inference_timesteps=steps, retry_badcase=False)
        return trim(np.asarray(w, np.float32).reshape(-1), self.sr)

    def best(self, text, direct, ref, rng, tries=3, out=None):
        top = None
        n = len(norm(text))
        for i in range(tries):
            x = self.take(text, direct, 11 + 7 * i, ref)
            h = self.hear(x)
            d, p = len(x) / self.sr, f0(x, self.sr)
            pace = d / max(n, 1)
            flat = max(0, 2.2 - spread(x, self.sr)) * .12 if n > 8 else 0
            bad = flat + wer(text, h) + (0.5 if p and not rng[0] * .85 <= p <= rng[1] * 1.3 else 0) + (0.6 if pace > 1.1 and n > 3 else 0) \
                + (0.4 if pace < .17 else 0)
            if top is None or bad < top[0]:
                top = (bad, x, h, p, d)
            if bad < (.12 if n > 6 else .3):
                break
        sf.write(out, top[1], self.sr)
        print(f"{'ok' if top[0] < .2 else '!!'} {top[0]:.2f} takes {i + 1} {top[4]:.1f}s {top[3]:.0f}Hz | {text[:60]} | {top[2][:60]}", flush=True)
        return top


def trim(x, sr, thr=.012):
    e = np.convolve(np.abs(x), np.ones(480) / 480, "same")
    i = np.where(e > thr * max(1e-6, e.max()) * 4)[0]
    if not len(i):
        return x
    a, b = max(0, i[0] - int(.05 * sr)), min(len(x), i[-1] + int(.16 * sr))
    x = x[a:b].copy()
    n = int(.012 * sr)
    x[:n] *= np.linspace(0, 1, n)
    x[-n * 3:] *= np.linspace(1, 0, n * 3)
    return x


def ref(who):
    return os.path.join(OUT, f"ref_{who}.wav")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    st = Studio()
    if sys.argv[1] == "refs":
        for w in sys.argv[2:] or CAST:
            if not os.path.exists(ref(w)):
                print(w, end=" ")
                st.best(CAST[w][1], CAST[w][0], None, CAST[w][2], 3, ref(w))
    else:
        part = int(sys.argv[2])
        eps = set(map(int, sys.argv[3:]))
        for c in script.parse()[part]["chapters"]:
            if eps and c["ep"] not in eps:
                continue
            for it in c["items"]:
                if it["k"] == "say" and it["who"] not in os.environ.get("SKIP", "").split(",") and it["who"] in (os.environ.get("ONLY") or it["who"]).split(",") and not os.path.exists(path(it, part, c["ep"])):
                    print(c["ep"], it["who"], end=" ")
                    st.best(it["text"], direction(it, part, c["ep"]), ref(it["who"]), CAST[it["who"]][2], 3, path(it, part, c["ep"]))
    print("done", round(time.time() - t0), "s")
