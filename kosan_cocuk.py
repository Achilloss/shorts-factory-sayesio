"""10 sn dikey (1080x1920) minimalist çöp adam animasyonu:
karanlık gecede düz yolda yürüyen çocuk, flaş geçişi, sonra koşu.
Görüntü PIL ile, ses numpy ile sentezlenir, ffmpeg ile birleştirilir."""
import math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else "out.mp4"
WAV = OUT.rsplit(".", 1)[0] + "_audio.wav"
W, H, FPS, DUR = 1080, 1920, 30, 10.0
SS = 2                      # süper örnekleme (kenar yumuşatma)
SW, SH = W * SS, H * SS
N = int(FPS * DUR)
GROUND = 1300               # yol üst çizgisi (1x)
T_FLASH = 5.0

def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def blend(t):               # 0 = yürüyüş, 1 = koşu
    return smooth((t - T_FLASH) / 0.6)

# ---- hareket zaman çizelgesi (görüntü ve ses aynı fazı kullanır) ----
def integrate(rate):
    dt = 1.0 / rate
    n = int(DUR * rate) + 1
    phase = np.zeros(n); scroll = np.zeros(n)
    p = s = 0.0
    for i in range(n):
        t = i * dt
        b = blend(t)
        freq = 0.95 + (1.65 - 0.95) * b          # adım döngüsü / sn
        speed = 230 + (1250 - 230) * b           # px/sn zemin kayması
        phase[i], scroll[i] = p, s
        p += 2 * math.pi * freq * dt
        s += speed * dt
    return phase, scroll

PH_V, SC_V = integrate(FPS)

# ---- çöp adam ----
def pose(phi, b):
    A = 0.42 + 0.48 * b          # uyluk salınımı
    K = 0.55 + 1.05 * b          # diz bükümü
    ARM = 0.45 + 0.55 * b
    ELB = 0.25 + 1.35 * b
    lean = 0.06 + 0.30 * b
    TH, SHN, TOR, UA, FA, HR = 105, 105, 135, 75, 70, 36
    def leg(ph):
        a = A * math.sin(ph)
        flex = K * max(0.0, math.cos(ph)) ** 1.2
        knee = (math.sin(a) * TH, math.cos(a) * TH)
        sa = a - flex
        foot = (knee[0] + math.sin(sa) * SHN, knee[1] + math.cos(sa) * SHN)
        return knee, foot
    l1, l2 = leg(phi), leg(phi + math.pi)
    low = max(l1[1][1], l2[1][1])
    bounce = b * 18 * abs(math.sin(phi))       # koşuda havada kalma
    hip = (0.0, -low - bounce)
    neck = (hip[0] + math.sin(lean) * TOR, hip[1] - math.cos(lean) * TOR)
    head = (neck[0] + math.sin(lean) * (HR + 8), neck[1] - math.cos(lean) * (HR + 8))
    def arm(ph):
        ua = -ARM * math.sin(ph) + lean * 0.5
        elbow = (neck[0] + math.sin(ua) * UA, neck[1] + math.cos(ua) * UA)
        fa = ua + ELB
        hand = (elbow[0] + math.sin(fa) * FA, elbow[1] + math.cos(fa) * FA)
        return elbow, hand
    a1, a2 = arm(phi), arm(phi + math.pi)
    P = lambda q: (hip[0] + q[0], hip[1] + q[1])
    return dict(hip=hip, neck=neck, head=head, hr=HR,
                legs=[(P(l1[0]), P(l1[1])), (P(l2[0]), P(l2[1]))], arms=[a1, a2])

def draw_figure(d, cx, gy, pz, back_col, front_col):
    s = SS
    T = lambda q: ((cx + q[0]) * s, (gy + q[1]) * s)
    lw = 13 * s
    def seg(p, q, col):
        d.line([T(p), T(q)], fill=col, width=lw)
        for r in (p, q):
            x, y = T(r); d.ellipse([x - lw / 2, y - lw / 2, x + lw / 2, y + lw / 2], fill=col)
    def limb(root, pair, col):
        seg(root, pair[0], col); seg(pair[0], pair[1], col)
    # arkadaki kol/bacak biraz soluk
    limb(pz["neck"], pz["arms"][1], back_col)
    limb(pz["hip"], pz["legs"][1], back_col)
    seg(pz["hip"], pz["neck"], front_col)
    limb(pz["hip"], pz["legs"][0], front_col)
    limb(pz["neck"], pz["arms"][0], front_col)
    hx, hy = T(pz["head"]); r = pz["hr"] * s
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=front_col)

# ---- sabit katmanlar ----
rng = np.random.default_rng(7)
def make_sky():
    y = np.linspace(0, 1, SH)[:, None]
    top, bot = np.array([4, 5, 10]), np.array([16, 19, 30])
    g = top + (bot - top) * y[..., None] ** 1.4
    img = np.broadcast_to(g, (SH, SW, 3)).astype(np.uint8)
    return Image.fromarray(img.copy())
