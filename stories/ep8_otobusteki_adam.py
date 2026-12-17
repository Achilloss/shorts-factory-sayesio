from stories._pixar import sc, F_YOUNG, OLD_M
SLUG = "otobusteki_adam"
TITLE = "The Man Who Stared at Me on the Bus"
DESCRIPTION = "A man on the bus stared at me for 20 minutes. When I got off, he followed me..."
HASHTAGS = "#story #bus #suspense #twist #storytime #shorts #kindness"
VOICES = dict(n=F_YOUNG, m=dict(OLD_M, rate="-4%", pitch="-2Hz"))
CAPTION_SPEAKERS = ("n", "m")
TARGET = 62.0
PROG = [(52, [52, 55, 59]), (48, [48, 52, 55]), (53, [53, 57, 60]), (50, [50, 53, 57])]
HOOK = ("20 MINUTES", "HE NEVER LOOKED AWAY")
OUTRO = ("Not every stranger", "is who you think.")
SCENES = [
    sc("hook", ("n", ["On the bus home, a man stared at me for twenty minutes straight.", "I was terrified."], 0.3)),
    sc("stare", ("n", ["Every time I looked up, his eyes were on me. He didn't smile. He didn't even blink."], 0.25)),
    sc("off", ("n", ["I couldn't take it anymore. At my stop, I jumped off the bus.", "And he got off too."], 0.25), sfx=["step@jumped"]),
    sc("follow", ("n", ["He was right behind me. My heart was pounding. I gripped my keys, ready to run."], 0.25), sfx=["step"], quiet=True),
    sc("note", ("n", ["Then he stopped, and held out a folded piece of paper."], 0.3), sfx=["rustle@paper"]),
    sc("twist", ("m", ["The man behind you was taking your wallet from your bag. I was afraid he'd hurt you if I said anything."], 0.3),
       ("m", ["So I took it back. It's in my pocket."], 0.35), tail=0.8),
    sc("give", ("n", ["He handed me my wallet, nodded once, and walked away. I never even got his name."], 0.3)),
    sc("end", ("n", ["I spent twenty minutes afraid of the only person protecting me."], 0.4), tail=2.6),
]
