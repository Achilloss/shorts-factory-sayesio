"""Directed voices (same method as the Jason film): VoxCPM2 (Apache-2.0), run in /home/user/tts/venv.
A voice is designed from a written description; each line is spoken by that voice with an acting direction,
checked with speech recognition and pitch, and taken again when a word is unclear or it does not fit its shot.
usage: /home/user/tts/venv/bin/python engine/voice2.py epNN [epNN ...]
-> epNN/build/<id>.wav (44.1 kHz) + build/lines.json with the 30 fps mouth envelope; refs and takes stay in cache/voice2."""
import difflib, hashlib, json, os, re, subprocess, sys, time
import numpy as np, soundfile as sf
DF = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from directions import EP
T = os.environ.get("TTSROOT", "/home/user/tts")
CACHE = os.path.join(DF, "..", "cache", "voice2"); os.makedirs(CACHE, exist_ok=True)
SR, FPS = 44100, 30
CHAIN = "highpass=f=70,equalizer=f=200:t=q:w=1:g=1,equalizer=f=3200:t=q:w=1.4:g=1.5,acompressor=threshold=-22dB:ratio=2.2:attack=8:release=160:makeup=2"
NUM = {"1000": "a thousand", "20": "twenty", "30": "thirty", "46": "fortysix", "47": "fortyseven", "11": "eleven", "57": "fiftyseven", "1157": "eleven fiftyseven", "10": "ten", "3": "three", "2": "two", "1": "one", "6": "six"}
def norm(s):
    s = s.lower().replace("mum", "mom").replace("forty-six", "fortysix").replace("forty-seven", "fortyseven").replace("fifty-seven", "fiftyseven").replace("11:57", "1157").replace("$10 million", "ten million dollars").replace(",000", "000")
    return " ".join(NUM.get(w, w) for w in re.sub(r"[^a-z0-9 ]", "", re.sub(r"[-.]", " ", s)).split()).split()
def wer(a, b):
    a, b = norm(a), norm(b)
    return sum(max(i2 - i1, j2 - j1) for o, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes() if o != "equal") / max(1, len(a))
def melody(x, sr):
    import librosa
    f, v, _ = librosa.pyin(librosa.resample(x, orig_sr=sr, target_sr=16000), fmin=55, fmax=500, sr=16000, frame_length=1024)
    f = f[v]
    return (float(np.median(f)), float(np.std(12 * np.log2(f / np.median(f))))) if len(f) > 5 else (0., 0.)
def trim(x, sr):
    e = np.convolve(np.abs(x), np.ones(480) / 480, "same"); i = np.where(e > .045 * max(1e-6, e.max()))[0]
    if not len(i): return x
    x = x[max(0, i[0] - int(.04 * sr)): i[-1] + int(.12 * sr)].copy(); n = int(.01 * sr)
    x[:n] *= np.linspace(0, 1, n); x[-3 * n:] *= np.linspace(1, 0, 3 * n); return x
class Studio:
    def __init__(self):
        import torch, sherpa_onnx
        torch.set_num_threads(int(os.environ.get("THREADS", 4)))
        if not hasattr(torch.jit, "script"): torch.jit.script = lambda f, *a, **k: f   # newer torch dropped it
        from voxcpm import VoxCPM
        self.torch = torch
        self.m = VoxCPM(voxcpm_model_path=f"{T}/vox", enable_denoiser=False, zipenhancer_model_path=None, optimize=False, device="cpu")
        self.sr = self.m.tts_model.sample_rate
        f = lambda n: f"{T}/asr/small.en-{n}"
        self.rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f("encoder.int8.onnx"), decoder=f("decoder.int8.onnx"), tokens=f("tokens.txt"), language="en", task="transcribe", num_threads=4)
    def hear(self, x):
        import librosa
        s = self.rec.create_stream(); s.accept_waveform(16000, librosa.resample(np.pad(x, 8000), orig_sr=self.sr, target_sr=16000)); self.rec.decode_stream(s); return s.result.text.strip()
    def best(self, text, direct, ref, rng, out, room=99., tries=3):
        """room: seconds before the next line or cut; a take that is longer costs points."""
        if os.path.exists(out): return
        top, n = None, len(norm(text))
        for i in range(tries):
            self.torch.manual_seed(11 + 7 * i)
            x = trim(np.asarray(self.m.generate(text=f"({direct}){text}", reference_wav_path=ref, cfg_value=2.0, inference_timesteps=9, retry_badcase=False), np.float32).reshape(-1), self.sr)
            h = self.hear(x); p, liv = melody(x, self.sr); d = len(x) / self.sr
            bad = wer(text, h) * (.5 if n < 3 else 1) + (.5 if p and not rng[0] * .8 <= p <= rng[1] * (1.12 if ref is None else 1.4) else 0) + (max(0, 2 - liv) * .12 if n > 6 else 0) \
                + (.4 if d / max(n, 1) < .15 else 0) + max(0, d / room - 1) * 3
            if top is None or bad < top[0]: top = (bad, x, h, p, d)
            if bad < (.12 if n > 6 else .2): break
        sf.write(out, top[1], self.sr)
        print(f"{'ok' if top[0] < .25 else '!!'} {top[0]:.2f} takes {i + 1} {top[4]:.2f}s/{room:.2f} {top[3]:.0f}Hz | {text[:60]} | {top[2][:60]}", flush=True)
