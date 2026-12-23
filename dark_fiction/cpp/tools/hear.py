"""Hear the dialogue inside a finished episode (music and effects included) and compare it with the script.
usage: /home/user/tts/venv/bin/python tools/hear.py epNN"""
import glob, json, re, subprocess, sys
import numpy as np, sherpa_onnx
T = "/home/user/tts/asr/small.en-"; ep = sys.argv[1]
r = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=T + "encoder.int8.onnx", decoder=T + "decoder.int8.onnx", tokens=T + "tokens.txt", language="en", task="transcribe", num_threads=2)
E = json.load(open(f"{ep}/ep.json")); L = json.load(open(f"../{E['src']}/build/lines.json")); V = f"{ep}/{E['file']}_cpp_{ep}.mp4"
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", V, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
print(V, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,duration", "-of", "csv=p=0", V], capture_output=True, text=True).stdout.split())
n = lambda s: re.sub(r"[^a-z]", "", s.lower().replace("mum", "mom"))
for k, t in E["cues"].items():
    x = a[int(max(0, t - .1) * 16000):int((t + L[k]["dur"] + .15) * 16000)]; s = r.create_stream(); s.accept_waveform(16000, np.pad(x, 4000)); r.decode_stream(s); h = s.result.text.strip()
    print("ok " if n(h) == n(L[k]["text"]) else "?? ", k, L[k]["text"], "=>", h)
