"""Sound mix, burned-in English captions and YouTube master. finish.py <silent.mkv> <out.mp4>"""
import sys, os, json, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "engine"))
import numpy as np, soundfile as sf
import sound as S
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1:3]; D = 8.0; SR = S.SR; n = int(D*SR)
L = json.load(open(f"{H}/audio/lines.json"))
buf = np.zeros((n, 2)); t = np.arange(n)/SR
def st(a, pan=0.0): return np.stack([a*(1-max(0, pan)*.55), a*(1+min(0, pan)*.55)], 1)
# rain on glass, wider than the voices
S.place(buf, np.stack([S.norm(S.lp(S.amb("street", D), 4200), 1), S.norm(S.lp(S.amb("street", D), 4200), 1)], 1), 0, .040)
S.place(buf, S.norm(S.amb("cafe", D)), 0, .022)
root = 138.59
dr = S.lp(np.sin(2*np.pi*root/2*t)+.6*np.sin(2*np.pi*root*.75*t)+.3*np.sin(2*np.pi*root*t), 600)
S.place(buf, S.norm(dr)*(.5+.5*np.clip(t/4.4, 0, 1))*(1-.7*np.clip((t-5.0)/.1, 0, 1)*(t < 5.35)), 0, .10)
for tt, m in ((.1, 1), (1.3, 1.189), (2.62, 1.5), (3.5, 1.335), (4.42, .891)):   # sparse piano
    d = S.T(2.2); f = root*2*m
    S.place(buf, S.verb((np.sin(2*np.pi*f*d)+.4*np.sin(4*np.pi*f*d)+.15*np.sin(6*np.pi*f*d))*S.env(len(d), .004, .55), .35, 1.8), tt, .085)
rs = S.T(1.2); S.place(buf, S.bp(S.noise(1.2), 500, 6000)*(rs/1.2)**2.5, 4.42, .050)     # riser into the focus pull
S.place(buf, S.s_sting(), 5.62, .42)                                                      # the tie comes into focus
for k in range(4):
    d = S.T(.35); b = np.sin(2*np.pi*50*d)*S.env(len(d), .002, .09)
    for o, g in ((0, 1), (.22, .6)): S.place(buf, b, 6.15+k*.55+o, .20*g)
voice = np.zeros((n, 2))
for l, pan, g in zip(L, (-.35, .35, .30), (1, 1, .92)):
    a, sr = sf.read(f"{H}/audio/{l['who']}.wav")
    if sr != SR: a = np.interp(np.arange(int(len(a)*SR/sr))*sr/SR, np.arange(len(a)), a)
    a = S.norm(a)*.62*g; S.place(voice, st(S.verb(a, .07, .7), pan), l["start"])
duck = S.lp(np.abs(voice).max(1), 5); duck = 1-.45*np.clip(duck/.08, 0, 1)
buf = buf*duck[:, None]+voice
buf *= np.clip((D-t)/.35, 0, 1)[:, None]*np.clip(t/.05, 0, 1)[:, None]
tmp = tempfile.mkdtemp(); sf.write(f"{tmp}/a.wav", np.clip(buf, -1, 1), SR)
# captions, one phrase at a time
J = next(l for l in L if l["who"] == "jason")["words"]; E = next(l for l in L if l["who"] == "elena"); M = next(l for l in L if l["who"] == "mark")
caps = [(E["start"], 2.60, "Mark? I haven't seen him in months."), (J[0]["start"], J[1]["start"]-.04, "Funny."),
        (J[1]["start"], J[-1]["end"]+.35, "He's wearing my wedding tie."), (M["start"], 7.72, "Jase... wait.")]
fp = subprocess.check_output(["fc-match", "-f", "%{file}", "DejaVu Sans:bold"]).decode()
for c in ("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",):
    if os.path.exists(c): fp = c
f = ImageFont.truetype(fp, 54); args, flt, last = [], [], "0:v"
from PIL import ImageFilter
for i, (a, b, s) in enumerate(caps):
    im = Image.new("RGBA", (1920, 1080)); sh = Image.new("RGBA", (1920, 1080)); w = f.getlength(s)
    ImageDraw.Draw(sh).text(((1920-w)/2, 962), s, font=f, fill=(0, 0, 0, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255)); sh = sh.filter(ImageFilter.GaussianBlur(6))
    im = Image.alpha_composite(im, sh); ImageDraw.Draw(im).text(((1920-w)/2, 960), s, font=f, fill=(255, 250, 240, 255), stroke_width=2, stroke_fill=(10, 10, 14, 255))
    im.save(f"{tmp}/{i}.png"); args += ["-i", f"{tmp}/{i}.png"]
    flt.append(f"[{last}][{i+2}:v]overlay=enable='between(t,{a:.3f},{b:.3f})'[v{i}]"); last = f"v{i}"
flt.append(f"[{last}]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-i", f"{tmp}/a.wav", *args, "-filter_complex", ";".join(flt)+";[1:a]loudnorm=I=-14:TP=-1.2:LRA=11,aresample=48000[a]",
    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
    "-c:a", "aac", "-b:a", "320k", "-t", "8", "-movflags", "+faststart", out], check=True)