SKY = make_sky()
STARS = [(rng.uniform(0, 3 * W), rng.uniform(80, GROUND - 450), rng.uniform(1.2, 3.2),
          rng.uniform(0.3, 1.0)) for _ in range(140)]
HILL_PTS = [(x, GROUND - 160 - 110 * math.sin(x / 420) - 60 * math.sin(x / 170 + 1.3))
            for x in range(0, 6000, 40)]

def make_glow():
    gs = 900 * SS
    yy, xx = np.mgrid[0:gs, 0:gs]
    cx = gs / 2
    # yukarıdan aşağı açılan ışık konisi
    dy = np.clip((yy - 150 * SS) / (gs - 150 * SS), 0, 1)
    width = 0.08 + 0.42 * dy
    dx = np.abs(xx - cx) / gs
    cone = np.clip(1 - dx / width, 0, 1) ** 1.6 * (0.35 + 0.65 * dy) * 0.22
    halo = np.exp(-(((xx - cx) ** 2 + (yy - 150 * SS) ** 2) / (2 * (60 * SS) ** 2))) * 0.9
    a = np.clip(cone + halo, 0, 1)
    rgba = np.zeros((gs, gs, 4), np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 170, 195, 235
    rgba[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(rgba)
GLOW = make_glow()
LAMP_GAP, LAMP_H = 760, 640

def make_vignette():
    yy, xx = np.mgrid[0:SH, 0:SW]
    r = np.sqrt(((xx - SW / 2) / (SW * 0.62)) ** 2 + ((yy - SH * 0.6) / (SH * 0.62)) ** 2)
    a = np.clip((r - 0.55) / 0.6, 0, 1) ** 1.3 * 235
    rgba = np.zeros((SH, SW, 4), np.uint8); rgba[..., 3] = a.astype(np.uint8)
    return Image.fromarray(rgba)
VIG = make_vignette()

# ---- kare çizimi ----
def render(i):
    t = i / FPS
    b = blend(t)
    phi, sc = PH_V[i], SC_V[i]
    img = SKY.copy()
    d = ImageDraw.Draw(img, "RGBA")
    s = SS
    # yıldızlar (çok yavaş paralaks)
    for (x, y, r, a) in STARS:
        xx = (x - sc * 0.03) % (3 * W)
        if xx < W:
            tw = 0.6 + 0.4 * math.sin(t * 2 + x)
            c = int(200 * a * tw)
            d.ellipse([(xx - r) * s, (y - r) * s, (xx + r) * s, (y + r) * s], fill=(c, c, c + 20))
    # tepeler
    off = (sc * 0.15) % 2600
    pts = [((x - off) * s, y * s) for x, y in HILL_PTS if -100 < x - off < W + 100]
    d.polygon(pts + [(W * s, GROUND * s), (0, GROUND * s)], fill=(13, 15, 24))
    # sokak lambaları
    base = sc * 0.85
    k0 = int(base // LAMP_GAP) - 1
    for k in range(k0, k0 + 4):
        x = k * LAMP_GAP - base + 300
        if -500 < x < W + 500:
            top = GROUND - LAMP_H
            img.paste(GLOW, (int((x + 40 - 450) * s), int((top + 9 - 150) * s)), GLOW)
            d.line([(x * s, GROUND * s), (x * s, top * s)], fill=(28, 31, 42), width=9 * s)
            d.line([(x * s, top * s), ((x + 40) * s, top * s)], fill=(28, 31, 42), width=7 * s)
            d.ellipse([(x + 28) * s, (top + 2) * s, (x + 52) * s, (top + 16) * s], fill=(230, 238, 255))
    # yol
    d.rectangle([0, GROUND * s, W * s, (GROUND + 70) * s], fill=(70, 76, 92))
    d.rectangle([0, GROUND * s, W * s, (GROUND + 5) * s], fill=(150, 160, 180))
    d.rectangle([0, (GROUND + 70) * s, W * s, H * s], fill=(8, 9, 14))
    doff = sc % 160
    for k in range(-1, W // 160 + 2):
        x = k * 160 - doff
        d.rectangle([x * s, (GROUND + 32) * s, (x + 80) * s, (GROUND + 40) * s], fill=(205, 212, 225))
    # koşu çizgileri
    cx = 470 + 160 * smooth((t - 6.5) / 3.3)
    if b > 0.05:
        for k in range(7):
            yy = GROUND - 60 - k * 55 + 10 * math.sin(k * 3.1)
            ln = (120 + 60 * ((k * 37) % 5)) * b
            ph = ((t * 9 + k * 0.37) % 1.0)
            x0 = cx - 90 - ph * 260
            al = int(150 * b * (1 - ph))
            d.line([(x0 * s, yy * s), ((x0 - ln) * s, yy * s)], fill=(220, 230, 255, al), width=4 * s)
    # gölge + çocuk
    pz = pose(phi, b)
    d.ellipse([(cx - 60) * s, (GROUND - 6) * s, (cx + 60) * s, (GROUND + 8) * s], fill=(0, 0, 0, 120))
    draw_figure(d, cx, GROUND, pz, (150, 158, 178), (245, 248, 255))
    img.paste(VIG, (0, 0), VIG)
    img = img.resize((W, H), Image.LANCZOS)
    # koşuda hafif kamera sarsıntısı
    if b > 0:
        dx = int(5 * b * math.sin(t * 47)); dy = int(4 * b * math.sin(t * 61 + 1))
        img = img.transform(img.size, Image.AFFINE, (1, 0, dx, 0, 1, dy), fillcolor=(5, 6, 10))
    # flaş geçişi
    fa = 0.0
    if T_FLASH - 0.12 <= t < T_FLASH:
        fa = (t - (T_FLASH - 0.12)) / 0.12
    elif t >= T_FLASH:
        fa = math.exp(-(t - T_FLASH) / 0.12)
    # sonda karanlığa kararma
    fade = smooth((t - 9.45) / 0.55)
    arr = np.asarray(img).astype(np.float32)
    if fa > 0.003:
        arr = arr * (1 - fa) + 255 * fa
    if fade > 0:
        arr = arr * (1 - fade)
    return arr.clip(0, 255).astype(np.uint8).tobytes()

# ---- ses ----
SR = 44100
def audio():
    n = int(SR * DUR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    rnd = np.random.default_rng(3)
    # rüzgâr: süzülmüş gürültü
    w = np.cumsum(rnd.normal(0, 1, n)); w -= np.convolve(w, np.ones(4000) / 4000, "same")
    w /= np.abs(w).max() + 1e-9
    out += 0.09 * w * (0.7 + 0.3 * np.sin(t * 0.9))
    def add(at, sig, gain=1.0):
        i = int(at * SR)
        if i >= n: return
        j = min(n, i + len(sig)); out[i:j] += gain * sig[: j - i]
    def thump(f0=90, dur=0.09, noise=0.3):
        tt = np.arange(int(SR * dur)) / SR
        env = np.exp(-tt / (dur / 4))
        f = f0 * (1 + 1.5 * np.exp(-tt / 0.01))
        return env * (np.sin(2 * np.pi * np.cumsum(f) / SR) + noise * rnd.normal(0, 1, len(tt)) * np.exp(-tt / 0.008))
    # ayak sesleri: faz π/2 + kπ noktalarında
    ph, _ = integrate(SR // 10)
    tt10 = np.arange(len(ph)) / (SR // 10)
    steps = np.floor((ph - math.pi / 2) / math.pi)
    for k in np.nonzero(np.diff(steps) > 0)[0]:
        tm = tt10[k + 1]
        if tm < 9.6:
            add(tm, thump(110, 0.07, 0.6), 0.22 + 0.25 * blend(tm))
    # ritim: 120 bpm; flaştan önce yumuşak kalp atışı, sonra tam bas
    beat = 0.5
    for k in range(int(DUR / beat)):
        tm = k * beat
        if tm < T_FLASH:
            if k % 2 == 0:
                add(tm, thump(55, 0.25, 0.05), 0.35); add(tm + 0.18, thump(50, 0.2, 0.05), 0.22)
        else:
            add(tm, thump(52, 0.32, 0.1), 0.75)
            hat = rnd.normal(0, 1, int(SR * 0.03)) * np.exp(-np.arange(int(SR * 0.03)) / (SR * 0.006))
            add(tm + beat / 2, hat, 0.12)
    # bas hattı (flaştan sonra)
    m = t >= T_FLASH
    notes = [41.2, 41.2, 49.0, 36.7]
    idx = ((t - T_FLASH) // 1.0).astype(int) % 4
    fb = np.array(notes)[idx]
    bass = np.sin(2 * np.pi * np.cumsum(fb) / SR)
    bass = np.tanh(2.2 * bass) * 0.22
    puls = 0.6 + 0.4 * np.abs(np.sin(np.pi * (t - T_FLASH) / beat))
    out += np.where(m, bass * puls * np.clip((t - T_FLASH) / 0.3, 0, 1), 0)
    # flaş: yükselen hışırtı + patlama
    wl = int(SR * 0.6)
    nz = rnd.normal(0, 1, wl)
    sw = np.convolve(nz, np.ones(6) / 6, "same") * np.linspace(0, 1, wl) ** 2
    add(T_FLASH - 0.6, sw, 0.35)
    add(T_FLASH, thump(40, 0.9, 0.5), 0.9)
    # son kararma
    out *= np.clip((DUR - t) / 0.6, 0, 1)
    out /= np.abs(out).max() + 1e-9
    out *= 0.9
    pcm = (out * 32767).astype(np.int16)
    with wave.open(WAV, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())

audio()
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", WAV,
                       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
                       "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT],
                      stdin=subprocess.PIPE)
for i in range(N):
    ff.stdin.write(render(i))
    if i % 30 == 0:
        print(f"kare {i}/{N}", flush=True)
ff.stdin.close(); ff.wait()
print("bitti:", OUT, ff.returncode)
