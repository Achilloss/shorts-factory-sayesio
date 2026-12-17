from stories._pixar import sc, F_NARR, M_YOUNG
SLUG = "ac_gelen_cocuk"
TITLE = "The Boy With the Empty Lunchbox"
DESCRIPTION = "When I was a teacher, one boy came to class every day with an empty lunchbox. 15 years later..."
HASHTAGS = "#story #teacher #kindness #emotional #storytime #shorts #wholesome"
VOICES = dict(n=F_NARR, m=M_YOUNG)
CAPTION_SPEAKERS = ("n", "m")
TARGET = 62.0
PROG = [(53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62]), (57, [57, 60, 64])]
HOOK = ("EVERY DAY", "THE SAME EMPTY LUNCHBOX")
OUTRO = ("Kindness", "always finds its way back.")
SCENES = [
    sc("hook", ("n", ["When I was a teacher, one boy came to class every single day with an empty lunchbox."], 0.3), sfx=["click@empty"]),
    sc("notice", ("n", ["He never complained. At lunch, he just sat by the window and drank water, while the others ate."], 0.25)),
    sc("secret", ("n", ["So every morning, before the bell, I slipped a sandwich and an apple into his lunchbox."], 0.25), sfx=["rustle@slipped"]),
    sc("never", ("n", ["He never asked. I never told.", "For three whole years, that lunchbox was never empty again."], 0.25)),
    sc("years", ("n", ["Then he graduated, and life moved on.", "Fifteen years later, someone knocked on my door."], 0.3), sfx=["knock@knocked"], tail=0.5),
    sc("door", ("n", ["A tall young man in a suit. Holding an old, dented, blue lunchbox."], 0.25)),
    sc("twist", ("m", ["You never said a word, teacher. But I always knew it was you."], 0.3), ("m", ["Now it's my turn."], 0.5), tail=0.9, quiet=True),
    sc("end", ("n", ["Inside was a sandwich. And a note:", "For the kid in your class who needs it."], 0.4), tail=2.6, sfx=["click@Inside"]),
]
