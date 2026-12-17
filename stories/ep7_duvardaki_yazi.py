from stories._pixar import sc, M_NARR, OLD_W
SLUG = "duvardaki_yazi"
TITLE = "The Words Behind My Wallpaper"
DESCRIPTION = "I peeled the old wallpaper in my new apartment. Underneath: a date, two names, and 60 years of notes..."
HASHTAGS = "#story #love #emotional #mystery #storytime #shorts #wholesome"
VOICES = dict(n=M_NARR, a=OLD_W)
CAPTION_SPEAKERS = ("n", "a")
TARGET = 62.0
PROG = [(48, [48, 52, 55]), (53, [53, 57, 60]), (57, [57, 60, 64]), (55, [55, 59, 62])]
HOOK = ("BEHIND MY WALLPAPER", "60 YEARS OF NOTES")
OUTRO = ("Every home", "remembers its love story.")
SCENES = [
    sc("hook", ("n", ["When I moved into my new apartment, I peeled off the old wallpaper.", "Underneath, someone had written a date. And two names."], 0.3), sfx=["unfold@peeled"]),
    sc("first", ("n", ["June, nineteen sixty-two. Anna and Tom. Our first home."], 0.3)),
    sc("more", ("n", ["I kept peeling. There were more notes. Same handwriting. Spread across sixty years."], 0.25), sfx=["unfold@peeling"]),
    sc("notes", ("n", ["Our baby girl took her first steps right here.", "She left for college today. The house is too quiet."], 0.25)),
    sc("later", ("n", ["Forty years together. Still dancing in this kitchen.", "Tom is gone. I still talk to him here, every morning."], 0.25), tail=0.6),
    sc("last", ("n", ["Next to the window, in shaky letters, I found the very last one."], 0.3), sfx=["unfold@found"]),
    sc("twist", ("a", ["To whoever lives here next: we were so happy here. Please be happy too."], 0.4), tail=1.1, quiet=True),
    sc("end", ("n", ["I never put the wallpaper back.", "I just added one line under hers: Thank you, Anna. I'll try."], 0.4), tail=2.6),
]
