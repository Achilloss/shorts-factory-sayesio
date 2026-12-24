"""Unplugged, episode 3: How to Fool a Machine."""
from dsl import B, L, S, cam

PI = 3.14159
W1, W2, W3 = (("WARDEN_%d" % i, "WARDEN", {"visor": "blue"}) for i in (1, 2, 3))
X = {"extra": 1}
NE = ("NOAH", None, {"ear": 0})
CAP = ("NOAH", None, {"ear": 1})
SUIT = ("NOAH", "NOAH_WARDEN", {"helm": 1, "ear": 0})
BASE = dict(grade="lamp", key=(140, (255, 206, 150)), amb=[("room", 0.4)])
CREW = [NE, "MARA", "ELIAS", "DAX", "JUNO"]
METRO = dict(grade="lamp", key=(150, (255, 214, 170)), amb=[("room", 0.45)])
COLD = dict(grade="cold", amb=[("city", 0.25)])

EP = dict(
    n=3, title="How to Fool a Machine", next="The Man Who Pulled the Plug", title_after="door",
    scenes=[
        # ------------------------------------------------------------ every smart way out
        S("door", "base", CREW, music=("tension", {"level": 0.9, "seed": 2}), **BASE, beats=[
            B("found", cam("fix", (2.4, -4.6, 5.6), (11.2, 13, 5.2), (3.6, -2.0, 5.4), (11.0, 13, 5.2), lens=31), [
                L("SOLACE", "Fifth Street. Blue door. Nineteen steps down.", 0.25, room=1),
                L("JUNO", "[fear] She found us! She found us!")],
              {"JUNO": [("at", 7.4, 9.4, 2.5), ("mood", 0, "fear"), ("look", 0, (12, 14, 6)), ("g", 0, "back", "L1"), ("turn", "L1-0.2", 0.2, 0.4), ("look", "L1", None), ("g", "L1", "open", 2)], "NOAH": [("at", 4.4, 6.0, 2.4), ("mood", 0, "fear"), ("look", 0, (12, 14, 6))],
               "MARA": [("at", 14.6, 5.4, 2.9), ("mood", 0, "fear"), ("look", 0, (12, 14, 6))], "ELIAS": [("hide", 0)], "DAX": [("hide", 0)]}, fn="screens_ring", fx=[("static", 0, 0.5)]),
            B("back", cam("cu", "DAX", d=8.0, ang=18, lens=37, push=0.12), [
                L("DAX", "[angry] The back exit! Move!", 0.2),
                L("SOLACE", "Forty Wardens, Dax.", 0.2, room=1),
                L("DAX", "...The roof!", 0.15),
                L("SOLACE", "Drones.", 0.2, room=1)],
              {"DAX": [("at", 2.6, 5.4, -0.2), ("mood", 0, "angry"), ("look", 0, "JUNO"), ("g", "L0", "point", 1.2), ("look", "L1", (8, 6, 9)), ("mood", "L1", "worry"), ("look", "L2", (0, 2, 12)), ("mood", "L3", "fear")], "JUNO": [("at", 8.4, 9.4, 0.2)], "NOAH": [("at", -2.6, 8.8, 0.4)], "MARA": [("at", 6.8, 13.6, 0.2)], "ELIAS": [("at", -6.4, 11.4, 0.6)]}, fn="screens_ring"),
            B("tunnel", cam("two", "JUNO", "ELIAS", d=9.6, lens=36, push=0.1), [
                L("ELIAS", "The old tunnel...", 0.15),
                L("SOLACE", "I flooded it four minutes ago.", 0.3, room=1),
                L("JUNO", "[crying] She's thought of everything!")],
              {"ELIAS": [("at", 3.4, 7.4, -1.1), ("mood", 0, "worry"), ("look", 0, "JUNO"), ("look", "L1", (6, 0, 9)), ("mood", "L1", "sad")], "JUNO": [("at", -1.2, 7.2, 1.1), ("mood", 0, "fear"), ("look", 0, "ELIAS"), ("mood", "L2", "cry"), ("g", "L2", "facepalm", 1.6)], "NOAH": [("at", -6.4, 11.6, 0.6), ("mood", 0, "focus")], "DAX": [("at", 8, 11, -0.4)], "MARA": [("at", 1.0, 13.4, 0)]}, fn="screens_ring"),
            B("smart", cam("cu", "NOAH", d=7.2, ang=-16, lens=40, push=0.2), [
                L("NARR", "Every smart way out... she had already thought of.", 0.5),
                L("NOAH", "What about the front door?", 0.45),
                L("SOLACE", "That would be stupid, Noah.", 0.6, room=1),
                L("NOAH", "[happy] I know.")],
              {"NOAH": [("at", -3.4, 7.6, 0.1), ("mood", 0, "worry"), ("look", 0, (-4, 1, 2.4)), ("look", "L0e", None), ("mood", "L1-0.1", "focus"), ("mood", "L3-0.4", "smug")], "MARA": [("at", 1.6, 10.6, -0.5), ("mood", 0, "worry"), ("look", 0, "NOAH")], "DAX": [("at", 5.4, 13, -0.4)], "JUNO": [("at", -8.4, 12.4, 0.6), ("mood", 0, "fear"), ("look", 0, "NOAH")], "ELIAS": [("hide", 0)]}, fn="screens_ring", tail=0.8, music=("hush", {"level": 0.6, "seed": 3})),
        ]),
        # ------------------------------------------------------------ the front door
        S("front", "alley", CREW + [W1], grade="night", key=(520, (200, 214, 255)), amb=[("rain", 0.45)], music=("chase", {"level": 0.75, "seed": 4}), beats=[
            B("open", cam("fix", (4.9, 5.0, 5.6), (-0.6, 15.2, 4.2), (4.4, 6.4, 5.4), (-0.6, 15.2, 4.2), lens=33), [
                L("WARDEN", "Citizens. You are not supposed to come out here.", 0.25),
                L("NOAH", "Oh! Sorry. Then we'll wait for the others!")],
              {"NOAH": [("at", 0, 21, 0), ("walk", 0.2, [(0.0, 14.0)], 6), ("mood", 0, "focus"), ("look", 0, "WARDEN_1"), ("mood", "L1", "happy"), ("g", "L1", "open", 1.6)], "WARDEN_1": [("at", -3.2, 9.4, PI - 0.5), ("g", "L0", "hold", 1.4)],
               "MARA": [("at", 0.4, 24, 0), ("walk", 0.6, [(1.8, 16.0)], 6, {"face": -0.3}), ("mood", 0, "worry")], "DAX": [("at", 0, 27, 0), ("walk", 0.9, [(-1.6, 16.8)], 6, {"face": 0.1}), ("mood", 0, "angry")], "JUNO": [("hide", 0)], "ELIAS": [("hide", 0)]}, fn="door_stay"),
            B("thanks", cam("fix", (-5.4, 4.4, 5.0), (0.6, 13.0, 4.2), (-4.8, 5.2, 5.0), (0.6, 13.0, 4.2), lens=34), [
                L("WARDEN", "Thank you for your cooperation.", 0.7),
                L("DAX", "[whispering] I can't believe that worked.")],
              {"WARDEN_1": [("at", 0.6, 8.6, PI - 0.3), ("g", "L0", "nod", 1), ("turn", "L0e", -0.1, 0.6)], "NOAH": [("at", 2.6, 13.0, -0.6), ("mood", 0, "happy"), ("look", 0, "WARDEN_1")], "DAX": [("at", -1.6, 14.4, 0.3), ("mood", 0, "surprise"), ("look", 0, "WARDEN_1"), ("look", "L1", None)], "MARA": [("at", 5.0, 15.0, -0.7), ("mood", 0, "grin"), ("look", 0, "WARDEN_1")], "JUNO": [("hide", 0)], "ELIAS": [("hide", 0)]}, fn="door_stay", tail=0.3),
        ]),
        S("coin", "street_night", CREW, grade="night", key=(260, (190, 210, 255)), args={"ears": 0}, amb=[("rain", 0.5)], music=("chase", {"level": 0.85, "seed": 4, "join": 1}), beats=[
            B("run", cam("fol", "NOAH", (2.0, -14, 3.4), (-0.9, 0, 3.4), (0.2, -11, 3.0), lens=30), [
                L("JUNO", "[fear] Left or right? Noah, left or right?!", 0.15)],
              {"NOAH": [("at", -0.6, 44, 0), ("walk", 0, [(-0.6, 12)], 11, {"run": 1}), ("mood", 0, "fear"), ("look", 0, None)], "MARA": [("at", 2.8, 47, 0), ("walk", 0, [(2.8, 15)], 11, {"run": 1}), ("mood", 0, "fear")], "JUNO": [("at", -5.0, 45.0, 0), ("walk", 0, [(-5.0, 13.0)], 11, {"run": 1}), ("mood", 0, "fear")],
               "DAX": [("at", -2.0, 52, 0), ("walk", 0, [(-2.0, 20)], 11, {"run": 1}), ("mood", 0, "angry")], "ELIAS": [("at", 4.4, 53, 0), ("walk", 0, [(4.4, 21)], 11, {"run": 1}), ("mood", 0, "worry")]}, fx=[("run", 0, "end")], shake=0.8, fn="drones_far"),
            B("choose", cam("cu", "NOAH", d=7.4, ang=-14, lens=39, push=0.16), [
                L("NOAH", "If I choose, she'll know. She knows how I choose.", 0.4),
                L("NOAH", "So I won't.")],
              {"NOAH": [("at", 0, 12, 0), ("mood", 0, "fear"), ("look", 0, "JUNO"), ("look", 1.0, None), ("mood", 1.0, "focus"), ("mood", "L1", "smug")], "JUNO": [("at", -3.6, 14.0, 0.7), ("mood", 0, "fear"), ("look", 0, "NOAH")], "MARA": [("at", 4.4, 15.4, -0.5), ("mood", 0, "worry"), ("look", 0, "NOAH")], "DAX": [("at", 7, 24, 0)], "ELIAS": [("hide", 0)]}, fn="drones_far", label="TRICK 1: THE COIN", tail=0.2, music=("hush", {"level": 0.7, "seed": 5})),
            B("flip", cam("fix", (2.6, 3.4, 5.0), (-0.4, 12, 5.0), (2.2, 4.2, 5.0), (-0.4, 12, 4.8), lens=36), [
                L("NOAH", "Heads! Left!")],
              {"NOAH": [("at", 0, 12, 0.1), ("mood", 0, "focus"), ("g", 0.1, "flip", 1.9), ("look", 0.4, (0.4, 9, 9)), ("look", 1.5, (0.3, 9.4, 4.0)), ("mood", "L0", "grin")], "JUNO": [("at", -3.6, 14.0, 0.7), ("mood", 0, "surprise"), ("look", 0, (0.4, 10, 7)), ("look", "L0", "NOAH")], "MARA": [("at", 4.0, 14.4, -0.6), ("mood", 0, "surprise"), ("look", 0, (0.4, 10, 7)), ("look", "L0", "NOAH")], "DAX": [("at", 7, 24, 0)], "ELIAS": [("hide", 0)]}, fn="coin_flip", lead=2.0, tail=0.3, fx=[("coin", 0.35), ("coin", 1.85, 0.5)]),
            B("wrong", cam("fix", (-3.0, -13, 3.8), (2.6, 14, 6.5), (-2.4, -11, 3.8), (3.4, 14, 7.5), lens=28), [
                L("NARR", "For the first time in eleven years... Solace guessed wrong.")],
              {"NOAH": [("at", -3.4, 14, -PI / 2), ("walk", 0, [(-12, 12.4)], 10, {"run": 1})], "MARA": [("at", -0.6, 15, -PI / 2), ("walk", 0, [(-12, 13)], 10, {"run": 1})], "JUNO": [("at", -6, 15.4, -PI / 2), ("walk", 0, [(-12.2, 13.4)], 10, {"run": 1})], "DAX": [("hide", 0)], "ELIAS": [("hide", 0)]}, fn="drones_right", fx=[("drone", 0, 3.5)], tail=0.5),
        ]),
        S("idk", "tower", ["KANE"], grade="cold", music=("cold", {"level": 0.9, "seed": 11}), key=(170, (200, 220, 255)), beats=[
            B("where", cam("cu", "KANE", d=8.4, ang=16, lens=37, push=0.16), [
                L("KANE", "Where are they?", 1.1),
                L("KANE", "Solace?", 0.6),
                L("SOLACE", "I don't know.", 0.8, room=1),
                L("KANE", "[whispering] What did you just say?")],
              {"KANE": [("at", -0.6, 10.6, 0.2), ("mood", 0, "smug"), ("look", 0, None), ("mood", "L0e+0.4", "neutral"), ("look", "L1", (18, 6, 9)), ("mood", "L2e", "fear"), ("look", "L3", None)]}, tail=0.8),
        ]),
        # ------------------------------------------------------------ line seven
        S("metro", "metro", CREW, music=("heist", {"level": 0.6, "seed": 3}), **METRO, beats=[
            B("what", cam("fix", (12.0, -12.0, 8.0), (-1.0, 8, 3.8), (8.0, -8.0, 7.0), (-1.0, 8, 3.9), lens=29), [
                L("JUNO", "[surprised] What is this place?", 0.2),
                L("ELIAS", "Line Seven. She closed it. People kept getting on the wrong train... and liking it.")],
              {"JUNO": [("at", 3.4, 5.0, 0.5), ("mood", 0, "surprise"), ("look", 0, (-6, 14, 8)), ("turn", 1.0, 2.6, 1.2)], "ELIAS": [("at", -4.0, 6.6, 0.5), ("mood", 0, "happy"), ("look", 0, "JUNO"), ("g", "L1", "open", 2)], "NOAH": [("at", 0.2, 9.6, 0.2), ("mood", 0, "worry")], "MARA": [("at", 7.6, 9.4, -0.5), ("mood", 0, "happy"), ("look", 0, (0, 14, 7))], "DAX": [("sit", -9.6, 10.4, 0.5, 2.0), ("mood", 0, "worry")]}),
            B("rule", cam("cu", "NOAH", d=7.0, ang=16, lens=40, push=0.18), [
                L("NOAH", "She's faster than us. She's smarter than us. But she has never broken a rule. Not once.", 0.5),
                L("NOAH", "That's not her strength. That's her leash.")],
              {"NOAH": [("at", 0.2, 8.0, 0.1), ("mood", 0, "focus"), ("look", 0, "MARA"), ("look", 2.4, "JUNO"), ("look", "L1", None), ("mood", "L1", "smug")], "MARA": [("at", 5.0, 5.4, -1.0)], "JUNO": [("at", -4.6, 4.4, 1.0)], "ELIAS": [("at", -5.4, 13.4, 0.5), ("mood", 0, "happy"), ("look", 0, "NOAH")], "DAX": [("at", 5.6, 13.6, -0.4), ("mood", 0, "worry"), ("look", 0, "NOAH")]}, tail=0.3),
            B("dax", cam("two", "DAX", "NOAH", d=9.4, lens=37, push=0.14, side=1), [
                L("NOAH", "We wake people up. One by one. And then I'm getting Leo out.", 0.3),
                L("DAX", "[angry] You're the one who put them in there!", 0.6),
                L("NOAH", "Yes. That's why I'm the one who takes them out.")],
              {"DAX": [("at", -2.4, 6.6, 1.1), ("mood", 0, "angry"), ("look", 0, "NOAH"), ("g", "L1", "point", 1.6), ("mood", "L2e-0.3", "worry")], "NOAH": [("at", 2.4, 6.8, -1.1), ("mood", 0, "focus"), ("look", 0, "DAX"), ("mood", "L1", "sad"), ("mood", "L2", "focus")], "MARA": [("at", 6.8, 12.0, -0.6), ("mood", 0, "worry"), ("look", 0, "DAX")], "JUNO": [("at", -7.0, 12.0, 0.6), ("mood", 0, "worry"), ("look", 0, "DAX")], "ELIAS": [("at", -0.2, 14.4, 0), ("mood", 0, "sad")]}, tail=0.9),
            B("in", cam("cu", "DAX", d=7.4, ang=-16, lens=39, push=0.1), [
                L("DAX", "...I'm in.")],
              {"DAX": [("at", -2.4, 6.6, 0.4), ("mood", 0, "sad"), ("look", 0, "NOAH"), ("mood", "L0", "focus"), ("look", "L0-0.5", (-1.0, -6, 5.4)), ("g", "L0", "nod", 1)], "NOAH": [("at", 2.4, 5.4, -1.1)], "JUNO": [("at", -6.6, 12.0, 0.4), ("mood", 0, "happy")], "MARA": [("at", 4.8, 13.0, -0.3), ("mood", 0, "happy")]}, lead=0.5, tail=0.5),
        ]),
        S("tea", "metro", [NE, "MARA", ("X_j", "JUNO", X)], music=("spark", {"level": 0.6, "seed": 7}), **METRO, beats=[
            B("cups", cam("two", "MARA", "NOAH", d=9.0, lens=38, push=0.12), [
                L("MARA", "Tea or coffee?", 0.5),
                L("NOAH", "I... which one do I like?", 0.35),
                L("MARA", "[laugh] Nobody knows! That's the fun part!")],
              {"MARA": [("at", -2.2, 6.0, 1.1), ("mood", 0, "happy"), ("look", 0, "NOAH"), ("g", 0, "hold2", "end"), ("mood", "L2", "joy")], "NOAH": [("at", 2.2, 6.2, -1.1), ("mood", 0, "surprise"), ("look", 0, (-0.9, 5.2, 3.6)), ("mood", "L1", "worry"), ("look", "L2", "MARA"), ("mood", "L2e", "shy")], "X_j": [("sit", -9.6, 10.4, 0.6, 2.0), ("mood", 0, "happy"), ("look", 0, "NOAH")]}, fn="two_cups", tail=0.5),
        ]),
        S("teacher", "metro", [NE, "ELIAS", "MARA", "JUNO"], music=("hush", {"level": 0.7, "seed": 12}), **METRO, beats=[
            B("lost", cam("two", "ELIAS", "NOAH", d=9.0, lens=38, push=0.14), [
                L("ELIAS", "Four thousand and twelve games. Do you know why you always lost?", 0.4),
                L("NOAH", "Because she's better.", 0.35),
                L("ELIAS", "Because you played to win. She knows everything about winning.")],
              {"ELIAS": [("sit", -2.3, 6.4, 0.9, 2.0), ("mood", 0, "happy"), ("look", 0, "NOAH"), ("look", "L2", (0, 5.8, 3.4))], "NOAH": [("sit", 2.3, 6.4, -0.9, 2.0), ("mood", 0, "worry"), ("look", 0, (0, 5.8, 3.4)), ("look", "L0+1.8", "ELIAS")], "MARA": [("at", 7.6, 13.0, -0.4), ("g", 0, "paint", "end")], "JUNO": [("at", -8.0, 13.4, 0.4)]}, fn="board"),
            B("confuse", cam("cu", "ELIAS", d=7.0, ang=-14, lens=40, push=0.14), [
                L("ELIAS", "So don't try to beat her. Try to confuse her."),
                L("NOAH", "How do you confuse something that knows everything?", 0.4),
                L("ELIAS", "[chuckle] The same way you confuse me, son. Be ridiculous.", 0.4)],
              {"ELIAS": [("sit", -2.3, 6.4, 0.9, 2.0), ("mood", 0, "smug"), ("look", 0, "NOAH"), ("mood", "L2", "joy"), ("mood", "L2+0.9", "happy")], "NOAH": [("sit", 2.3, 6.4, -0.9, 2.0)]}, fn="board", tail=0.6),
        ]),
        # ------------------------------------------------------------ trick two
        S("smile", "gate", ["DAX", "JUNO", "MARA", W1, ("X_a", "PASSER_1", X), ("X_b", "COWORKER_1", X)], music=("heist", {"level": 0.75, "seed": 6}), **COLD, beats=[
            B("gate", cam("fix", (-2.0, -5.0, 6.0), (-11.0, 14, 4.6), (-3.8, -2.0, 5.6), (-11.0, 14, 4.7), lens=31), [
                L("NARR", "Then came the smile gates. No smile... no entry.")],
              {"X_a": [("at", -11, 19, 0), ("walk", 0, [(-11, 3)], 3.8), ("mood", 0, "joy")], "WARDEN_1": [("at", -7.0, 15.4, -0.3)], "X_b": [("at", -11, 26, 0), ("walk", 0, [(-11, 11.6)], 3.8), ("mood", 0, "joy")], "DAX": [("at", -11.4, 31, 0), ("mood", 0, "angry")], "JUNO": [("at", -13.4, 34, 0)], "MARA": [("at", -9.4, 34, 0)]}, fn="gate", label="TRICK 2: THE SMILE"),
            B("dont", cam("two", "JUNO", "DAX", d=9.6, lens=37, push=0.1), [
                L("DAX", "I don't smile.", 0.2),
                L("JUNO", "[happy] Everybody smiles!", 0.2),
                L("DAX", "[angry] I don't.", 0.3),
                L("MARA", "Then think of something you love.")],
              {"DAX": [("at", -8.6, 31, -1.1), ("mood", 0, "angry"), ("look", 0, "JUNO"), ("look", "L3+0.3", (-11.0, 20, 4.4)), ("mood", "L3e", "worry")], "JUNO": [("at", -12.6, 30.8, 1.1), ("mood", 0, "joy"), ("look", 0, "DAX")], "MARA": [("at", -10.4, 35.4, 0), ("mood", 0, "worry"), ("look", 0, "DAX")], "X_a": [("hide", 0)], "X_b": [("hide", 0)], "WARDEN_1": [("at", -7, 15.4, 0)]}, fn="gate"),
            B("miss", cam("cu", "DAX", d=8.6, ang=14, lens=37, push=0.2), [
                L("WARDEN", "Citizen. Your smile is missing.", 2.4),
                L("WARDEN", "Thank you, citizen. What makes you so happy?", 0.5),
                L("DAX", "[happy] Sandwiches.", 0.7),
                L("WARDEN", "Sandwiches are approved.")],
              {"DAX": [("at", -11, 14.4, 0), ("mood", 0, "angry"), ("look", 0, None), ("mood", "L0e+0.3", "neutral"), ("mood", "L0e+1.0", "smug"), ("mood", "L0e+1.6", "grin")], "JUNO": [("at", -13.6, 22, 0.1), ("mood", 0, "fear"), ("look", 0, "DAX")], "MARA": [("at", -9.0, 23, -0.1), ("mood", 0, "worry"), ("look", 0, "DAX")], "WARDEN_1": [("at", -6.4, 10.4, -2.4)], "X_a": [("hide", 0)], "X_b": [("hide", 0)]}, fn="gate", tail=0.3),
            B("scary", cam("cu", "JUNO", d=8.0, ang=-16, lens=38, push=0.1), [
                L("JUNO", "[laugh] That was the scariest thing I've ever seen.")],
              {"JUNO": [("at", -10.8, 0.6, 0.2), ("mood", 0, "joy"), ("look", 0, (-8.6, -5, 5.0)), ("g", "L0+0.2", "laugh", 1.4)], "DAX": [("at", -7.6, 2.4, -0.4), ("mood", 0, "grin"), ("look", 0, None), ("mood", "L0+1.6", "angry"), ("look", "L0+1.6", "JUNO")], "MARA": [("at", -13.6, 3.4, 0.3), ("mood", 0, "joy"), ("look", 0, (-9.4, -4, 5.0))], "WARDEN_1": [("at", -7, 15.4, 0)]}, fn="gate", tail=0.4),
        ]),
        S("laws", "metro", [NE, "JUNO", "DAX", "MARA"], music=("heist", {"level": 0.7, "seed": 4}), **METRO, beats=[
            B("book", cam("cu", "JUNO", d=8.2, ang=16, lens=38, push=0.12), [
                L("NARR", "And Juno? Juno had read the law. All forty eight thousand of them.", 0.35),
                L("JUNO", "[happy] Oh, this one is beautiful. A Warden must help any citizen who drops something!")],
              {"JUNO": [("sit", 5.6, 9.6, -0.4, 2.0), ("mood", 0, "focus"), ("look", 0, (5.0, 7.6, 3.2)), ("g", 0, "read", "end"), ("mood", "L1", "joy"), ("look", "L1", "NOAH")], "NOAH": [("at", 0.6, 6.2, 1.6), ("mood", 0, "neutral"), ("look", 0, "JUNO")], "DAX": [("at", 9.6, 13.6, -0.5)], "MARA": [("at", -5, 12, 0.6)]}, fn="books"),
            B("rice", cam("two", "DAX", "NOAH", d=9.4, lens=37, push=0.1), [
                L("DAX", "So what do we drop?", 0.5),
                L("NOAH", "[happy] Rice.")],
              {"DAX": [("at", -2.6, 6.8, 1.0), ("mood", 0, "worry"), ("look", 0, "NOAH")], "NOAH": [("at", 2.4, 6.6, -1.0), ("mood", 0, "focus"), ("look", 0, "DAX"), ("mood", "L1-0.4", "grin")], "JUNO": [("sit", 5.6, 11.6, -0.4, 2.0), ("mood", 0, "joy"), ("look", 0, "NOAH")], "MARA": [("at", -7, 13, 0.6), ("mood", 0, "happy"), ("look", 0, "NOAH")]}, fn="books", tail=0.35),
        ]),
        S("rice", "boulevard", ["DAX", CAP, W1, ("X_a", "PASSER_3", X)], args={"mode": "cold"}, music=("playful", {"level": 0.7, "seed": 7}), **COLD, beats=[
            B("oops", cam("fix", (-3.4, 0.6, 5.4), (-10.8, 11, 3.0), (-4.4, 2.2, 5.0), (-10.8, 11, 2.8), lens=32), [
                L("DAX", "Oops.", 0.8),
                L("WARDEN", "Allow me to help you, citizen.", 0.3)],
              {"DAX": [("at", -12.8, 11.6, 0.9), ("mood", 0, "neutral"), ("look", 0, "WARDEN_1"), ("g", 0, "hold", "L0"), ("look", "L0", None), ("mood", "L0", "grin"), ("g", "L0", "shrug", 1.4)], "WARDEN_1": [("at", -8.0, 13.6, -0.9), ("look", 0, "DAX"), ("look", "L0+0.5", (-10.2, 9.8, 0)), ("g", "L1", "lean", "end")], "NOAH": [("at", -14.6, 16, 0.6), ("mood", 0, "neutral"), ("look", 0, "DAX")], "X_a": [("at", -9, 40, 0), ("walk", 0, [(-8.8, 24)], 3)]}, fn="rice_fall", fx=[("spray", "L0+0.1", 1.0)], label="TRICK 3: THE RICE", tail=0.2),
            B("count", cam("fix", (-5.4, 0.8, 6.0), (-9.6, 10.4, 1.7), (-6.3, 3.0, 5.6), (-9.8, 10.8, 1.8), lens=34), [
                L("WARDEN", "One. Two. Three.", 0.5),
                L("NARR", "There were fifty thousand grains in that bag.")],
              {"WARDEN_1": [("at", -10.0, 12.4, 0.1), ("look", 0, (-9.6, 7.4, 0.6)), ("g", 0, "kneel", "end")], "DAX": [("at", -13.4, 18, PI + 0.4), ("walk", 0.4, [(-13.4, 50)], 4)], "NOAH": [("at", -11.2, 19, PI), ("walk", 0.4, [(-11.2, 50)], 4)], "X_a": [("hide", 0)]}, fn="rice_fall", tail=0.5),
        ]),
        # ------------------------------------------------------------ trick three
        S("red", "crossing", ["JUNO", "NOAH", W1, W2, W3], music=("chase", {"level": 0.75, "seed": 6}), **COLD, beats=[
            B("run", cam("fix", (14.6, 13.8, 5.0), (-4, 18.4, 3.9), (15.0, 14.4, 4.9), (2, 18.2, 3.9), lens=31), [
                L("NOAH", "[fear] Juno! Anything! Do anything!", 0.05),
                L("JUNO", "[happy] Wait for it... now!")],
              {"NOAH": [("at", -17, 16.6, PI / 2), ("walk", 0, [(8.8, 16.6)], 10, {"run": 1, "face": PI / 2 - 1.2}), ("mood", 0, "fear")], "JUNO": [("at", -20, 19.4, PI / 2), ("walk", 0, [(8.8, 20.0)], 10.6, {"run": 1, "face": -PI / 2}), ("mood", 0, "fear"), ("mood", "L1", "joy"), ("g", "L1e-0.4", "hold", 1)],
               "WARDEN_1": [("at", -30, 15.4, PI / 2), ("walk", 0, [(-8.6, 15.4)], 7.4)], "WARDEN_2": [("at", -32.5, 18.2, PI / 2), ("walk", 0, [(-8.6, 18.2)], 7.4)], "WARDEN_3": [("at", -35, 21, PI / 2), ("walk", 0, [(-8.6, 21)], 7.4)]}, fn="light", fx=[("run", 0, 2.6), ("robo", 0.8, 2)], shake=0.5, label="TRICK 4: THE RED LIGHT"),
            B("law", cam("fix", (-0.6, 5.6, 4.4), (-8.2, 19, 6.1), (-1.2, 7.0, 4.3), (-8.2, 19, 6.2), lens=31), [
                L("WARDEN", "Citizens. Come back, please.", 0.25),
                L("JUNO", "[happy] We can't! It's red! Law twelve!", 0.7),
                L("WARDEN", "...Correct. We will wait.")],
              {"WARDEN_1": [("at", -8.6, 15.4, PI / 2 - 0.4), ("look", 0, "JUNO"), ("look", "L1+0.6", (-6.8, 24, 9)), ("look", "L2", "JUNO")], "WARDEN_2": [("at", -8.6, 18.2, PI / 2 - 0.4), ("look", 0, "JUNO"), ("look", "L1+0.7", (-6.8, 24, 9)), ("look", "L2", "JUNO")], "WARDEN_3": [("at", -8.6, 21, PI / 2 - 0.4), ("look", 0, "JUNO"), ("look", "L1+0.8", (-6.8, 24, 9)), ("look", "L2", "JUNO")],
               "NOAH": [("at", 8.8, 16.6, -PI / 2)], "JUNO": [("at", 8.8, 20, -PI / 2)]}, fn="light", music=("playful", {"level": 0.7, "seed": 5})),
            B("bye", cam("two", "NOAH", "JUNO", d=9.4, lens=37, push=0.1), [
                L("NOAH", "How long will they stay there?", 0.25),
                L("JUNO", "[laugh] Until somebody changes the law!")],
              {"NOAH": [("at", 9.0, 16.6, 0.7), ("mood", 0, "surprise"), ("look", 0, (-8, 18, 4)), ("look", "L0", "JUNO"), ("mood", "L1", "joy")], "JUNO": [("at", 13.0, 17.4, -0.8), ("mood", 0, "smug"), ("look", 0, "NOAH"), ("mood", "L1", "joy"), ("g", "L1", "shrug", 1.4)]}, fn="light"),
            B("nine", cam("fix", (-1.0, 11.0, 6.4), (-8.8, 18.4, 4.8), (-2.6, 12.2, 6.0), (-8.8, 18.4, 5.0), lens=36), [
                L("NARR", "They waited for nine hours. One of them became a home.")],
              {"WARDEN_1": [("at", -8.6, 15.4, PI / 2 - 0.4)], "WARDEN_2": [("at", -8.6, 18.2, PI / 2 - 0.4), ("look", "L0+1.8", (-8.4, 14, 12))], "WARDEN_3": [("at", -8.6, 21, PI / 2 - 0.4), ("look", "L0+2.2", "WARDEN_2")], "NOAH": [("hide", 0)], "JUNO": [("hide", 0)]}, fn="light", tail=0.7),
        ]),
        # ------------------------------------------------------------ the queue
        S("queue", "plaza", ["MARA", NE, W1, W2, ("X_a", "PASSER_1", X), ("X_b", "PASSER_2", X), ("X_c", "COWORKER_1", X)], args={"mode": "news"}, music=("playful", {"level": 0.7, "seed": 10}), **COLD, beats=[
            B("three", cam("fix", (-9.4, 1.6, 5.8), (1.6, 14, 3.8), (-7.6, 3.4, 5.4), (2.0, 14, 3.8), lens=30), [
                L("NARR", "Mara borrowed three dolls from a shop window. And one sign.", 0.4),
                L("WARDEN", "Citizens. Come with us.", 0.35),
                L("MARA", "[happy] Of course! Law thirty. Please wait your turn!")],
              {"X_a": [("at", -1.0, 14, -PI / 2), ("g", 0, "stiff", "end"), ("mood", 0, "blank")], "X_b": [("at", 1.6, 14, -PI / 2), ("g", 0, "stiff", "end"), ("mood", 0, "blank")], "X_c": [("at", 4.2, 14, -PI / 2), ("g", 0, "stiff", "end"), ("mood", 0, "blank")], "MARA": [("at", -5.2, 14.6, 1.2), ("mood", 0, "smug"), ("look", 0, "WARDEN_1"), ("g", "L2", "point", 1.6), ("mood", "L2", "joy")],
               "NOAH": [("at", -6.4, 18, 1.2), ("mood", 0, "worry"), ("look", 0, "WARDEN_1")], "WARDEN_1": [("at", 19, 12, -PI / 2), ("walk", "L0+0.6", [(7.4, 12.6)], 5.4)], "WARDEN_2": [("at", 22, 15, -PI / 2), ("walk", "L0+0.6", [(10.4, 13.6)], 5.4)]}, fn="queue_sign", fx=[("robo", "L0+0.8", 2)], label="TRICK 5: THE QUEUE"),
            B("turn", cam("fix", (6.4, 5.4, 5.0), (6.4, 14, 4.2), (5.2, 6.2, 4.9), (5.4, 14, 4.2), lens=31), [
                L("WARDEN", "Of course.", 0.9),
                L("WARDEN", "The line is not moving.", 0.3),
                L("NARR", "It never did.")],
              {"X_a": [("at", -1.0, 14, -PI / 2), ("g", 0, "stiff", "end"), ("mood", 0, "blank")], "X_b": [("at", 1.6, 14, -PI / 2), ("g", 0, "stiff", "end"), ("mood", 0, "blank")], "X_c": [("at", 4.2, 14, -PI / 2), ("g", 0, "stiff", "end"), ("mood", 0, "blank")], "MARA": [("hide", 0)], "NOAH": [("hide", 0)],
               "WARDEN_1": [("at", 7.0, 12.8, -PI / 2 + 0.3), ("walk", "L0e", [(7.0, 14)], 2.4, {"face": -PI / 2 + 0.3}), ("look", "L1", None)], "WARDEN_2": [("at", 10.0, 13.4, -PI / 2 + 0.3), ("walk", "L0e", [(9.8, 14)], 2.4, {"face": -PI / 2 + 0.3})]}, fn="queue_sign", tail=0.5),
        ]),
        # ------------------------------------------------------------ trick four
        S("wall", "alley_paint", [NE, "MARA", W1, W2], grade="night", key=(520, (200, 214, 255)), amb=[("rain", 0.35)], music=("heist", {"level": 0.75, "seed": 8}), beats=[
            B("dead", cam("fix", (2.6, 3.2, 5.4), (-4.4, 11, 4.2), (1.8, 4.0, 5.2), (-4.4, 11, 4.3), lens=28), [
                L("NOAH", "[fear] It's a dead end! Mara! What are you doing?!", 0.2),
                L("MARA", "Painting. Don't breathe on it.")],
              {"NOAH": [("at", 5.8, 8.6, PI / 2 + 1), ("walk", 0, [(-0.4, 12.0)], 8, {"run": 1, "face": -0.95}), ("mood", 0, "fear"), ("look", 1.3, "MARA"), ("g", "L0+0.8", "open", 1.4)], "MARA": [("at", -5.4, 10.4, -PI / 2 + 0.5), ("mood", 0, "focus"), ("look", 0, (-7.4, 10.2, 5)), ("g", 0, "paint", "L1+0.6"), ("look", "L1", (0.6, 4.4, 5.0)), ("turn", "L1-0.1", -0.35, 0.5), ("mood", "L1", "smug")]}, fn="paint_door", label="TRICK 6: THE PAINTED DOOR"),
            B("bonk", cam("fix", (3.6, 5.4, 5.2), (-6.4, 10.4, 4.1), (2.8, 6.2, 5.0), (-6.4, 10.4, 4.1), lens=29), [
                L("WARDEN", "They went through that door.", 1.5),
                L("WARDEN", "Open, please.")],
              {"NOAH": [("hide", 0)], "MARA": [("hide", 0)], "WARDEN_1": [("at", 1.0, -4, PI), ("walk", 0, [(0.6, 9.2)], 7.4, {"face": -PI / 2}), ("walk", "L0e", [(-5.9, 10.2)], 6.4), ("walk", "L0e+1.12", [(-5.1, 10.2)], 5, {"back": 1}), ("g", "L1-0.1", "bang", "end")], "WARDEN_2": [("at", 4.4, -8, PI), ("walk", 0, [(3.4, 12.6)], 7.0, {"face": -PI / 2})]}, fn="paint_door", fx=[("robo", 0, 1.6), ("bang", "L0e+1.05", 0.25), ("bang", "L1", "end")], tail=0.5),
            B("dont", cam("two", "MARA", "NOAH", d=8.4, lens=38, push=0.12), [
                L("MARA", "[whispering] Don't laugh. Noah, don't you dare laugh!", 0.4),
                L("NOAH", "[laugh] He said please!")],
              {"MARA": [("at", 3.6, -13.4, 1.0), ("mood", 0, "tense"), ("look", 0, "NOAH"), ("mood", "L1", "joy"), ("g", "L1", "laugh", 1.6)], "NOAH": [("at", 7.0, -13.0, -1.0), ("mood", 0, "grin"), ("look", 0, "MARA"), ("g", "L1", "laugh", "end"), ("mood", "L1", "joy")], "WARDEN_1": [("at", -5.3, 10.2, -PI / 2), ("g", 0, "bang", "end")], "WARDEN_2": [("hide", 0)]}, fn="paint_door", fx=[("bang", 0, "end")], tail=0.8),
        ]),
        S("news", "plaza", [("X_a", "PASSER_1", X), ("X_b", "PASSER_3", X), ("X_c", "FAM_TEEN", X)], args={"mode": "news"}, music=("playful", {"level": 0.6, "seed": 14}), **COLD, beats=[
            B("tonight", cam("fix", (-8, -4, 4.8), (0, 58, 24), (-5, 1, 4.6), (0, 58, 25), lens=29), [
                L("ANCHOR", "[happy] Good news! There is no resistance. None at all!", 0.35, room=1),
                L("ANCHOR", "Also, please stop knocking on painted doors.", room=1)],
              {"X_a": [("at", -1, 18, PI)], "X_b": [("at", 4, 20, PI - .2)], "X_c": [("at", 8, 17, PI + .3)]}, fn="no_resistance", tail=1.2),
        ]),
        # ------------------------------------------------------------ do not blink
        S("dolls", "window", [CAP, "MARA", W1, ("X_a", "PASSER_1", X), ("X_b", "COWORKER_1", X)], grade="night", key=(200, (255, 224, 200)), amb=[("rain", 0.35)], music=("tension", {"level": 0.75, "seed": 14}), beats=[
            B("still", cam("fix", (7.4, -9.0, 5.8), (-0.4, 5, 4.4), (5.0, -7.4, 5.4), (0.0, 5, 4.6), lens=32), [
                L("NARR", "And when there was no time for a plan... they simply stopped moving.", 0.3)],
              {"NOAH": [("at", 1.5, 6.0, -0.55, 1.3), ("g", 0, "stiff", "end"), ("mood", 0, "blank"), ("look", 0, None)], "MARA": [("at", -1.7, 6.0, 0.5, 1.3), ("g", 0, "stiff", "end"), ("mood", 0, "blank"), ("look", 0, None)], "X_a": [("at", -5.4, 6.4, 0.3, 1.3), ("g", 0, "stiff", "end"), ("mood", 0, "blank")], "X_b": [("at", 5.2, 6.4, -0.3, 1.3), ("g", 0, "stiff", "end"), ("mood", 0, "blank")],
               "WARDEN_1": [("at", -14, -0.6, PI / 2), ("walk", 0.2, [(-3.6, -0.4)], 3.8, {"face": PI - 0.67})]}, fx=[("robo", 0.2, 3.6)], label="TRICK 7: DON'T BLINK"),
            B("look", cam("cu", "NOAH", d=7.0, ang=14, lens=40, push=0.2), [
                L("WARDEN", "This one looks unhappy.", 1.0)],
              {"NOAH": [("at", 1.5, 6.0, -0.4, 1.3), ("g", 0, "stiff", "end"), ("mood", 0, "blank"), ("look", 0, None), ("mood", "L0e+0.3", "grin")], "MARA": [("at", -1.7, 6.0, 0.5, 1.3), ("g", 0, "stiff", "end"), ("mood", 0, "blank")], "WARDEN_1": [("at", 6.4, -1.0, PI)]}, lead=1.2, tail=1.0, fx=[("heart", 0, "end")]),
            B("phew", cam("two", "MARA", "NOAH", d=8.6, lens=39, push=0.14), [
                L("MARA", "[whispering] He said you look unhappy!", 0.5),
                L("NOAH", "[whispering] I was standing next to you. I've never been less unhappy.")],
              {"NOAH": [("at", 1.6, 6.0, -1.0, 1.3), ("mood", 0, "worry"), ("look", 0, "MARA"), ("mood", "L1", "love")], "MARA": [("at", -1.6, 6.0, 1.0, 1.3), ("mood", 0, "grin"), ("look", 0, "NOAH"), ("mood", "L1e-0.4", "shy")], "WARDEN_1": [("at", 9, -1.0, PI / 2), ("walk", 0, [(24, -1.0)], 3.6)]}, tail=1.0, music=("spark", {"level": 0.55, "seed": 3})),
        ]),
        # ------------------------------------------------------------ no plan at all
        S("roof", "roof", [NE, "MARA"], grade="night", key=(230, (255, 206, 170)), amb=[("city", 0.2)], music=("spark", {"level": 0.8, "seed": 5}), beats=[
            B("laughed", cam("fix", (9.5, -6.0, 6.2), (0, 7.4, 4.0), (6.5, -4.0, 5.4), (0, 7.4, 4.0), lens=33), [
                L("MARA", "You laughed today. Really laughed.", 0.4),
                L("NOAH", "It hurt a little. Right here.", 0.35),
                L("MARA", "[chuckle] That's how you know it was yours.")],
              {"MARA": [("sit", -1.9, 7.4, 0.35, 1.6), ("mood", 0, "happy"), ("look", 0, "NOAH")], "NOAH": [("sit", 1.9, 7.4, -0.35, 1.6), ("mood", 0, "happy"), ("look", 0, (3, -8, 3)), ("look", "L1", "MARA"), ("g", "L1", "hold", 1.6)]}),
            B("wrong", cam("cu", "NOAH", d=6.8, ang=-24, lens=41, push=0.14), [
                L("NOAH", "I'm scared all the time now. What if I choose wrong?", 0.6),
                L("MARA", "Then it's your wrong.")],
              {"NOAH": [("sit", 1.9, 7.4, -0.35, 1.6), ("mood", 0, "worry"), ("look", 0, (-1.4, -2, 3.0)), ("look", "L1", "MARA"), ("mood", "L1e", "happy")], "MARA": [("sit", -1.9, 7.4, 0.35, 1.6)]}, tail=0.4),
            B("photo", cam("fix", (0.1, 1.2, 5.8), (-0.1, 5.4, 3.3), (0.1, -1.6, 5.6), (0, 7.0, 4.5), lens=36), [
                L("MARA", "Look. My grandmother took this. The sea. And one little bench."),
                L("NOAH", "What did people do there?", 0.5),
                L("MARA", "Nothing. They just sat.", 0.5)],
              {"NOAH": [("sit", 1.9, 7.4, -0.35, 1.6), ("mood", 0, "surprise"), ("look", 0, (0, 4.6, 3.0)), ("mood", "L0e", "calm"), ("look", "L1+0.2", "MARA")], "MARA": [("sit", -1.9, 7.4, 0.35, 1.6), ("mood", 0, "happy"), ("look", 0, (0, 4.6, 3.0)), ("look", "L2-0.2", "NOAH"), ("mood", "L2", "calm")]}, fn="photo_in", tail=1.4),
            B("plan", cam("cu", "MARA", d=6.6, ang=24, lens=41, push=0.16), [
                L("MARA", "When this is over, I want to sit right there. With you. And have absolutely no plan.", 0.8),
                L("NOAH", "I never know what you're going to do next.", 0.5)],
              {"MARA": [("sit", -1.9, 7.4, 0.35, 1.6), ("mood", 0, "love"), ("look", 0, (2, -10, 5)), ("look", 2.4, "NOAH"), ("mood", "L1e", "surprise")], "NOAH": [("sit", 1.9, 7.4, -0.35, 1.6), ("mood", 0, "love"), ("look", 0, "MARA")]}, tail=0.3),
            B("nicest", cam("two", "MARA", "NOAH", d=8.2, lens=40, push=0.16), [
                L("MARA", "[whispering] That's the nicest thing anyone has ever said to me.")],
              {"MARA": [("sit", -1.5, 7.4, 0.8, 1.6), ("mood", 0, "love"), ("look", 0, "NOAH"), ("g", "L0e", "lean", "end")], "NOAH": [("sit", 1.5, 7.4, -0.8, 1.6), ("mood", 0, "love"), ("look", 0, "MARA"), ("g", "L0e", "lean", "end")]}, tail=2.9),
        ]),
        # ------------------------------------------------------------ trick five
        S("more", "metro", CREW, music=("heist", {"level": 0.65, "seed": 5}), **METRO, beats=[
            B("one", cam("two", "JUNO", "NOAH", d=9.6, lens=37, push=0.12), [
                L("JUNO", "Every camera in the country is looking for you! How do we hide one Noah?", 0.4),
                L("NOAH", "We don't. We make more of them.")],
              {"JUNO": [("at", -2.2, 6.4, 1.1), ("mood", 0, "worry"), ("look", 0, "NOAH"), ("g", "L0+0.6", "open", 2), ("mood", "L1e-0.3", "surprise")], "NOAH": [("at", 2.4, 6.6, -1.1), ("mood", 0, "focus"), ("look", 0, "JUNO"), ("mood", "L1", "smug")], "MARA": [("at", 5.8, 12.4, -0.5), ("mood", 0, "smug"), ("look", 0, "NOAH")], "DAX": [("at", -6.4, 12.8, 0.5), ("mood", 0, "worry"), ("look", 0, "NOAH")], "ELIAS": [("at", -0.2, 14.2, 0), ("mood", 0, "focus"), ("look", 0, "NOAH")]}),
            B("count", cam("cu", "NOAH", d=7.0, ang=14, lens=40, push=0.18), [
                L("NOAH", "She counts faces. She counts earpieces. But do you know what she never counts?", 0.7),
                L("NOAH", "Her own Wardens.")],
              {"NOAH": [("at", 2.4, 6.6, -0.2), ("mood", 0, "focus"), ("look", 0, (-1.6, -2, 4.6)), ("look", 2.2, None), ("mood", "L1", "grin")], "JUNO": [("at", -3.2, 5.0, 1.1)], "MARA": [("at", 6.8, 12.4, -0.5), ("mood", 0, "smug"), ("look", 0, "NOAH")], "ELIAS": [("at", -0.8, 13.4, 0), ("mood", 0, "happy"), ("look", 0, "NOAH")], "DAX": [("hide", 0)]}, tail=0.6),
        ]),
        S("five", "plaza", [("NOAH", "NOAH_HOOD", {"ear": 1}), W1, W2, ("X_a", "PASSER_2", X), ("X_b", "GRAN", X)], grade="cold", args={"mode": "news"}, amb=[("city", 0.25)], music=("heist", {"level": 0.9, "seed": 10}), beats=[
            B("square", cam("fix", (-6, -7, 4.8), (1.5, 30, 14), (-3.4, -1, 4.6), (1.0, 30, 13), lens=27), [
                L("NARR", "And then came the big one. At nine o'clock, Noah was in the square.")],
              {"NOAH": [("at", 6, 26, 0), ("walk", 0, [(1.0, 9)], 3.6, {"face": -0.2}), ("mood", 0, "smug")], "WARDEN_1": [("at", -20, 30, 1.2), ("walk", 0.8, [(-5, 20)], 6)], "WARDEN_2": [("at", 22, 34, -1.2), ("walk", 0.8, [(10, 22)], 6)], "X_a": [("at", -10, 18, 0.6), ("look", 0, "NOAH")], "X_b": [("at", 9, 14, -0.6), ("look", 0, "NOAH")]}, fn="found_noah", label="TRICK 8: TOO MANY NOAHS", fx=[("robo", 0.8, 2)]),
        ]),
        S("five2", "park_pink", [("NOAH", "NOAH_HOOD", {"ear": 1}), ("N_2", "NOAH_HOOD", {"ear": 1}), W1, W2], grade="cold", amb=[("birds", 0.2)], music=("heist", {"level": 0.9, "seed": 10, "join": 1}), beats=[
            B("park", cam("fix", (6.0, -6.6, 5.6), (-1.0, 8, 4.0), (4.6, -5.0, 5.2), (-1.0, 8, 4.0), lens=32), [
                L("NARR", "He was also in the park. Twice.")],
              {"NOAH": [("at", -7.0, 8.6, PI / 2), ("walk", 0, [(0.6, 7.4)], 3.4, {"face": 0.3}), ("mood", 0, "smug")], "N_2": [("at", 9.4, 10.6, -PI / 2), ("walk", 0, [(3.4, 9.6)], 3.0, {"face": 0.0}), ("mood", 0, "smug")], "WARDEN_1": [("at", -16, 16, 1.5), ("walk", 0.4, [(-5.4, 13.6)], 5.4, {"face": 0.6})], "WARDEN_2": [("hide", 0)]}, fx=[("robo", 0.4, 2)], tail=0.2),
            B("pigeon", cam("fix", (-3.0, -6.0, 4.0), (1.0, 14, 10.0), (-2.0, -5.0, 4.0), (1.0, 14, 10.5), lens=30), [
                L("NARR", "[chuckle] And also, somehow... he was a pigeon.")],
              {"NOAH": [("hide", 0)], "N_2": [("hide", 0)], "WARDEN_1": [("at", 0.6, 9.0, 0.3), ("look", 0, (3, 8, 12))], "WARDEN_2": [("at", 5.4, 10.4, 0.1), ("look", 0, (3, 8, 12))]}, fn="pigeon", fx=[("drone", 0, "end")], tail=0.6),
        ]),
        S("which", "tower", ["KANE"], grade="cold", music=("cold", {"level": 0.8, "seed": 12}), key=(170, (200, 220, 255)), beats=[
            B("real", cam("cu", "KANE", d=7.6, ang=16, lens=38, push=0.1), [
                L("KANE", "[angry] Which one is the real one?!", 0.6),
                L("SOLACE", "...All of them.", 0.3, room=1)],
              {"KANE": [("at", -0.6, 10.6, 0.2), ("mood", 0, "furious"), ("look", 0, (6.0, -4, 7.4)), ("g", "L0", "open", 1.2), ("mood", "L1", "fear")]}, tail=0.5),
        ]),
        # ------------------------------------------------------------ then who am I?
        S("suit", "center", [SUIT, "LEO", W1, "BAKER", ("X_b", "VIOLIN", X)], grade="cold", amb=[("room", 0.4)], key=(150, (220, 232, 255)), music=("tension", {"level": 0.8, "seed": 10}), beats=[
            B("in", cam("fix", (9.0, -11.0, 7.4), (0.0, 7, 3.8), (6.4, -8.6, 6.4), (0.4, 7, 3.9), lens=31), [
                L("NARR", "The real Noah was in the one place she would never look. Right beside her own Wardens.")],
              {"NOAH": [("at", -16, -4, 1.4), ("walk", 0, [(-4.6, 2.4)], 3.6, {"face": 2.0})], "WARDEN_1": [("at", 6.4, 8.4, -0.6), ("look", 1.6, "NOAH")], "LEO": [("sit", 0, 7.0, 0, 2.3), ("mood", 0, "blank")], "BAKER": [("sit", -9.0, 11.6, 0.2, 2.3), ("mood", 0, "blank")], "X_b": [("sit", 9.4, 11.6, -0.2, 2.3), ("mood", 0, "blank")]}, fx=[("robo", 0, 3)]),
            B("unit", cam("two", "NOAH", "WARDEN_1", d=9.6, lens=37, push=0.16), [
                L("WARDEN", "Unit number?", 0.8),
                L("NOAH", "...Seven.", 0.5),
                L("WARDEN", "I am unit seven.", 1.2),
                L("NOAH", "Then... who am I?", 1.1),
                L("WARDEN", "Calculating.")],
              {"NOAH": [("at", -2.6, 2.6, 1.1), ("look", 0, "WARDEN_1"), ("look", "L2e+0.4", None), ("look", "L3", "WARDEN_1")], "WARDEN_1": [("at", 2.4, 2.8, -1.1), ("look", 0, "NOAH"), ("look", "L3e+0.3", (0, -6, 9)), ("g", "L0", "hold", 1.0)]}, tail=0.6, fx=[("heart", 0, "L3")]),
            B("still", cam("fix", (0.0, -5.4, 5.6), (2.2, 3.4, 4.3), (0.4, -4.0, 5.2), (2.4, 3.4, 4.4), lens=35), [
                L("NARR", "He is still calculating.")],
              {"NOAH": [("walk", 0, [(-1.6, 5.4)], 3.4, {"face": 2.6})], "WARDEN_1": [("at", 2.4, 2.8, -0.4), ("look", 0, (0, -6, 9)), ("look", 1.2, (5, -6, 9))]}, tail=0.5, music=("playful", {"level": 0.5, "seed": 11})),
        ]),
        S("sorry", "center", [SUIT, "LEO", W1, "BAKER", ("X_b", "VIOLIN", X)], grade="cold", amb=[("room", 0.4)], key=(150, (230, 232, 250)), music=("sorrow", {"level": 0.85, "seed": 9}), beats=[
            B("leo", cam("two", "NOAH", "LEO", d=8.6, lens=38, push=0.14), [
                L("NOAH", "[whispering] Leo. Leo, it's me!", 0.6),
                L("LEO", "[happy] Hello. I am happy.", 0.8),
                L("NOAH", "[crying] I'm so sorry. Come on. We're going home.")],
              {"NOAH": [("at", -3.6, 4.6, 1.5), ("mood", 0, "worry"), ("look", 0, "LEO"), ("mood", "L1e", "cry"), ("g", "L2+0.6", "hold", 1.8)], "LEO": [("sit", 0, 7.0, 0, 2.3), ("mood", 0, "blank"), ("look", 0, None), ("look", "L1", "NOAH")], "WARDEN_1": [("at", 9, -9, 1.0)], "BAKER": [("sit", -9.0, 11.6, 0.2, 2.3), ("mood", 0, "blank")], "X_b": [("sit", 9.4, 11.6, -0.2, 2.3), ("mood", 0, "blank")]}, fn="helm_off"),
            B("jar", cam("two", "BAKER", "NOAH", d=8.6, lens=38, push=0.16), [
                L("NOAH", "I pressed the button. It was me. I brought you this.", 1.1),
                L("BAKER", "[whispering] ...Cinnamon?", 0.7),
                L("BAKER", "[crying] My grandmother was right.")],
              {"BAKER": [("sit", -9.0, 11.6, 0.5, 2.3), ("mood", 0, "blank"), ("look", 0, None), ("look", "L0e+0.3", (-7.0, 9.0, 4.4)), ("mood", "L1-0.3", "surprise"), ("mood", "L2-0.4", "cry"), ("look", "L2", "NOAH")], "NOAH": [("at", -5.4, 9.2, -1.5), ("mood", 0, "sad"), ("look", 0, "BAKER"), ("g", 0.6, "hold", "end"), ("mood", "L2", "happy")], "LEO": [("at", -1.6, 13.6, -0.6), ("mood", 0, "blank"), ("look", 0, "NOAH")], "X_b": [("sit", 9.4, 11.6, -0.2, 2.3), ("mood", 0, "blank")], "WARDEN_1": [("hide", 0)]}, fn="jar_gift", tail=1.4),
        ]),
        S("pizza", "center", [SUIT, "LEO", W1, "BAKER", ("X_b", "VIOLIN", X)], grade="red", amb=[("room", 0.4)], key=(150, (255, 214, 206)), music=("chase", {"level": 0.8, "seed": 8}), beats=[
            B("done", cam("fix", (1.6, -8.4, 5.6), (0.2, 4.6, 4.2), (1.0, -6.6, 5.4), (0.2, 4.6, 4.3), lens=30), [
                L("WARDEN", "I have finished calculating. You are not a Warden.", 0.15),
                L("NOAH", "[fear] Leo! Leo, get behind me!")],
              {"WARDEN_1": [("at", 6.2, 4.4, -PI / 2 + 0.4), ("walk", "L0", [(3.8, 4.0)], 2.4)], "NOAH": [("at", -3.0, 4.0, 0.7), ("mood", 0, "fear"), ("look", 0, "WARDEN_1"), ("look", "L1", (-6.4, 3.0, 5)), ("look", "L1+1.0", "WARDEN_1"), ("g", "L1", "hold_l", 2)], "LEO": [("at", -6.4, 6.8, 1.2), ("mood", 0, "blank"), ("look", 0, "WARDEN_1"), ("walk", "L1+0.5", [(-1.6, 6.6), (0.4, 4.4)], 4)], "BAKER": [("at", -9.6, 9.0, 1.2), ("mood", 0, "fear"), ("look", 0, "WARDEN_1")], "X_b": [("at", -11.6, 6.6, 1.2), ("mood", 0, "fear"), ("look", 0, "WARDEN_1")]}, fn="alarm_red", fx=[("alarm", 0, "end")], shake=0.4),
            B("like", cam("two", "LEO", "WARDEN_1", d=9.2, lens=38, push=0.16), [
                L("LEO", "[happy] Hello! Do you like pizza?", 1.4),
                L("WARDEN", "...Nobody has ever asked me that."),
                L("LEO", "[happy] You should try it!", 0.6)],
              {"LEO": [("at", -2.2, 4.0, 1.2), ("mood", 0, "blank"), ("look", 0, "WARDEN_1"), ("g", "L0", "open", 1.4)], "WARDEN_1": [("at", 2.4, 4.0, -1.2), ("look", 0, "LEO"), ("look", "L0e+0.5", (0, -8, 7))], "NOAH": [("at", -6.6, 7.6, 1.0), ("mood", 0, "surprise"), ("look", 0, "LEO")], "BAKER": [("hide", 0)], "X_b": [("hide", 0)]}, fn="alarm_red", tail=0.9, music=("playful", {"level": 0.55, "seed": 2})),
        ]),
        S("fear", "metro", CREW + ["LEO", ("X_a", "BAKER", X), ("X_b", "VIOLIN", X)], music=("hush", {"level": 0.75, "seed": 9}), **METRO, beats=[
            B("all", cam("cu", "ELIAS", d=8.6, ang=-20, lens=37, push=0.12), [
                L("ELIAS", "She took his fear. All of it.", 0.4),
                L("NOAH", "Will it come back?", 0.5),
                L("ELIAS", "I don't know, son.")],
              {"ELIAS": [("at", -1.4, 6.8, 0.4), ("mood", 0, "sad"), ("look", 0, "LEO"), ("look", "L1", (2.4, 0.0, 4.6))], "LEO": [("sit", -9.6, 10.4, 0.7, 2.0), ("mood", 0, "blank")], "NOAH": [("at", 2.6, 5.2, -1.2), ("mood", 0, "worry"), ("look", 0, "ELIAS")], "MARA": [("at", 3.4, 13.4, -0.4), ("mood", 0, "sad"), ("look", 0, "LEO")], "DAX": [("hide", 0)], "JUNO": [("hide", 0)], "X_a": [("at", 7.4, 13.8, -0.5), ("mood", 0, "sad")], "X_b": [("at", -4.6, 14.6, 0.2), ("mood", 0, "sad")]}),
            B("leo", cam("cu", "LEO", d=6.8, ang=14, lens=40, push=0.16), [
                L("LEO", "[happy] It's all right, Noah. Nothing is scary.")],
              {"LEO": [("sit", -9.6, 10.4, 0.4, 2.0), ("mood", 0, "blank"), ("look", 0, None)], "NOAH": [("hide", 0)], "ELIAS": [("hide", 0)], "X_b": [("hide", 0)]}, tail=0.6),
            B("me", cam("cu", "NOAH", d=6.6, ang=-14, lens=41, push=0.14), [
                L("NOAH", "[whispering] That's what scares me.", 0.5)],
              {"NOAH": [("at", 2.6, 5.2, -0.5), ("mood", 0, "sad"), ("look", 0, (-3.0, -1.0, 4.6)), ("look", "L0e+0.2", (0.4, -2, 2.6)), ("mood", "L0e+0.2", "down")], "MARA": [("at", 5.6, 9.4, -0.3), ("mood", 0, "sad"), ("look", 0, "NOAH")], "ELIAS": [("at", -1.4, 9.4, 0.3), ("mood", 0, "sad"), ("look", 0, "NOAH")], "LEO": [("hide", 0)]}, tail=1.8),
        ]),
        S("song", "metro", [NE, "LEO", "VIOLIN", "MARA", ("X_a", "BAKER", X), ("X_b", "ELIAS", X)], music=("violin", {"level": 1.1, "seed": 1}), **METRO, beats=[
            B("play", cam("fix", (6.6, -5.4, 6.0), (-0.6, 9, 4.0), (4.4, -3.4, 5.4), (-1.4, 9, 4.0), lens=33), [
                L("NARR", "That night, someone played a song that was not on the list.", 1.0)],
              {"VIOLIN": [("at", 0.6, 8.6, 0.1), ("mood", 0, "happy"), ("g", 0, "fiddle", "end")], "LEO": [("sit", -9.6, 10.4, 0.9, 2.0), ("mood", 0, "blank"), ("look", 0, "VIOLIN")], "NOAH": [("at", -6.4, 13.6, 0.7), ("mood", 0, "sad"), ("look", 0, "LEO")], "MARA": [("at", 4.6, 12.6, -0.5), ("mood", 0, "happy"), ("look", 0, "VIOLIN")], "X_a": [("at", 7.6, 11.4, -0.8), ("mood", 0, "happy"), ("look", 0, "VIOLIN")], "X_b": [("at", 7.0, 14.6, -0.5), ("mood", 0, "happy"), ("look", 0, "VIOLIN")]}, fn="violin"),
            B("pretty", cam("two", "LEO", "NOAH", d=8.8, lens=38, push=0.16), [
                L("LEO", "Noah? My eyes are wet. Is that a mistake?", 0.7),
                L("NOAH", "[whispering] No, Leo. That's not a mistake.")],
              {"LEO": [("sit", -9.6, 10.4, 0.7, 2.0), ("mood", 0, "neutral"), ("look", 0, "VIOLIN"), ("mood", "L0", "sad"), ("look", "L0", "NOAH")], "NOAH": [("at", -5.8, 10.8, -1.1), ("mood", 0, "sad"), ("look", 0, "LEO"), ("mood", "L0e", "surprise"), ("mood", "L1", "love"), ("g", "L1+0.4", "hold_l", "end")], "VIOLIN": [("at", 0.6, 8.6, -0.4), ("mood", 0, "happy"), ("g", 0, "fiddle", "end")]}, fn="violin", tail=1.3),
        ]),
        # ------------------------------------------------------------ live, in front of everybody
        S("hack", "metro", ["JUNO", NE, "MARA", "DAX"], music=("heist", {"level": 0.7, "seed": 12}), **METRO, beats=[
            B("mic", cam("cu", "JUNO", d=8.0, ang=-16, lens=38, push=0.1), [
                L("JUNO", "[happy] Channel one. The president's ear. In three, two, one...", 0.3)],
              {"JUNO": [("sit", 5.6, 9.6, 0.2, 2.0), ("mood", 0, "smug"), ("look", 0, (5.4, 7.4, 3.6)), ("g", 0, "type", 2.0), ("look", 2.0, "NOAH"), ("mood", "L0+1.8", "grin")], "NOAH": [("at", 1.0, 9.4, 0.9), ("mood", 0, "smug"), ("look", 0, "JUNO")], "MARA": [("at", 9.8, 12.4, -0.6), ("mood", 0, "happy"), ("look", 0, "JUNO")], "DAX": [("at", 3.0, 13.6, 0.0), ("mood", 0, "neutral"), ("look", 0, "JUNO")]}, fn="books", label="TRICK 9: THE PRESIDENT"),
        ]),
        S("live", "office_president", ["HALE"], grade="day", music=("playful", {"level": 0.7, "seed": 12}), key=(120, (255, 230, 206)), beats=[
            B("socks", cam("cu", "HALE", d=11, ang=0, lens=37, push=0.25, h=0.3), [
                L("JUNO", "I don't write my own speeches.", 0.2, room=1),
                L("HALE", "I don't write my own speeches!", 0.45),
                L("JUNO", "I don't even choose my own socks.", 0.2, room=1),
                L("HALE", "I don't even choose my own socks!", 0.5),
                L("HALE", "...Wait.")],
              {"HALE": [("sit", 0, 10.5, 0, 2.6), ("mood", 0, "happy"), ("look", 0, None), ("g", "L1", "open", 1.4), ("g", "L3", "hold", 1.4), ("mood", "L3e+0.1", "neutral"), ("mood", "L4", "surprise")]}, tail=1.1),
        ]),
        S("crowd", "plaza", [("X_a", "PASSER_1", X), ("X_b", "PASSER_2", X), ("X_c", "TEACHER", X), ("X_d", "KID_C", X), ("X_e", "OLDMAN", X)], args={"mode": "news"}, music=("playful", {"level": 0.7, "seed": 12, "join": 1}), **COLD, beats=[
            B("look", cam("fix", (4.4, 7.0, 4.6), (-0.6, 21, 4.0), (3.4, 9.0, 4.5), (-0.6, 21, 4.1), lens=32), [
                L("NARR", "And in the square, for the first time in years... people actually listened.")],
              {"X_a": [("at", -4, 20, 0.3), ("mood", 0, "blank"), ("mood", 1.0, "surprise"), ("look", 1.2, "X_b")], "X_b": [("at", 0.6, 21.5, 0.2), ("mood", 0, "blank"), ("mood", 1.4, "surprise"), ("look", 1.6, "X_a")], "X_c": [("at", 5.0, 24, 0.0), ("mood", 0, "surprise")], "X_d": [("at", 2.6, 19, 0.1), ("mood", 0, "joy"), ("g", 0.8, "laugh", 2)], "X_e": [("at", -8.4, 24, 0.4), ("mood", 0, "happy")]}),
        ]),
        S("poem", "office_president", ["HALE"], grade="day", music=("sorrow", {"level": 0.6, "seed": 1}), key=(120, (255, 226, 196)), beats=[
            B("quiet", cam("cu", "HALE", d=9.4, ang=-12, lens=38, push=0.2, h=0.2), [
                L("HALE", "Hello? What do I say now?", 0.9),
                L("NARR", "But Juno had switched off the microphone. For the first time in eleven years, there was nobody in his ear.")],
              {"HALE": [("sit", 0, 10.5, 0, 2.6), ("mood", 0, "fear"), ("look", 0, (4, 6, 9)), ("look", 1.4, (-4, 6, 8)), ("mood", "L1+1.5", "worry"), ("look", "L1+2.5", (0, 5, 3.9))]}),
            B("moon", cam("cu", "HALE", d=8.2, ang=10, lens=40, push=0.18, h=0.2), [
                L("HALE", "The moon is a window... that somebody forgot to close.", 1.0),
                L("HALE", "[whispering] I wrote that. Me.")],
              {"HALE": [("sit", 0, 10.5, 0, 2.6), ("mood", 0, "sad"), ("look", 0, (0, 5, 3.9)), ("look", "L0+0.5", (5, 2, 11)), ("mood", "L0e", "happy"), ("look", "L1", None), ("g", "L1", "hold", "end"), ("mood", "L1e", "love")]}, tail=2.2),
        ]),
        S("fired", "office_president", ["HALE", "KANE", W1], grade="cold", music=("cold", {"level": 0.9, "seed": 15}), key=(120, (220, 230, 255)), beats=[
            B("back", cam("fix", (9.0, -6.4, 7.4), (-0.6, 8.6, 5.0), (7.4, -4.8, 6.8), (-1.8, 8.4, 4.9), lens=31), [
                L("KANE", "Put it back in your ear, Mister President.", 0.8),
                L("HALE", "No. I don't think I will.")],
              {"HALE": [("sit", 0, 10.5, 0, 2.6), ("mood", 0, "worry"), ("look", 0, "KANE"), ("mood", "L1", "focus"), ("look", "L1+0.2", (4, -6, 5.6), 0.6)], "KANE": [("at", -13, 2, 1.3), ("walk", 0, [(-5.4, 6.0)], 4, {"face": 2.0}), ("mood", 0, "smug"), ("look", 0, "HALE"), ("g", "L0+0.3", "hold", 1.8)], "WARDEN_1": [("at", -14.5, -2, 1.3), ("walk", 0.3, [(-9.6, 2.6)], 4, {"face": 2.0})]}, fx=[("steps", 0, 1.8)]),
            B("need", cam("cu", "KANE", d=7.2, ang=-14, lens=40, push=0.16), [
                L("KANE", "Then she doesn't need you any more.", 0.9),
                L("KANE", "And neither do I.")],
              {"KANE": [("at", -5.4, 5.0, 0.3), ("mood", 0, "neutral"), ("look", 0, "HALE"), ("mood", "L1", "smug"), ("look", "L1", None)], "WARDEN_1": [("at", -10.6, 9.0, 0.7)], "HALE": [("at", 14, 14, 0)]}, tail=0.8),
        ]),
        # ------------------------------------------------------------ people begin to wake
        S("why", "class", ["TEACHER", ("KID", "KID_C", {}), ("KID2", "KID_D", {}), ("X_l", "KID_A", X), ("X_m", "KID_B", X)], grade="day", amb=[("room", 0.3)], music=("hope", {"level": 0.75, "seed": 1}), beats=[
            B("why", cam("fix", (-6.0, 12.6, 5.4), (0.4, 2.8, 3.2), (-4.4, 11.6, 5.0), (0.4, 2.8, 3.3), lens=32), [
                L("TEACHER", "Because Solace says so.", 0.4),
                L("KID", "[happy] Why?", 0.35),
                L("KID2", "[happy] Why?", 0.3, seed=3)],
              {"TEACHER": [("at", 7.4, 13.0, 0.4)], "KID": [("sit", 0.6, 3.4, PI, 1.7), ("mood", 0, "happy"), ("look", 0, (6, 13, 6)), ("g", "L1-0.2", "pointup", "end")], "KID2": [("sit", -4.6, 3.4, PI, 1.7), ("mood", 0, "happy"), ("look", 0, (6, 13, 6)), ("look", "L1", "KID"), ("look", "L2", (6, 13, 6)), ("g", "L2-0.2", "pointup", "end")],
               "X_l": [("sit", 5.6, 3.4, PI, 1.7), ("mood", 0, "happy"), ("look", 0, "KID"), ("g", "L2e", "pointup", "end")], "X_m": [("sit", -1.6, -1.6, PI, 1.7), ("mood", 0, "joy"), ("g", "L2e+0.2", "pointup", "end")]}, tail=0.5),
        ]),
        S("hug", "park_pink", ["ANNA", "BEN"], grade="day", amb=[("birds", 0.3)], music=("hope", {"level": 0.8, "seed": 1, "join": 1}), beats=[
            B("four", cam("fix", (3.6, -4.6, 5.0), (-0.6, 6.2, 4.0), (2.2, -3.4, 4.9), (-0.6, 6.2, 4.1), lens=36), [
                L("NARR", "Somebody hugged for four seconds. Then five. Then ten.")],
              {"ANNA": [("at", -2.0, 6.0, 1.3), ("mood", 0, "love"), ("g", 0, "hug", "end"), ("look", 0, "BEN")], "BEN": [("at", 0.4, 6.2, -1.3), ("mood", 0, "love"), ("g", 0, "hug", "end"), ("look", 0, "ANNA")]}, tail=0.4),
        ]),
        S("love", "dining", [("MUM", "FAM_MUM", {}), ("TEEN", "FAM_TEEN", {}), ("X_a", "FAM_DAD", X), ("X_b", "KID_D", X)], grade="lamp", amb=[("room", 0.3)], key=(150, (255, 214, 170)), music=("hope", {"level": 0.85, "seed": 1, "join": 1}), beats=[
            B("out", cam("cu", "TEEN", d=7.6, ang=16, lens=38, push=0.14), [
                L("TEEN", "Mum?", 0.5),
                L("TEEN", "I love you too.")],
              {"TEEN": [("sit", 4.4, 7.4, -1.0, 2.0), ("mood", 0, "worry"), ("look", 0, (3.4, 5.6, 3.6)), ("g", 0.1, "ear", 1.0), ("look", 1.4, "MUM"), ("mood", "L1", "happy")], "MUM": [("sit", -4.4, 7.4, 1.0, 2.0), ("look", 0, "TEEN")], "X_a": [("sit", -1.6, 11.0, 0.1, 2.0)], "X_b": [("sit", 1.8, 11.0, -0.1, 2.0)]}, fn="teen_out", lead=1.4, tail=1.0),
            B("mum", cam("cu", "MUM", d=6.8, ang=-16, lens=40, push=0.16), [
                L("NARR", "Two hundred and six became two thousand. And then... twenty thousand.")],
              {"MUM": [("sit", -4.4, 7.4, 1.0, 2.0), ("mood", 0, "surprise"), ("look", 0, "TEEN"), ("mood", 1.2, "love"), ("g", 1.0, "hold", 2.4)], "TEEN": [("sit", 4.4, 7.4, -1.0, 2.0)]}, tail=1.7),
        ]),
        # ------------------------------------------------------------ lessons
        S("lessons", "tower", ["KANE"], grade="cold", music=("cold", {"level": 1.0, "seed": 14}), key=(170, (200, 220, 255)), beats=[
            B("coin", cam("fix", (6.4, -4.6, 6.0), (-0.6, 9.4, 4.5), (4.6, -2.0, 5.6), (-0.4, 9.4, 4.6), lens=34), [
                L("KANE", "[angry] They beat you with a coin! With a sandwich! With a bag of rice!", 0.7),
                L("SOLACE", "They are not beating me, Victor.", 0.3, room=1)],
              {"KANE": [("at", -3.6, 10.6, 0.9), ("walk", 0, [(1.0, 9.4)], 3, {"face": 0.5}), ("mood", 0, "furious"), ("look", 0, (12, -3, 7.8)), ("g", "L0+1.4", "open", 2.2), ("mood", "L1", "angry")]}, shake=0.3),
            B("teach", cam("cu", "KANE", d=6.8, ang=18, lens=41, push=0.2), [
                L("KANE", "[angry] Then what do you call this?!", 0.8),
                L("SOLACE", "Lessons.", 1.0, room=1)],
              {"KANE": [("at", 1.0, 9.4, 0.3), ("mood", 0, "furious"), ("look", 0, (7, -2, 7.4)), ("mood", "L1", "surprise"), ("mood", "L1e+0.5", "smug"), ("look", "L1e+0.4", None)]}, tail=1.8),
        ]),
        S("step", "crossing", ["JUNO", W1, W2, W3], grade="cold", amb=[("city", 0.2)], music=("tension", {"level": 0.8, "seed": 12}), beats=[
            B("good", cam("fix", (2.4, 7.4, 4.5), (-6.0, 19, 5.9), (1.4, 9.0, 4.4), (-5.8, 19, 6.0), lens=31), [
                L("JUNO", "[happy] Still red! Good boys!", 0.6)],
              {"JUNO": [("at", -2.8, 27, 0), ("walk", 0, [(-3.4, 19.4)], 4.4, {"face": -1.0}), ("mood", 0, "joy"), ("look", 1.4, "WARDEN_2"), ("g", "L0+0.2", "wave", 1.4)], "WARDEN_1": [("at", -8.6, 15.4, PI / 2 - 0.4)], "WARDEN_2": [("at", -8.6, 18.2, PI / 2 - 0.4), ("look", 1.6, "JUNO")], "WARDEN_3": [("at", -8.6, 21, PI / 2 - 0.4)]}, fn="light", lead=0.8),
            B("foot", cam("fix", (-4.0, 14.4, 1.3), (-8.0, 18.2, 1.0), (-4.4, 14.8, 1.2), (-7.6, 18.2, 1.0), lens=34), [
                L("WARDEN", "Law twelve has been removed.", 0.4)],
              {"WARDEN_2": [("at", -8.6, 18.2, PI / 2), ("walk", "L0e-0.4", [(-6.0, 18.2)], 2.4)], "WARDEN_1": [("at", -8.6, 15.4, PI / 2), ("walk", "L0e", [(-6.0, 15.6)], 2.4)], "WARDEN_3": [("at", -8.6, 21, PI / 2)], "JUNO": [("at", -2.6, 20.6, -1.4)]}, fn="light", fx=[("thud", "L0e-0.05", 0.9)], tail=1.0),
            B("juno", cam("cu", "JUNO", d=7.2, ang=-12, lens=39, push=0.2), [
                L("JUNO", "[whispering] ...That's not fair.")],
              {"JUNO": [("at", -2.0, 19.4, -0.1), ("mood", 0, "surprise"), ("look", 0, "WARDEN_2"), ("mood", 0.7, "fear"), ("g", 0.4, "back", "end")], "WARDEN_2": [("at", -5.0, 18.7, 1.35)], "WARDEN_1": [("at", -8.0, 15.0, 1.0)], "WARDEN_3": [("at", -7.4, 22.6, 1.5)]}, fn="light", lead=0.7, tail=1.4, fx=[("heart", 0, "end")], music=("boom", {"level": 1.0})),
        ]),
    ])