def parts(st, ep, key, ps, ref, rng, room, vid):
    """The feeling turns inside the line: every part is spoken with its own direction, then joined with a pause.
    ps: [(direction, text, pause before in s, loudness 0..1), ...]"""
    n = [max(1, len(norm(p[1]))) for p in ps]; free = max(.5, room - sum(p[2] for p in ps)); out = []
    for i, (d, say, gap, loud) in enumerate(ps):
        f = f"{CACHE}/{ep}_{key}_{i}_{h(vid, d, say)}.wav"; st.best(say, d + ", natural everyday speech", ref, rng, f, free * n[i] / sum(n) + .25)
        x, sr = sf.read(f); out += [np.zeros(int(gap * sr)), x / max(1e-6, np.abs(x).max()) * loud]
    f = f"{CACHE}/{ep}_{key}_all.wav"; sf.write(f, np.concatenate(out), sr); return f
def h(*a): return hashlib.sha1(json.dumps(a).encode()).hexdigest()[:14]
def main():
    st = Studio()
    for ep in sys.argv[1:]:
        t0 = time.time(); voices, spk, lines = EP[int(ep[2:])]
        C = json.load(open(f"{DF}/{ep}/cast.json")); E = json.load(open(f"{DF}/cpp/{ep}/ep.json"))
        cs = sorted((t, k) for k, t in E["cues"].items()) + [(E["black"], None)]
        room = {k: cs[i + 1][0] - t - .1 for i, (t, k) in enumerate(cs[:-1])}
        old = f"{DF}/{ep}/build/old_voice/lines.json"                 # episodes with acting timed to the first voices: stay near their length
        if int(ep[2:]) < 5 and os.path.exists(old):
            for k, l in json.load(open(old)).items(): room[k] = min(room.get(k, 99.), l["dur"] * 1.4 + .35)
        meta = {}; os.makedirs(f"{DF}/{ep}/build", exist_ok=True)
        for v, (desc, passage, rng) in voices.items(): st.best(passage, desc, None, rng, f"{CACHE}/ref_{ep}_{h(v, desc, passage)}.wav")
        for key, who, text in C["lines"]:
            v = spk[who]; desc, passage, rng = voices[v]; d = lines[key]
            ref = f"{CACHE}/ref_{ep}_{h(v, desc, passage)}.wav"
            if isinstance(d, list): take = parts(st, ep, key, d, ref, rng, min(room.get(key, 99.), 9.), h(desc, passage))
            else:
                d, say = d if isinstance(d, tuple) else (d, text); take = f"{CACHE}/{ep}_{key}_{h(desc, passage, d, say)}.wav"
                st.best(say, d + ", natural everyday speech", ref, rng, take, min(room.get(key, 99.), 9.))
            x, sr = sf.read(take); tempo = min(1.15, max(1., len(x) / sr / room.get(key, 99.)))
            af = CHAIN + (f",atempo={tempo:.4f}" if tempo > 1 else "")
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", take, "-af", af, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
            a = np.frombuffer(raw, np.float32).copy(); a *= .9 / max(1e-6, np.abs(a).max())
            sf.write(f"{DF}/{ep}/build/{key}.wav", a, SR, subtype="FLOAT")
            hop = SR // FPS; e = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a), hop)]); m = np.percentile(e, 95) or 1
            meta[key] = dict(who=who, text=text, dur=round(len(a) / SR, 3), env=[round(float(min(1., (float(q) / float(m)) ** .8)), 3) for q in e])
            if len(a) / SR > room.get(key, 99.) + .05: print("TOO LONG", ep, key, len(a) / SR, room[key])
        json.dump(meta, open(f"{DF}/{ep}/build/lines.json", "w"), ensure_ascii=False)
        print("VOICED", ep, round(time.time() - t0), "s", flush=True)
main()
