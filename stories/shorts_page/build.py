"""Library page of the ten Shorts, same layout as the long series page in green velvet -> deliver/shorts_page/
  python build.py <work folder> [media.json]"""
import json, os, re, subprocess, sys
from people import GROUPS, PEOPLE
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", ".."); D = os.path.join(R, "deliver"); OUT = os.path.join(D, "shorts_page")
DIRS = "honest_man_realistic calm_man man_from_1026 light_years no_one_dies equally_rich last_day never_alone sold_memories last_human".split()
COVER = [3, 50.4, 64, 24, 65, 51.5, 22, 42, 52, 42]
FIVE = "#roblox #minecraft #robloxstory #storytime #animation"
def video(n): return os.path.join(D, DIRS[n - 1], f"human_experiment_{n:02d}.mp4")
def ff(*a): subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, a)], check=True)
def story(n, d):
    p = os.path.join(R, "stories", d); return json.load(open(os.path.join(p, next(f for f in sorted(os.listdir(p)) if f.startswith(f"{n:02d}_")))))
def main(media=None):
    media = json.load(open(media)) if media else {}
    os.makedirs(OUT + "/c", exist_ok=True); os.makedirs(OUT + "/p", exist_ok=True)
    eps = []
    for n in range(1, 11):
        t = open(f"{D}/metadata_ep{n}.md").read()
        g = lambda k: re.search(r"\*\*" + k + r"\*\*.*?\n(.*?)(?=\n\*\*|\n###|\Z)", t, re.S)[1].strip()
        title = g("Title")
        if n == 6: title = "All Money Was Shared Equally… Then People Chased Something Else 💸 | The Human Experiment #6"
        tags = re.findall(r"#\w+", g("Tags")); lead = ["#roblox", "#minecraft", "#robloxstory", "#minecraftstory", "#robloxanimation", "#minecraftanimation", "#robloxshorts", "#minecraftshorts"]
        tags = lead + [x for x in tags if x not in lead]
        box = []
        for x in tags:
            if len(" ".join(y + "," for y in box + [x])) <= 495: box.append(x)
        j = lambda L: " ".join(x + "," for x in L)
        desc = g("Description") + "\n\n" + j(tags[:15])
        q = [l for l in g("Description").split("\n") if "Tell me in the comments" in l][0].replace(" Tell me in the comments", "")
        assert len(title) <= 100 and len(desc) <= 5000
        s = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video(n)], capture_output=True, text=True).stdout)
        eps.append(dict(n=n, name=story(n, "en")["title"], tr=story(n, "")["title"], len=str(round(s)) + " saniye", file=f"Roblox-ChatGPT-Senaryo-{n}.mp4", titles=[title], desc=desc, box=j(box), nbox=len(box), pool=j(tags), npool=len(tags), pin=q, tik=g("Caption") + "\n\n" + FIVE, **media.get(str(n), dict(watch="", mb=0, parts=[]))))
        ff("-ss", COVER[n - 1], "-i", video(n), "-frames:v", 1, "-vf", "scale=720:-1", "-q:v", 4, f"{OUT}/p/{n}.jpg")
    cast = []
    for id, name, g_, role, ep, look, wear, nature, st, line, pic in PEOPLE:
        said = " ".join(str(s.get("text") or s.get("say")) for s in story(ep, "en")["segments"])
        assert not line or line in said, (name, line)
        if isinstance(pic[0], str):
            k = 2400 / 910; hh = pic[3] * k; w = hh * .8; x = max(0, pic[1] * k - w / 2)
            ff("-i", f"{D}/cast/{pic[0]}.png", "-frames:v", 1, "-vf", f"crop={int(w)}:{int(hh)}:{int(x)}:{int(pic[2] * k)},scale=640:800:flags=lanczos", "-q:v", 3, f"{OUT}/c/{id}.jpg")
        else:
            ff("-ss", pic[1], "-i", video(pic[0]), "-frames:v", 1, "-vf", f"crop={pic[2]},scale=640:800:flags=lanczos", "-q:v", 3, f"{OUT}/c/{id}.jpg")
        cast.append(dict(id=id, name=name, g=g_, role=role, eps=[ep], look=look, wear=wear, nature=nature, story=st, line=line, lineEp=ep))
    t = open(f"{R}/stories/unplugged/texts/page.html").read()
    def r(a, b, c=1):
        nonlocal t
        assert t.count(a) >= 1, a
        t = t.replace(a, b)
    r("Roblox Dizi</title>", "Roblox ChatGPT Senaryo</title>"); r("<h1>Roblox Dizi", "<h1>Roblox ChatGPT Senaryo")
    t = re.sub(r'(claude:search" content=")[^"]*', r"\1Roblox tarzı on kısa hikâyenin (The Human Experiment) video arşivi: 1000 ışık yılı, 1026'dan gelen adam, son insan ve diğerleri. Videolar izlenir, indirilir, indirildi ve yüklendi diye işaretlenir. Başlık, açıklama, etiket ve TikTok metinleri kopyalanır. Karakterler sekmesi var. Zümrüt yeşili kadife sayfa. Shorts video library, upload checklist.", t)
    t = re.sub(r":root\{[^}]*\}", ":root{color-scheme:dark;--bg:#0f3d34;--panel:#174f44;--lift:#25665a;--ink:#f6f2e6;--soft:#bdd8cd;--hot:#f3a9b8;--dark:#08261f;--ok:#f7e0ae}", t, count=1)
    r("#6a2d3e", "#3b7a6c"); r("unplugged-marks", "roblox-senaryo-marks"); r("'roblox-dizi-'", "'roblox-senaryo-'"); r("dört bölümden", "on bölümden"); r("Dört bölüm, tek hikâye.", "On kısa hikâye.")
    r("e.tr+'. '+e.len+' dakika, 1080p.'", "e.tr+'. '+e.len+', 1080p.'"); r("e.len+' dakika'", "e.len")
    r("alts(e.titles.slice(1)),", ""); r("Sahne dakikaları, kadro ve '+e.k+' etiket içinde.'", "En önemli 15 etiket sonunda.'")
    t = re.sub(r"\n?  ?field\('Türkçe başlık'.*?\{lang:'tr',wide:1\}\)\);", "field('Türkçe adı','Türkçe başlık olarak kullanabilirsin.',e.tr,{lang:'tr',big:1,wide:1}));", t, flags=re.S)
    r("r.append(d,field('Sözü',c.lineEp+'. bölümden',c.line,{big:1}))", "r.append(d);if(c.line)r.append(field('Sözü',c.lineEp+'. bölümden',c.line,{big:1}))")
    noise = "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9 .35' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .75 0 0 0 0 1 0 0 0 0 .9 0 0 0 .16 0'/%3E%3C/filter%3E%3Crect width='220' height='220' filter='url(%23n)'/%3E%3C/svg%3E\")"
    r("</style>", f"""/* velvet: a fine nap, wide soft sheen, no hard edges */
body{{background:{noise},radial-gradient(120vw 70vh at 85% 0,#1c6354 0,transparent 70%) fixed,radial-gradient(110vw 80vh at 0 100%,#17584a 0,transparent 70%) fixed,var(--bg)}}
header{{background:{noise},radial-gradient(90% 160% at 25% 0,#13493d,#08261f 75%);border-radius:0 0 30px 30px;box-shadow:0 14px 40px #041a1580}}
.card,section.f,.k{{background:{noise},radial-gradient(130% 90% at 20% 0,#226556,#14483d 75%);border-radius:26px;box-shadow:0 14px 34px #041a1566,inset 0 1px 0 #ffffff1c}}
button{{border-radius:18px;box-shadow:inset 0 1px 0 #ffffff1f,inset 0 -8px 16px #00000014;transition:filter .2s}}button:hover:enabled{{filter:brightness(1.08)}}
.hot{{background:radial-gradient(120% 180% at 30% 0,#fbc6cf,#ee9aac)}}nav a{{border-bottom-width:4px}}video,.face,#msg{{border-radius:24px}}.mark::before{{border-radius:7px}}
#list{{grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr))}}.card{{display:grid;grid-template-columns:118px minmax(0,1fr)}}.card .pic{{aspect-ratio:auto;height:100%;min-height:230px;border-radius:0;box-shadow:none}}.pic::after{{border-width:14px 0 14px 24px}}.two button{{padding:0 6px;font-size:14px}}.card .mark::before{{margin-right:6px}}
.top{{grid-template-columns:minmax(0,320px) minmax(0,1fr)}}video{{aspect-ratio:9/16}}
@media(max-width:760px){{.top{{grid-template-columns:minmax(0,1fr)}}video{{max-height:72vh;object-fit:contain}}}}
@media(prefers-reduced-motion:reduce){{button{{transition:none}}}}
</style>""")
    data = json.dumps(dict(eps=eps, cast=cast, groups=GROUPS), ensure_ascii=False).replace("<", "\\u003c")
    open(OUT + "/index.html", "w").write(t.replace("__DATA__", data)); print(len(eps), len(cast), [len(e["titles"][0]) for e in eps], [len(e["box"]) for e in eps])
main(*sys.argv[1:])
