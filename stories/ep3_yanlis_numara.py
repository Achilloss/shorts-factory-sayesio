from stories._pixar import sc, F_NARR, M_YOUNG
SLUG = "yanlis_numara"
TITLE = "A Text From a Wrong Number at 3 AM"
DESCRIPTION = "At 3 a.m., a stranger texted me: 'Mom, I'm sorry.' I'm not his mom. I answered anyway..."
HASHTAGS = "#story #emotional #kindness #storytime #shorts #wrongnumber #hope"
VOICES = dict(n=F_NARR, m=dict(M_YOUNG, rate="-8%", pitch="-2Hz"))
CAPTION_SPEAKERS = ("n", "m")
TARGET = 62.0
PROG = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]
HOOK = ("3:07 AM", "A TEXT FROM A STRANGER")
OUTRO = ("Sometimes all it takes", "is someone who answers.")
SCENES = [
    sc("hook", ("n", ["At three a.m., my phone lit up. A number I didn't know."], 0.3), ("m", ["Mom, I'm sorry."], 0.35)),
    sc("reply", ("n", ["I'm not anyone's mom. I almost went back to sleep. But I couldn't.", "So I wrote back: It's okay, sweetheart. Where are you?"], 0.25)),
    sc("talk", ("m", ["Somewhere cold. I just needed to know you're not angry."], 0.3), ("n", ["We kept texting. One hour. Then two."], 0.3)),
    sc("dark", ("n", ["Slowly, I understood. He wasn't okay. He was somewhere very dark, and completely alone."], 0.3), tail=0.6, quiet=True),
    sc("stay", ("n", ["So I stayed. I told him about pancakes. About the sunrise. About how tomorrow is always a little lighter."], 0.25)),
    sc("morning", ("n", ["The sky turned orange. At seven a.m., one last message came."], 0.3)),
    sc("twist", ("m", ["I knew this wasn't my mom's number. I just needed someone to answer."], 0.3),
       ("m", ["Thank you. I'm still here."], 0.6), tail=1.0, quiet=True),
    sc("end", ("n", ["I never deleted that number.", "I saved it under two words: Still here."], 0.4), tail=2.6),
]
