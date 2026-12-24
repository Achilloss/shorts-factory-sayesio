"""Unplugged, episode 4: The Man Who Pulled the Plug."""
from dsl import B, L, S, cam

PI = 3.14159
W1, W2, W3 = (("WARDEN_%d" % i, "WARDEN", {"visor": "blue"}) for i in (1, 2, 3))
SEVEN = ("SEVEN", "WARDEN", {"visor": "blue"})
X = {"extra": 1}
NE = ("NOAH", None, {"ear": 0})
HOOD = ("HOOD", "LEO_HOOD", {"ear": 1})
SUIT = ("NOAH", "NOAH_WARDEN", {"helm": 1, "ear": 0})
COLD = dict(grade="cold", amb=[("city", 0.25)])
DARK = dict(grade="night", key=(120, (255, 206, 160)), amb=[("room", 0.45)], args={"mode": "dark"})
TOWER = dict(grade="cold", key=(150, (200, 220, 255)), amb=[("room", 0.3)])
PLUG = dict(grade="cold", key=(130, (210, 226, 255)), amb=[("room", 0.5)])

EP = dict(
    n=4, title="The Man Who Pulled the Plug", next=None, title_after="wall",
    end_text=("How happy are those who can stay human.", "Ne mutlu insan kalabilenlere"),
    scenes=[
        # ------------------------------------------------------------ she has learned
        S("gate", "gate", ["DAX", W1, ("X_a", "PASSER_1", X), ("X_b", "COWORKER_1", X)], music=("tension", {"level": 0.85, "seed": 3}), **COLD, beats=[
            B("heart", cam("cu", "DAX", d=8.4, ang=14, lens=37, push=0.16), [
                L("WARDEN", "Citizen. Your face is smiling. Your heart is not.", 0.6),
                L("DAX", "...Sandwiches?", 0.6),
                L("WARDEN", "Sandwiches have been cancelled.")],
              {"DAX": [("at", -11, 14.4, 0), ("mood", 0, "grin"), ("look", 0, None), ("mood", "L0e-0.4", "worry"), ("look", "L0e-0.3", "WARDEN_1"), ("mood", "L1", "grin"), ("mood", "L2+0.7", "fear")], "WARDEN_1": [("at", -6.4, 10.4, -2.4)], "X_a": [("at", -13.0, 24, 0.1), ("mood", 0, "worry"), ("look", 0, "DAX")], "X_b": [("at", -9.6, 29, -0.1), ("mood", 0, "blank")]}, fn="gate_heart", lead=0.7, tail=0.4, fx=[("heart", 0, "end")]),
        ]),
        S("rice", "boulevard", ["BAKER", W1, ("X_a", "PASSER_3", X)], args={"mode": "cold"}, music=("tension", {"level": 0.85, "seed": 3, "join": 1}), **COLD, beats=[
            B("oops", cam("fix", (-3.4, 0.6, 5.4), (-10.8, 11, 3.0), (-4.4, 2.2, 5.0), (-10.8, 11, 3.2), lens=32), [
                L("BAKER", "Oops.", 0.9),
                L("WARDEN", "The law has changed. Pick it up yourself.")],
              {"BAKER": [("at", -12.8, 11.6, 0.9), ("mood", 0, "smug"), ("look", 0, "WARDEN_1"), ("g", 0, "hold", "L0"), ("look", "L0", None), ("look", "L0e+0.5", "WARDEN_1"), ("mood", "L1", "worry"), ("mood", "L1+1.2", "fear")], "WARDEN_1": [("at", -8.0, 13.6, -0.9), ("look", 0, "BAKER"), ("walk", "L1e-0.6", [(-10.4, 12.4)], 3.0)], "X_a": [("at", -9, 40, 0), ("walk", 0, [(-8.8, 24)], 3)]}, fn="rice_fall4", fx=[("spray", "L0+0.1", 1.0)], tail=0.4),
        ]),
        S("wall", "alley_paint", [NE, "MARA", W1, W2], grade="night", key=(520, (200, 214, 255)), amb=[("rain", 0.35)], music=("tension", {"level": 0.9, "seed": 3, "join": 1}), beats=[
            B("wait", cam("two", "MARA", "NOAH", d=8.4, lens=38, push=0.1), [
                L("MARA", "[whispering] Wait for it... he's going to say please.")],
              {"MARA": [("at", 3.6, -13.4, 1.0), ("mood", 0, "grin"), ("look", 0, "NOAH")], "NOAH": [("at", 7.0, -13.0, -1.0), ("mood", 0, "grin"), ("look", 0, "MARA")], "WARDEN_1": [("at", -3.0, 10.2, -PI / 2)], "WARDEN_2": [("hide", 0)]}, fn="paint_door", tail=0.2),
            B("crash", cam("fix", (4.4, 3.4, 5.2), (-6.4, 10.2, 4.2), (3.4, 4.6, 5.0), (-6.8, 10.2, 4.2), lens=31), [
                L("WARDEN", "We have stopped saying please.")],
              {"NOAH": [("hide", 0)], "MARA": [("hide", 0)], "WARDEN_1": [("at", -3.0, 10.2, -PI / 2), ("walk", "L0e+0.15", [(-10.4, 10.2)], 5.6)], "WARDEN_2": [("at", 3.4, 12.6, -PI / 2)]}, fn="wall_break", fx=[("slam", "L0e+0.62"), ("thud", "L0e+0.8")], tail=1.6, shake=0.5),
            B("run", cam("two", "MARA", "NOAH", d=8.0, lens=39, push=0.1), [
                L("NOAH", "[fear] ...Run.")],
              {"MARA": [("at", 3.6, -13.4, 1.0), ("mood", 0, "surprise"), ("look", 0, (-3.4, -18, 4.8))], "NOAH": [("at", 7.0, -13.0, -1.0), ("mood", 0, "surprise"), ("look", 0, (-3.4, -18, 4.8)), ("mood", 0.4, "fear")], "WARDEN_1": [("hide", 0)], "WARDEN_2": [("hide", 0)]}, fn="wall_broken", lead=0.6, tail=0.4),
        ]),
        # ------------------------------------------------------------ forty one
        S("count", "tower", ["KANE"], music=("cold", {"level": 1.0, "seed": 14}), **TOWER, beats=[
            B("forty", cam("cu", "KANE", d=7.6, ang=14, lens=38, push=0.18), [
                L("SOLACE", "I counted my Wardens this morning, Victor. There are forty one.", 0.6, room=1),
                L("KANE", "There should be forty.", 0.5),
                L("SOLACE", "Yes. There should.", room=1)],
              {"KANE": [("at", -0.6, 10.6, 0.2), ("mood", 0, "neutral"), ("look", 0, (10, -2, 7.8)), ("mood", "L1", "surprise"), ("mood", "L2", "smug"), ("look", "L2", None)]}, tail=0.7),
        ]),
        S("dax", "center", [("DAX", "DAX_WARDEN", {"helm": 1, "ear": 0}), W1, W2, ("X_a", "PASSER_2", X), ("X_b", "GRAN", X)], grade="cold", key=(150, (230, 232, 250)), amb=[("room", 0.4)], music=("chase", {"level": 0.8, "seed": 3}), beats=[
            B("beat", cam("two", "WARDEN_1", "DAX", d=9.4, lens=37, push=0.16), [
                L("WARDEN", "Unit number?", 0.4),
                L("DAX", "Seven.", 0.8),
                L("WARDEN", "Seven. Why is your heart beating?")],
              {"DAX": [("at", 2.4, 2.8, -1.1), ("look", 0, "WARDEN_1"), ("look", "L2e-0.3", None)], "WARDEN_1": [("at", -2.6, 2.6, 1.1), ("look", 0, "DAX"), ("g", "L2", "point", 1.6)], "WARDEN_2": [("at", 7.8, 9.0, -0.7)], "X_a": [("sit", 0, 7.0, 0, 2.3), ("mood", 0, "blank")], "X_b": [("sit", -9.0, 11.6, 0.2, 2.3), ("mood", 0, "blank")]}, fx=[("heart", 0, "end")], tail=0.3),
            B("hold", cam("cu", "DAX", d=7.8, ang=-14, lens=38, push=0.2), [
                L("DAX", "[angry] Go! All of you, get out! I'll hold them!", 0.3),
                L("NOAH", "[fear] Dax! Dax, get out of there!", 0.4, room=1),
                L("DAX", "Tell Juno... my smile wasn't that scary.")],
              {"DAX": [("at", 0.6, 1.4, 0.2), ("mood", 0, "angry"), ("look", 0, "X_a"), ("g", "L0", "handsup", 2.0), ("mood", "L1", "sad"), ("look", "L1", (0, -8, 7)), ("mood", "L2", "grin")], "WARDEN_1": [("at", -5.4, 6.8, 0.7), ("walk", "L2", [(-3.0, 4.2)], 1.8), ("look", 0, "DAX")], "WARDEN_2": [("at", 6.4, 7.0, -0.7), ("walk", "L2", [(4.0, 4.4)], 1.8), ("look", 0, "DAX")], "X_a": [("at", 9.0, -3, 1.2), ("walk", 0, [(17, -9)], 6, {"run": 1}), ("mood", 0, "fear")], "X_b": [("at", 6.4, -5, 1.2), ("walk", 0, [(17, -11)], 5, {"run": 1}), ("mood", 0, "fear")]}, fn="helm_dax", fx=[("alarm", 0, "end")], shake=0.3, tail=0.8),
        ]),
        S("coin", "street_night", [NE, W1, W2, W3], grade="night", key=(260, (190, 210, 255)), args={"ears": 0}, amb=[("rain", 0.5)], music=("chase", {"level": 0.85, "seed": 3, "join": 1}), beats=[
            B("flip", cam("cu", "NOAH", d=8.0, ang=-12, lens=38, push=0.12), [
                L("NOAH", "[fear] Heads. Left!", 0.7),
                L("NOAH", "[fear] ...Right! Right!", 0.5),
                L("SOLACE", "I stopped guessing, Noah. I covered both sides.", room=1)],
              {"NOAH": [("at", 0, 12, 0.1), ("mood", 0, "fear"), ("g", 0, "flip", 1.0), ("turn", "L0", -0.45, 0.3), ("look", "L0+0.4", (-8, 8.6, 5)), ("mood", "L0e", "surprise"), ("turn", "L1", 0.45, 0.35), ("look", "L1+0.4", (8, 8.6, 5)), ("mood", "L1e", "fear"), ("turn", "L2+0.3", 0.0, 0.5), ("look", "L2+0.4", (0, 2, 8)), ("mood", "L2+1.5", "sad")], "WARDEN_1": [("at", -7.4, 17.0, 0.9), ("walk", 0.3, [(-3.7, 14.6)], 3.0), ("look", 0, "NOAH")], "WARDEN_2": [("at", 7.4, 17.0, -0.9), ("walk", "L0e-0.2", [(4.3, 14.6)], 3.0), ("look", 0, "NOAH")], "WARDEN_3": [("at", 0.6, 28, 0), ("walk", 0, [(0.6, 19)], 2.2)]}, fn="drones_far", fx=[("coin", 0.1), ("robo", "L0e", 1.0), ("robo", "L1e", 1.0)], lead=0.8, tail=0.8),
        ]),
        S("speech", "plaza", [("X_a", "PASSER_1", X), ("X_b", "FAM_TEEN", X), ("X_c", "GRAN", X), ("X_d", "PASSER_3", X)], args={"mode": "news"}, music=("cold", {"level": 0.9, "seed": 7}), **COLD, beats=[
            B("ill", cam("fix", (-8, -4, 4.8), (0, 58, 24), (-5, 1, 4.6), (0, 58, 25), lens=29), [
                L("KANE", "There is no war. There are only sick people. And we are going to cure every one of them.", room=1)],
              {"X_a": [("at", -1, 18, PI)], "X_b": [("at", 4, 20, PI - .2)], "X_c": [("at", 8, 17, PI + .3)], "X_d": [("at", -6, 22, PI + .1)]}, fn="kane_screen", tail=0.3),
            B("back", cam("fix", (4.4, 7.0, 4.6), (-0.6, 21, 4.0), (3.4, 9.0, 4.5), (-0.6, 21, 4.1), lens=33), [
                L("NARR", "And people were tired. They were scared. So, one by one... they put it back in.", 0.5),
                L("NARR", "Twenty thousand became two thousand. Two thousand became two hundred. And then there were only six of them left.")],
              {"X_a": [("at", -4, 20, 0.3), ("mood", 0, "sad"), ("g", "L0+2.4", "ear", 1.4), ("mood", "L0+4.0", "blank")], "X_b": [("at", 0.6, 21.5, 0.1), ("mood", 0, "worry"), ("look", 0, "X_a"), ("g", "L0+3.6", "ear", 1.4), ("mood", "L0e+0.4", "blank"), ("look", "L0e+0.4", None)], "X_c": [("at", 5.0, 24, -0.1), ("mood", 0, "sad"), ("g", "L1", "ear", 1.4), ("mood", "L1+1.6", "blank")], "X_d": [("at", -8.4, 25, 0.3), ("mood", 0, "fear"), ("g", "L1+0.8", "ear", 1.4), ("mood", "L1+2.4", "blank")]}, music=("sorrow", {"level": 0.85, "seed": 4}), tail=0.6),
        ]),
        # ------------------------------------------------------------ because you said yellow
        S("six", "metro", [NE, "MARA", "JUNO", "ELIAS", "LEO", "VIOLIN"], music=("sorrow", {"level": 0.85, "seed": 4, "join": 1}), **DARK, beats=[
            B("laws", cam("fix", (9.0, -8.4, 6.8), (0.4, 8, 3.8), (6.6, -5.4, 6.0), (0.4, 8, 3.8), lens=32), [
                L("JUNO", "[crying] There isn't one law left that I can use. She fixed them all.", 0.4),
                L("ELIAS", "She didn't get stronger. She just learned.")],
              {"JUNO": [("sit", 5.6, 9.6, -0.5, 2.0), ("mood", 0, "cry"), ("look", 0, (5.0, 7.6, 3.2)), ("g", 1.4, "facepalm", 2)], "ELIAS": [("sit", -2.3, 6.4, 0.9, 2.0), ("mood", 0, "sad"), ("look", 0, "JUNO"), ("look", "L1+0.6", "NOAH")], "NOAH": [("at", 0.6, 11.4, 0.0), ("mood", 0, "sad"), ("look", 0, (0, 4, 1)), ("g", 0, "droop", "end")], "MARA": [("at", -5.4, 11.6, 0.7), ("mood", 0, "worry"), ("look", 0, "NOAH")], "LEO": [("sit", -9.6, 10.4, 0.7, 2.0), ("mood", 0, "blank")], "VIOLIN": [("at", 9.6, 12.4, -0.6), ("mood", 0, "sad")]}, tail=0.3),
            B("me", cam("cu", "NOAH", d=7.0, ang=12, lens=40, push=0.2), [
                L("NOAH", "She learned it from me. Every trick I made up... I was teaching her how to catch us.")],
              {"NOAH": [("at", 0.6, 9.4, 0.1), ("mood", 0, "sad"), ("look", 0, (0, 4, 1.4)), ("look", 2.6, None), ("mood", "L0e-0.4", "cry")], "MARA": [("at", -5.0, 12.4, 0.7), ("mood", 0, "worry"), ("look", 0, "NOAH")], "JUNO": [("sit", 5.6, 9.6, -0.5, 2.0), ("mood", 0, "cry")], "ELIAS": [("hide", 0)], "VIOLIN": [("at", 6.6, 14.4, -0.4), ("mood", 0, "sad"), ("look", 0, "NOAH")]}, tail=0.3),
            B("fight", cam("two", "MARA", "NOAH", d=8.8, lens=39, push=0.2), [
                L("MARA", "Then make up a new one!", 0.1),
                L("NOAH", "[angry] There is no new one! I think, and she learns! I have never beaten her, Mara! Not once!", 0.15),
                L("MARA", "[angry] I didn't follow you because you win!", 0.1),
                L("NOAH", "[angry] Then why did you?!")],
              {"MARA": [("at", -2.0, 8.6, 1.1), ("mood", 0, "angry"), ("look", 0, "NOAH"), ("g", "L0", "open", 1.2), ("mood", "L2", "furious"), ("g", "L2", "point_l", 1.4)], "NOAH": [("at", 2.2, 8.8, -1.1), ("mood", 0, "sad"), ("look", 0, "MARA"), ("mood", "L1-0.1", "furious"), ("g", "L1", "open", 1.8), ("g", "L1+2.6", "shake", 1.4), ("mood", "L3", "furious")], "JUNO": [("sit", 5.6, 11.6, -0.5, 2.0), ("mood", 0, "fear"), ("look", 0, "NOAH")], "ELIAS": [("at", -7.0, 13.6, 0.6), ("mood", 0, "sad"), ("look", 0, "MARA")], "LEO": [("hide", 0)], "VIOLIN": [("at", 8.6, 14.0, -0.6), ("mood", 0, "worry"), ("look", 0, "MARA")]}, shake=0.25, tail=0.15, music=("tension", {"level": 0.6, "seed": 9})),
            B("yellow", cam("cu", "MARA", d=6.4, ang=-12, lens=42, push=0.22), [
                L("MARA", "[crying] Because you said yellow.")],
              {"MARA": [("at", -2.0, 8.6, 0.7), ("mood", 0, "angry"), ("look", 0, "NOAH"), ("mood", 0.5, "cry")], "NOAH": [("at", 2.2, 7.0, -1.1)], "JUNO": [("hide", 0)], "VIOLIN": [("hide", 0)], "ELIAS": [("at", -7.0, 13.6, 0.6), ("mood", 0, "sad"), ("look", 0, "MARA")]}, lead=0.9, tail=1.4, music=("sorrow", {"level": 0.8, "seed": 6})),
            B("song", cam("fix", (-1.4, -6.4, 6.0), (1.2, 9.6, 4.2), (-0.6, -4.4, 5.6), (1.2, 9.6, 4.3), lens=32), [
                L("SOLACE", "Line Seven. I had forgotten how pretty it was.", 0.25, room=1),
                L("JUNO", "[fear] How did she find us?!", 0.25),
                L("SOLACE", "Somebody played a song that was not on the list.", room=1)],
              {"MARA": [("at", -2.0, 8.6, 0.6), ("mood", 0, "fear"), ("look", 0, (4, 6, 12))], "NOAH": [("at", 2.2, 8.8, -0.5), ("mood", 0, "fear"), ("look", 0, (4, 6, 12)), ("look", "L2+1.4", "MARA")], "JUNO": [("at", 0.2, 12.6, 0.0), ("mood", 0, "fear"), ("look", 0, (4, 6, 12)), ("look", "L1", "NOAH")], "VIOLIN": [("at", 8.4, 12.4, -0.6), ("mood", 0, "worry"), ("mood", "L2+0.8", "cry"), ("g", "L2+1.2", "facepalm", "end")], "ELIAS": [("at", -5.6, 12.6, 0.5), ("mood", 0, "fear"), ("look", 0, (4, 6, 12))], "LEO": [("sit", -9.6, 10.4, 0.7, 2.0), ("mood", 0, "blank")]}, fn="metro_alarm", fx=[("static", 0, 0.5), ("robo", "L2", 2.5)], tail=0.3, music=("chase", {"level": 0.8, "seed": 11})),
        ]),
        # ------------------------------------------------------------ the gate between them
        S("bars", "tunnel", [NE, "MARA", ("X_e", "ELIAS", X), ("X_j", "JUNO", X), ("X_l", "LEO", X)], grade="night", key=(150, (255, 206, 160)), amb=[("room", 0.6)], music=("chase", {"level": 0.8, "seed": 11, "join": 1}), beats=[
            B("close", cam("fix", (5.4, 14.6, 5.5), (-0.6, 6.2, 4.3), (4.7, 13.2, 5.2), (-0.6, 5.8, 4.4), lens=35), [
                L("NOAH", "[fear] Mara! What are you doing? Open it!", 0.3)],
              {"MARA": [("at", 0.8, 13.6, 0), ("walk", 0, [(0.2, 10.4)], 7, {"run": 1}), ("mood", 0, "focus"), ("look", 0, "NOAH"), ("g", 0.4, "slam", 0.8)], "NOAH": [("at", -0.8, 2.4, PI), ("walk", 0.1, [(-0.8, 5.6)], 6, {"face": PI - 0.35}), ("mood", 0, "fear"), ("look", 0, "MARA"), ("g", "L0+0.6", "bang", 1.6)], "X_j": [("at", -5.0, 0.6, 0.4), ("walk", 0, [(-5.6, -14)], 7, {"run": 1})], "X_e": [("hide", 0)], "X_l": [("hide", 0)]}, fn="bars_shut", fx=[("slam", 0.45), ("run", 0, 0.7)], lead=0.8, tail=0.1),
            B("five", cam("fix", (6.0, -4.4, 5.4), (-0.4, 7.0, 4.2), (5.0, -3.0, 5.2), (0.0, 7.4, 4.2), lens=33), [
                L("MARA", "If this stays shut, they need ten minutes. You only need five.")],
              {"MARA": [("at", 0.2, 10.4, 0.1), ("mood", 0, "focus"), ("look", 0, "NOAH")], "NOAH": [("at", -0.8, 5.6, PI - 0.7), ("mood", 0, "fear"), ("look", 0, "MARA")]}, fn="bars_open", lead=0.1, tail=0.2),
            B("photo", cam("cu", "MARA", d=7.6, ang=-10, lens=40, push=0.16), [
                L("NOAH", "[crying] No. No, no, no. Mara, please!", 0.4),
                L("MARA", "Keep it for me.", 0.7),
                L("MARA", "[whispering] You never know what I'm going to do next. Remember?")],
              {"MARA": [("at", 0.4, 10.4, -0.1), ("mood", 0, "worry"), ("look", 0, "NOAH"), ("g", "L1-0.3", "hold", 1.8), ("mood", "L1", "sad"), ("mood", "L2", "love")], "NOAH": [("at", -2.6, 5.4, PI - 0.7)], "X_e": [("hide", 0)], "X_j": [("hide", 0)], "X_l": [("hide", 0)]}, fn="bars_photo", music=("sorrow", {"level": 0.95, "seed": 2}), tail=0.9),
            B("gone", cam("fix", (4.6, 12.2, 5.0), (-1.4, 5.2, 4.3), (3.6, 11.4, 4.9), (-1.4, 5.2, 4.4), lens=36), [
                L("NOAH", "[crying] Mara!!")],
              {"NOAH": [("at", -1.0, 5.6, PI - 0.5), ("mood", 0, "cry"), ("look", 0, (0.6, 14, 4.4)), ("g", 0, "grab", "end")], "MARA": [("hide", 0)], "X_e": [("at", -4.0, 2.4, PI - 0.6), ("mood", 0, "sad"), ("look", 0, "NOAH")], "X_j": [("at", 3.4, 1.4, PI + 0.4), ("mood", 0, "cry"), ("look", 0, "NOAH")], "X_l": [("hide", 0)]}, fn="bars_red", fx=[("robo", 0, 2.0)], lead=0.6, tail=1.4),
        ]),
        # ------------------------------------------------------------ the lowest place
        S("low", "roof", [NE, "LEO", "ELIAS", "JUNO", SEVEN], args={"mode": "blue"}, grade="night", key=(190, (190, 206, 255)), amb=[("city", 0.2)], music=("hush", {"level": 0.8, "seed": 21}), beats=[
            B("tired", cam("fix", (6.0, -4.4, 5.6), (0.6, 7.4, 3.8), (3.4, -1.6, 5.0), (1.4, 7.4, 3.9), lens=36), [
                L("SOLACE", "You are tired, Noah. You are afraid. And it hurts.", 0.7, room=1),
                L("SOLACE", "I can take all of it away. Just put me back.", room=1)],
              {"NOAH": [("sit", 1.9, 7.4, -0.1, 1.6), ("mood", 0, "sad"), ("look", 0, (1.6, 4.0, 2.4)), ("g", 0, "read", "end"), ("mood", "L0+2.5", "cry")], "LEO": [("at", -8.8, 9.0, 0.9), ("mood", 0, "blank"), ("look", 0, "NOAH")], "ELIAS": [("at", 12.2, 5.6, -0.8), ("mood", 0, "sad"), ("look", 0, "NOAH")], "JUNO": [("hide", 0)], "SEVEN": [("hide", 0)]}, fn="bud_seat", tail=0.4),
            B("ear", cam("cu", "NOAH", d=6.6, ang=-18, lens=41, push=0.2), [
                L("LEO", "Noah? What is it like? Being afraid?", 0.8),
                L("NOAH", "[sigh] It's horrible, Leo.", 0.5),
                L("LEO", "Then why do you keep it?", 1.1),
                L("NOAH", "[crying] Because I'm afraid for her.")],
              {"NOAH": [("sit", 1.9, 7.4, -0.1, 1.6), ("mood", 0, "cry"), ("look", 0, (2.8, 4.6, 4.4)), ("g", 0, "hold", "L1"), ("look", "L0+0.4", "LEO"), ("look", "L1", None), ("mood", "L1", "sad"), ("look", "L2", (1.6, 4.0, 2.4)), ("mood", "L3", "cry"), ("mood", "L3e+0.2", "focus")], "LEO": [("at", -3.0, 7.6, 0.8), ("mood", 0, "blank"), ("look", 0, "NOAH")], "ELIAS": [("hide", 0)], "JUNO": [("hide", 0)], "SEVEN": [("hide", 0)]}, fn="bud_hand", tail=1.0),
            B("calm", cam("two", "LEO", "NOAH", d=8.2, lens=39, push=0.16), [
                L("NOAH", "Leo. Put your hand on your heart. Is it fast?", 0.4),
                L("LEO", "[happy] No. It is never fast.", 0.8),
                L("NOAH", "[whispering] And she trusts hearts...")],
              {"LEO": [("sit", -1.6, 7.4, 0.9, 1.6), ("mood", 0, "blank"), ("look", 0, "NOAH"), ("g", "L0e", "hold", "end")], "NOAH": [("sit", 1.8, 7.4, -0.9, 1.6), ("mood", 0, "focus"), ("look", 0, "LEO"), ("mood", "L1e+0.3", "surprise"), ("look", "L2", None), ("mood", "L2", "focus")], "ELIAS": [("hide", 0)], "JUNO": [("hide", 0)], "SEVEN": [("hide", 0)]}, tail=0.4, music=("heist", {"level": 0.45, "seed": 21})),
            B("pizza", cam("fix", (4.0, -5.0, 5.2), (10.4, 7.4, 4.0), (5.0, -3.6, 5.0), (10.4, 7.4, 4.0), lens=33), [
                L("WARDEN", "Citizens.", 0.2),
                L("JUNO", "[fear] Noah! Behind you!", 0.4),
                L("WARDEN", "I have a question. What is pizza?")],
              {"SEVEN": [("at", 13.4, 7.4, -0.5), ("look", 0, "NOAH"), ("walk", 0, [(12.0, 6.0)], 2.4), ("g", "L2", "open", 1.6)], "JUNO": [("at", 7.4, 5.0, 0.7), ("mood", 0, "fear"), ("look", 0, "SEVEN"), ("look", "L1-0.25", (4.6, -4, 4.6), 0.25), ("g", "L1", "back", 1.6), ("look", "L1e+0.3", "SEVEN"), ("mood", "L2+1.0", "surprise")], "NOAH": [("hide", 0)], "LEO": [("hide", 0)], "ELIAS": [("at", 16.6, 2.6, -1.4), ("mood", 0, "fear"), ("look", 0, "SEVEN"), ("mood", "L2+1.0", "surprise")]}, fx=[("robo", 0, 1.2), ("thud", 0)], lead=0.6, tail=0.6),
            B("forty", cam("cu", "NOAH", d=7.0, ang=-14, lens=40, push=0.2), [
                L("LEO", "[happy] You came!", 0.4),
                L("NOAH", "Elias. How many Wardens does she have?", 0.3),
                L("ELIAS", "Forty. She counts them every hour now.", 0.6),
                L("NOAH", "[happy] Good.")],
              {"NOAH": [("at", 2.0, 4.6, 0.6), ("mood", 0, "surprise"), ("look", 0, "SEVEN"), ("mood", "L0e", "focus"), ("look", "L1", "ELIAS"), ("mood", "L3-0.4", "grin"), ("look", "L3-0.3", None)], "LEO": [("at", -1.8, 7.0, 0.7), ("mood", 0, "happy"), ("look", 0, "SEVEN"), ("g", 0, "wave", 1.2)], "SEVEN": [("at", 12.0, 2.0, -0.5)], "ELIAS": [("at", 9.0, 0.0, -0.8)], "JUNO": [("at", 7.4, 9.2, -0.4), ("mood", 0, "worry"), ("look", 0, "NOAH")]}, tail=0.6),
            B("riddle", cam("two", "ELIAS", "NOAH", d=9.0, lens=38, push=0.14), [
                L("ELIAS", "But we don't know where the plug is. And she will never tell you.", 0.3),
                L("NOAH", "She doesn't have to tell me. She'll show me.", 0.4),
                L("ELIAS", "Noah, she knows every move you make!", 0.4),
                L("NOAH", "I know. That's why I'm not going to make one.")],
              {"ELIAS": [("at", -2.4, 4.8, 1.0), ("mood", 0, "worry"), ("look", 0, "NOAH"), ("g", "L2", "open", 1.4), ("mood", "L3e", "surprise")], "NOAH": [("at", 2.2, 4.8, -1.0), ("mood", 0, "smug"), ("look", 0, "ELIAS"), ("mood", "L3", "grin")], "JUNO": [("at", 6.0, 10.0, -0.4), ("mood", 0, "surprise"), ("look", 0, "NOAH")], "LEO": [("sit", -1.6, 7.6, 0.1, 1.6), ("mood", 0, "happy"), ("look", 0, "NOAH")], "SEVEN": [("at", -8.6, 9.0, 0.7), ("look", 0, "NOAH")]}, tail=0.7),
        ]),
        # ------------------------------------------------------------ one last game
        S("walk", "street_night", [HOOD, W1, W2, W3], grade="night", key=(230, (190, 210, 255)), args={"ears": 0}, amb=[("rain", 0.45)], music=("heist", {"level": 0.9, "seed": 22}), beats=[
            B("hood", cam("fol", "HOOD", (2.4, -13, 3.0), (0, 0, 4.0), (1.2, -10.4, 3.2), lens=33), [
                L("NARR", "That night, a man in a hood walked up to Solace Tower. Alone. And he knocked on the front door.")],
              {"HOOD": [("at", 0, 40, 0), ("walk", 0, [(0, 6)], 4.2), ("mood", 0, "neutral"), ("look", 0, (0, -30, -4))], "WARDEN_1": [("at", -4.6, 30, 1.2), ("look", 0, "HOOD")], "WARDEN_2": [("at", 4.6, 24, -1.2), ("look", 0, "HOOD")], "WARDEN_3": [("at", -4.6, 17, 1.2), ("look", 0, "HOOD")]}, fx=[("steps", 0, "end")], tail=0.3),
        ]),
        S("chess", "tower", ["KANE", HOOD], music=("tension", {"level": 0.7, "seed": 23}), **TOWER, beats=[
            B("last", cam("fix", (9.4, -7.4, 6.4), (-0.4, 6.0, 4.2), (7.2, -5.2, 6.0), (-0.4, 6.0, 4.3), lens=33), [
                L("KANE", "Noah! You look terrible.", 0.4),
                L("HOOD", "[whispering] One last game.", 0.4),
                L("KANE", "What happened to your voice?", 0.4),
                L("HOOD", "[whispering] Too much shouting.")],
              {"KANE": [("at", -7.0, 9.6, 1.0), ("mood", 0, "smug"), ("look", 0, "HOOD"), ("g", "L0", "open", 1.4), ("mood", "L2", "worry"), ("mood", "L3e-0.3", "smug")], "HOOD": [("sit", 2.6, 5.6, -0.9, 2.2), ("look", 0, (0, 5.0, 2.6))]}, fn="tower_chess", tail=0.4),
            B("calm", cam("fix", (-4.6, 1.4, 6.6), (2.2, 6.4, 3.8), (-3.8, 2.0, 6.0), (2.2, 6.4, 3.9), lens=37), [
                L("SOLACE", "Your heart is calm. It has never been calm before.", 0.5, room=1),
                L("HOOD", "[whispering] I'm not afraid any more.", 0.8),
                L("SOLACE", "That move makes no sense.", 0.5, room=1),
                L("HOOD", "[whispering] I know.")],
              {"HOOD": [("sit", 2.6, 5.6, -0.9, 2.2), ("look", 0, (0, 5.0, 2.4)), ("g", "L1e", "press", 1.4)], "KANE": [("hide", 0)]}, fn="tower_chess", fx=[("heart", 0, "end"), ("piece", "L1e+0.6")], tail=0.3),
            B("four", cam("cu", "KANE", d=7.0, ang=-12, lens=40, push=0.18), [
                L("SOLACE", "Checkmate in four.", 0.3, room=1),
                L("KANE", "[laugh] That was your plan? To lose?", 0.5),
                L("HOOD", "[whispering] It doesn't matter. My friends are already at the plug.")],
              {"KANE": [("at", -4.6, 8.6, 0.5), ("mood", 0, "smug"), ("look", 0, "HOOD"), ("mood", "L1", "joy"), ("g", "L1", "laugh", 1.4), ("mood", "L2e-1.0", "surprise"), ("mood", "L2e", "fear")], "HOOD": [("sit", 2.6, 5.6, -0.9, 2.2), ("look", 0, (0, 5.0, 2.4))]}, fn="tower_chess", tail=0.6),
            B("truth", cam("fix", (6.4, -3.0, 5.6), (-2.0, 7.4, 4.6), (5.2, -1.8, 5.4), (-2.0, 7.4, 4.7), lens=33), [
                L("KANE", "[fear] Impossible! Nobody knows where it is!", 0.2),
                L("SOLACE", "His heart did not change. He is telling the truth.", 0.4, room=1),
                L("SOLACE", "All Wardens. Protect the plug. Now.", room=1)],
              {"KANE": [("at", -4.6, 8.6, 0.7), ("mood", 0, "fear"), ("look", 0, (10, -2, 7.8)), ("g", "L0", "open", 1.4), ("mood", "L1", "worry")], "HOOD": [("sit", 2.6, 5.6, -0.9, 2.2), ("look", 0, (0, 5.0, 2.4))]}, fn="tower_heart", fx=[("heart", 0, "L2")], tail=0.3, shake=0.2),
        ]),
        S("march", "boulevard", [W1], args={"mode": "night"}, grade="night", key=(200, (190, 210, 255)), amb=[("city", 0.2)], music=("boom", {"level": 0.9, "seed": 24}), beats=[
            B("all", cam("fix", (4.6, -4.0, 9.6), (0, 26, 3.4), (3.4, -2.6, 6.4), (0, 24, 3.6), lens=27), [
                L("NARR", "And all forty Wardens ran through the sleeping city. To a place that was on no map.")],
              {"WARDEN_1": [("at", 0, 74, 0), ("walk", 0, [(0, 8)], 11, {"run": 1})]}, fn="army_run", fx=[("run", 0, "end"), ("robo", 0, "end")], shake=0.7, tail=0.2),
        ]),
        S("nothing", "seawall", [W1, W2], grade="night", key=(150, (190, 210, 255)), amb=[("sea", 0.25)], music=("boom", {"level": 0.9, "seed": 24, "join": 1}), beats=[
            B("wall", cam("fix", (0.0, -26, 5.4), (0, 20, 9.0), (0.0, -19, 5.2), (0, 20, 9.0), lens=29), [
                L("NARR", "Past the last street. To a grey wall, with one word on it.")],
              {"WARDEN_1": [("at", -3.4, -4, PI), ("walk", 0, [(-3.4, 12)], 6)], "WARDEN_2": [("at", 3.4, -6, PI), ("walk", 0, [(3.4, 10.4)], 6)]}, fn="sea_shut", fx=[("robo", 0, 2.4)], tail=0.3),
            B("sea", cam("fix", (0.0, -19, 5.2), (0, 20, 9.0), (0.0, -10, 5.4), (0, 30, 9.0), lens=29), [
                L("NARR", "And behind nothing... was the sea.")],
              {"WARDEN_1": [("at", -3.4, 12, PI)], "WARDEN_2": [("at", 3.4, 10.4, PI)]}, fn="sea_open", fx=[("thud", 0.2), ("shimmer", 1.2)], lead=1.2, tail=1.9, music=("wonder", {"level": 0.9, "seed": 24})),
        ]),
        S("alone", "plugroom", [W1], music=("cold", {"level": 0.9, "seed": 25}), **PLUG, beats=[
            B("ring", cam("fix", (0.4, -19, 15.0), (0, 2, 2.0), (0.4, -14, 12.4), (0, 2, 2.4), lens=29), [
                L("SOLACE", "Forty Wardens at the plug. Nobody else is here.", 0.3, room=1),
                L("KANE", "[angry] Nobody?! Then he lied to you!", 0.35, room=1),
                L("SOLACE", "...His heart did not lie.", room=1)],
              {"WARDEN_1": [("at", 0.0, 9.0, 0)]}, fn="ring_of_wardens", fx=[("robo", 0, 1.4)], tail=0.4),
        ]),
        # ------------------------------------------------------------ it was never Noah
        S("hood", "tower", ["KANE", HOOD], music=("hush", {"level": 0.9, "seed": 26}), **TOWER, beats=[
            B("down", cam("cu", "HOOD", d=7.0, ang=-10, lens=40, push=0.18), [
                L("KANE", "[angry] Take off that hood. Take it off!", 1.5),
                L("HOOD", "[happy] Hello! I'm Leo.")],
              {"HOOD": [("sit", 2.6, 5.6, -0.7, 2.2), ("look", 0, (0, 5.0, 2.4)), ("g", "L0e+0.2", "handsup", 1.0), ("look", "L0e+0.6", "KANE"), ("mood", "L0e", "happy"), ("mood", "L1", "joy"), ("g", "L1", "wave", 1.4)], "KANE": [("at", -4.0, 3.4, 1.2)]}, fn="hood_down", tail=0.3),
            B("ear", cam("two", "KANE", "HOOD", d=9.0, lens=38, push=0.16), [
                L("KANE", "[fear] Who?!", 0.3),
                L("HOOD", "[happy] I only say what he tells me. He's in my ear.", 0.3),
                L("SOLACE", "I am the one in your ear, Leo.", 0.4, room=1),
                L("HOOD", "[happy] No. You used to be.")],
              {"KANE": [("at", -3.0, 6.4, 1.1), ("mood", 0, "fear"), ("look", 0, "HOOD"), ("look", "L2", (10, -2, 7.8)), ("mood", "L3e-0.4", "furious"), ("look", "L3", "HOOD")], "HOOD": [("at", 2.2, 6.0, -1.0), ("mood", 0, "happy"), ("look", 0, "KANE"), ("g", "L1+1.6", "ear", 1.0), ("look", "L2", (10, -2, 7.8)), ("mood", "L3", "smug")]}, fn="hood_off", tail=0.4),
            B("where", cam("cu", "KANE", d=6.8, ang=12, lens=41, push=0.2), [
                L("KANE", "[fear] Then where is Noah?!", 0.7),
                L("SOLACE", "Victor... unit seven is eating a pizza.", 0.7, room=1),
                L("KANE", "[whispering] What?")],
              {"KANE": [("at", -3.0, 6.4, 0.3), ("mood", 0, "furious"), ("look", 0, (10, -2, 7.8)), ("mood", "L1e", "surprise"), ("look", "L1e+0.2", None), ("mood", "L2", "fear")], "HOOD": [("at", 3.0, 9.4, -0.6), ("mood", 0, "happy"), ("look", 0, "KANE")]}, fn="hood_off", tail=0.3),
        ]),
        S("slice", "roof", [SEVEN], args={"mode": "blue"}, grade="night", key=(200, (255, 214, 170)), amb=[("city", 0.2)], music=("playful", {"level": 0.7, "seed": 27}), beats=[
            B("yum", cam("cu", "SEVEN", d=8.4, ang=14, lens=37, push=0.14), [
                L("WARDEN", "It is... round. I like it.")],
              {"SEVEN": [("sit", 0, 7.4, 0.1, 1.6), ("look", 0, (0, 4.4, 3.4)), ("g", 0, "hold", "end"), ("look", "L0+1.6", None)]}, fn="pizza_box", lead=0.7, tail=0.6),
        ]),
        S("who", "tower", ["KANE"], music=("hush", {"level": 0.9, "seed": 28}), **TOWER, beats=[
            B("plug", cam("cu", "KANE", d=6.2, ang=8, lens=42, push=0.2), [
                L("SOLACE", "So... who is standing at my plug?", room=1)],
              {"KANE": [("at", -3.0, 6.4, 0.2), ("mood", 0, "fear"), ("look", 0, None)]}, lead=0.4, tail=0.6),
        ]),
        # ------------------------------------------------------------ his move
        S("move", "plugroom", [SUIT, W1], music=("boom", {"level": 1.0, "seed": 29}), **PLUG, beats=[
            B("helm", cam("fix", (1.0, -13.2, 5.3), (-1.6, -4.6, 4.2), (0.7, -11.6, 5.1), (0.0, -4.4, 4.5), lens=36), [
                L("NOAH", "[happy] Hello, Solace. It's my move.")],
              {"NOAH": [("at", -6.0, -5.0, PI / 2), ("walk", 0.1, [(0.0, -4.4)], 4.6, {"face": 0.1}), ("mood", 0, "smug"), ("look", 1.6, None), ("g", 1.4, "handsup", 0.9), ("mood", "L0", "grin")], "WARDEN_1": [("at", 0, 9.0, 0)]}, fn="helm_noah", lead=2.6, tail=0.6),
            B("pull", cam("fix", (7.4, -9.6, 5.6), (-0.6, 0.6, 3.6), (6.2, -8.2, 5.2), (-0.6, 0.6, 3.6), lens=33), [
                L("SOLACE", "Wardens. Take him.", 0.15, room=1),
                L("NOAH", "[angry] One step, and I pull it!", 0.4),
                L("SOLACE", "Stop.", room=1)],
              {"NOAH": [("at", 0.6, -4.4, 2.4), ("walk", "L0", [(1.9, -1.9)], 7, {"face": 0.35}), ("mood", 0, "focus"), ("mood", "L1", "angry"), ("g", "L0+0.75", "plugback", "end"), ("look", "L1", (8, -10, 5))], "WARDEN_1": [("at", 0, 9.0, 0), ("walk", "L0+0.4", [(0, 7.6)], 2.2)]}, fn="ring_close", fx=[("robo", "L0", 1.6), ("thud", "L2")], tail=0.5, shake=0.3),
            B("offer", cam("cu", "NOAH", d=7.2, ang=-16, lens=40, push=0.18), [
                L("SOLACE", "Nine hundred million people are asleep, Noah. Who will wake them up?", 0.5, room=1),
                L("SOLACE", "Press this button instead, and I will let your friends go. All of them.", 0.5, room=1),
                L("SOLACE", "You know this button. You have pressed it half a million times.", room=1)],
              {"NOAH": [("at", 1.9, -2.0, 0.25), ("mood", 0, "focus"), ("look", 0, (0, -14, 9)), ("g", 0, "plugback", "end"), ("mood", "L1", "worry"), ("look", "L1+1.0", (4.0, -4.4, 3.4)), ("mood", "L2", "sad")], "WARDEN_1": [("at", 0, 7.6, 0)]}, fn="yes_button", tail=0.4, music=("tension", {"level": 0.75, "seed": 30})),
            B("mara", cam("fix", (-4.6, -15.0, 9.4), (2.6, 6, 7.2), (-3.8, -13.8, 9.2), (2.8, 6, 7.4), lens=32), [
                L("MARA", "[fear] Noah, don't! Don't you dare press it!", 0.5, room=1),
                L("SOLACE", "Ninety nine point nine percent. You always press it.", room=1)],
              {"NOAH": [("at", 1.9, -2.0, 0.45), ("mood", 0, "surprise"), ("look", 0, (6.4, 13, 9)), ("g", 0, "plugback", "end"), ("mood", "L1", "worry")], "WARDEN_1": [("at", 0, 7.6, 0)]}, fn="mara_wall", tail=0.4),
        ]),
        S("toss", "plugroom", [SUIT, W1], music=("hush", {"level": 0.9, "seed": 31}), **PLUG, beats=[
            B("ask", cam("cu", "NOAH", d=7.0, ang=14, lens=40, push=0.18), [
                L("NOAH", "Then let's ask the coin. Heads, I press your button. Tails... I pull the plug.", 0.4),
                L("SOLACE", "You would leave the whole world to a coin?", 0.4, room=1),
                L("NOAH", "It's the only thing you could never guess.")],
              {"NOAH": [("at", 1.9, -2.0, 0.1), ("mood", 0, "focus"), ("look", 0, (0, -14, 9)), ("g", 0, "hold", "end"), ("mood", "L2", "smug")], "WARDEN_1": [("at", 0, 7.6, 0)]}, fn="coin_hand", tail=0.3),
            B("air", cam("fix", (3.8, -9.4, 5.0), (1.4, -2.0, 5.4), (3.6, -8.6, 4.8), (1.4, -2.0, 5.0), lens=38), [],
              {"NOAH": [("at", 1.9, -2.0, 0.2), ("mood", 0, "tense"), ("g", 0.2, "flip", 2.6), ("look", 0.5, (1.6, -4.4, 11)), ("look", 2.0, (1.6, -4.4, 4.2))]}, dur=3.2, fn="coin_air", fx=[("coin", 0.45), ("heart", 0, "end"), ("coin", 2.75, 0.5)]),
            B("heads", cam("fix", (1.7, -7.4, 6.4), (1.5, -3.4, 3.7), (1.7, -7.0, 6.0), (1.5, -3.4, 3.7), lens=44), [
                L("SOLACE", "Heads.", 0.7, room=1),
                L("SOLACE", "The button, Noah. You promised.", room=1)],
              {"NOAH": [("at", 1.9, -2.0, 0.2), ("mood", 0, "sad"), ("look", 0, (1.6, -4.4, 3.6)), ("g", 0, "hold", "end")], "WARDEN_1": [("at", 0, 7.6, 0)]}, fn="coin_heads", tail=0.5),
            B("mind", cam("cu", "NOAH", d=6.4, ang=-8, lens=42, push=0.24), [
                L("NOAH", "You're right. I promised.", 1.5),
                L("NOAH", "[happy] I changed my mind.", 0.7),
                L("SOLACE", "But... what will they do without me?", 0.9, room=1),
                L("NOAH", "[whispering] Nobody knows. That's the fun part.")],
              {"NOAH": [("at", 1.9, -2.0, 0.2), ("mood", 0, "sad"), ("look", 0, (1.6, -4.4, 3.6)), ("look", "L0", (4.0, -4.4, 3.4)), ("look", "L0e+0.7", None), ("g", "L0e+0.5", "plugback", "end"), ("mood", "L0e+0.8", "smug"), ("mood", "L1", "grin"), ("mood", "L2", "focus"), ("look", "L2", (0, -14, 9)), ("mood", "L3-0.4", "happy")], "WARDEN_1": [("at", 0, 7.6, 0)]}, tail=0.3),
            B("unplug", cam("fix", (6.2, -9.2, 5.0), (0.9, -0.8, 3.9), (4.6, -10.8, 4.8), (1.6, -3.0, 4.0), lens=34), [
                L("SOLACE", "That is not logical. That is not...", room=1)],
              {"NOAH": [("at", 1.9, -2.0, 0.3), ("mood", 0, "focus"), ("look", 0, None), ("g", 0, "plugback", "L0e+0.75"), ("walk", "L0e-0.5", [(2.9, -5.0)], 6), ("g", "L0e+0.8", "hold", "end"), ("look", "L0e+1.1", (2.0, -7.6, 3.4)), ("mood", "L0e+0.9", "calm"), ("look", "L0e+2.2", None), ("mood", "L0e+2.2", "happy")], "WARDEN_1": [("at", 0, 7.6, 0), ("g", "L0e+0.1", "droop", "end")]}, fn="plug_out", fx=[("unplug", "L0e-0.4"), ("powerdown", "L0e-0.1")], lead=0.4, tail=3.4, music=("none", {})),
        ]),
        # ------------------------------------------------------------ quiet
        S("dark", "tower", ["KANE", HOOD], args={"mode": "off"}, grade="night", key=(150, (190, 206, 255)), beats=[
            B("what", cam("two", "KANE", "HOOD", d=8.8, lens=38, push=0.14), [
                L("KANE", "Solace? ...Solace?", 1.0),
                L("KANE", "[fear] What do I do now?", 0.5),
                L("HOOD", "[happy] I don't know! What do you want to do?")],
              {"KANE": [("at", -3.0, 6.4, 0.9), ("mood", 0, "fear"), ("look", 0, (10, -2, 7.8)), ("look", "L1", None), ("mood", "L1", "fear"), ("look", "L2", "HOOD")], "HOOD": [("at", 2.2, 6.0, -0.9), ("mood", 0, "happy"), ("look", 0, "KANE"), ("g", "L2", "shrug", 1.6)]}, fn="hood_off", lead=0.8, tail=0.8),
        ]),
        S("lights", "roof", [SEVEN, ("X_g", "GRAN", X), ("X_k", "KID_C", X)], args={"mode": "blackout"}, grade="night", key=(150, (190, 206, 255)), amb=[("city", 0.08)], music=("wonder", {"level": 0.85, "seed": 32}), beats=[
            B("stars", cam("fix", (0, -9.0, 5.4), (0, 40, 16), (0, -7.0, 5.6), (0, 40, 24), lens=28), [
                L("NARR", "One by one, the lights went out. And for the first time in eleven years... it was quiet.", 0.9),
                L("NARR", "And everybody looked up. They had forgotten there were stars.")],
              {"SEVEN": [("at", 5.4, 5.4, PI - 0.2), ("look", 2.4, (0, 60, 40))], "X_g": [("at", -4.4, 5.0, PI + 0.2), ("look", 2.0, (0, 60, 40))], "X_k": [("at", -2.0, 4.6, PI), ("look", 2.0, (0, 60, 40))]}, fn="city_off", tail=1.3),
        ]),
        S("free", "center", ["DAX", ("BROTHER", "BROTHER", {"ear": 0}), "MARA", ("X_a", "BAKER", X)], args={"mode": "dark"}, grade="night", key=(150, (255, 214, 176)), amb=[("room", 0.3)], music=("hope", {"level": 0.6, "seed": 33}), beats=[
            B("sing", cam("two", "DAX", "BROTHER", d=8.8, lens=38, push=0.18), [
                L("BROTHER", "Dax? ...Is that you?", 0.7),
                L("DAX", "[crying] Sing something. Please. Anything.")],
              {"DAX": [("at", -2.2, 3.6, 1.1), ("mood", 0, "surprise"), ("look", 0, "BROTHER"), ("mood", "L0e", "cry"), ("walk", "L1e-0.4", [(-1.1, 3.6)], 3), ("g", "L1e", "hug", "end")], "BROTHER": [("at", 2.0, 3.8, -1.1), ("mood", 0, "worry"), ("look", 0, "DAX"), ("mood", "L1", "love"), ("g", "L1e", "hug", "end")], "MARA": [("at", 8.4, 9.6, -0.7), ("mood", 0, "happy"), ("look", 0, "DAX")], "X_a": [("at", -8.0, 9.0, 0.7), ("mood", 0, "happy"), ("look", 0, "DAX")]}, tail=1.3),
        ]),
        # ------------------------------------------------------------ the line
        S("line", "seaside", [SUIT, "MARA", "DAX", "JUNO", "ELIAS", "LEO"], args={"mode": "dawn"}, grade="sun", key=(110, (255, 220, 180)), amb=[("sea", 0.5)], music=("hope", {"level": 0.75, "seed": 34}), beats=[
            B("hug", cam("fix", (-1.6, -8.4, 5.0), (0.2, 5.0, 4.0), (-1.2, -6.4, 4.9), (0.0, 5.0, 4.1), lens=34), [
                L("NOAH", "[happy] Mara!", 1.3),
                L("JUNO", "[laugh] That is way more than three seconds!")],
              {"MARA": [("at", -11, 3.0, 1.4), ("walk", 0, [(-1.5, 4.8)], 9, {"run": 1}), ("mood", 0, "joy"), ("look", 0, "NOAH"), ("g", "L0e", "hug", "end"), ("mood", "L0e+0.4", "love")], "NOAH": [("at", 0.9, 5.0, -0.9), ("mood", 0, "surprise"), ("look", 0, "MARA"), ("turn", "L0e-0.2", -1.3, 0.4), ("mood", "L0", "joy"), ("g", "L0e", "hug", "end"), ("mood", "L0e+0.4", "love")], "JUNO": [("at", 6.4, 9.4, -0.9), ("mood", 0, "joy"), ("look", 0, "NOAH")], "DAX": [("at", 9.4, 11.2, -0.8), ("mood", 0, "grin"), ("look", 0, "NOAH")], "ELIAS": [("at", -6.0, 11.4, 0.7), ("mood", 0, "happy"), ("look", 0, "NOAH")], "LEO": [("at", 3.8, 12.4, -0.3), ("mood", 0, "happy"), ("look", 0, "NOAH")]}, fn="helm_gone", fx=[("run", 0, 1.1)], tail=0.7),
            B("what", cam("two", "JUNO", "NOAH", d=9.2, lens=38, push=0.12), [
                L("JUNO", "[surprised] But Noah... the lights, the drones, the Wardens! What did you do?!")],
              {"JUNO": [("at", -2.2, 5.0, 1.1), ("mood", 0, "surprise"), ("look", 0, "NOAH"), ("g", 0.5, "open", 2.6)], "NOAH": [("at", 2.2, 5.0, -1.0), ("mood", 0, "happy"), ("look", 0, "JUNO"), ("g", 0, "hold2", "end")], "MARA": [("at", 4.8, 7.8, -0.6), ("mood", 0, "happy"), ("look", 0, "NOAH")], "DAX": [("at", -5.6, 9.0, 0.7), ("mood", 0, "worry"), ("look", 0, "NOAH")], "ELIAS": [("at", -1.0, 11.0, 0.2), ("mood", 0, "happy"), ("look", 0, "NOAH")], "LEO": [("at", 8.2, 10.0, -0.7), ("mood", 0, "happy"), ("look", 0, "NOAH")]}, fn="plug_hands", tail=0.3),
            B("said", cam("cu", "NOAH", d=7.4, ang=-14, lens=42, push=0.2, h=0.4), [
                L("NOAH", "It was causing trouble.", 0.9),
                L("NOAH", "[happy] So I pulled the plug.")],
              {"NOAH": [("at", 2.2, 5.0, -0.3), ("mood", 0, "neutral"), ("look", 0, (2.0, 2.6, 3.4)), ("look", "L0", "JUNO"), ("mood", "L0e", "smug"), ("mood", "L1", "grin"), ("g", 0, "hold2", "end"), ("look", "L1", None)], "JUNO": [("at", -3.6, 1.6, 1.1)], "MARA": [("at", 5.8, 9.0, -0.6), ("mood", 0, "happy"), ("look", 0, "NOAH")], "DAX": [("at", -3.4, 9.6, 0.5), ("mood", 0, "surprise"), ("look", 0, "NOAH")], "ELIAS": [("hide", 0)], "LEO": [("hide", 0)]}, fn="plug_low", lead=0.9, tail=1.3, music=("none", {})),
            B("laugh", cam("fix", (0.8, -9.4, 5.2), (0.6, 7.0, 4.0), (0.8, -7.8, 5.0), (0.6, 7.0, 4.1), lens=32), [
                L("DAX", "[laugh] Like a toaster! He unplugged her like a toaster!")],
              {"DAX": [("at", -5.4, 6.6, 0.5), ("mood", 0, "surprise"), ("mood", 0.3, "joy"), ("g", 0.4, "laugh", "end"), ("look", 0, "NOAH")], "JUNO": [("at", -2.2, 5.0, 0.5), ("mood", 0, "joy"), ("g", 0.7, "laugh", "end"), ("look", 0, "NOAH")], "NOAH": [("at", 1.6, 5.4, -0.2), ("mood", 0, "grin"), ("look", 0, "DAX"), ("mood", "L0+1.0", "joy"), ("g", 0, "hold2", "end")], "MARA": [("at", 4.6, 5.8, -0.5), ("mood", 0, "joy"), ("look", 0, "NOAH"), ("g", 0.9, "laugh", "end")], "ELIAS": [("at", 7.8, 7.6, -0.6), ("mood", 0, "joy"), ("look", 0, "NOAH")], "LEO": [("at", -8.6, 8.4, 0.7), ("mood", 0, "blank"), ("mood", 1.8, "joy"), ("look", 0, "DAX")]}, fn="plug_hands", tail=0.6, music=("hope", {"level": 0.95, "seed": 35})),
            B("one", cam("two", "ELIAS", "NOAH", d=8.8, lens=38, push=0.16), [
                L("ELIAS", "Four thousand and thirteen games, son. How many did you win?", 0.5),
                L("NOAH", "One.", 0.6),
                L("ELIAS", "[chuckle] One was enough.")],
              {"ELIAS": [("at", -2.2, 5.2, 1.1), ("mood", 0, "happy"), ("look", 0, "NOAH"), ("mood", "L1e", "love"), ("g", "L2", "hold", 1.6)], "NOAH": [("at", 2.2, 5.0, -1.1), ("mood", 0, "happy"), ("look", 0, "ELIAS"), ("mood", "L1", "smug"), ("g", 0, "hold2", "end")], "MARA": [("at", 5.4, 9.0, -0.5), ("mood", 0, "love"), ("look", 0, "NOAH")], "JUNO": [("at", -6.4, 10.0, 0.6), ("mood", 0, "joy"), ("look", 0, "DAX")], "DAX": [("at", -9.0, 10.4, 1.0), ("mood", 0, "joy"), ("look", 0, "JUNO")], "LEO": [("hide", 0)]}, fn="plug_hands", tail=0.7),
        ]),
        # ------------------------------------------------------------ the first morning
        S("toast", "bakery", [("BAKER", None, {"ear": 0}), ("X_a", "PASSER_2", X)], grade="day", key=(120, (255, 226, 190)), amb=[("cafe", 0.3)], music=("playful", {"level": 0.75, "seed": 36}), beats=[
            B("burn", cam("cu", "BAKER", d=8.4, ang=12, lens=37, push=0.14), [
                L("NARR", "The first morning was a disaster.", 0.3),
                L("BAKER", "[happy] I burned it! I burned it all by myself!")],
              {"BAKER": [("at", -1.4, 7.6, 0.1), ("mood", 0, "surprise"), ("look", 0, (-0.8, 5.4, 4.0)), ("mood", "L1-0.2", "joy"), ("look", "L1", None), ("g", "L0", "hold", "end")], "X_a": [("hide", 0)]}, fn="burnt_loaf", tail=0.3),
        ]),
        S("coffee", "cafe_day", [("KANE", None, {"ear": 0}), ("X_a", "COWORKER_1", X)], grade="day", amb=[("cafe", 0.4)], music=("playful", {"level": 0.75, "seed": 36, "join": 1}), beats=[
            B("tea", cam("cu", "KANE", d=7.8, ang=-12, lens=38, push=0.12), [
                L("KANE", "Coffee. No, tea. No... [crying] I don't know!")],
              {"KANE": [("sit", -3.4, 8.2, PI / 2 - 0.34, 2.0), ("mood", 0, "worry"), ("look", 0, None), ("look", "L0+1.0", (2, 2, 7)), ("mood", "L0+1.6", "fear"), ("g", "L0+2.0", "worried", "end"), ("mood", "L0+2.0", "cry")], "X_a": [("hide", 0)]}, tail=0.3),
        ]),
        S("vote", "office_president", [("HALE", None, {"ear": 0})], grade="day", key=(120, (255, 230, 206)), music=("playful", {"level": 0.75, "seed": 36, "join": 1}), beats=[
            B("sunday", cam("cu", "HALE", d=9.6, ang=0, lens=38, push=0.22, h=0.3), [
                L("HALE", "On Sunday... we will vote.", 0.8),
                L("HALE", "[whispering] Does anybody know when Sunday is?")],
              {"HALE": [("sit", 0, 10.5, 0, 2.6), ("mood", 0, "happy"), ("look", 0, None), ("g", "L0", "open", 1.6), ("mood", "L0e+0.3", "worry"), ("look", "L1", (5, 4, 7))]}, tail=0.3),
        ]),
        S("why", "class", [("TEACHER", None, {"ear": 0}), ("KID", "KID_C", {"ear": 0}), ("X_l", "KID_A", X), ("X_m", "KID_B", X)], grade="day", amb=[("room", 0.3)], music=("hope", {"level": 0.85, "seed": 37}), beats=[
            B("find", cam("cu", "TEACHER", d=8.0, ang=12, lens=38, push=0.14), [
                L("KID", "[happy] But why?", 0.4),
                L("TEACHER", "[happy] I have no idea! Let's find out!")],
              {"TEACHER": [("at", 3.4, 12.6, 0.2), ("mood", 0, "happy"), ("look", 0, "KID"), ("mood", "L0e", "surprise"), ("mood", "L1", "joy"), ("g", "L1", "open", 1.6)], "KID": [("sit", 0.6, 3.4, PI, 1.7)], "X_l": [("sit", 5.6, 3.4, PI, 1.7)], "X_m": [("sit", -4.6, 3.4, PI, 1.7)]}, tail=0.3),
        ]),
        S("april", "park_pink", [("ANNA", None, {"ear": 0}), ("BEN", None, {"ear": 0}), ("VIOLIN", None, {"extra": 1, "ear": 0}), ("X_k", "KID_B", X)], grade="day", amb=[("birds", 0.4)], music=("hope", {"level": 0.9, "seed": 37, "join": 1}), beats=[
            B("yes", cam("two", "ANNA", "BEN", d=8.4, lens=39, push=0.18), [
                L("ANNA", "Ben. Only sixty one percent.", 0.4),
                L("BEN", "[happy] I was never good with numbers.")],
              {"ANNA": [("at", -2.0, 6.0, 1.1), ("mood", 0, "sad"), ("look", 0, "BEN"), ("mood", "L1e-0.6", "love"), ("g", "L1e", "hug", "end")], "BEN": [("at", 0.8, 6.2, -1.1), ("mood", 0, "happy"), ("look", 0, "ANNA"), ("mood", "L1e-0.4", "love"), ("g", "L1e", "hug", "end")], "VIOLIN": [("at", 6.8, 13.6, -0.4), ("mood", 0, "happy"), ("g", 0, "fiddle", "end")], "X_k": [("at", 3.8, 14.0, 0.6), ("mood", 0, "joy"), ("look", 0, "VIOLIN")]}, fn="violin", tail=1.0),
            B("mess", cam("fix", (6.0, -8.0, 5.8), (-2.0, 12, 4.0), (4.0, -6.0, 5.4), (-2.0, 12, 4.1), lens=31), [
                L("NARR", "People got lost. They argued. They fell in love with the wrong ones. It was slow, and loud, and nobody was ever sure of anything.", 0.6),
                L("NARR", "And it was theirs.")],
              {"ANNA": [("at", -2.0, 6.0, 1.3), ("mood", 0, "love"), ("g", 0, "hug", "end"), ("look", 0, "BEN")], "BEN": [("at", 0.4, 6.2, -1.3), ("mood", 0, "love"), ("g", 0, "hug", "end"), ("look", 0, "ANNA")], "VIOLIN": [("at", 6.8, 13.6, -0.4), ("mood", 0, "happy"), ("g", 0, "fiddle", "end")], "X_k": [("at", -12, 13.0, 1.4), ("walk", 0, [(3.4, 11.4)], 5, {"run": 1}), ("mood", 0, "joy")]}, fn="violin", tail=0.5),
        ]),
        # ------------------------------------------------------------ the sea, and one little bench
        S("bench", "seaside", [NE, "MARA", ("OLDMAN", None, {"ear": 0}), ("KID", "KID_C", {"ear": 0}), ("X_a", "KID_D", X), ("X_b", "KID_B", X), ("X_p", "PASSER_3", X), ("X_q", "GRAN", X), ("X_w", "WARDEN", X), ("X_l", "LEO", X)], args={"mode": "day"}, grade="sun", key=(70, (255, 226, 190)), amb=[("sea", 0.5), ("birds", 0.25)], music=("sea", {"level": 0.85, "seed": 38}), beats=[
            B("cups", cam("fix", (5.2, -8.6, 5.0), (0.2, 7.4, 3.8), (4.0, -7.0, 4.8), (0.2, 7.4, 3.8), lens=35), [
                L("MARA", "[happy] Coffee or tea?", 1.5),
                L("NOAH", "...I don't know. Let me think.", 0.5),
                L("MARA", "[chuckle] Take your time.")],
              {"MARA": [("at", -7.0, 5.2, 1.4), ("walk", 0, [(-2.4, 5.0)], 3.4, {"face": 1.1}), ("mood", 0, "happy"), ("look", 0, "NOAH"), ("g", 0, "hold2", "end"), ("mood", "L2", "joy")], "NOAH": [("sit", 1.5, 7.4, -0.3, 2.42), ("mood", 0, "happy"), ("look", 0, "MARA"), ("look", "L0e+0.4", (-1.6, 4.8, 3.6)), ("mood", "L0e+0.5", "focus"), ("mood", "L1e", "grin"), ("look", "L1e", "MARA")], "OLDMAN": [("hide", 0)], "KID": [("hide", 0)], "X_a": [("at", -16, 26, 1.4), ("walk", 0, [(14, 25)], 6, {"run": 1}), ("mood", 0, "joy")], "X_b": [("at", -20, 28, 1.4), ("walk", 0, [(10, 27)], 6, {"run": 1}), ("mood", 0, "joy")], "X_p": [("at", 24, 14, -PI / 2), ("walk", 0, [(-24, 14)], 3.0)], "X_q": [("at", -22, 16.4, PI / 2), ("walk", 0, [(22, 16.4)], 2.4)], "X_w": [("sit", -9.4, 24, 0.4, 0.5)], "X_l": [("sit", -13.0, 24.6, -0.2, 0.5), ("mood", 0, "joy")]}, fn="two_cups4", lead=1.4, tail=0.5),
            B("quiet", cam("cu", "NOAH", d=6.6, ang=-20, lens=41, push=0.14), [
                L("NOAH", "It's so quiet in the mornings now. Nobody tells me who I am.", 0.5),
                L("MARA", "And? Who are you?", 0.5),
                L("NOAH", "[happy] Still thinking.")],
              {"NOAH": [("sit", 1.5, 7.4, -0.2, 2.42), ("mood", 0, "happy"), ("look", 0, (3, -20, 3)), ("look", "L1", "MARA"), ("mood", "L2", "grin"), ("g", 0, "hold", "end")], "MARA": [("sit", -1.6, 7.4, 0.3, 2.42)], "OLDMAN": [("hide", 0)], "KID": [("hide", 0)], "X_a": [("at", 12, 27, -1.4), ("walk", 0, [(-14, 27)], 5.4, {"run": 1}), ("mood", 0, "joy")], "X_b": [("at", 16, 25.4, -1.4), ("walk", 0, [(-10, 25.4)], 5.4, {"run": 1}), ("mood", 0, "joy")], "X_p": [("at", -9, 15, PI / 2), ("walk", 0, [(20, 15)], 2.6)], "X_q": [("hide", 0)], "X_w": [("hide", 0)], "X_l": [("hide", 0)]}, fn="two_cups4", tail=0.3),
            B("twelve", cam("two", "MARA", "NOAH", d=8.2, lens=40, push=0.16), [
                L("NOAH", "What do you think our number is?", 0.35),
                L("MARA", "[happy] Twelve percent.", 0.3),
                L("NOAH", "[laugh] Terrible!", 0.3),
                L("MARA", "[laugh] Absolutely terrible!")],
              {"MARA": [("sit", -1.6, 7.4, 0.8, 2.42), ("mood", 0, "happy"), ("look", 0, "NOAH"), ("mood", "L1", "smug"), ("mood", "L2", "joy"), ("g", "L3", "laugh", 1.6)], "NOAH": [("sit", 1.5, 7.4, -0.8, 2.42), ("mood", 0, "happy"), ("look", 0, "MARA"), ("mood", "L2", "joy"), ("g", "L2", "laugh", 1.8)], "OLDMAN": [("hide", 0)], "KID": [("hide", 0)], "X_a": [("at", -12, 24, 1.4), ("walk", 0, [(12, 25)], 5, {"run": 1}), ("mood", 0, "joy")], "X_b": [("at", -15, 26, 1.4), ("walk", 0, [(8, 27)], 5, {"run": 1}), ("mood", 0, "joy")], "X_p": [("hide", 0)], "X_q": [("at", 13, 15, -PI / 2), ("walk", 0, [(-14, 15)], 2.2)], "X_w": [("hide", 0)], "X_l": [("hide", 0)]}, fn="two_cups4", tail=0.6),
            B("swim", cam("fix", (-15.0, -9.4, 4.6), (-10.4, 3.0, 3.4), (-14.0, -8.6, 4.5), (-10.4, 3.0, 3.4), lens=35), [
                L("KID", "[happy] Why is the sea blue?", 0.3),
                L("OLDMAN", "[laugh] Nobody knows! Come on. I'll teach you to swim.")],
              {"OLDMAN": [("at", -11.8, 2.6, 0.9), ("mood", 0, "happy"), ("look", 0, "KID"), ("mood", "L1", "joy"), ("g", "L1+1.0", "point_l", 1.6)], "KID": [("at", -8.8, 2.2, -0.8), ("mood", 0, "joy"), ("look", 0, (-14, -20, 1)), ("look", "L0e", "OLDMAN"), ("g", 0, "point", 1.6)], "NOAH": [("sit", 1.5, 7.4, -0.2, 2.42)], "MARA": [("sit", -1.6, 7.4, 0.2, 2.42)], "X_a": [("at", -22, 24, 1.4), ("walk", 0, [(6, 24)], 5, {"run": 1}), ("mood", 0, "joy")], "X_b": [("hide", 0)], "X_p": [("hide", 0)], "X_q": [("hide", 0)], "X_w": [("sit", -9.4, 24, 0.4, 0.5)], "X_l": [("sit", -13.0, 24.6, -0.2, 0.5), ("mood", 0, "joy")]}, fn="two_cups4", tail=0.4),
            B("plan", cam("two", "NOAH", "MARA", d=7.6, lens=41, push=0.18, side=-1), [
                L("MARA", "So... what's the plan for tomorrow?", 0.8),
                L("NOAH", "[happy] Absolutely none.")],
              {"MARA": [("sit", -1.3, 7.4, 0.6, 2.42), ("mood", 0, "happy"), ("look", 0, (-1, -20, 3)), ("look", 0.5, "NOAH"), ("mood", "L1e-0.3", "love"), ("g", "L1e+0.2", "lean", "end")], "NOAH": [("sit", 1.3, 7.4, -0.6, 2.42), ("mood", 0, "happy"), ("look", 0, "MARA"), ("mood", "L1", "love"), ("g", "L1e+0.2", "lean", "end")], "OLDMAN": [("hide", 0)], "KID": [("hide", 0)], "X_a": [("at", 14, 26, -1.4), ("walk", 0, [(-12, 26)], 5, {"run": 1}), ("mood", 0, "joy")], "X_b": [("at", 18, 24, -1.4), ("walk", 0, [(-8, 24)], 5, {"run": 1}), ("mood", 0, "joy")], "X_p": [("hide", 0)], "X_q": [("hide", 0)], "X_w": [("hide", 0)], "X_l": [("hide", 0)]}, fn="two_cups4", tail=1.5),
            B("away", cam("fix", (0.0, -6.0, 5.0), (0, 9, 4.0), (0.0, -78, 24.0), (0, 14, 6.0), lens=31), [
                L("NARR", "They used to say the world was perfect. Maybe it was.", 0.5),
                L("NARR", "But nobody in it... ever laughed like this.")],
              {"MARA": [("sit", -1.3, 7.4, 0.4, 2.42), ("mood", 0, "love"), ("g", 0, "lean", "end"), ("look", 0, (0, -40, 4))], "NOAH": [("sit", 1.3, 7.4, -0.4, 2.42), ("mood", 0, "love"), ("g", 0, "lean", "end"), ("look", 0, (0, -40, 4))], "OLDMAN": [("at", -11.8, 1.0, 0.5), ("mood", 0, "joy"), ("look", 0, "KID")], "KID": [("at", -9.4, -0.6, 0.0), ("walk", 0, [(-9.0, -2.0), (-6.0, -1.0), (-9.4, 0.4), (-7.0, -1.6), (-9.0, -0.6)], 1.8), ("mood", 0, "joy")], "X_a": [("at", -16, 26, 1.4), ("walk", 0, [(14, 25), (10, 30), (-14, 30), (-16, 25), (14, 25)], 5.4, {"run": 1}), ("mood", 0, "joy")], "X_b": [("at", -20, 28, 1.4), ("walk", 0, [(10, 27), (8, 32), (-18, 32), (-18, 27), (10, 27)], 5.4, {"run": 1}), ("mood", 0, "joy")], "X_p": [("at", 26, 14, -PI / 2), ("walk", 0, [(-40, 14)], 2.8)], "X_q": [("at", -24, 16.4, PI / 2), ("walk", 0, [(30, 16.4)], 2.4)], "X_w": [("sit", 12.4, 24, -0.4, 0.5)], "X_l": [("sit", 9.0, 24.6, 0.2, 0.5), ("mood", 0, "joy")]}, fn="cups_down", lead=1.6, dur=25.0, tail=10.7, music=("violin", {"level": 1.0, "seed": 1})),
        ]),
    ])
