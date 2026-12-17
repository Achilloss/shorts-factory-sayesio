from stories._pixar import sc, M_NARR, OLD_M
SLUG = "dedemin_mektuplari"
TITLE = "Letters From My Grandpa, After He Died"
DESCRIPTION = "Even after my grandpa died, a letter from him arrived every holiday. Right on time..."
HASHTAGS = "#story #grandpa #letters #emotional #storytime #shorts #promise"
VOICES = dict(n=M_NARR, g=dict(OLD_M, fx="memory"), p=dict(OLD_M, voice="en-US-GuyNeural", rate="-6%"))
CAPTION_SPEAKERS = ("n", "g", "p")
TARGET = 62.0
PROG = [(48, [48, 52, 55]), (55, [55, 59, 62]), (57, [57, 60, 64]), (53, [53, 57, 60])]
HOOK = ("HE DIED IN MARCH", "HIS LETTERS KEPT COMING")
OUTRO = ("Some promises", "outlive us.")
SCENES = [
    sc("hook", ("n", ["Even after my grandpa died, a letter from him arrived every single holiday."], 0.3)),
    sc("first", ("n", ["The first one came a month after his funeral.", "His handwriting. His old blue ink. Right on time."], 0.25), sfx=["unfold@first"]),
    sc("letter", ("g", ["Happy holidays, kiddo. Don't forget to call your mother. And eat something green."], 0.3), tail=0.6),
    sc("years", ("n", ["Then another came. And another. Every holiday, for years.", "Each one knew exactly what I needed to hear."], 0.25), sfx=["rustle@another"]),
    sc("wait", ("n", ["I had to know who was sending them. So one morning, I waited by the mailbox."], 0.25)),
    sc("postman", ("n", ["It was our old mailman. The one who used to play chess with Grandpa."], 0.3), tail=0.5),
    sc("twist", ("p", ["Before he died, your grandpa gave me ten years of letters.", "He made me promise. One every holiday."], 0.3), tail=0.9, quiet=True),
    sc("end", ("n", ["This year, the last one came. It said:"], 0.3), ("g", ["Now you write one, kiddo."], 0.4), tail=2.6),
]
