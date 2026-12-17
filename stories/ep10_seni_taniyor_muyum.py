from stories._pixar import sc, M_NARR, OLD_W
SLUG = "seni_taniyor_muyum"
TITLE = "Do I Know You?"
DESCRIPTION = "My mom has Alzheimer's. Today she told me: 'You're so sweet. I wish you were my son.'"
HASHTAGS = "#story #mom #alzheimers #emotional #storytime #shorts #love"
VOICES = dict(n=M_NARR, m=OLD_W)
CAPTION_SPEAKERS = ("n", "m")
TARGET = 62.0
PROG = [(53, [53, 57, 60]), (55, [55, 59, 62]), (52, [52, 55, 59]), (57, [57, 60, 64])]
HOOK = ("SHE FORGOT ME", "BUT NOT HOW TO LOVE")
OUTRO = ("Love remembers", "what the mind forgets.")
SCENES = [
    sc("hook", ("n", ["My mother has Alzheimer's. Today, she smiled at me and said:"], 0.3),
       ("m", ["You're so sweet. I wish you were my son."], 0.3)),
    sc("visit", ("n", ["I visit her every day, at four. And every day, she meets me for the first time."], 0.3)),
    sc("name", ("n", ["Every day, I tell her my name.", "And every day, she says: What a lovely name. My son has that name too."], 0.25)),
    sc("forget", ("n", ["She forgot my birthday. My face. The years she spent raising me."], 0.3), tail=0.6, quiet=True),
    sc("remember", ("n", ["But she never forgot to ask one thing."], 0.3), ("m", ["Have you eaten, dear? You look thin."], 0.3)),
    sc("hands", ("n", ["And when I leave, she still holds my hand, like I'm five years old crossing the street."], 0.3)),
    sc("twist", ("n", ["She falls in love with a stranger, every single day.", "And that stranger is me."], 0.35), tail=0.8, quiet=True),
    sc("end", ("n", ["So now, I'm a son who meets his mother for the first time. Every day."], 0.4), tail=2.6),
]
