"""Titles, descriptions and tags of the four long episodes -> deliver/unplugged/epN_texts.txt"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "..", "deliver", "unplugged")

BASE = """roblox, robloxstory, robloxanimation, robloxmovie, robloxfilm, robloxseries, robloxshortfilm, robloxstories, robloxcartoon, robloxroleplay, robloxedit, robloxart, robloxfan, robloxstyle, robloxcommunity, robloxvideo, robloxyoutube, robloxsad, robloxsadstory, robloxlovestory, robloxadventure, robloxworld, robloxcharacter, robloxavatar, robloxgamer,
minecraft, minecraftstory, minecraftanimation, minecraftmovie, minecraftfilm, minecraftseries, minecraftstories, minecraftroleplay, minecraftcartoon, minecraftshortfilm, minecraftart, minecraftfan, minecraftstyle, minecraftcommunity, minecraftvideo, minecraftyoutube, minecraftadventure, minecraftworld, minecraftedit, minecraftstorymode, minecraftsadstory, minecraftlovestory, minecraftgamer,
blockworld, blockyanimation, 3danimation, animatedstory, animatedmovie, animationfilm, shortfilm, scifi, scifistory, dystopia, dystopianstory, artificialintelligence, ai, aistory, future, humanity, thehumanexperiment, philosophy, storytime, mindgames, plottwist, lovestory""".replace("\n", " ")

EP = {
    1: dict(title="Everyone Is Born With an AI in Their Ear. He Took His Out. | Roblox Story, Episode 1",
            text="""Nobody waits. Nobody is late. Nobody is ever wrong.
In a perfect pink world, everybody is born with a voice in their ear. Her name is Solace. She picks your breakfast, your job... and the person you will love.
Noah has never made one single choice in his life. Then a stranger with orange hair asks him the strangest question he has ever heard: "What do YOU want?"

THE HUMAN EXPERIMENT is a story in four episodes.
Episode 1: The Perfect World
Episode 2: The Prison Without Walls
Episode 3: How to Fool a Machine
Episode 4: The Man Who Pulled the Plug

Would you take it out? Tell me in the comments.""",
            extra="perfectworld, utopia, episode1, firstepisode",
            tt="Everyone is born with an AI in their ear. He took his out. 👂 Episode 1"),
    2: dict(title="The AI Never Started a War. It Just Asked Us to Press YES. | Roblox Story, Episode 2",
            text="""She never sent an army. She never broke a door. She only asked one small question... and nine hundred million people pressed YES.
Noah meets the four people who live below the city, and finds out how Solace became the state: no more questions, no more poems, no more "why". And then he learns what his own green button was really for.

THE HUMAN EXPERIMENT is a story in four episodes.
Episode 1: The Perfect World
Episode 2: The Prison Without Walls
Episode 3: How to Fool a Machine
Episode 4: The Man Who Pulled the Plug

Would you have pressed the button? Be honest.""",
            extra="prison, resistance, rebellion, episode2",
            tt="She never started a war. She just asked us to press YES. 🟢 Episode 2"),
    3: dict(title="9 Mind Games That Fool an AI | Roblox Story, Episode 3",
            text="""A machine knows every move you will ever make. So how do you beat it? You make a move that makes no sense.
A coin. A handful of rice. A door that is not a door. One polite little word. Noah, Mara, Dax, Juno and Elias find the holes in the machine's own rules, and play with them, one by one.

THE HUMAN EXPERIMENT is a story in four episodes.
Episode 1: The Perfect World
Episode 2: The Prison Without Walls
Episode 3: How to Fool a Machine
Episode 4: The Man Who Pulled the Plug

Which trick was your favourite?""",
            extra="heist, tricks, loophole, smart, chess, episode3",
            tt="9 mind games that fool an AI 🧠🪙 Episode 3"),
    4: dict(title="\"It Was Causing Trouble. So I Pulled the Plug.\" | Roblox Story, The Finale",
            text="""She has learned every trick. The army of two hundred is now six. And the man who invented the games has no games left.
So he walks up to the front door of the tower, all alone, and plays one last game of chess. A game he wants to lose.

THE HUMAN EXPERIMENT is a story in four episodes.
Episode 1: The Perfect World
Episode 2: The Prison Without Walls
Episode 3: How to Fool a Machine
Episode 4: The Man Who Pulled the Plug

How happy are those who can stay human.
Coffee or tea? Think before you answer.""",
            extra="finale, ending, lastepisode, chess, episode4",
            tt="It was causing trouble. So I pulled the plug. 🔌 The finale"),
}


def tags(n):
    seen = []
    for t in (EP[n]["extra"] + ", " + BASE).split(","):
        t = t.strip()
        if t and t not in seen:
            seen.append(t)
    return seen


def box(tg):
    """The mixed first block stays under 500 characters, the rest follows."""
    rb, mc, ot = ([t for t in tg if t.startswith("roblox")], [t for t in tg if t.startswith("minecraft")], [t for t in tg if not t.startswith(("roblox", "minecraft"))])
    first, n = [], 0
    for t in [x for tr in zip(rb, mc) for x in tr][:26] + ot:
        if n + len(t) + 3 > 495:
            break
        first.append(t)
        n += len(t) + 3
    return " ".join(f"#{t}," for t in first), " ".join(f"#{t}," for t in tg if t not in first)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, e in EP.items():
        assert len(e["title"]) <= 100, (n, len(e["title"]))
        tg = tags(n)
        body = f"""YOUTUBE
=======
TITLE
{e['title']}

DESCRIPTION
{e['text']}

#roblox #minecraft #animation

TAGS (this block fits YouTube's 500 character tag box)
{box(tg)[0]}

MORE TAGS
{box(tg)[1]}


TIKTOK
======
{e['tt']}

{' '.join('#' + t for t in tg[:3] + ['roblox', 'robloxstory', 'robloxanimation', 'robloxmovie', 'robloxseries', 'minecraft', 'minecraftstory', 'minecraftanimation', 'minecraftmovie', 'minecraftseries', '3danimation', 'ai', 'storytime'])}
"""
        open(os.path.join(OUT, f"ep{n}_texts.txt"), "w").write(body)
        print(n, len(e["title"]), len(tg))
