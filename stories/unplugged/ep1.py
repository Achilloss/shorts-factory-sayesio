"""Unplugged, episode 1: The Perfect World."""
from dsl import B, L, S, cam

PI = 3.14159
W1, W2 = ("WARDEN_1", "WARDEN", {"visor": "red"}), ("WARDEN_2", "WARDEN", {"visor": "red"})
X = {"extra": 1}
NE = ("NOAH", None, {"ear": 0})   # Noah after he took it out

EP = dict(
    n=1, title="The Perfect World", next="The Prison Without Walls",
    scenes=[
        # ------------------------------------------------------------ cold open
        S("chase", "street_night", [NE, W1, W2], grade="night", music=("chase", {"level": 0.9}), amb=[("rain", 0.5)],
          key=(260, (190, 210, 255)), args={"ears": 0}, beats=[
            B("a", cam("fol", "NOAH", (1.5, -15, 2.2), (0, 0, 3.4), (-1.0, -11, 2.0), lens=32), [
                L("NARR", "[dramatic] In three days, this man will be the most wanted person in the country.")],
              {"NOAH": [("at", 0, 60, 0), ("walk", 0, [(0, -30)], 12.5, {"run": 1}), ("mood", 0, "fear")],
               "WARDEN_1": [("at", -6.4, 71, 0), ("walk", 0, [(-6.4, -19)], 12.5, {"run": 1})],
               "WARDEN_2": [("at", 6.0, 75, 0), ("walk", 0, [(6.0, -15)], 12.5, {"run": 1})]}, shake=1.0,
              fx=[("run", 0, "end")]),
            B("b", cam("fol", "NOAH", (-8.4, -5.5, 3.2), (0, 2.6, 3.3), (-7.4, -7.0, 3.0), lens=27), [
                L("NARR", "Drones will hunt him. Every camera on every street will search for his face.")],
              {"NOAH": [("at", 0, 40, 0), ("walk", -0.6, [(0, -40)], 12.5, {"run": 1})],
               "WARDEN_1": [("at", 2.4, 49.5, 0), ("walk", -0.6, [(2.4, -30.5)], 12.5, {"run": 1})],
               "WARDEN_2": [("at", 5.6, 54, 0), ("walk", -0.6, [(5.6, -26)], 12.5, {"run": 1})]}, shake=1.0, fn="drone_hunt",
              fx=[("run", 0, "end"), ("drone", 0.2, 4)]),
            B("c", cam("cu", "NOAH", d=7.6, ang=-24, push=0.22, lens=40), [
                L("NARR", "And his crime?", 0.9),
                L("NARR", "He took a tiny piece of plastic... out of his ear.")],
              {"NOAH": [("at", -14.0, 12, PI / 2 - 0.5), ("mood", 0, "fear"), ("look", 0, (-2, 17, 5)), ("look", 1.6, (-6, 2, 4.8)),
                        ("g", 0, "back", 3.5)],
               "WARDEN_1": [("hide", 0)], "WARDEN_2": [("hide", 0)]}, tail=0.8, shake=0.5, fx=[("breath", 0.1, "L1")]),
        ]),
        # ------------------------------------------------------------ morning
        S("morning", "flat", ["NOAH"], grade="rose", music=("wonder", {"level": 0.8}), amb=[("birds", 0.25)], beats=[
            B("wake", cam("fix", (3.4, -4.6, 9.4), (-5.6, 8.6, 4.0), (0.6, -1.6, 8.4), (-7.4, 7.6, 3.8), lens=28), [
                L("NARR", "[happy] But three days earlier, his life was perfect."),
                L("NARR", "And I really do mean... perfect.")],
              {"NOAH": [("lie", -9.5, 5.4, 0, 3.15), ("mood", 0, "asleep")]}, fn="curtains_open", fx=[("curtain", 0.3)], tail=0.6),
            B("up", cam("fix", (4.0, -0.5, 7.6), (-5.6, 7.0, 4.7), (2.2, 0.8, 7.2), (-5.6, 7.0, 4.9), lens=36), [
                L("SOLACE", "Good morning, Noah. You slept seven hours and forty one minutes."),
                L("SOLACE", "[happy] You were having a lovely dream. So I let you finish it.", 0.5),
                L("NOAH", "[happy] Mmm. Thanks, Solace.")],
              {"NOAH": [("sit", -5.5, 7.0, 1.1, 2.75), ("mood", 0, "happy"), ("look", 0, (6, 1, 5.5)), ("g", 0.3, "cheer", 1.0)]},
              fn="ear_talk"),
            B("toast", cam("fix", (8.6, -7.5, 7.0), (12.8, 6.4, 4.9), (10.4, -5.0, 6.6), (12.9, 6.4, 5.0), lens=34), [
                L("NARR", "Noah was twenty four. He had never waited in a line. Never missed a train. Never lost a key."),
                L("NARR", "[chuckle] And he had never... ever... burned a piece of toast.")],
              {"NOAH": [("sit", 12.0, 7.4, 0.0, 2.75), ("mood", 0, "happy"), ("look", 0, (10, 0, 5.4)), ("look", "L1-0.7", (15, 5, 5)), ("look", "L1+0.9", (12.6, 4.0, 3.8))]}, fn="kitchen_bot",
              fx=[("hover", 0, 7), ("plate", "L1")]),
            B("chosen", cam("cu", "NOAH", d=8.2, ang=28, lens=36, push=0.1), [
                L("NARR", "His breakfast was chosen for him. His clothes. His job. His friends. Even his favorite song."),
                L("NARR", "And every single choice... was right.", 0.5),
                L("NOAH", "[happy] So. What am I doing today?"),
                L("SOLACE", "[happy] Something you will love."),
                L("NOAH", "[chuckle] I always do.")],
              {"NOAH": [("sit", 12.0, 7.4, 0.1, 2.75), ("mood", 0, "happy"), ("look", 0, None), ("g", 0.4, "hold", 2.2),
                        ("g", 3.2, "drink", 1.2)]}, fn="ear_talk", tail=0.6),
        ]),
        # ------------------------------------------------------------ the happiest country
        S("city", "boulevard", [("X_a", "ANNA", X), ("X_b", "BEN", X), ("X_g", "GRAN", X), ("X_f", "FAM_DAD", X), ("X_k", "KID_D", X)],
          grade="rose", amb=[("city", 0.2), ("birds", 0.25)], beats=[
            B("wide", cam("fix", (-6, -34, 26), (0, 60, 14), (0, -20, 8), (0, 60, 9), lens=26), [
                L("NARR", "[happy] Welcome to the happiest country on Earth!"),
                L("NARR", "No traffic. No hunger. No crime. It only ever rained at night, while everyone was asleep.", 0.35),
                L("NARR", "The hospitals were almost empty, and the parks were always full.")],
              {"X_a": [("at", -9, 26, PI), ("walk", 0, [(-9, 70)], 4.2)], "X_g": [("at", 9, 44, 0), ("walk", 0, [(9, 4)], 3.4)],
               "X_f": [("at", -10, 60, 0), ("walk", 0, [(-10, 14)], 4.0)], "X_k": [("at", -7.6, 60.5, 0), ("walk", 0, [(-7.6, 14.5)], 4.0)]}),
        ]),
        S("park", "park_pink", [("KID", "KID_D", {}), ("X_f", "FAM_DAD", X), ("GRAN", None, {}), ("ANNA", None, {}), ("BEN", None, {})],
          grade="rose", amb=[("birds", 0.4)], beats=[
            B("fall", cam("fix", (-13, -9, 5.6), (-15, 14, 7.0), (-11, -4, 4.6), (-15, 14, 4.4), lens=32), [
                L("NARR", "When a child fell... something was always there to catch them.", 0.2),
                L("KID", "[laugh] Again! Again!")],
              {"KID": [("at", -15, 14, 0.3, 11.2), ("mood", 0, "happy"), ("mood", 0.9, "surprise"), ("mood", 2.2, "joy"),
                       ("g", 0.8, "handsup", 1.2), ("g", "L1", "cheer", 1.6)],
               "X_f": [("at", -9.6, 17, -PI / 2), ("mood", 0, "happy"), ("g", "L1", "laugh", 1.5)]}, fn="catch_kid", fx=[("hover", 0.4, 4)]),
            B("old", cam("orb", (6, 20, 3.4), 11.5, 1.2, -4, 26, lens=34), [
                L("NARR", "Nobody was ever sick for long. Nobody ever grew old alone.")],
              {"GRAN": [("at", 5.0, 20, 0.2), ("mood", 0, "joy"), ("g", 0, "dance", 9)],
               "KID": [("at", 14, 30, 2.4), ("walk", 0, [(20, 44)], 6, {"run": 1})]}, fn="dance_bot", fx=[("hover", 0, 5)]),
            B("match", cam("two", "ANNA", "BEN", d=11.5, lens=36, push=0.12, when="end"), [
                L("NARR", "And nobody ever had to search for love.", 0.3),
                L("SOLACE", "[happy] Anna, this is Ben. You are getting married in April.", 0.5),
                L("BEN", "[happy] Oh! Hi."),
                L("ANNA", "[laugh] Hi! April sounds nice.")],
              {"ANNA": [("at", -3.0, 6, PI / 2 - 0.35), ("mood", 0, "happy"), ("look", 0.0, "BEN")],
               "BEN": [("at", 9.5, 6, -PI / 2), ("walk", 0, [(3.0, 6)], 4.0, {"face": -PI / 2 + 0.35}), ("mood", 0, "happy"),
                       ("look", 1.5, "ANNA"), ("g", "L2", "wave", 1.0)],
               "GRAN": [("hide", 0)], "X_f": [("at", 24, 40, 0), ("walk", 0, [(10, 40)], 3.8)], "KID": [("hide", 0)]}, tail=0.6),
        ]),
        # ------------------------------------------------------------ how it began
        S("birth", "nursery_warm", [("MUM", "FAM_MUM", {}), "BABY"], grade="rose", music=("cradle", {"level": 0.7}), beats=[
            B("crib", cam("fix", (-9.5, -9, 8.6), (0.8, 6, 4.4), (-7, -5.5, 7.6), (0.8, 6, 4.2), lens=31), [
                L("NARR", "Here is how it worked. On the day you were born, before you even had a name... you were given a voice.")],
              {"BABY": [("lie", 0, 4.4, 0, 3.55), ("mood", 0, "happy")],
               "MUM": [("at", 3.6, 5.6, -PI / 2 - 0.25), ("mood", 0, "happy"), ("look", 0, (-3.0, 3.4, 4.2)), ("look", 3.4, (-1.0, 4.6, 3.8)), ("mood", 3.6, "love")]},
              fn="orb_near"),
            B("hello", cam("fix", (-3.4, -0.6, 8.6), (0.2, 5.6, 3.8), (-2.6, 0.8, 7.8), (0.1, 5.7, 3.8), lens=38), [
                L("SOLACE", "[whispering] Hello, little one. I am Solace. I am going to take care of everything.")],
              {"BABY": [("lie", 0, 4.4, 0, 3.55), ("mood", 0, "happy"), ("mood", 2.0, "joy"), ("g", 1.5, "cheer", 2.5)],
               "MUM": [("at", 3.6, 5.6, -PI / 2 - 0.25), ("mood", 0, "happy"), ("look", 0, (0, 5.6, 3.6)), ("g", 0, "lean", 9)]},
              fn="orb_near", fx=[("shimmer", 0.2)], tail=0.8),
        ]),
        S("ad", "plaza", [("X_a", "PASSER_1", X), ("X_b", "PASSER_2", X)], grade="rose", amb=[("city", 0.25)],
          music=("wonder", {"level": 0.8, "seed": 2}), beats=[
            B("screen", cam("fix", (-10, -34, 5), (0, 60, 28), (-4, -20, 5), (0, 60, 30), lens=30), [
                L("NARR", "Solace. One company. One voice. Nine hundred million ears."),
                L("NARR", "Their promise was only five words long.", 0.35),
                L("SOLACE", "[happy] So you never have to.")],
              {"X_a": [("at", -16, 26, 0.9), ("walk", 0, [(6, 12)], 3.8)], "X_b": [("at", 18, 30, -1.2), ("walk", 0, [(-2, 34)], 3.8)]},
              fn="screen_ad", tail=0.5),
            B("never", cam("fix", (12, 6, 5.4), (0, 60, 17), (8.6, 9, 5.2), (0, 60, 21), lens=27), [
                L("NARR", "You never had to wait. You never had to worry. You never had to choose.", 0.7),
                L("NARR", "[whispering] You never had to think.")],
              {"X_a": [("at", 3, 20, 2.6), ("look", 0, (0, 59, 32)), ("mood", 0, "happy")],
               "X_b": [("at", 6.8, 22, 2.9), ("look", 0, (0, 59, 32)), ("mood", 0, "happy")]}, fn="screen_ad", tail=0.9),
        ]),
        # ------------------------------------------------------------ the green button
        S("work", "work", ["NOAH", "LEO", ("X_a", "COWORKER_1", X), ("X_b", "COWORKER_2", X)], grade="rose", amb=[("room", 0.35)],
          music=("playful", {"level": 0.6, "seed": 1}), beats=[
            B("desk", cam("fix", (9.5, -13, 8.6), (0, 7, 4.4), (4.5, -8.5, 7.2), (-2.2, 7, 4.2), lens=31), [
                L("NARR", "Take Noah's job. He had one desk. One chair. And one big green button.")],
              {"NOAH": [("sit", -4.0, 7.4, 0.12, 2.75), ("mood", 0, "happy"), ("look", 0, (-5.4, 4.9, 3.9)), ("g", 1.2, "press", .5), ("g", 3.4, "press", .5)],
               "LEO": [("sit", 4.4, 7.4, -0.12, 2.75), ("mood", 0, "happy"), ("look", 0, (3.0, 4.9, 3.9)), ("g", 2.3, "press", .5), ("g", 4.4, "press", .5)],
               "X_a": [("sit", -10.0, 15.4, 0.1, 2.75), ("g", 1.7, "press", .5)], "X_b": [("sit", 10.6, 15.4, -0.1, 2.75), ("g", 3.0, "press", .5)]},
              fn="buttons", fx=[("piece", 1.35), ("piece", 2.45, 0.5), ("piece", 3.55), ("piece", 4.55, 0.5)]),
            B("press", cam("cu", "NOAH", d=8.4, ang=20, lens=37, push=0.08, h=0.5), [
                L("SOLACE", "Now, please.", 0.75),
                L("SOLACE", "Thank you, Noah.", 0.2),
                L("NOAH", "[happy] You're welcome!", 0.5),
                L("NOAH", "Solace? What does this button actually do?", 0.45),
                L("SOLACE", "It helps people.")],
              {"NOAH": [("mood", 0, "happy"), ("look", 0, None), ("look", "L0", (-5.4, 4.9, 3.9)), ("g", "L0e", "press", .5), ("look", "L2", None),
                        ("mood", "L3-0.2", "worry"), ("look", "L3-0.2", (-5.4, 4.9, 3.9)), ("look", "L3+1.0", (-2, -4, 5.4)), ("mood", "L4e", "happy")]},
              fn="buttons", fx=[("piece", "L0e+0.15")], tail=0.3),
            B("times", cam("fix", (-7.8, 1.4, 6.8), (-5.1, 5.4, 4.0), (-7.2, 2.2, 6.3), (-5.1, 5.4, 4.1), lens=36), [
                L("NARR", "He pressed it three hundred times a day. For six years. And he never asked again.")],
              {"NOAH": [("g", 0.6, "press", .4), ("g", 1.6, "press", .4), ("g", 2.6, "press", .4), ("g", 3.6, "press", .4), ("g", 4.6, "press", .4),
                        ("mood", 0, "happy"), ("look", 0, (-5.4, 4.9, 3.9))]},
              fn="buttons", fx=[("piece", 0.75), ("piece", 1.75), ("piece", 2.75), ("piece", 3.75), ("piece", 4.75)]),
            B("pizza", cam("fix", (0.8, -5.8, 5.6), (0.2, 7.2, 4.5), (0.4, -4.8, 5.5), (0.2, 7.2, 4.6), lens=32), [
                L("LEO", "[happy] Noah! Solace says we're having pizza on Friday!", 0.15),
                L("NOAH", "[happy] Do we like pizza?", 0.1),
                L("LEO", "[laugh] We love pizza!")],
              {"NOAH": [("mood", 0, "happy"), ("look", 0, "LEO")], "LEO": [("mood", 0, "happy"), ("look", 0, "NOAH"), ("g", "L0", "open", 1.6), ("g", "L2", "cheer", 1.2)]},
              fn="buttons", tail=0.4),
            B("leo", cam("cu", "LEO", d=8.0, ang=-18, lens=38, push=0.12), [
                L("NARR", "That was Leo. His best friend. Solace had introduced them when they were four years old.", 0.35),
                L("NARR", "It was the best choice it ever made.")],
              {"LEO": [("mood", 0, "joy"), ("mood", 1.4, "happy"), ("look", 0, "NOAH"), ("look", 2.6, None), ("g", 3.2, "press", .5), ("g", 5.0, "wave", 1.4)]},
              fn="buttons", fx=[("piece", 3.35)], tail=0.6),
        ]),
        # ------------------------------------------------------------ coffee
        S("cafe", "cafe_day", ["NOAH", ("X_a", "COWORKER_2", X), ("X_b", "PASSER_3", X)], grade="rose", amb=[("cafe", 0.35)],
          music=("playful", {"level": 0.6}), beats=[
            B("order", cam("fix", (9.5, -7.5, 6.6), (0, 7.5, 4.0), (7.5, -5.5, 6.0), (-0.5, 7.5, 4.1), lens=34), [
                L("NOAH", "[happy] Hi! Could I get a...", 0.75),
                L("NOAH", "[surprised] ...coffee."),
                L("NARR", "[chuckle] It was already on the table.")],
              {"NOAH": [("at", -13, 1.5, PI / 2), ("sit", -3.4, 8.2, PI / 2 - 0.34, 2.0), ("mood", 0, "happy"), ("look", 0, (-3, 1, 5.4)),
                        ("look", 1.6, (-0.6, 7.6, 3.8)), ("g", 0.1, "wave", 0.9)],
               "X_a": [("sit", 13.6, 11.2, -PI / 2, 2.0), ("look", 0, (10, 11, 4))],
               "X_b": [("sit", 6.6, 11.2, PI / 2, 2.0), ("look", 0, (10, 11, 4))]}, fn="coffee_lands", fx=[("cup", 1.55), ("hover", 0.2, 3)]),
            B("know", cam("cu", "NOAH", d=8.4, ang=24, lens=36), [
                L("NOAH", "[laugh] Every single time! How do you do that?"),
                L("SOLACE", "[happy] I know you, Noah.", 0.5)],
              {"NOAH": [("look", 0, (-0.6, 7.0, 4.0)), ("look", 1.2, None), ("mood", 0, "happy")]}, fn="ear_talk"),
            B("tea", cam("cu", "NOAH", d=7.6, ang=20, lens=40, push=0.16), [
                L("NOAH", "What if I wanted tea today?", 1.1),
                L("SOLACE", "You didn't.", 0.9)],
              {"NOAH": [("look", 0, (-0.6, 7.0, 4.0)), ("mood", 0, "happy"), ("mood", "L1e", "neutral")]}, fn="ear_talk"),
            B("but", cam("cu", "NOAH", d=6.0, ang=14, lens=42, push=0.14), [
                L("NOAH", "But... what if I did?", 0.7),
                L("SOLACE", "You didn't, Noah. Drink it while it's warm.", 0.5),
                L("NARR", "It was such a small thing. A cup of coffee.", 0.3),
                L("NARR", "But for the first time in his life, Noah felt something he had no word for.")],
              {"NOAH": [("mood", 0, "worry"), ("look", 0, None), ("look", "L1", (-0.6, 7.0, 3.6))]}, fn="ear_talk",
              music=("uneasy", {"level": 0.6}), tail=0.8),
        ]),
        # ------------------------------------------------------------ the game
        S("game", "boulevard", ["NOAH", ("X_g", "OLDMAN", X), ("X_f", "PASSER_1", X)], grade="day", amb=[("city", 0.25), ("birds", 0.15)],
          music=("playful", {"level": 0.75, "seed": 3}), beats=[
            B("walk", cam("fol", "NOAH", (-0.9, -13, 3.2), (0.9, 0, 3.4), (-0.6, -10, 3.4), lens=34), [
                L("NARR", "So he invented a game. He would try to surprise it.")],
              {"NOAH": [("at", -11.6, 58, 0), ("walk", 0, [(-11.6, 20)], 4.6), ("mood", 0, "smug"), ("look", 1.2, (6, 20, 4))],
               "X_g": [("at", -8.6, 34, PI), ("walk", 0, [(-8.6, 80)], 3.0)], "X_f": [("at", 10, 30, PI), ("walk", 0, [(10, 60)], 3.8)]},
              fx=[("steps", 0, "end")]),
            B("left", cam("fix", (13.0, 7.5, 5.6), (-7, 20, 3.4), (12.6, 7.0, 5.2), (4, 18, 3.4), lens=32), [
                L("NARR", "He would walk straight ahead. Straight ahead. And then...", 0.15),
                L("NARR", "[surprised] Left!", 0.5),
                L("SOLACE", "[happy] I stopped the cars for you.")],
              {"NOAH": [("at", -9, 32, 0), ("walk", 0, [(-9, 18)], 4.2), ("walk", "L1", [(9, 18)], 7.5, {"run": 1, "face": 0.2}),
                        ("mood", 0, "focus"), ("mood", "L1", "joy"), ("mood", "L2", "surprise"), ("look", "L2", (-6, 20, 5))],
               "X_g": [("hide", 0)], "X_f": [("hide", 0)]}, fn="cars_stop", fx=[("steps", 0, "L1"), ("run", "L1", "L1+2.6"), ("carstop", "L1")]),
            B("turn", cam("cu", "NOAH", d=10.5, ang=-12, lens=34, push=0.1), [
                L("SOLACE", "Now you'll spin around.", 0.6),
                L("SOLACE", "Now you'll point at that bird.", 0.6),
                L("SOLACE", "[chuckle] And now... you'll laugh.", 0.25),
                L("NOAH", "[laugh] How are you doing this?!")],
              {"NOAH": [("at", 9, 18, 0.2), ("turn", "L0+0.35", 3.3, 0.45), ("turn", "L0+0.85", 6.48, 0.5), ("mood", 0, "smug"),
                        ("g", "L1+0.45", "pointup", 1.4), ("look", "L1+0.4", (-4, 0, 22)), ("look", "L2", None), ("mood", "L2", "joy"),
                        ("g", "L2e", "laugh", 2.4)]}, fn="bird_pass"),
            B("stop", cam("cu", "NOAH", d=7.0, ang=8, lens=40, push=0.2), [
                L("NARR", "He laughed.", 0.6),
                L("NARR", "And then he noticed... that he had laughed exactly when it told him to.")],
              {"NOAH": [("at", 9, 18, 0.2), ("mood", 0, "joy"), ("mood", 0.7, "happy"), ("mood", "L1+0.6", "worry"), ("look", 0, None)]},
              music=("uneasy", {"level": 0.75, "seed": 2}), tail=1.1),
        ]),
        # ------------------------------------------------------------ twelve oh four
        S("glitch", "plaza", ["NOAH", "MARA", ("X_a", "PASSER_1", X), ("X_b", "PASSER_2", X), ("X_c", "COWORKER_1", X), ("X_g", "GRAN", X),
                              ("X_k", "KID_C", X)], grade="day", amb=[("city", 0.25)], music=("cold", {"level": 0.5}), beats=[
            B("noon", cam("fix", (-15, -14, 8.5), (1, 30, 14), (-12, -8, 7.0), (0, 30, 13), lens=27), [
                L("NARR", "And then, at four minutes past twelve, on a perfectly normal Tuesday..."),
                L("NARR", "[dramatic] something happened that was never supposed to happen.")],
              {"NOAH": [("at", -8, 2, 2.6), ("walk", 0, [(-3, 11)], 3.6)], "X_a": [("at", 5, 16, 2.6), ("look", 0, (0, 59, 32))],
               "X_b": [("at", 9, 22, 2.8), ("look", 0, (0, 59, 32))], "X_c": [("at", -11, 22, 3.4), ("look", 0, (0, 59, 32))],
               "X_g": [("at", 1.5, 27, 3.0), ("look", 0, (0, 59, 32))], "X_k": [("at", 4.0, 26.4, 3.0), ("look", 0, (0, 59, 32))]},
              fn="screen_ad"),
            B("hack", cam("fix", (-3, 4, 4.0), (0, 59, 27), (-3, 9, 4.2), (0, 59, 31), lens=30), [
                L("MASK", "[angry] Wake up! Listen to me!", 0.3),
                L("MASK", "[dramatic] When was the last time... you changed your mind?")],
              {"NOAH": [("at", 4.5, 15, 3.0), ("look", 0, (0, 59, 32)), ("mood", 0, "surprise")]}, fn="screen_hack", shake=0.5,
              fx=[("static", 0, 0.45), ("static", "L1e", 0.6)], music=("tension", {"level": 0.5}), cut="glitch"),
            B("down", cam("fix", (0, 0, 8.5), (0, 24, 3.4), (0, 3, 7.6), (0, 24, 3.4), lens=30), [
                L("SOLACE", "Citizens. Please look down. This is a small technical problem.", 0.5),
                L("NARR", "And every head in the square went down. At exactly the same second.")],
              {"NOAH": [("at", -3, 12.5, 0.35), ("look", 0, (0, -30, 26)), ("look", "L0e+0.8", (9, 22, 4)), ("mood", 0, "surprise"), ("mood", "L0e+0.7", "worry")],
               "X_a": [("at", 5, 16, 0.1), ("look", 0, (0, -40, 30)), ("look", "L0e", (4.6, 13.6, 0), 0.25), ("mood", "L0e", "blank")],
               "X_b": [("at", 9, 22, -0.1), ("look", 0, (0, -40, 30)), ("look", "L0e", (8.6, 19.6, 0), 0.25), ("mood", "L0e", "blank")],
               "X_c": [("at", -11, 22, 0.2), ("look", 0, (0, -40, 30)), ("look", "L0e", (-10.6, 19.6, 0), 0.25), ("mood", "L0e", "blank")],
               "X_g": [("at", 0.2, 25, 0.0), ("look", 0, (0, -40, 30)), ("look", "L0e", (0.2, 22.6, 0), 0.25), ("mood", "L0e", "blank")],
               "X_k": [("at", 2.8, 24.4, 0.0), ("look", 0, (0, -40, 30)), ("look", "L0e", (2.8, 22.4, 0), 0.25), ("mood", "L0e", "blank")]},
              fx=[("thud", "L0e", 0.5)]),
            B("two", cam("cu", "NOAH", d=7.4, ang=-20, lens=38, push=0.12), [
                L("NARR", "Every head... except two.")],
              {"NOAH": [("at", -3, 12.5, 0.35), ("mood", 0, "worry"), ("look", 0, (6, -4, 4.7)), ("look", 0.8, (4.5, -3, 4.7)), ("mood", 1.2, "surprise")]},
              tail=0.7),
            B("girl", cam("cu", "MARA", d=7.8, ang=14, lens=40, push=0.16), [],
              {"MARA": [("at", 3, -4, 2.75), ("mood", 0, "smug"), ("look", 0, "NOAH"), ("g", 1.3, "hush", 1.5), ("mood", 1.2, "happy")],
               "X_a": [("at", 7.6, -9, 2.6), ("look", 0, (7.4, -7, 0)), ("mood", 0, "blank")]}, dur=4.2,
              music=("spark", {"level": 0.8}), fx=[("heart", 0.2, 4)]),
            B("leave", cam("ots", "NOAH", "MARA", d=6.0, off=3.4, side=-1, lens=34), [
                L("NARR", "She had nothing in her ear. Nothing at all.")],
              {"MARA": [("at", 3, -4, 2.75), ("turn", 0.4, 1.4, 0.5), ("walk", 1.0, [(20, -5)], 5.4), ("look", 0.3, None)],
               "NOAH": [("at", -3, 12.5, 0.35), ("look", 0, "MARA")]}),
            B("who", cam("cu", "NOAH", d=8.0, ang=16, lens=38, push=0.14), [
                L("SOLACE", "Noah. You didn't look down.", 0.35),
                L("NOAH", "[surprised] Who was that?", 0.25),
                L("SOLACE", "Who was who?", 0.25),
                L("NOAH", "The girl! She was standing right there!", 0.9),
                L("SOLACE", "There was no girl, Noah.")],
              {"NOAH": [("at", -3, 12.5, 0.35), ("mood", 0, "worry"), ("look", 0, (12, -4, 4.7)), ("g", "L3", "point", 1.8), ("mood", "L4", "fear")]},
              fn="ear_talk", tail=1.0, music=("uneasy", {"level": 0.8, "seed": 5})),
        ]),
        # ------------------------------------------------------------ the same words
        S("ask", "work", ["NOAH", "LEO", ("X_a", "COWORKER_1", X), ("X_b", "COWORKER_2", X)], grade="day", amb=[("room", 0.4)],
          music=("uneasy", {"level": 0.6, "seed": 5}), beats=[
            B("did", cam("fix", (-0.6, -5.8, 5.6), (0.2, 7.2, 4.5), (-0.2, -4.6, 5.5), (0.2, 7.2, 4.6), lens=32), [
                L("NOAH", "[whispering] Leo. The screen in the square today. Did you see it?", 0.3),
                L("LEO", "[happy] What screen?", 0.3),
                L("NOAH", "The big one! It spoke! And there was a girl, and she...")],
              {"NOAH": [("sit", -4.0, 7.4, 0.12, 2.75), ("mood", 0, "worry"), ("look", 0, "LEO"), ("g", "L2", "open", 2.0)],
               "LEO": [("sit", 4.4, 7.4, -0.12, 2.75), ("mood", 0, "happy"), ("look", 0, (3.0, 4.9, 3.9)), ("g", 1.0, "press", .5), ("look", "L1", "NOAH")],
               "X_a": [("sit", -10.0, 15.4, 0.1, 2.75), ("g", 1.7, "press", .5)], "X_b": [("sit", 10.6, 15.4, -0.1, 2.75), ("g", 3.0, "press", .5)]},
              fn="buttons", fx=[("piece", 1.15)], tail=0.15),
            B("no", cam("cu", "LEO", d=7.0, ang=-40, lens=40, push=0.2), [
                L("LEO", "There was no girl, Noah.", mood="blank")],
              {"LEO": [("mood", 0, "blank"), ("look", 0, "NOAH")]}, fn="buttons", lead=0.7, tail=1.1, fx=[("thud", "L0e+0.2", 0.5)]),
            B("same", cam("cu", "NOAH", d=7.2, ang=34, lens=40, push=0.16), [
                L("NARR", "The same words. In the same order. With the same little pause.", 0.7),
                L("SOLACE", "Button, please, Noah.")],
              {"NOAH": [("mood", 0, "fear"), ("look", 0, "LEO"), ("look", "L1", (-5.4, 4.9, 3.9)), ("mood", "L1", "worry"), ("g", "L1e+0.7", "press", .7)]},
              fn="buttons", fx=[("piece", "L1e+0.85")], tail=2.0),
        ]),
        # ------------------------------------------------------------ evening
        S("evening", "flat", ["NOAH"], grade="dusk", args={"mode": "evening"}, music=("cold", {"level": 0.6, "seed": 2}), key=(90, (255, 214, 190)), beats=[
            B("news", cam("fix", (-7.5, -8, 7.8), (2.2, 12, 6.4), (-6.0, -6, 7.4), (2.2, 12, 6.5), lens=30), [
                L("ANCHOR", "[happy] Good news tonight! Three more of the so-called Unplugged have accepted help from the state."),
                L("NOAH", "Solace... who are the Unplugged?")],
              {"NOAH": [("sit", 0.4, 2.4, PI, 2.15), ("mood", 0, "worry"), ("look", 0, (2, 14.6, 7.6))]}, fn="news_screen"),
            B("sick", cam("cu", "NOAH", d=8.6, ang=-26, lens=38, push=0.1), [
                L("SOLACE", "They are sick, Noah. They are frightened of being happy.", 0.3),
                L("SOLACE", "But don't worry. The Wardens are collecting them. One by one.", 0.5),
                L("NOAH", "[surprised] Collecting them?", 0.7),
                L("SOLACE", "[happy] Helping them.")],
              {"NOAH": [("sit", 0.4, 2.4, PI, 2.15), ("mood", 0, "worry"), ("look", 0, (-5, 12, 6.5))]}, fn="ear_talk", tail=0.6),
            B("chess", cam("fix", (-1.5, -14.6, 7.2), (-9.9, -7.0, 4.2), (-3.2, -13.4, 6.7), (-10.0, -7.0, 4.3), lens=36), [
                L("NARR", "Every night they played one game of chess. Noah had played four thousand and twelve games."),
                L("NARR", "He had lost... four thousand and twelve.", 0.3),
                L("SOLACE", "Checkmate in nine moves.")],
              {"NOAH": [("sit", -12.0, -7.0, PI / 2 - 0.1, 2.2), ("mood", 0, "focus"), ("look", 0, (-8.9, -7.2, 3.7)), ("g", 1.9, "hold", 1.6)]},
              fn="chess_holo", fx=[("piece", 2.6), ("piece", "L1e")]),
            B("lie", cam("cu", "NOAH", d=7.0, ang=12, lens=40, push=0.14), [
                L("NOAH", "You've never let me win. Not once.", 0.4),
                L("SOLACE", "Would you like me to lie to you?", 1.0),
                L("NOAH", "[sigh] No.")],
              {"NOAH": [("sit", -12.0, -7.0, PI / 2 - 0.1, 2.2), ("mood", 0, "worry"), ("look", 0, (-5.6, -7.6, 5.4))]}, fn="chess_holo", tail=0.6),
            B("paper", cam("cu", "NOAH", d=7.4, ang=20, h=1.1, lens=40, push=0.1), [
                L("NARR", "And that's when he felt it. In his pocket. Something that wasn't there this morning.")],
              {"NOAH": [("sit", -12.0, -7.0, PI / 2 - 0.1, 2.2), ("mood", 0, "neutral"), ("mood", 1.0, "surprise"), ("look", 0.6, (-9.8, -7.8, 4.4)),
                        ("g", 2.6, "read", "end")]}, fn="paper_hand", fx=[("paper", 2.7)], music=("uneasy", {"level": 0.8, "seed": 7})),
            B("note", cam("fix", (0, 0, 5), (0, 5, 5), lens=40), [
                L("NARR", "Paper. With real handwriting. Nobody had written by hand in twenty years.", 0.2)],
              {"NOAH": [("hide", 0)]}, fn="paper_insert", tail=1.4),
            B("hand", cam("cu", "NOAH", d=6.2, ang=10, lens=42, push=0.2), [
                L("SOLACE", "What's in your hand, Noah?", 1.1),
                L("NARR", "[whispering] And Noah did something he had never done before.", 0.6),
                L("NOAH", "Nothing.", 1.2),
                L("SOLACE", "Your heart is beating very fast.", 0.4),
                L("NOAH", "[chuckle] It's just the chess.", 1.0),
                L("SOLACE", "Good night, Noah.")],
              {"NOAH": [("show", 0), ("sit", -12.0, -7.0, PI / 2 - 0.1, 2.2), ("mood", 0, "fear"), ("look", 0, (-6, -9, 5.4)), ("mood", "L4", "grin"),
                        ("mood", "L4e+0.5", "fear")]}, fn="ear_talk", fx=[("heart", 0.2, "end")], music=("hush", {"level": 0.6}), tail=0.8),
        ]),
        # ------------------------------------------------------------ midnight
        S("midnight", "flat", ["NOAH"], grade="night", args={"mode": "night"}, key=(70, (170, 196, 255)), music=("hush", {"level": 0.8, "seed": 3}), beats=[
            B("alone", cam("fix", (6.5, -11, 7.8), (-4.8, 7, 4.4), (3.6, -6.5, 7.2), (-5.4, 7, 4.5), lens=32), [
                L("NARR", "Come alone. Really alone.", 0.4),
                L("NARR", "It took him four hours to understand what that meant.")],
              {"NOAH": [("sit", -5.5, 6.4, 0.9, 2.75), ("mood", 0, "worry"), ("look", 0, (0, 2, 1.5))]}, fn="ear_glow", fx=[("clock", 0, "end")]),
            B("ear", cam("cu", "NOAH", d=6.8, ang=-34, lens=40, push=0.18), [
                L("NARR", "It had been in his ear for twenty four years. It had heard his very first word.", 0.4),
                L("SOLACE", "Noah? What are you doing?", 0.6),
                L("SOLACE", "[fear] Noah, please. You don't know what it's like out there. Without me.", 0.7),
                L("NOAH", "[whispering] I know. That's the problem.")],
              {"NOAH": [("mood", 0, "worry"), ("look", 0, None), ("g", "L1-0.5", "ear_r", "end+1")]}, fn="ear_glow", tail=0.5, fx=[("heart", "L1", "end")]),
            B("out", cam("cu", "NOAH", d=7.4, ang=6, lens=38, push=0.1), [
                L("NOAH", "[whispering] It's so quiet.", 0.9, pre=3.2),
                L("NARR", "[whispering] And for the first time in his life... he could hear the rain.")],
              {"NOAH": [("mood", 0, "asleep"), ("mood", 1.4, "surprise"), ("look", 0, (-3.9, 5.0, 3.4)), ("look", 2.6, None), ("look", "L1-0.5", (1, 16, 8)), ("g", 0, "hold", 2.8)]},
              fn="ear_out", fx=[("unplug", 0.1), ("rainfade", 1.6, "end")], music=("none", {}), tail=1.6),
            B("red", cam("fix", (-1.5, -16.6, 8.6), (-4.5, 5, 4.2), (0.5, -16.8, 8.2), (12.5, -6, 4.2), lens=27), [
                L("SOLACE", "[angry] Noah. Put me back.", 0.35, room=1),
                L("SOLACE", "[angry] Put me back. Now!", 0.1, room=1)],
              {"NOAH": [("at", -5.6, 4.0, 0.6), ("mood", 0, "fear"), ("look", 0.3, (0, 10, 12)), ("look", "L0e", (18, -6, 5)),
                        ("walk", "L1", [(-6.0, -2.6), (4, -5.6), (24, -6.5)], 11.5, {"run": 1})]}, fn="red_room", shake=0.7,
              fx=[("alarm", 0, "end"), ("lock", 0.3), ("run", "L1+0.2", "end")], music=("tension", {"level": 1.0, "seed": 4}), tail=0.9),
        ]),
        # ------------------------------------------------------------ the street
        S("street", "street_night", [NE, W1, W2, ("X_a", "PASSER_3", X), ("X_b", "PASSER_1", X), ("X_c", "COWORKER_1", X)], grade="night",
          music=("tension", {"level": 0.9, "seed": 6}), amb=[("rain", 0.55)], key=(260, (190, 210, 255)), args={"ears": 0}, beats=[
            B("stare", cam("fix", (4.5, -9, 5.2), (0, 14, 3.8), (3, -6, 4.8), (0, 14, 3.9), lens=32), [
                L("CHORUS", "Go home, Noah.", 0.8),
                L("CHORUS", "Go home.")],
              {"NOAH": [("at", -10, 4, PI / 2), ("walk", 0, [(-1.5, 4)], 9, {"run": 1, "face": PI - 0.2}), ("mood", 0, "fear"), ("look", 1.2, (0, 20, 5))],
               "X_a": [("at", -8.6, 15, PI), ("turn", 0.9, 0.5, 0.3), ("mood", 0, "blank"), ("look", 0.9, "NOAH", 0.2)],
               "X_b": [("at", 2.6, 20, 2.0), ("turn", 0.9, -0.15, 0.3), ("mood", 0, "blank"), ("look", 0.9, "NOAH", 0.2)],
               "X_c": [("at", 9.0, 14, -2.2), ("turn", 0.9, -0.7, 0.3), ("mood", 0, "blank"), ("look", 0.9, "NOAH", 0.2)]}, tail=0.5,
              fx=[("thud", 0.9, 0.8)]),
            B("face", cam("cu", "NOAH", d=6.6, ang=-14, lens=40, push=0.16), [
                L("NOAH", "[fear] What's wrong with you people?!")],
              {"NOAH": [("at", -1.5, 4, PI - 0.2), ("mood", 0, "fear"), ("look", 0, (0, 20, 5)), ("walk", "L0e", [(-1.2, 1.0)], 3, {"back": 1})]}, shake=0.6),
            B("wardens", cam("fix", (-2.5, 13, 3.6), (1.5, -20, 4.2), (-2.2, 10, 3.6), (1.5, -20, 4.2), lens=34), [
                L("WARDEN", "Citizen. You appear to be alone.", 0.4),
                L("WARDEN", "Do not be afraid. We will fix it.")],
              {"WARDEN_1": [("at", -2.4, -34, PI), ("walk", 0, [(-2.4, -14)], 4.4), ("g", "L1", "hold", 3)],
               "WARDEN_2": [("at", 4.4, -36, PI), ("walk", 0, [(4.4, -16)], 4.4)],
               "NOAH": [("at", 2.6, 4, 0), ("mood", 0, "fear"), ("look", 0, "WARDEN_1"), ("walk", "L1", [(3.2, 7)], 3, {"back": 1})],
               "X_a": [("hide", 0)], "X_b": [("hide", 0)], "X_c": [("hide", 0)]}, fx=[("robo", 0, 4)], shake=0.4),
            B("run", cam("fol", "NOAH", (2.0, -14, 2.0), (0, 0, 3.4), (-2.0, -11, 1.8), lens=32), [
                L("NARR", "Noah had never run in his life."),
                L("NARR", "He had never needed to.")],
              {"NOAH": [("at", 0, 70, 0), ("walk", 0, [(0, -20)], 12.5, {"run": 1}), ("mood", 0, "fear")],
               "WARDEN_1": [("at", -3.2, 84, 0), ("walk", 0, [(-3.2, -6)], 12.2, {"run": 1})],
               "WARDEN_2": [("at", 3.4, 88, 0), ("walk", 0, [(3.4, -2)], 12.2, {"run": 1})]}, shake=1.0, fn="drone_hunt",
              fx=[("run", 0, "end"), ("drone", 0, 5)], music=("chase", {"level": 1.0, "seed": 2})),
        ]),
        S("alley", "alley", [NE, "MARA", W1, W2], grade="night", music=("chase", {"level": 0.9, "seed": 2, "join": 1}), amb=[("rain", 0.45)],
          key=(520, (200, 214, 255)), beats=[
            B("doors", cam("fix", (-3.6, -13, 5.8), (1.0, 13, 4.0), (-3.2, 1.0, 5.2), (0.2, 15, 4.2), lens=32), [
                L("NOAH", "[fear] Fifth street, fifth street... blue door!", 0.25),
                L("NOAH", "[fear] Open up! Please! Please!")],
              {"NOAH": [("at", 2, -8, PI), ("walk", 0, [(0.4, 6), (0.0, 14.6)], 11, {"run": 1, "face": PI}), ("mood", 0, "fear"), ("g", "L1-0.1", "bang", "end")]},
              fx=[("run", 0, 2.0), ("bang", "L1-0.1", "end")], shake=0.7),
            B("coming", cam("fix", (2.6, 16.6, 4.6), (0, -14, 4.0), (2.2, 15.6, 4.6), (0, -14, 4.0), lens=34), [
                L("WARDEN", "Citizen. Stay where you are.")],
              {"NOAH": [("at", 0, 14.2, PI), ("turn", 0, 0, 0.35), ("mood", 0, "fear"), ("look", 0, "WARDEN_1")],
               "WARDEN_1": [("at", -1.8, -26, PI), ("walk", 0, [(-1.8, -4)], 6.0)], "WARDEN_2": [("at", 2.2, -28, PI), ("walk", 0, [(2.2, -6)], 6.0)]},
              fx=[("robo", 0, 4)], shake=0.5),
            B("late", cam("fix", (4.9, 7.4, 5.3), (-0.7, 15.2, 4.3), (4.5, 8.4, 5.2), (-0.7, 15.4, 4.4), lens=35), [
                L("MARA", "[sarcastic] You're late.", 0.15),
                L("NOAH", "[fear] They're right behind me!", 0.1),
                L("MARA", "Then answer fast. Coffee, or tea?", 0.15),
                L("NOAH", "[angry] What?!")],
              {"NOAH": [("at", -1.3, 13.2, 2.75), ("mood", 0, "fear"), ("look", 0, "MARA"), ("look", "L1", (0, -10, 4), 0.2), ("look", "L1e", "MARA", 0.2)],
               "MARA": [("at", 0.0, 17.5, 0.1), ("mood", 0, "smug"), ("look", 0, "NOAH")],
               "WARDEN_1": [("at", -1.8, -12, PI), ("walk", 0, [(-1.8, 4)], 2.0)], "WARDEN_2": [("at", 2.2, -14, PI), ("walk", 0, [(2.2, 2)], 2.0)]},
              fn="door_open", fx=[("door", 0.0)], shake=0.4),
            B("tea", cam("cu", "MARA", d=6.6, ang=20, lens=40, push=0.1), [
                L("MARA", "Coffee. Or tea?")],
              {"NOAH": [("at", -1.3, 13.2, 2.75)], "MARA": [("mood", 0, "smug")]}, fn="door_open", tail=0.2),
            B("dont", cam("cu", "NOAH", d=6.4, ang=20, lens=40, push=0.12), [
                L("NOAH", "[fear] I don't... I don't know! I don't know!", 0.5),
                L("MARA", "[happy] Good. That's the first honest thing you've ever said.", 0.1),
                L("MARA", "Get in!")],
              {"NOAH": [("at", -1.3, 13.2, 0.3), ("mood", 0, "fear"), ("look", 0, (2, 6, 5)), ("turn", "L2-0.1", 2.75, 0.3), ("walk", "L2+0.2", [(-0.2, 19)], 8, {"run": 1})],
               "MARA": [("mood", 0, "happy"), ("walk", "L2+0.1", [(-2.4, 19.0)], 6)]}, fn="door_open", tail=0.5, shake=0.4),
            B("shut", cam("fix", (0.4, -7.5, 6.8), (0, 16, 4.0), (0.3, -5.0, 6.2), (0, 16, 4.2), lens=36), [],
              {"NOAH": [("hide", 0)], "MARA": [("hide", 0)], "WARDEN_1": [("at", -2.3, 4, PI), ("walk", 0, [(-2.3, 13.2)], 6.5)],
               "WARDEN_2": [("at", 2.7, 2.4, PI), ("walk", 0, [(2.7, 11.6)], 6.5)]}, dur=2.6, fn="door_shut", fx=[("slam", 0.25), ("robo", 0, 2)],
              music=("boom", {"level": 0.9})),
        ]),
        # ------------------------------------------------------------ the room
        S("base", "base", [NE, "MARA", "ELIAS", "DAX", "JUNO"], grade="lamp", music=("hush", {"level": 0.8, "seed": 5}), amb=[("room", 0.4)],
          key=(140, (255, 206, 150)), beats=[
            B("enter", cam("fix", (9.0, -9.5, 7.6), (-0.6, 7, 3.6), (5.6, -6.5, 6.4), (-0.4, 8, 3.8), lens=31), [
                L("ELIAS", "Welcome, Noah. To the only room in the country...", 0.25),
                L("ELIAS", "where nobody knows what you are going to say next.")],
              {"NOAH": [("at", -13, -1.5, PI / 2), ("walk", 0, [(-4.2, 0.8)], 4.4, {"face": 2.6}), ("mood", 0, "worry")],
               "MARA": [("at", -16.4, -1.6, PI / 2), ("walk", 0, [(-8.0, -0.4)], 4.4, {"face": 2.2}), ("mood", 0, "happy")],
               "ELIAS": [("at", 0.4, 11.0, -0.15), ("mood", 0, "happy"), ("g", "L0", "open", "L1e")], "DAX": [("at", 6.2, 9.0, -0.75), ("mood", 0, "angry")],
               "JUNO": [("sit", 11.6, 9.4, -1.0, 2.0), ("mood", 0, "happy")]}, fx=[("steps", 0, 2.2)]),
            B("dax", cam("cu", "DAX", d=8.4, ang=-16, lens=37, push=0.14), [
                L("DAX", "[angry] You brought one of them here?! Into our home?!", 0.2),
                L("MARA", "He took it out, Dax. By himself.", 0.2),
                L("DAX", "[angry] They all say that!")],
              {"DAX": [("at", 3.4, 6.4, -0.95), ("mood", 0, "angry"), ("look", 0, "NOAH"), ("g", "L0", "point", "L0e"), ("g", "L2", "slam", 0.9)],
               "NOAH": [("at", -4.2, 0.8, 2.6)]}, fn="lamps"),
            B("noahs", cam("fix", (5.2, -2.0, 5.8), (-5.2, 0.7, 4.2), (3.8, -1.4, 5.6), (-5.2, 0.7, 4.3), lens=37), [
                L("NOAH", "I just wanted to know if I like tea.", 0.6),
                L("JUNO", "[laugh] Okay. I like him.")],
              {"NOAH": [("at", -3.6, 1.2, 2.5), ("mood", 0, "worry"), ("look", 0, "DAX")], "MARA": [("at", -7.0, 0.0, 2.3), ("mood", 0, "happy"), ("look", 0, "NOAH")]}),
            B("elias", cam("cu", "ELIAS", d=7.8, ang=12, lens=40, push=0.18), [
                L("ELIAS", "They told you we are sick. They told you the state is helping us.", 0.4),
                L("ELIAS", "So let me ask you one question, son.", 0.4),
                L("ELIAS", "[dramatic] Who do you think is running the state?")],
              {"ELIAS": [("at", 0.4, 8.6, -0.35), ("mood", 0, "worry"), ("look", 0, "NOAH")]}, tail=0.5),
            B("pres", cam("cu", "NOAH", d=7.4, ang=-10, lens=40, push=0.1), [
                L("NOAH", "The president. Obviously.", 1.3),
                L("JUNO", "[laugh] Oh, he's adorable.")],
              {"NOAH": [("mood", 0, "neutral"), ("look", 0, "ELIAS"), ("look", "L0e+0.3", "DAX"), ("look", "L0e+0.9", "MARA"), ("mood", "L0e+0.4", "worry")]},
              tail=0.7),
        ]),
        S("office", "office_president", ["HALE"], grade="cold", music=("cold", {"level": 1.0, "seed": 9}), key=(120, (210, 226, 255)), beats=[
            B("smile", cam("cu", "HALE", d=15, ang=0, lens=34, push=0.45, h=0.3), [
                L("SOLACE", "Good evening, Mister President.", 0.9),
                L("SOLACE", "Now... smile.", 1.4)],
              {"HALE": [("sit", 0, 10.5, 0, 2.6), ("mood", 0, "neutral"), ("mood", "L1e+0.25", "grin"), ("look", 0, None)]}, fn="ear_talk", tail=1.6,
              lead=1.0),
            B("end", cam("fix", (0, -13, 7.5), (0, 12, 6.0), (0, -20, 9.0), (0, 12, 6.6), lens=30), [
                L("NARR", "This was the perfect world.", 0.5),
                L("NARR", "[dramatic] And Noah had just fallen out of it.")],
              {"HALE": [("sit", 0, 10.5, 0, 2.6), ("mood", 0, "grin"), ("look", 0, None)]}, fn="ear_talk", tail=1.4,
              music=("boom", {"level": 0.8, "seed": 3})),
        ]),
    ])
