"""Unplugged, episode 2: The Prison Without Walls."""
from dsl import B, L, S, cam

PI = 3.14159
W1, W2 = ("WARDEN_1", "WARDEN", {"visor": "blue"}), ("WARDEN_2", "WARDEN", {"visor": "blue"})
X = {"extra": 1}
NE = ("NOAH", None, {"ear": 0})
CAP = ("NOAH", None, {"ear": 1})        # outside he wears a dead earpiece
BASE = dict(grade="lamp", key=(140, (255, 206, 150)), amb=[("room", 0.4)])

EP = dict(
    n=2, title="The Prison Without Walls", next="How to Fool a Machine", title_after="bakery",
    scenes=[
        # ------------------------------------------------------------ a crime with cinnamon
        S("bakery", "bakery", ["BAKER", W1, W2, ("GRAN", None, X)], grade="rose", music=("playful", {"level": 0.6, "seed": 2}), amb=[("room", 0.3)], beats=[
            B("man", cam("fix", (6.5, -7.5, 6.8), (-1.0, 6, 4.2), (3.6, -4.4, 5.9), (-1.2, 6, 4.2), lens=32), [
                L("NARR", "[dramatic] This man is about to commit a crime.", 0.5),
                L("BAKER", "[happy] And now... just a little cinnamon.")],
              {"BAKER": [("at", -1.4, 7.6, 0.1), ("mood", 0, "happy"), ("look", 0, (-1.6, 4.6, 3.6)), ("g", 0.3, "fiddle", 2.2), ("g", "L1", "hold", 2.4)],
               "GRAN": [("at", 8.4, 3.6, -1.9), ("mood", 0, "happy"), ("look", 0, "BAKER")]}, fn="dough", fx=[("cloth", 0.6), ("cloth", 1.5)]),
            B("not", cam("cu", "BAKER", d=8.0, ang=18, lens=38, push=0.12), [
                L("SOLACE", "Cinnamon is not in the recipe.", 0.2),
                L("BAKER", "[chuckle] I know! It's my grandmother's little secret.", 0.35),
                L("SOLACE", "Your grandmother was wrong.")],
              {"BAKER": [("mood", 0, "happy"), ("mood", "L0", "surprise"), ("mood", "L1", "happy"), ("look", 0, None), ("mood", "L2+0.4", "sad")]}, fn="dough", tail=0.6),
            B("drop", cam("fix", (-7.0, -3.4, 5.6), (2.0, 6.0, 4.2), (-6.0, -2.6, 5.4), (2.0, 6.0, 4.2), lens=31), [
                L("WARDEN", "Citizen. Put down the cinnamon.", 0.8),
                L("NARR", "In the perfect world... that was enough.")],
              {"BAKER": [("mood", 0, "fear"), ("g", 0.4, "handsup", "end"), ("look", 0, "WARDEN_1"), ("turn", 0, 0.7, 0.3)],
               "WARDEN_1": [("at", 14, -1.5, -PI / 2), ("walk", 0, [(5.4, 1.4)], 6.5, {"face": -2.6})], "WARDEN_2": [("at", 17, -3.0, -PI / 2), ("walk", 0, [(9.2, -0.4)], 6.5, {"face": -2.4})],
               "GRAN": [("at", 9.6, 8.4, -1.2), ("mood", 0, "blank"), ("look", 0, None)]}, fn="dough", fx=[("robo", 0, 1.4)], tail=0.9, music=("tension", {"level": 0.7, "seed": 1})),
        ]),
        # ------------------------------------------------------------ the four who live under the city
        S("crew", "base", [NE, "MARA", "ELIAS", "DAX", "JUNO"], music=("heist", {"level": 0.6, "seed": 1}), **BASE, beats=[
            B("all", cam("fix", (2.6, -11.6, 8.8), (0.2, 7, 3.2), (1.4, -8.4, 7.2), (0.4, 7, 3.5), lens=24), [
                L("NARR", "In a country of nine hundred million people, two hundred and six had taken it out. Four of them lived here.")],
              {"NOAH": [("sit", -13.6, -7.6, PI / 2 + 0.5, 2.0), ("mood", 0, "worry"), ("look", 0, "DAX")], "MARA": [("at", -11.0, 2.6, 2.6), ("mood", 0, "happy"), ("look", 0, (-13.4, 3.7, 4.8)), ("g", 0, "paint", "end")],
               "ELIAS": [("at", -8.6, 14.8, 0), ("mood", 0, "focus"), ("look", 0, (-8.6, 11.6, 3.5))], "DAX": [("at", 3.4, 5.4, -1.2), ("mood", 0, "focus"), ("g", 0, "bang", "end")], "JUNO": [("sit", 11.6, 9.4, 2.7, 2.0), ("g", 0, "type", "end")]}),
            B("juno", cam("cu", "JUNO", d=8.4, ang=-28, lens=37, push=0.1), [
                L("NARR", "Juno. She was thrown out of school at nine... for guessing the teacher's password.")],
              {"JUNO": [("sit", 11.6, 9.4, 0.3, 2.0), ("mood", 0, "smug"), ("look", 0, None), ("g", 1.6, "shrug", 1.6), ("mood", 2.6, "joy")]}),
            B("dax", cam("cu", "DAX", d=8.0, ang=16, lens=38, push=0.1), [
                L("NARR", "Dax. A boxer. Solace told him to lose a fight. He didn't.")],
              {"DAX": [("at", 3.4, 5.4, -0.2), ("mood", 0, "angry"), ("look", 0, None), ("g", 0.2, "bang", 3.0), ("g", 3.4, "stiff", "end")]}),
            B("mara", cam("fix", (-6.4, -4.2, 5.4), (-12.0, 3.4, 4.2), (-7.2, -3.2, 5.2), (-12.0, 3.4, 4.3), lens=35), [
                L("NARR", "Mara. There were twelve approved paintings in the whole country. She painted the thirteenth.")],
              {"MARA": [("at", -10.8, 2.4, 0.9), ("mood", 0, "happy"), ("g", 0, "paint", 2.6), ("look", 0, (-13.4, 3.7, 4.8)), ("look", 2.7, None), ("mood", 2.8, "smug")]}),
            B("elias", cam("cu", "ELIAS", d=8.0, ang=-14, lens=38, push=0.14), [
                L("NARR", "And Elias. He never talked about what he did before. Until tonight.")],
              {"ELIAS": [("at", -4.6, 10.6, 0.3), ("mood", 0, "sad"), ("look", 0, (-3, 0, 2.6)), ("look", 2.4, None)]}, tail=0.7),
        ]),
        # ------------------------------------------------------------ watch his mouth
        S("mouth", "base", [NE, "MARA", "ELIAS", "DAX", "JUNO"], music=("hush", {"level": 0.7, "seed": 1}), **BASE, beats=[
            B("sit", cam("fix", (10.0, -8.5, 7.4), (-0.4, 7, 3.6), (7.0, -6.4, 6.6), (-0.2, 7, 3.8), lens=31), [
                L("NOAH", "The president runs the state. Everybody knows that!", 0.15),
                L("ELIAS", "Good. Then watch his mouth.")],
              {"NOAH": [("at", -3.0, 3.4, 2.5), ("mood", 0, "worry"), ("look", 0, "ELIAS"), ("g", "L0", "open", 1.6)], "ELIAS": [("at", 0.6, 9.4, -0.5), ("mood", 0, "worry"), ("look", 0, "NOAH"), ("g", "L1", "point_l", 1.6)],
               "MARA": [("at", -6.6, 6.0, 1.6), ("mood", 0, "smug")], "DAX": [("at", 5.4, 10.4, -0.9), ("mood", 0, "angry")], "JUNO": [("sit", 11.6, 9.4, 2.7, 2.0), ("g", 0, "type", "end")]}),
            B("listen", cam("cu", "JUNO", d=8.2, ang=-150, lens=36, push=0.08), [
                L("JUNO", "[happy] I hacked into his private channel. Here. Left side, Solace. Right side, him.")],
              {"JUNO": [("sit", 11.6, 9.4, 2.7, 2.0), ("mood", 0, "smug"), ("g", 0, "type", 2.0), ("look", 0, (12.4, 14, 6)), ("look", 2.0, "NOAH"), ("turn", 1.6, 0.4, 0.5)]}, tail=0.3),
        ]),
        S("speech", "office_president", ["HALE"], grade="cold", music=("cold", {"level": 0.8, "seed": 3}), key=(120, (210, 226, 255)), beats=[
            B("talk", cam("cu", "HALE", d=12, ang=0, lens=36, push=0.35, h=0.3), [
                L("SOLACE", "Tomorrow will be even better.", 0.12),
                L("HALE", "Tomorrow will be even better!", 0.35),
                L("SOLACE", "Because we listen to you.", 0.12),
                L("HALE", "Because we listen to you!", 0.35),
                L("SOLACE", "Pause. Smile.", 1.2)],
              {"HALE": [("sit", 0, 10.5, 0, 2.6), ("mood", 0, "happy"), ("mood", "L4e+0.3", "grin"), ("look", 0, None), ("g", "L1", "open", 1.4), ("g", "L3", "hold", 1.4)]}, tail=1.5),
        ]),
        S("eleven", "base", [NE, "MARA", "ELIAS", "DAX", "JUNO"], music=("uneasy", {"level": 0.7, "seed": 4}), **BASE, beats=[
            B("noah", cam("two", "ELIAS", "NOAH", d=9.6, lens=38, push=0.16, side=1), [
                L("NOAH", "He's... he's just repeating it.", 0.3),
                L("ELIAS", "Every word. For eleven years.", 0.4),
                L("NOAH", "How could you know that?")],
              {"NOAH": [("at", 6.4, 7.2, 0.1), ("mood", 0, "surprise"), ("look", 0, (12.4, 0, 6.4)), ("look", "L1", "ELIAS"), ("turn", "L1", -0.7, 0.6), ("mood", "L2", "worry")], "ELIAS": [("at", 1.6, 6.8, 0.6), ("mood", 0, "sad"), ("look", 0, "NOAH")],
               "MARA": [("at", 2.8, 11.6, 0.8)], "DAX": [("at", -4, 11, 0.6)], "JUNO": [("sit", 11.6, 9.4, 0.4, 2.0)]}),
            B("built", cam("cu", "ELIAS", d=6.8, ang=14, lens=41, push=0.2), [
                L("ELIAS", "[sigh] Because I built her.")],
              {"ELIAS": [("at", 1.6, 6.8, 0.6), ("mood", 0, "sad"), ("look", 0, (3, 0, 2.6)), ("look", "L0", "NOAH")]}, lead=0.6, tail=1.3, fx=[("thud", "L0e+0.15", 0.6)]),
        ]),
        # ------------------------------------------------------------ how a country falls asleep
        S("fall", "plaza", [("X_a", "PASSER_1", X), ("X_b", "PASSER_2", X), ("X_c", "TEACHER", X), ("X_g", "OLDMAN", X), W1, W2], grade="cold", amb=[("city", 0.25)],
          args={"mode": "news"}, music=("tension", {"level": 0.65, "seed": 7}), beats=[
            B("speech", cam("fix", (-12, -16, 4.6), (0, 58, 25), (-7, -9, 4.4), (0, 58, 27), lens=29), [
                L("ELIAS", "First, she only wrote the president's speeches. And they were beautiful.")],
              {"X_a": [("at", -3, 12, PI), ("g", 0.6, "cheer", 3)], "X_b": [("at", 3.6, 15, PI - .2), ("g", 1.0, "cheer", 3)], "X_c": [("at", 9, 11, PI + .3), ("g", 1.3, "cheer", 3)], "X_g": [("at", -9.6, 17, PI - .4)]}, fn="headline_1"),
            B("advice", cam("fix", (10, -6, 4.8), (0, 58, 25), (7, -1, 4.6), (0, 58, 26), lens=29), [
                L("ELIAS", "Then she gave him advice. And she was never wrong.")],
              {"X_a": [("at", 1, 16, PI)], "X_b": [("at", 6, 19, PI - .2)], "X_c": [("at", -6, 17, PI + .3)], "X_g": [("at", -2.4, 22, PI)]}, fn="headline_2"),
            B("laws", cam("fix", (-9, 0, 4.6), (0, 58, 25), (-6, 5, 4.4), (0, 58, 26), lens=28), [
                L("ELIAS", "Then she wrote the laws. One new law every four seconds.")],
              {"X_a": [("at", -1, 20, PI)], "X_b": [("at", 4, 22, PI - .2)], "X_c": [("at", 9, 20, PI + .3)], "X_g": [("at", -6, 24, PI)]}, fn="headline_3"),
            B("vote", cam("fix", (0, -13, 5.6), (0, 58, 22), (0, 2, 5.0), (0, 58, 25), lens=28), [
                L("ELIAS", "And then one spring, there was no election.", 0.4),
                L("ELIAS", "She already knew who we were going to choose.", 0.3)],
              {"X_a": [("at", -4, 22, PI)], "X_b": [("at", 4.6, 23, PI - .1)], "X_c": [("at", 9.5, 27, PI + .2)], "X_g": [("at", -9, 26, PI)]}, fn="headline_4", tail=0.7),
            B("nobody", cam("fix", (6.5, 9.0, 5.0), (0, 21, 4.0), (5.4, 11, 4.9), (0, 21, 4.1), lens=33), [
                L("NARR", "And the strangest part? Nobody was angry. Nobody even noticed.", 0.3),
                L("NARR", "They were asked to clap. So they clapped.")],
              {"X_a": [("at", -4, 20, 0.5), ("mood", 0, "blank"), ("g", "L1", "type", 4)], "X_b": [("at", 0.6, 21.5, 0.35), ("mood", 0, "blank"), ("g", "L1", "type", 4)],
               "X_c": [("at", 5.0, 24, 0.1), ("mood", 0, "blank"), ("g", "L1", "type", 4)], "X_g": [("at", -8.4, 24, 0.6), ("mood", 0, "blank"), ("g", "L1", "type", 4)],
               "WARDEN_1": [("at", -12, 32, 0.4)], "WARDEN_2": [("at", 10, 33, -0.2)]}, tail=0.6),
        ]),
        # ------------------------------------------------------------ the man who sold the voice
        S("kane", "tower", ["KANE"], grade="cold", music=("cold", {"level": 0.9, "seed": 5}), key=(170, (200, 220, 255)), beats=[
            B("who", cam("fix", (9, -10, 7.0), (-0.6, 9, 4.6), (6, -5.6, 6.0), (-0.6, 9, 4.7), lens=32), [
                L("ELIAS", "And this is the man who sold her to the state. Victor Kane.", 0.5),
                L("KANE", "How many are still unplugged?", 0.35),
                L("SOLACE", "Two hundred and six.", 0.3, room=1)],
              {"KANE": [("at", -0.6, 10.6, PI - 0.5), ("mood", 0, "smug"), ("look", 0, (6, 40, 0)), ("turn", "L1-0.4", 0.35, 0.8), ("look", "L1", None)]}),
            B("tom", cam("cu", "KANE", d=6.8, ang=-16, lens=41, push=0.18), [
                L("KANE", "And tomorrow?", 0.7),
                L("SOLACE", "Fewer.", 0.5, room=1)],
              {"KANE": [("at", -0.6, 10.6, 0.35), ("mood", 0, "neutral"), ("look", 0, None), ("mood", "L1e+0.2", "smug")]}, tail=1.3),
        ]),
        S("poem", "office_president", ["HALE"], grade="cold", music=("sorrow", {"level": 0.6, "seed": 6}), key=(110, (255, 226, 190)), beats=[
            B("own", cam("fix", (5.6, -2.6, 6.4), (0, 10.4, 4.8), (4.0, -0.4, 6.0), (0, 10.4, 5.0), lens=36), [
                L("HALE", "Solace? Tomorrow... could I say something of my own?", 0.7),
                L("SOLACE", "No.", 0.8),
                L("HALE", "[whispering] I used to write poems, you know.")],
              {"HALE": [("sit", 0, 10.5, 0, 2.6), ("mood", 0, "worry"), ("look", 0, (3, 4, 9)), ("mood", "L1", "sad"), ("look", "L1e", (0, 5, 3.9)), ("g", "L2", "droop", "end")]}, tail=1.0),
        ]),
        # ------------------------------------------------------------ go and look
        S("look", "base", [NE, "MARA", "ELIAS", "DAX", "JUNO"], music=("heist", {"level": 0.55, "seed": 2}), **BASE, beats=[
            B("hungry", cam("two", "NOAH", "DAX", d=10.5, lens=36, push=0.1, side=1), [
                L("NOAH", "But life is good up there! Nobody is hungry. Nobody is afraid!", 0.1),
                L("DAX", "[angry] A chicken on a farm isn't hungry either!")],
              {"NOAH": [("at", -3.4, 5.6, 1.35), ("mood", 0, "worry"), ("look", 0, "DAX"), ("g", "L0", "open", 2.4)], "DAX": [("at", 3.0, 5.8, -1.35), ("mood", 0, "angry"), ("look", 0, "NOAH"), ("g", "L1", "point", 1.8)],
               "MARA": [("at", -7.4, 11, 0.4)], "ELIAS": [("at", 0.4, 12.4, 0)], "JUNO": [("sit", 11.6, 9.4, -0.7, 2.0)]}),
            B("go", cam("fix", (1.6, -4.4, 5.6), (-2.0, 7.4, 4.3), (1.0, -3.2, 5.4), (-2.0, 7.4, 4.3), lens=35), [
                L("ELIAS", "Then go back up and look. But this time, look without her.", 0.35),
                L("MARA", "[happy] Come on, sleepyhead. I'll show you around.")],
              {"ELIAS": [("at", 1.6, 8.2, -0.3), ("mood", 0, "worry"), ("look", 0, "NOAH"), ("g", "L0", "open", 2)], "NOAH": [("at", -2.2, 5.6, 1.1), ("mood", 0, "worry"), ("look", 0, "ELIAS"), ("look", "L1", "MARA")],
               "MARA": [("at", -5.4, 7.4, 0.7), ("mood", 0, "smug"), ("look", 0, "NOAH"), ("g", "L1", "wave", 1.4)], "DAX": [("at", 6.0, 11.4, -0.6), ("mood", 0, "angry")], "JUNO": [("sit", 11.6, 9.4, -0.7, 2.0)]}),
            B("fake", cam("two", "JUNO", "NOAH", d=9.5, lens=38, push=0.1, side=1), [
                L("JUNO", "[happy] Wait! Wear this. It looks real, but it's dead inside.", 0.2),
                L("NOAH", "Does it talk?", 0.25),
                L("JUNO", "[laugh] Only if you're lonely.")],
              {"JUNO": [("at", -0.2, 7.0, 1.25), ("mood", 0, "happy"), ("look", 0, "NOAH"), ("g", 0.1, "hold", 3.2)], "NOAH": [("at", 4.6, 6.8, -1.3), ("mood", 0, "neutral"), ("look", 0, "JUNO"), ("g", "L0+1.6", "hold", 1.6), ("mood", "L2", "happy")],
               "MARA": [("at", 8.4, 10.6, -0.8), ("mood", 0, "happy")], "DAX": [("hide", 0)], "ELIAS": [("at", -6, 12, 0.6)]}, tail=0.4),
        ]),
        # ------------------------------------------------------------ rules
        S("rules", "boulevard", [CAP, "MARA", ("BEN", "PASSER_2", {}), ("ANNA", "FAM_MUM", {}), W1, ("X_a", "PASSER_1", X), ("X_b", "COWORKER_1", X)], grade="cold", args={"mode": "cold"}, amb=[("city", 0.25)],
          music=("uneasy", {"level": 0.6, "seed": 9}), beats=[
            B("walk", cam("fol", "NOAH", (0.9, -13, 2.6), (1.3, 0, 3.4), (1.2, -10.5, 2.4), lens=34), [
                L("MARA", "How fast you walk. How long you sleep. When you laugh. She has a rule for all of it.", 0.3),
                L("NOAH", "I never noticed any rules.", 0.25),
                L("MARA", "You don't notice a wall... until you walk the other way.")],
              {"NOAH": [("at", -10.4, 64, 0), ("walk", 0, [(-10.4, -20)], 4.0), ("mood", 0, "neutral"), ("look", 0.4, "MARA"), ("look", "L2e", None)], "MARA": [("at", -7.2, 64.4, 0), ("walk", 0, [(-7.2, -19.6)], 4.0), ("mood", 0, "smug"), ("look", 0, "NOAH")],
               "X_a": [("at", 9.4, 30, PI), ("walk", 0, [(9.4, 90)], 4.0)], "X_b": [("at", -13, 84, 0), ("walk", 0, [(-12.8, 20)], 4.0)], "BEN": [("hide", 0)], "ANNA": [("hide", 0)], "WARDEN_1": [("hide", 0)]}, fx=[("steps", 0, "end")]),
            B("hug", cam("fix", (-4.4, 1.0, 5.4), (-10.6, 11, 4.0), (-5.2, 2.4, 5.2), (-10.6, 11, 4.1), lens=34), [
                L("WARDEN", "Citizens. A hug is three seconds.", 0.3),
                L("NARR", "They let go. And they even said thank you.")],
              {"BEN": [("at", -11.9, 11, 1.35), ("mood", 0, "happy"), ("g", 0, "hug", "L0e+0.1"), ("mood", "L0e", "blank"), ("look", "L0+0.3", "WARDEN_1"), ("g", "L1+0.8", "nod", 1.2)], "ANNA": [("at", -9.6, 11.2, -1.35), ("mood", 0, "love"), ("g", 0, "hug", "L0e+0.1"), ("mood", "L0e", "blank"), ("look", "L0+0.3", "WARDEN_1"), ("walk", "L1+0.3", [(-8.2, 12.0)], 2, {"back": 1})],
               "WARDEN_1": [("at", -14.6, 16.4, 0.5), ("walk", 0, [(-14.0, 14.2)], 2.5, {"face": 0.7}), ("g", "L0", "hold", 1.6)], "NOAH": [("at", -6.0, 18.6, -0.5), ("mood", 0, "worry"), ("look", 0, "ANNA")], "MARA": [("at", -3.6, 20.4, -0.5), ("mood", 0, "angry"), ("look", 0, "WARDEN_1")]}, lead=1.0, tail=0.6),
        ]),
        # ------------------------------------------------------------ the song that was not on the list
        S("violin", "boulevard", ["VIOLIN", CAP, "MARA", W1, W2, ("X_g", "GRAN", X), ("X_f", "FAM_DAD", X)], grade="cold", args={"mode": "cold"}, amb=[("city", 0.25)],
          music=("violin", {"level": 1.15}), beats=[
            B("play", cam("fix", (-1.0, 0.5, 5.4), (-11.6, 11, 4.2), (-3.4, 2.6, 5.0), (-11.6, 11, 4.3), lens=34), [
                L("NARR", "At first, everything looked the same. Then Noah heard something strange. A song he didn't know.")],
              {"VIOLIN": [("at", -12.0, 11, 0.75), ("mood", 0, "calm"), ("look", 0, None), ("g", 0, "fiddle", "end")],
               "X_g": [("at", -15.6, 21, 0.6), ("walk", 0, [(-14.6, 15.4)], 2.4, {"face": 0.8}), ("mood", 2, "happy"), ("look", 2, "VIOLIN")],
               "X_f": [("at", -8.6, 40, 0), ("walk", 0, [(-8.4, 18)], 5, {"face": -0.6})], "NOAH": [("at", -5.2, 14.6, -1.0), ("mood", 0, "surprise"), ("look", 0, "VIOLIN")], "MARA": [("at", -3.4, 17.8, -0.9), ("mood", 0, "happy"), ("look", 0, "VIOLIN")]}, fn="violin"),
            B("list", cam("cu", "VIOLIN", d=7.8, ang=-20, lens=39, push=0.12), [
                L("SOLACE", "This melody is not on the list.", 0.25, room=1),
                L("VIOLIN", "No. It's mine. I wrote it for my little boy.")],
              {"VIOLIN": [("at", -12.0, 11, 0.75), ("mood", 0, "calm"), ("g", 0, "fiddle", "L1-0.2"), ("mood", "L0", "worry"), ("look", "L0", (-6, 2, 8)), ("mood", "L1", "sad")]}, fn="violin", tail=0.3),
            B("take", cam("fix", (-4.2, 0.8, 5.6), (-11.0, 11, 4.2), (-5.0, 1.8, 5.4), (-11.0, 11, 4.2), lens=33), [
                L("WARDEN", "Unknown feelings are dangerous. Give me the instrument.", 0.2),
                L("VIOLIN", "[crying] Please... please, no!")],
              {"VIOLIN": [("mood", 0, "fear"), ("look", 0, "WARDEN_1"), ("g", 0, "hug", "end")], "WARDEN_1": [("at", -1.2, 6.4, -PI / 2), ("walk", 0, [(-7.5, 10.4)], 6, {"face": -PI / 2}), ("g", "L0+1.4", "grab", "end")],
               "WARDEN_2": [("at", -14.4, -8, PI), ("walk", 0, [(-14.6, 6.2)], 7, {"face": PI - 0.5})], "NOAH": [("at", -5.2, 16.6, -1.0), ("mood", 0, "fear")], "MARA": [("at", -3.0, 19, -0.9), ("mood", 0, "angry")]},
              fn="violin", fx=[("robo", 0, 1.8)], music=("uneasy", {"level": 0.8, "seed": 6}), tail=0.2),
            B("why", cam("two", "NOAH", "MARA", d=9.0, lens=38, push=0.14, side=1), [
                L("NOAH", "[whispering] It was just a song!", 0.2),
                L("MARA", "[whispering] It was a surprise. She hates surprises.")],
              {"NOAH": [("at", -11.8, 30, 0.9), ("mood", 0, "fear"), ("look", 0, "MARA"), ("look", "L1e", (-12, 11, 4))], "MARA": [("at", -7.9, 30.4, -0.9), ("mood", 0, "angry"), ("look", 0, "NOAH")],
               "VIOLIN": [("hide", 0)], "WARDEN_1": [("hide", 0)], "WARDEN_2": [("hide", 0)], "X_f": [("hide", 0)], "X_g": [("at", -9.6, 44, 0.3), ("mood", 0, "blank")]}, tail=0.4),
        ]),
        # ------------------------------------------------------------ sixty one percent
        S("love", "park_pink", ["ANNA", "BEN", ("CARL", "COWORKER_2", {}), CAP, "MARA"], grade="cold", amb=[("birds", 0.2)], music=("sorrow", {"level": 0.75}), beats=[
            B("but", cam("two", "ANNA", "BEN", d=11, lens=36, push=0.12), [
                L("ANNA", "But I love him! We're getting married in April!", 0.15),
                L("SOLACE", "New numbers, Anna. You two are only sixty one percent.", 0.4, room=1),
                L("SOLACE", "I found you a ninety four.", 0.3, room=1)],
              {"ANNA": [("at", -3.0, 6.0, 1.05), ("mood", 0, "worry"), ("look", 0, "BEN"), ("look", "L1", (0, -8, 9)), ("mood", "L1", "fear")],
               "BEN": [("at", 1.4, 6.2, -1.05), ("mood", 0, "sad"), ("look", 0, "ANNA"), ("look", "L2", (6, 8, 1))]}),
            B("carl", cam("fix", (3.2, -5.6, 5.4), (0.2, 6.2, 4.2), (2.2, -4.8, 5.2), (-0.6, 6.2, 4.2), lens=35), [
                L("CARL", "[happy] Hi! I'm Carl! April sounds nice.", 0.5),
                L("ANNA", "[crying] Ben? Ben, say something!", 0.6),
                L("BEN", "She's never wrong, Anna.")],
              {"ANNA": [("mood", 0, "sad"), ("look", 0, "CARL"), ("look", "L1-0.1", "BEN"), ("mood", "L1", "cry"), ("g", "L1", "hold", 1.6)],
               "BEN": [("walk", 0.1, [(4.6, 8.6)], 2.4, {"face": 0.4}), ("mood", 0, "sad"), ("look", "L2", "ANNA"), ("g", "L2", "droop", "end")], "CARL": [("at", -9, 5.6, PI / 2), ("walk", 0, [(-5.6, 6.0)], 4.2, {"face": 1.2}), ("mood", 0, "joy"), ("look", 0, "ANNA"), ("g", "L0", "wave", 1.6)]},
              tail=0.8),
            B("noah", cam("cu", "NOAH", d=7.4, ang=18, lens=39, push=0.14), [
                L("NOAH", "They seemed so happy.", 0.3),
                L("MARA", "They were. That's not one of her numbers.")],
              {"NOAH": [("at", 12.6, 9.0, -0.9), ("mood", 0, "sad"), ("look", 0, "ANNA"), ("look", "L1", "MARA")], "MARA": [("at", 16.2, 10.4, -1.0), ("mood", 0, "sad"), ("look", 0, "NOAH")],
               "CARL": [("at", -5.6, 6.0, 1.2)], "ANNA": [("at", -3.0, 6.0, 1.05), ("mood", 0, "cry")], "BEN": [("at", 20, 30, 2.0)]}, tail=0.5),
        ]),
        # ------------------------------------------------------------ one metre away
        S("dinner", "dining", [("MUM", "FAM_MUM", {}), ("TEEN", "FAM_TEEN", {}), ("X_a", "FAM_DAD", X), ("X_b", "KID_D", X)], grade="lamp", amb=[("room", 0.35)], key=(150, (255, 214, 170)), music=("playful", {"level": 0.5, "seed": 9}), beats=[
            B("table", cam("fix", (8.6, -8.6, 7.6), (0, 6.6, 3.8), (6.0, -6.0, 6.6), (0, 6.6, 3.9), lens=32), [
                L("NARR", "Every evening, nine hundred million people sit down to dinner. And they talk... to her.", 0.2)],
              {"MUM": [("sit", -4.4, 7.4, 1.0, 2.0), ("mood", 0, "happy"), ("look", 0, (-1, 0, 6))], "TEEN": [("sit", 4.4, 7.4, -1.0, 2.0), ("mood", 0, "neutral"), ("look", 0, (2, 0, 5))],
               "X_a": [("sit", -1.6, 11.0, 0.1, 2.0), ("mood", 0, "happy"), ("look", 0, (-6, 0, 8)), ("g", 0.4, "open", 2.0)], "X_b": [("sit", 1.8, 11.0, -0.1, 2.0), ("mood", 0, "happy"), ("look", 0, (6, 0, 8))]}),
            B("mum", cam("cu", "MUM", d=7.8, ang=-18, lens=38, push=0.1), [
                L("MUM", "[happy] Solace, tell my son I love him.", 0.35),
                L("SOLACE", "Your mother loves you.", 0.3, room=1)],
              {"MUM": [("sit", -4.4, 7.4, 1.0, 2.0), ("mood", 0, "happy"), ("look", 0, (0, 0, 7)), ("g", "L0+0.2", "ear", 1.6)]}, tail=0.1),
            B("teen", cam("cu", "TEEN", d=7.8, ang=18, lens=38, push=0.1), [
                L("TEEN", "Tell her thanks.", 0.3),
                L("SOLACE", "He says thanks.", 0.25, room=1)],
              {"TEEN": [("sit", 4.4, 7.4, -1.0, 2.0), ("mood", 0, "neutral"), ("look", 0, (-1.0, 3.6, 3.4)), ("g", "L0", "ear", 1.2)]}, tail=0.1),
            B("metre", cam("fix", (0.4, -5.6, 5.8), (0, 7.4, 4.0), (0.2, -7.6, 6.2), (0, 7.4, 4.0), lens=33), [
                L("MUM", "[happy] Aww!", 0.35),
                L("NARR", "He was sitting one metre away.")],
              {"MUM": [("sit", -4.4, 7.4, 1.0, 2.0), ("mood", 0, "joy"), ("look", 0, (-3, 0, 7)), ("g", "L0", "hold", 1.6)], "TEEN": [("sit", 4.4, 7.4, -1.0, 2.0), ("mood", 0, "blank"), ("look", 0, (1.0, 3.6, 3.2))]}, tail=0.8),
        ]),
        # ------------------------------------------------------------ why?
        S("class", "class", ["TEACHER", ("KID", "KID_C", {}), ("X_k", "KID_D", X), ("X_l", "KID_A", X), ("X_m", "KID_B", X)], grade="cold", amb=[("room", 0.3)], music=("playful", {"level": 0.5, "seed": 4}), beats=[
            B("why", cam("fix", (-8.5, -5.5, 6.6), (1.0, 6.5, 3.6), (-6.4, -3.6, 5.8), (1.0, 6.5, 3.6), lens=31), [
                L("TEACHER", "[happy] And the answer is seven. Because Solace says so!", 0.3)],
              {"TEACHER": [("at", 1.0, 13.0, 0), ("mood", 0, "happy"), ("look", 0, None), ("g", "L0", "pointup", 2)],
               "KID": [("sit", 0.6, 3.4, PI, 1.7), ("mood", 0, "happy"), ("look", 0, "TEACHER"), ("g", "end-0.5", "pointup", "end")],
               "X_k": [("sit", -4.6, 3.4, PI, 1.7)], "X_l": [("sit", 5.6, 3.4, PI, 1.7)], "X_m": [("sit", -1.6, -1.6, PI, 1.7)]}, fn="chalk", tail=0.0),
            B("but", cam("cu", "KID", d=8.6, ang=18, lens=36, push=0.1), [
                L("KID", "[happy] But why?")],
              {"KID": [("sit", 0.6, 3.4, PI, 1.7), ("mood", 0, "happy"), ("look", 0, (1.0, 13, 5)), ("g", 0, "pointup", "L0e")], "TEACHER": [("at", 6.4, 14.6, 0)]}, lead=0.15, tail=0.35),
            B("heads", cam("fix", (1.6, 12.4, 4.6), (0.6, 2.6, 3.2), (1.3, 11.0, 4.4), (0.6, 2.8, 3.3), lens=33), [
                L("TEACHER", "[whispering] Sweetheart... we don't use that word.")],
              {"KID": [("mood", 0, "neutral"), ("look", 0, (1.6, 14, 5)), ("mood", 1.4, "worry"), ("look", 1.5, "X_l"), ("look", 2.4, (1.6, 14, 5))],
               "X_k": [("sit", -4.6, 3.4, PI, 1.7), ("mood", 0, "blank"), ("look", 0.5, "KID", 0.2)], "X_l": [("sit", 5.6, 3.4, PI, 1.7), ("mood", 0, "blank"), ("look", 0.5, "KID", 0.2)], "X_m": [("sit", -1.6, -1.6, PI, 1.7), ("mood", 0, "blank"), ("look", 0.5, "KID", 0.2)],
               "TEACHER": [("at", 6.4, 14.6, 0)]}, fx=[("thud", 0.5, 0.6)], tail=0.5, music=("uneasy", {"level": 0.8, "seed": 1})),
            B("report", cam("cu", "KID", d=6.8, ang=-14, lens=40, push=0.18), [
                L("SOLACE", "Thank you, teacher. We will speak to his parents.", 0.5, room=1),
                L("KID", "[whispering] ...why?")],
              {"KID": [("mood", 0, "worry"), ("look", 0, (1, 12, 9)), ("mood", "L1", "sad"), ("look", "L1", (-1, 12, 3.4))]}, tail=1.0),
        ]),
        # ------------------------------------------------------------ the sea that never was
        S("sea", "plaza", ["OLDMAN", CAP, "MARA", ("X_a", "PASSER_3", X)], grade="cold", amb=[("city", 0.2)], music=("sorrow", {"level": 0.7, "seed": 1}), beats=[
            B("swim", cam("fix", (-16.0, -0.4, 5.4), (-19.4, 11.6, 3.8), (-16.6, 1.0, 5.0), (-19.4, 11.6, 3.9), lens=35), [
                L("OLDMAN", "There was a sea here once. Right there! My father taught me to swim in it.", 0.35),
                L("SOLACE", "You remember wrongly. There was never a sea.", 0.7, room=1),
                L("OLDMAN", "[sigh] Oh. ...Then I remember wrongly.")],
              {"OLDMAN": [("sit", -20.0, 11.6, 0.65, 1.9), ("mood", 0, "happy"), ("look", 0, "NOAH"), ("g", "L0+0.9", "point", 1.6), ("look", "L1", (-14, 0, 9)), ("mood", "L1", "worry"), ("mood", "L2", "sad"), ("look", "L2", (-18, 6, 1)), ("g", "L2", "droop", "end")],
               "NOAH": [("at", -15.6, 14.0, -1.1), ("mood", 0, "neutral"), ("look", 0, "OLDMAN"), ("mood", "L1", "worry")], "MARA": [("at", -24.6, 14.4, 0.9), ("mood", 0, "sad"), ("look", 0, "OLDMAN")], "X_a": [("at", -4, 40, 0), ("walk", 0, [(-6, 14)], 3.6)]}, tail=0.8),
            B("photo", cam("two", "MARA", "NOAH", d=9.4, lens=38, push=0.16, side=1), [
                L("MARA", "[whispering] He's right. There was a sea. I have a photograph.", 0.35),
                L("NOAH", "Then why would she lie?", 0.35),
                L("MARA", "She doesn't lie. The truth is just... whatever she says today.")],
              {"MARA": [("at", -8.0, 9.0, 1.0), ("mood", 0, "tense"), ("look", 0, "NOAH")], "NOAH": [("at", -4.0, 9.2, -1.0), ("mood", 0, "worry"), ("look", 0, "MARA"), ("mood", "L2", "fear")], "OLDMAN": [("sit", -20.0, 11.6, 0.65, 1.9), ("mood", 0, "sad"), ("g", 0, "droop", "end")]}, tail=0.7),
        ]),
        # ------------------------------------------------------------ two tuesdays
        S("tuesday", "plaza", [CAP, "MARA", ("PASSER", "PASSER_1", {}), ("X_b", "PASSER_2", X), ("X_c", "FAM_TEEN", X)], grade="cold", args={"mode": "news"}, amb=[("city", 0.25)], music=("playful", {"level": 0.55, "seed": 6}), beats=[
            B("today", cam("fix", (-9, -8, 4.8), (0, 58, 23), (-6, -2, 4.6), (0, 58, 25), lens=28), [
                L("SOLACE", "Good morning, citizens. Today is Tuesday.", 0.3, room=1)],
              {"NOAH": [("at", 0.6, 14, PI - .1)], "MARA": [("at", 4.0, 13.4, PI)], "PASSER": [("at", -5.4, 17, PI + .2)], "X_b": [("at", 10, 26, PI), ("walk", 0, [(-12, 30)], 3.8)], "X_c": [("at", -14, 22, PI)]}, fn="headline_5", tail=0.5),
            B("yest", cam("fix", (3.6, -0.6, 5.6), (-1.2, 12.4, 4.2), (2.8, 0.6, 5.4), (-1.2, 12.4, 4.3), lens=34), [
                L("NOAH", "Wait. Yesterday was Tuesday.", 0.3),
                L("PASSER", "[happy] Solace says it's Tuesday.", 0.3),
                L("NOAH", "But don't you remember? You were here!", 0.3),
                L("PASSER", "[happy] Then I remember wrongly!")],
              {"NOAH": [("at", 1.2, 12.6, -0.9), ("mood", 0, "worry"), ("look", 0, "PASSER"), ("g", "L2", "open", 1.6)], "PASSER": [("at", -3.6, 12.0, 0.95), ("mood", 0, "happy"), ("look", 0, "NOAH"), ("mood", "L1", "blank"), ("mood", "L3", "blank")], "MARA": [("at", 4.8, 14.6, -0.8), ("mood", 0, "smug"), ("look", 0, "NOAH")],
               "X_b": [("at", -14, 32, 0.4)], "X_c": [("at", 10, 28, -0.4)]}, tail=0.35),
            B("two", cam("cu", "MARA", d=7.4, ang=16, lens=39, push=0.12), [
                L("MARA", "[sarcastic] Last month we had three. She needed the extra work days.")],
              {"MARA": [("at", 4.8, 14.6, -0.4), ("mood", 0, "smug"), ("look", 0, "NOAH")], "PASSER": [("hide", 0)], "NOAH": [("at", 1.0, 12.0, 1.2)]}, tail=0.3),
        ]),
        # ------------------------------------------------------------ smile like an idiot
        S("scan", "boulevard", [CAP, "MARA", ("X_a", "PASSER_3", X), ("X_b", "COWORKER_1", X)], grade="cold", args={"mode": "cold"}, amb=[("city", 0.2)], key=(160, (255, 236, 220)), music=("tension", {"level": 0.85, "seed": 8}), beats=[
            B("drone", cam("fix", (-4.6, 0.6, 4.6), (-10.4, 11, 5.4), (-5.4, 2.0, 4.6), (-10.2, 11, 5.6), lens=31), [
                L("WARDEN", "Citizen. Stop. Your heart is beating very fast.", 0.3),
                L("MARA", "[whispering] Smile. Smile like an idiot. Now!")],
              {"NOAH": [("at", -11.8, 17, 0), ("walk", 0, [(-11.4, 11.6)], 3.6, {"face": 0.5}), ("mood", 0, "worry"), ("look", 0.8, (-9, 6.5, 8.6)), ("mood", 0.9, "fear")], "MARA": [("at", -8.6, 17.4, 0), ("walk", 0, [(-8.2, 12.0)], 3.6, {"face": -0.2}), ("mood", 0, "neutral"), ("look", 0.8, (-9, 6.5, 8.6)), ("look", "L1-0.1", "NOAH"), ("mood", "L1", "tense")],
               "X_a": [("at", 9, 30, PI), ("walk", 0, [(9, 60)], 4)], "X_b": [("at", -13.4, 46, 0)]}, fn="scan", fx=[("drone", 0, "end"), ("heart", "L0", "end")]),
            B("love", cam("cu", "NOAH", d=9.0, ang=4, lens=36, push=0.12, off=1.4), [
                L("MARA", "[happy] He's just in love, officer! With me!", 0.35),
                L("WARDEN", "Impossible. You are only twelve percent.", 0.35),
                L("MARA", "[laugh] I know! Isn't it terrible?")],
              {"NOAH": [("at", -11.4, 11.6, 0.5), ("mood", 0, "grin"), ("look", 0, (-9, 6.5, 8.6)), ("look", "L0+0.8", "MARA"), ("mood", "L1", "grin")], "MARA": [("at", -8.9, 11.8, 0.1), ("mood", 0, "joy"), ("look", 0, (-9, 6.5, 8.6)), ("g", "L0", "hold", 1.6), ("look", "L2", (-7.4, -4, 5.4))]},
              fn="scan", fx=[("drone", 0, "end")], tail=0.5),
            B("phew", cam("two", "NOAH", "MARA", d=8.6, lens=38, push=0.12, side=1), [
                L("NOAH", "[surprised] Only twelve percent?", 0.5),
                L("MARA", "[chuckle] Don't let it go to your head.")],
              {"NOAH": [("at", -11.6, 11.6, 1.1), ("mood", 0, "worry"), ("look", 0, "MARA"), ("mood", "L1e", "shy")], "MARA": [("at", -8.0, 11.8, -1.1), ("mood", 0, "neutral"), ("look", 0, "NOAH"), ("mood", "L1", "smug")]}, tail=0.7, music=("spark", {"level": 0.5, "seed": 1})),
        ]),
        # ------------------------------------------------------------ quietly, politely
        S("night", "street_night", [("X_w", "COWORKER_2", X), ("X_k", "KID_A", X), ("X_m", "PASSER_3", X), W1, W2], grade="night", amb=[("rain", 0.45)], key=(250, (190, 210, 255)), music=("sorrow", {"level": 0.9, "seed": 7}), beats=[
            B("walked", cam("fix", (3.6, -6.4, 4.8), (-3.0, 9, 4.2), (1.8, -4.8, 4.8), (-3.4, 9, 4.2), lens=32), [
                L("NARR", "[dramatic] And every night, they came. For a woman who went for a walk... without a destination.", 0.3)],
              {"X_w": [("at", -3.4, 17, 0), ("walk", 0, [(-3.4, 8.6)], 2.6, {"face": 0.3}), ("mood", 0, "happy"), ("mood", 2.7, "fear"), ("look", 2.7, (-0.4, -3, 6))], "WARDEN_1": [("at", -7.4, 24, 0), ("walk", 0.6, [(-7.0, 9.6)], 4.4, {"face": 0.9})], "WARDEN_2": [("at", 1.6, 26, 0), ("walk", 0.6, [(0.6, 9.8)], 4.4, {"face": -0.8})],
               "X_k": [("hide", 0)], "X_m": [("hide", 0)]}, fx=[("steps", 0, 3), ("robo", 2.4, 1.4)]),
            B("horse", cam("fix", (6.4, -3.6, 4.0), (11.0, 8.6, 3.4), (6.8, -2.4, 3.8), (11.0, 8.6, 3.4), lens=33), [
                L("NARR", "For a boy who drew a blue horse.", 0.6)],
              {"X_k": [("at", 10.6, 8.6, -0.25), ("mood", 0, "worry"), ("look", 0, "WARDEN_1"), ("g", 0, "hold2", "end")], "WARDEN_1": [("at", 14.0, 6.4, -1.9), ("g", 0.6, "grab", "end")], "WARDEN_2": [("hide", 0)], "X_w": [("hide", 0)], "X_m": [("hide", 0)]}, fn="blue_horse"),
            B("maybe", cam("fix", (-5.4, -10.2, 5.0), (-10.8, 3, 4.3), (-6.4, -8.4, 4.9), (-10.8, 3, 4.3), lens=35), [
                L("NARR", "For a man who said... maybe.", 0.9),
                L("NARR", "Quietly. Politely. One by one.")],
              {"X_m": [("at", -10.8, 3.0, 0.35), ("mood", 0, "sad"), ("look", 0, None), ("g", 0, "droop", "end")], "WARDEN_1": [("at", -14.0, 4.2, 0.7), ("g", 0, "grab", "end")], "WARDEN_2": [("at", -7.4, 5.0, -0.5)], "X_w": [("hide", 0)], "X_k": [("hide", 0)]}, tail=0.8),
        ]),
        # ------------------------------------------------------------ the screen next to the button
        S("desk", "work", [CAP, "LEO", W1, W2, "MARA"], grade="cold", args={"mode": "late"}, amb=[("room", 0.4)], key=(170, (200, 214, 255)), music=("hush", {"level": 0.7, "seed": 8}), beats=[
            B("back", cam("fix", (8.5, -10, 7.4), (-2.0, 6, 4.0), (3.6, -7.2, 6.4), (-3.6, 6, 4.2), lens=32), [
                L("NARR", "Noah could only think of one person. Leo. He had to wake up Leo.", 0.3),
                L("NARR", "But Leo wasn't there yet. Only the desk. And the button.")],
              {"NOAH": [("at", 12, 15.5, -PI / 2), ("walk", 0, [(1.0, 13.0), (-4.0, 8.4)], 4.2, {"face": 0.0}), ("mood", 0, "worry"), ("look", 3.5, (-3, 4.6, 3.7))], "LEO": [("hide", 0)], "MARA": [("at", 20, 17.6, -1.2), ("mood", 0, "tense")]}, fx=[("steps", 0, 4.4)]),
            B("never", cam("cu", "NOAH", d=7.2, ang=18, h=0.6, lens=40, push=0.14), [
                L("NARR", "In six years, he had never once looked at the little screen beside it.")],
              {"NOAH": [("at", -4.0, 8.0, 0.0), ("mood", 0, "worry"), ("look", 0, (-3.0, 4.6, 3.7)), ("mood", "L0e-0.6", "fear")]}, tail=0.3),
            B("tablet", cam("fix", (-2.3, 4.9, 6.2), (-2.3, 4.82, 3.7), lens=34), [
                L("NOAH", "[whispering] The baker...", 0.5),
                L("NOAH", "[whispering] Collect him? ...Press for yes.")],
              {"NOAH": [("at", -4.0, 9.4, 0.0)]}, fn="tablet", fx=[("thud", 0.15, 0.7)], tail=0.6, music=("tension", {"level": 0.9, "seed": 3})),
            B("oh", cam("cu", "NOAH", d=6.2, ang=-12, lens=42, push=0.22), [
                L("NOAH", "[fear] It was me. All this time... it was me.")],
              {"NOAH": [("at", -4.0, 8.0, 0.0), ("mood", 0, "fear"), ("look", 0, (-3.0, 4.6, 3.7)), ("look", "L0", None), ("g", 0, "back", "end")]}, tail=0.9, fx=[("heart", 0, "end")]),
        ]),
        S("leo", "work", [CAP, "LEO", W1, W2, "MARA"], grade="cold", args={"mode": "late"}, amb=[("room", 0.4)], key=(170, (200, 214, 255)), music=("tension", {"level": 0.75, "seed": 5}), beats=[
            B("hi", cam("two", "NOAH", "LEO", d=10.4, h=1.7, ang=-16, lens=34, push=0.12, when=1.3), [
                L("LEO", "[happy] Noah! Everybody was so worried about you!", 0.1),
                L("NOAH", "[fear] Leo, listen to me. Take it out of your ear. One minute, please!", 0.35),
                L("LEO", "[happy] He's here. Yes. He's right here.")],
              {"NOAH": [("at", -3.2, 11.0, 1.25), ("mood", 0, "fear"), ("look", 0, "LEO"), ("g", "L1", "open", 2.4)], "LEO": [("at", 9, 11.6, -PI / 2), ("walk", 0, [(2.6, 11.2)], 5.5, {"face": -0.8}), ("mood", 0, "joy"), ("look", 0, "NOAH"), ("mood", "L1", "neutral"), ("turn", "L2-0.3", -0.1, 0.5), ("look", "L2-0.3", (1.0, -6, 7)), ("mood", "L2", "blank"), ("g", "L2", "ear", "end")]}, fx=[("steps", 0, 1.3)]),
            B("did", cam("cu", "LEO", d=6.6, ang=-12, lens=41, push=0.16), [
                L("NOAH", "Leo... what did you do?", 0.4),
                L("LEO", "[happy] I helped you!")],
              {"LEO": [("at", 2.6, 11.2, -0.7), ("mood", 0, "blank"), ("look", 0, "NOAH"), ("look", "L1-0.3", None), ("mood", "L1", "happy")], "NOAH": [("at", -3.2, 11.0, 1.25), ("mood", 0, "fear")]}, tail=0.6),
            B("run", cam("fix", (-8.5, 3.0, 6.0), (4.0, 13, 4.2), (-7.4, 4.0, 5.6), (4.0, 13, 4.2), lens=31), [
                L("WARDEN", "Citizen. We will fix it.", 0.1),
                L("MARA", "[angry] Noah! Run!")],
              {"WARDEN_1": [("at", 18, 13, -PI / 2), ("walk", 0, [(8.0, 12.6)], 6)], "WARDEN_2": [("at", 21, 10, -PI / 2), ("walk", 0, [(10.4, 9.8)], 6)],
               "NOAH": [("at", -3.2, 11.0, 1.25), ("mood", 0, "fear"), ("look", 0, "WARDEN_1"), ("g", 0, "back", "L1"), ("walk", "L1+0.25", [(-12, 18), (-22, 19)], 11, {"run": 1})], "MARA": [("at", -14, 19.5, 1.4), ("mood", 0, "angry"), ("look", 0, "NOAH"), ("g", "L1", "wave", 1), ("walk", "L1e", [(-23, 19.5)], 11, {"run": 1})],
               "LEO": [("at", 2.6, 11.2, -1.3), ("mood", 0, "blank"), ("look", 0, "NOAH")]}, fx=[("robo", 0, 1.8), ("run", "L1+0.3", "end")], tail=0.9, music=("chase", {"level": 0.85, "seed": 1})),
            B("four", cam("fix", (-3.6, 5.8, 5.6), (3.4, 11.8, 4.3), (-2.8, 6.4, 5.4), (3.4, 11.8, 4.3), lens=32), [
                L("WARDEN", "You too. You waited four seconds before you called us.", 0.2),
                L("LEO", "But... I did what you said! I always do what you say!", 0.1),
                L("LEO", "[fear] Noah! Noah!")],
              {"LEO": [("at", 2.6, 11.2, 0.5), ("mood", 0, "worry"), ("look", 0, (-3, 3, 5.6)), ("look", "L0+0.5", "WARDEN_1"), ("mood", "L1", "fear"), ("look", "L1", (0.4, -2, 5.6)), ("look", "L2", (-12, 6, 5)), ("g", "L2", "hold", "end")], "NOAH": [("hide", 0)], "MARA": [("hide", 0)],
               "WARDEN_1": [("at", 6.2, 12.6, -1.4), ("g", "L0+1.0", "grab", "end")], "WARDEN_2": [("at", 0.6, 15.0, 0.6), ("walk", "L0", [(-0.6, 12.6)], 3, {"face": 1.2}), ("g", "L1", "grab", "end")]}, tail=0.6, shake=0.3, music=("sorrow", {"level": 0.8, "seed": 2})),
        ]),
        # ------------------------------------------------------------ the chair
        S("chair", "center", ["LEO", W1, ("X_a", "BAKER", X), ("X_b", "VIOLIN", X)], grade="cold", amb=[("room", 0.4)], key=(150, (220, 232, 255)), music=("cold", {"level": 0.9, "seed": 8}), beats=[
            B("feel", cam("fix", (6.5, -7.5, 6.6), (0, 6, 4.0), (4.2, -4.6, 5.6), (0, 6, 4.2), lens=33), [
                L("SOLACE", "Hello, Leo. What do you feel?", 0.3, room=1),
                L("LEO", "[fear] I want to go home. I want my friend back!", 0.3)],
              {"LEO": [("sit", 0, 7.0, 0, 2.3), ("mood", 0, "fear"), ("look", 0, (0, 0, 9)), ("g", 0, "stiff", "end")], "WARDEN_1": [("at", 6.4, 11.4, -0.7)], "X_a": [("sit", -9.0, 11.6, 0.2, 2.3), ("mood", 0, "blank")], "X_b": [("sit", 9.4, 11.6, -0.2, 2.3), ("mood", 0, "blank")]}, fn="halo"),
            B("now", cam("cu", "LEO", d=6.6, ang=0, lens=41, push=0.2), [
                L("SOLACE", "And now?", 1.0, room=1),
                L("LEO", "[happy] Now I am happy.", mood="blank")],
              {"LEO": [("mood", 0, "fear"), ("look", 0, None), ("mood", "L0e+0.4", "neutral"), ("mood", "L1-0.15", "blank")]}, fn="halo", tail=1.4),
        ]),
        # ------------------------------------------------------------ three hundred a day
        S("guilt", "base", [NE, "MARA", "ELIAS", "DAX", "JUNO"], music=("sorrow", {"level": 0.75, "seed": 4}), **BASE, beats=[
            B("sign", cam("cu", "NOAH", d=8.2, ang=-22, lens=37, push=0.14), [
                L("JUNO", "The law says a human has to approve every arrest. So... they hired humans.", 0.5),
                L("NOAH", "Three hundred a day. For six years.")],
              {"NOAH": [("sit", -13.6, -7.6, PI / 2 - 0.5, 2.0), ("mood", 0, "sad"), ("look", 0, (-7, -10, 6.4)), ("g", 0, "droop", "L1", 0.6), ("look", "L1", None)], "JUNO": [("at", -6.4, -2.6, -1.0), ("mood", 0, "sad"), ("look", 0, "NOAH")], "MARA": [("at", -9.6, -1.6, -0.7), ("mood", 0, "sad"), ("look", 0, "NOAH")],
               "DAX": [("at", 2, 4, -0.8), ("mood", 0, "angry")], "ELIAS": [("at", -1, 8, -0.6), ("mood", 0, "sad")]}),
            B("bro", cam("cu", "DAX", d=7.0, ang=12, lens=40, push=0.18), [
                L("DAX", "My brother was number four thousand and something.", 0.8),
                L("DAX", "He just... he liked to sing.")],
              {"DAX": [("at", -4.6, -3.4, -1.1), ("mood", 0, "sad"), ("look", 0, (-13, -8, 3)), ("look", "L1", (-9, -10, 1))], "JUNO": [("hide", 0)], "MARA": [("at", -1.0, 2.0, -0.7), ("mood", 0, "sad")]}, tail=1.3),
        ]),
        # ------------------------------------------------------------ the first thing he ever chose
        S("yellow", "base", [NE, "MARA"], grade="lamp", key=(150, (255, 200, 140)), amb=[("room", 0.35)], args={"mode": "late"}, music=("spark", {"level": 0.7, "seed": 2}), beats=[
            B("night", cam("two", "MARA", "NOAH", d=10.4, lens=36, push=0.22, side=1), [
                L("MARA", "You can't sleep.", 0.5),
                L("NOAH", "She always told me when I was tired.", 0.6),
                L("MARA", "What's your favourite colour?")],
              {"MARA": [("at", -11.0, 1.6, -0.5), ("mood", 0, "calm"), ("look", 0, (-13.4, 1.0, 4.4)), ("g", 0, "paint", "L0e"), ("look", "L0+0.4", "NOAH"), ("turn", "L0+0.4", 0.7, 0.7), ("mood", "L2", "happy")], "NOAH": [("at", -6.4, 1.2, -0.7), ("mood", 0, "sad"), ("look", 0, "MARA"), ("look", "L1", (-7, -7, 4)), ("look", "L1e", "MARA")]}, tail=0.3),
            B("blue", cam("cu", "NOAH", d=6.8, ang=16, lens=41, push=0.14), [
                L("NOAH", "Blue. Solace says it's blue.", 0.35),
                L("MARA", "I didn't ask Solace.", 0.9),
                L("NOAH", "...Yellow?")],
              {"NOAH": [("at", -6.4, 1.2, -0.7), ("mood", 0, "neutral"), ("look", 0, "MARA"), ("mood", "L1", "worry"), ("look", "L1e+0.2", (-7, -6, 6.4)), ("look", "L2", "MARA"), ("mood", "L2", "surprise")], "MARA": [("at", -10.4, -1.0, 1.0), ("mood", 0, "happy")]}, tail=0.3),
            B("mara", cam("cu", "MARA", d=6.8, ang=-16, lens=41, push=0.14), [
                L("MARA", "Is that a question?", 0.8),
                L("NOAH", "No. ...Yellow.", 0.3)],
              {"MARA": [("at", -9.6, 1.4, 0.9), ("mood", 0, "smug"), ("look", 0, "NOAH"), ("mood", "L1e", "happy")], "NOAH": [("at", -5.4, -1.2, 2.4)]}, tail=0.4),
            B("dot", cam("two", "MARA", "NOAH", d=8.4, lens=40, push=0.16, side=1), [
                L("MARA", "[whispering] There. The first thing you ever chose.", 1.0),
                L("NOAH", "[whispering] It's beautiful.")],
              {"MARA": [("at", -9.4, 0.0, 1.2), ("mood", 0, "love"), ("look", 0, (-7.4, -0.2, 3.4)), ("g", 0, "hold", "end"), ("look", "L0e", "NOAH")], "NOAH": [("at", -5.4, 0.2, -1.2), ("mood", 0, "happy"), ("look", 0, (-7.4, -0.2, 3.4)), ("g", 0, "hold", "end"), ("mood", "L1", "love"), ("look", "L1", "MARA")]}, fn="dot", tail=1.4),
        ]),
        # ------------------------------------------------------------ everything has a plug
        S("plug", "base", [NE, "MARA", "ELIAS", "DAX", "JUNO"], music=("heist", {"level": 0.6, "seed": 5}), **BASE, beats=[
            B("cable", cam("fix", (-4.6, -2.4, 6.8), (-8.4, 12, 4.0), (-6.2, 1.4, 6.0), (-8.5, 12.6, 4.2), lens=34), [
                L("ELIAS", "Everything has a plug, Noah. Even her. One cable. I put it in with my own hands.", 0.3),
                L("NOAH", "Where?", 0.3),
                L("ELIAS", "That's the problem. They erased that room from every map. No doors. No cameras. Nothing.")],
              {"ELIAS": [("at", -8.8, 14.8, 0.1), ("mood", 0, "focus"), ("look", 0, "NOAH"), ("g", "L0", "open", 2.4), ("look", "L2", (-8.6, 11.6, 3.5)), ("g", "L2", "point", 2)], "NOAH": [("at", -13.6, 10.4, 0.8), ("mood", 0, "focus"), ("look", 0, "ELIAS")],
               "MARA": [("at", -12.8, 15.0, 0.4), ("mood", 0, "focus"), ("look", 0, "ELIAS")], "DAX": [("at", -3.0, 10.8, -0.9), ("mood", 0, "angry"), ("look", 0, "ELIAS")], "JUNO": [("at", -4.8, 15.2, -0.3), ("mood", 0, "neutral"), ("look", 0, "ELIAS")]}),
            B("ears", cam("cu", "ELIAS", d=7.4, ang=-14, lens=39, push=0.14), [
                L("ELIAS", "But I know one more thing. Her cameras can be fooled. What she really trusts... is the earpiece.", 0.35),
                L("ELIAS", "Take it off, and you are a ghost. Wear someone else's... and you are someone else.")],
              {"ELIAS": [("at", -8.8, 14.8, 0.2), ("mood", 0, "focus"), ("look", 0, "NOAH"), ("g", "L0", "ear", 1.6), ("look", "L1", None)]}, tail=0.35),
            B("beat", cam("cu", "DAX", d=7.4, ang=-20, lens=38, push=0.1), [
                L("DAX", "[angry] Nobody beats her! She knows what you'll do before you do it!")],
              {"DAX": [("at", -3.0, 10.8, -0.9), ("mood", 0, "angry"), ("look", 0, "NOAH"), ("g", "L0", "slam", 0.9)]}, tail=0.15),
            B("know", cam("cu", "NOAH", d=6.8, ang=16, lens=41, push=0.2), [
                L("NOAH", "I know. She beat me four thousand and twelve times.", 0.4),
                L("NOAH", "So I know exactly how she thinks. She expects me to be smart.", 0.5),
                L("NOAH", "She never, ever expects me to be stupid.")],
              {"NOAH": [("at", -13.6, 10.4, 0.5), ("mood", 0, "focus"), ("look", 0, "DAX"), ("look", "L1", None), ("mood", "L2", "smug")]}, tail=0.4),
            B("juno", cam("cu", "JUNO", d=7.4, ang=24, lens=38, push=0.08), [
                L("JUNO", "[laugh] Finally! A plan I'm qualified for!")],
              {"JUNO": [("at", -4.8, 15.0, 0.0), ("mood", 0, "joy"), ("g", "L0+0.3", "cheer", 1.5), ("look", 0, (-4.4, 7, 5))], "DAX": [("at", 1.0, 13.0, -1.0), ("mood", 0, "smug"), ("look", 0, "JUNO")], "ELIAS": [("at", -8.8, 14.8, 0.35), ("mood", 0, "happy")]}, tail=0.5),
            B("dark", cam("fix", (2.4, -4.6, 5.6), (11.6, 14, 5.6), (4.6, -0.6, 5.4), (12.2, 14, 5.8), lens=33), [
                L("SOLACE", "Hello, Noah.", 0.9, room=1),
                L("SOLACE", "I missed you.", 0.6, room=1),
                L("SOLACE", "It's your move.", 0.5, room=1)],
              {"JUNO": [("at", 7.4, 9.4, 2.5), ("mood", 0, "fear"), ("look", 0, (12, 14, 6)), ("g", 0, "back", "end")], "NOAH": [("at", 5.6, 6.0, 2.4), ("mood", 0, "fear"), ("look", 0, (12, 14, 6))], "MARA": [("at", 14.6, 5.4, 2.9), ("mood", 0, "fear"), ("look", 0, (12, 14, 6))],
               "ELIAS": [("hide", 0)], "DAX": [("hide", 0)]}, fn="screens_on", lead=1.2, tail=1.6, fx=[("static", 0.2, 0.9), ("thud", "L0", 0.8), ("static", "L2e+0.5", 0.6)], music=("cold", {"level": 1.0, "seed": 6})),
        ]),
    ])
