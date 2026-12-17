from stories._pixar import sc, F_YOUNG, OLD_W
SLUG = "annemin_sesli_mesaji"
TITLE = "My Mom's Last Voicemail"
DESCRIPTION = "For three years, I couldn't listen to my mom's last voicemail. Tonight, I pressed play..."
HASHTAGS = "#story #mom #emotional #voicemail #storytime #shorts #love"
VOICES = dict(n=F_YOUNG, m=dict(OLD_W, rate="-4%", pitch="-2Hz", fx="phone"), f=dict(OLD_W, rate="-10%", pitch="-3Hz", fx="far"))
CAPTION_SPEAKERS = ("n", "m", "f")
TARGET = 62.0
PROG = [(57, [57, 60, 64]), (53, [53, 57, 60]), (50, [50, 53, 57]), (52, [52, 56, 59])]
HOOK = ("3 YEARS", "ONE UNPLAYED VOICEMAIL")
OUTRO = ("Call your mom.", "Today.")
SCENES = [
    sc("hook", ("n", ["For three years, I couldn't listen to my mom's last voicemail."], 0.3)),
    sc("why", ("n", ["I kept it saved. I'd look at it every night.", "It was the last time I'd ever hear her voice. Pressing play felt like saying goodbye."], 0.25)),
    sc("press", ("n", ["Tonight, on her birthday, I finally pressed play."], 0.3), sfx=["click@pressed"], tail=0.6),
    sc("msg", ("m", ["Hi honey, it's Mom. I made your favorite soup. Come by if you can, okay? Don't work too late. Bye-bye."], 0.3)),
    sc("ordinary", ("n", ["That's it. Soup. An ordinary goodbye. The kind I used to skip."], 0.4)),
    sc("but", ("n", ["But the message kept going. She'd forgotten to hang up.", "I heard her kitchen. A spoon. The radio."], 0.3), tail=0.8, quiet=True),
    sc("twist", ("f", ["She works so hard, my girl. I'm so proud of her. I love her so much."], 0.5), tail=1.2, quiet=True),
    sc("end", ("n", ["Words she said when she thought no one was listening.", "I play it every night now."], 0.4), tail=2.6),
]
