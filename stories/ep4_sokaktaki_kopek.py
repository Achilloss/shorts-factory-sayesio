from stories._pixar import sc, M_NARR, OLD_W
SLUG = "sokaktaki_kopek"
TITLE = "The Stray Dog Who Walked Me Home"
DESCRIPTION = "For 40 days, a stray dog followed me home from work. At my door, he always turned back..."
HASHTAGS = "#story #dog #emotional #loyalty #storytime #shorts #dogsoftiktok"
VOICES = dict(n=M_NARR, o=OLD_W)
CAPTION_SPEAKERS = ("n", "o")
TARGET = 62.0
PROG = [(48, [48, 52, 55]), (57, [57, 60, 64]), (53, [53, 57, 60]), (55, [55, 59, 62])]
HOOK = ("40 DAYS", "ONE DOG. SAME TIME.")
OUTRO = ("Some friends", "never stop walking you home.")
SCENES = [
    sc("hook", ("n", ["For forty days, a stray dog followed me home from work.", "And every time, at my front door, he turned back."], 0.3), sfx=["step"]),
    sc("follow", ("n", ["Same corner. Same time. Six fifteen, every evening.", "He walked two steps behind me, like he already knew the way."], 0.25), sfx=["step"]),
    sc("door", ("n", ["He never came in. Not once. He'd sit on the sidewalk, look up at my window, and quietly walk away."], 0.25)),
    sc("ask", ("n", ["I left him food. He never touched it.", "So one evening, I asked the old woman next door."], 0.25), sfx=["knock@asked"]),
    sc("lady", ("o", ["Oh, that's Max. He belonged to the man who lived in your flat. Mister Harris."], 0.3)),
    sc("twist", ("o", ["Every evening at six fifteen, he came home from the factory. And Max walked with him, all the way to the door."], 0.25)),
    sc("passed", ("o", ["He passed away last spring.", "Max still walks him home."], 0.3), tail=1.0, quiet=True),
    sc("end", ("n", ["On day forty-one, I left my door open.", "He stopped. He looked at me. Then he came in, and he stayed."], 0.4), tail=2.6),
]
