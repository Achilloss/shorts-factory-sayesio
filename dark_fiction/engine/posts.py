"""Long YouTube and TikTok texts for the 20 episodes.

python3 engine/posts.py          rewrites the text part of every cpp/epNN/POST.md
python3 engine/posts.py --json   prints everything as JSON (used by the copy page)

Limits: YouTube ignores ALL hashtags above 60 on one video, a description holds
5000 characters and the tag field 500. TikTok takes 5 hashtags and 2200 characters.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "cpp"

BLOCK = """roblox minecraft robloxanimation minecraftanimation robloxstory minecraftstory robloxstories
minecraftstories robloxhorror minecrafthorror robloxshorts minecraftshorts robloxstyle minecraftstyle
scaryroblox scaryminecraft blockyanimation""".split()
COMMON = """shorts horrorstory creepystory horror horrorshorts storytime shortstory twistending mystery thriller
animation 3danimation animatedstory animatedshort shortfilm originalstory watchtillend viralshorts""".split()
FIELD = """roblox story, minecraft story, roblox animation, minecraft animation, roblox horror story,
minecraft horror story, scary story, plot twist, dark fiction, animated horror story, roblox style, minecraft style,
horror shorts, creepy story, 3d animation, twist ending""".replace("\n", " ").split(", ")

STYLE = ("🧱 ABOUT THE STYLE\nAn original blocky 3D animation for everyone who loves Roblox-style and Minecraft-style "
         "story videos. Every character, voice and piece of music belongs to this series. It was not made in Roblox or "
         "Minecraft and is not connected to either of them.")
SERIES = ("🎬 ABOUT THE SERIES\nDark Fiction is a set of 20 short stories with a twist at the end. Every episode has "
          "new characters, a new world and at least one clue hidden in plain sight. No episode needs another one, so "
          "you can start anywhere.\n\n🔔 Subscribe so you don't miss the next story, and send this one to a friend who "
          "always guesses the ending.")

# title, story, clue, question, episode hashtags, episode tags, tiktok caption, tiktok fifth hashtag
P = {}
P[1] = ("He's Blind. He Still Counted Three.",
"""A winter night, a cold and silent living room, and an old man sitting alone in the dark. Walter is blind. He has not seen a face in years, but he hears everything. When a masked burglar steps into his house, Walter does not scream and he does not run. He simply turns his head and says: "There are three of you."

The burglar does not believe him. He came alone. He is sure of it. But the old man has counted three sets of footsteps, and he has counted something else as well: "Only two of you are breathing."

The more the burglar shouts, the calmer Walter gets. Then the burglar looks into the black screen of the television, and the room behind him is not empty.""",
"Whose breath turns to fog in the cold room, and whose does not? The answer is on the screen long before Walter says it.",
"Would you have believed the old man, or would you have kept looking for the money?",
"ghoststory ghost homeinvasion blindman burglar haunted", "blind old man, ghost story, home invasion story, burglar story",
"""A blind old man hears a burglar in his house. He doesn't scream. He says: "There are three of you." The burglar swears he came alone. But Walter counted the footsteps, and then he counted the breathing. Look at the cold air in that room and watch whose breath you can see. 🥶 Did you catch it the first time?""", "ghoststory")
P[2] = ("His Parents Fought Over Him. So They Made Two.",
"""Eli is eight years old, and his parents want only one thing from each other: him. The court cannot cut one boy in half, so a laboratory offers another way. One glass cabin, one bright light, and two healthy boys walk out. One goes to Mom. One goes to Dad. Everybody gets what they wanted at last.

Almost everybody. Because when the lights go down, the technician opens the other door of the cabin, and somebody is still standing in there.

"They both get you," she tells him. And Eli asks the only question that nobody in that courtroom thought about: "Then who gets me?\"""",
"Read the file on the judge's desk in the courtroom. It tells you what is going to happen before anyone says a word about it.",
"Who is the real villain here: the lab, the court or the parents?",
"scifi clone clonestory custody family sadstory", "clone story, custody story, sci fi short, sad story",
"""Two parents. One boy. The court couldn't split him in half, so a lab made two. Both of them walked out healthy, and both parents got what they wanted. Then the technician opened the other door. 🧪 "They both get you." "Then who gets me?" Who do you blame for this one?""", "scifi")
P[3] = ("He Missed the Last Penalty on Purpose",
"""Giant silent ships hang over the stadium. The message is short: the winning nation will be chosen. Everybody believes the same thing, that the winners will live. The stands are praying. It all comes down to one last penalty.

The goalkeeper is shaking. "Please don't. I have two kids." The striker looks at him, and then he looks up at the stands. "So do I. They live in your country."

He can end it with one kick. Instead he puts the ball wide, and the whole other side of the stadium falls to its knees and thanks him. The goalkeeper holds him and cries: "You saved us. You saved all of us." Then the ships begin to move, and the voice from the sky explains what winning really means.""",
"Before the last kick, watch the light from the ships. Look at which stand it scans, and which one it does not care about.",
"You are standing at the penalty spot and your kids are in the other stand. Do you score or do you miss?",
"scifi football soccer penalty aliens dystopia", "last penalty, football story, alien ships, sci fi short",
"""One penalty decides which nation gets chosen. The keeper begs: "I have two kids." The striker answers: "So do I. They live in your country." So he misses on purpose, and everybody thanks him. Then the ships start to move. ⚽ Would you score or miss?""", "football")
P[4] = ("He Paid for Five Minutes With His Dead Mother",
"""There is a small shop where the walls are covered with photos of the dead. There is a counter, an owner with a ledger, and a door that opens for exactly five minutes. Daniel puts his money down and asks for one person: "I want my mother. Just five minutes."

The door opens, and there she is. She touches his face as if she were learning it by heart. "This time, eat your dinner. Okay?"

This time? Daniel stops. His mother shakes her head and says never mind. The clock runs out, he goes back through the door, and that is when the shop owner opens the ledger and asks the question that turns the whole story around: "How many is that now?\"""",
"Pause on the very first shot and look at every single photo on that wall. Then watch how often she checks her watch while she holds him.",
"If you had five minutes with someone you lost, who would you ask for and what would you say first?",
"sadstory emotional motherandson family scifi heartbreaking", "sad story, mother and son, five minutes with the dead, emotional story",
"""There is a shop where you can buy five minutes with someone who died. Daniel asks for his mother. She holds his face and says: "This time, eat your dinner." This time?! 🕯️ Look at the photos on the wall in the first shot, then watch it again. Who would you ask for?""", "sadstory")
P[5] = ("He Sat Alone at the Wedding, Watching the Clock",
"""The music is playing, the cake is huge, and everyone at this wedding is happy. Everyone except one man in an old mustard suit. He sits alone. No food, no friends, no small talk. He just keeps looking at his watch.

The groom walks over and asks the question every wedding guest gets: "Whose side are you on?" The answer is not what he expected. "The bride's. I'm her last husband."

Divorced? No. Three years ago he was sitting exactly where the groom is sitting now. And somebody tried to warn him too: "I didn't believe the one before me either." Across the room the bride cuts the first slice of cake, and the stranger begins to count.""",
"Look closely at the wedding cake, and then look at the other tables. He is not the only guest that nobody is serving.",
"A stranger tells you this at your own wedding. Do you eat the cake?",
"wedding weddingstory weddinghorror bride ghoststory creepy", "wedding horror, black widow story, creepy wedding, ghost story",
"""One guest sits alone at the wedding. No food, no friends, and he won't stop checking his watch. The groom asks whose side he's on. "The bride's. I'm her last husband." 💍 Then he starts counting: three, two... Look closely at the cake. Would you still eat it?""", "wedding")
P[6] = ("The Captcha Asked For Humans. He Picked His Mom. WRONG.",
"""It is late, the screen is glowing, and Leo only wants to get past one annoying captcha. "Select all squares with humans." Nine faces. Easy. He picks all nine, his own mother among them. WRONG. He tries again. WRONG again.

Then the webcam switches itself on. A tenth square appears, and the face inside it is his.

His mother comes in with a fresh cup of tea and asks why he never drinks it. Leo tells her what happened: "Mom. The computer says I'm not human." She does not even look surprised. She just says one quiet sentence, and after that nothing in this room looks the same.""",
"Count the cups on his desk. Then look at his eyes for the whole video and wait for him to do the one thing every human does.",
"Be honest: have you ever failed a captcha? How sure are you about yourself?",
"captcha scifi areyouhuman webcam computerhorror creepytech", "captcha story, are you human, computer horror, sci fi horror",
""""Select all humans." Leo picks nine faces, even his mom's. WRONG. He tries again. WRONG. Then the webcam adds one more square: him. 🟦 "Mom, the computer says I'm not human." Her answer is the scariest part. Count the cups on the desk and watch his eyes.""", "scifi")
P[7] = ("He Confessed to a Murder That Hasn't Happened Yet",
"""A man walks into the police station, holds out both wrists and says: "I killed my wife." The detective reaches for his pen. "When?" The man answers: "Tomorrow night. Eleven fifty-seven. In the kitchen, with the bread knife."

You cannot arrest someone for tomorrow, so the detective sends him home. "Go home, Mr. Hale. Sleep it off."

The next night everything happens exactly the way he described it, down to the minute. Now Mr. Hale is behind bars, shouting that he never did it, that he only saw it. It would be the perfect murder, with the perfect suspect. But one person asks him how he knew, and he should not have asked. "I didn't know. I saw your dream.\"""",
"Look at the photo standing on the detective's desk in the first scene. It answers a question nobody has asked yet.",
"When did you work out who did it: at the desk, in the kitchen or in the cell?",
"crimestory detective crime murdermystery premonition whodunit", "perfect murder, detective story, murder mystery, premonition",
"""He holds out his wrists. "I killed my wife." "When?" "Tomorrow night. Eleven fifty-seven." 🕚 The detective tells him to sleep it off. The next night it happens exactly like he said. So who did it? The answer is standing on the detective's desk in the very first scene.""", "mystery")
P[8] = ("He Found a Crack in the Sky. Then Something Looked Back.",
"""Sam is eight, he has a red bobble hat, and he has the best telescope on the street. One cold night he points it at the stars and sees something that should not be there. "Dad! The sky is broken!"

"Okay, let me see," says Dad, and bends down to the telescope. Then he goes very quiet. The crack is real. It is growing, and the stars around it are sliding like pieces of broken glass.

Behind the crack, something enormous opens its eye and looks straight back at them. Dad cannot move. Sam does what any friendly little boy would do. He waves. And far, far above him, somebody notices.""",
"At the start, look at the table next to the telescope. The whole story is sitting right there, small enough to hold in one hand.",
"If you found a crack in the sky, would you tell anyone or just stop looking up?",
"cosmichorror space telescope universe scifi stars", "cosmic horror, crack in the sky, space story, sci fi short",
"""Sam points his telescope at the stars and finds a crack. "Dad! The sky is broken!" His dad takes a look and goes quiet. Something is looking back. 🔭 So Sam waves at it. Look at the table next to the telescope before you watch it again.""", "cosmichorror")
P[9] = ("The Lift Says Only 1 Person Is Inside",
"""A jolt, a flicker, and the elevator stops between two floors. Two people are standing inside: Claire, who is expecting a baby, and Frank, an old man in a green suit. The little display on the wall says: 1 PERSON.

"There are two of us. The sensor's broken," says Frank. It has to be. But Claire puts one hand on her belly and asks quietly: "And what if it isn't?"

So they check. First her pulse. Then his. And in the silence that follows, both of them slowly understand who the display has been counting all along. This is one of the saddest stories in the series, and also the one with the most hope in it.""",
"Look for Claire and Frank in the elevator mirror. Watch it from the first second.",
"Was this a sad ending or a happy one for you?",
"elevator elevatorstory ghoststory sadstory emotional trapped", "elevator story, ghost story, sad story, trapped in elevator",
"""The elevator stops. Two people are standing inside, but the display says: 1 PERSON. "The sensor's broken." "And what if it isn't?" So they check their pulse. 🫀 Now look for them in the mirror. Sad ending or happy ending? I still can't decide.""", "ghoststory")
P[10] = ("At My Father's Funeral, My Phone Rang: DAD",
"""Rain, a small group of mourners, and a coffin going down into the ground. Owen is standing at the grave when his phone starts to ring. He looks at the screen, and the name on it is DAD.

He picks up. The voice is shaking: "Son! Don't let them bury it!" Owen can hardly speak. "Dad... you're dead." There is a short silence on the line. "No, son. Turn around."

At the gate of the cemetery stands his father, alive, phone at his ear, his eyes swollen from crying. And if his father is standing over there, then who is lying in the coffin, and why can Owen hear a phone ringing inside it?""",
"Watch the people at the funeral. Who are they hugging, and who does nobody look at, not even once?",
"Your phone rings and the name on the screen is someone you just buried. Do you pick up?",
"funeral phonecall cemetery ghoststory fatherandson sadstory", "funeral phone call, father and son, cemetery story, ghost story",
"""They are burying his father when his phone rings. The screen says: DAD. "Don't let them bury it!" "Dad... you're dead." "No, son. Turn around." 📱 Watch who everybody is hugging at that funeral. Would you have picked up?""", "ghoststory")
P[11] = ("Her Toy Lie Detector Went Red on One Answer",
"""Family dinner, and a silly little toy in the middle of the table: a lie detector. Green means true, red means lie. Lily is nine, and she wants to play.

"Do you love us?" Dad does not have to think. "More than anything in the world." GREEN. Then she asks the next one without blinking: "Are you my real dad?" An easy one. "Of course."

RED. The game is over. Dad stares at the light and asks the question he should have kept to himself: "Then... who am I?" Lily already knows the answer. She has had this conversation before. And then there are the voices from downstairs.""",
"Look carefully at Dad's face in the family photos on the wall, and count the plates on the table.",
"One question, one toy, only green or red. What would you never dare to ask at your own family table?",
"liedetector creepykid familysecret familydinner scifi family", "lie detector, creepy kid, family secret, sci fi horror",
"""Green means true. Red means lie. "Do you love us?" GREEN. "Are you my real dad?" "Of course." RED. 🚨 And then it gets much worse. Look at Dad's face in the photos on the wall and count the plates. Would you play this with your family?""", "creepykids")
P[12] = ("The Last Man On Earth Just Heard A Voice...",
"""Hundreds of marks on the wall. No people, no cars, no noise. Adam has been alone for so long that he has stopped talking. Then, one day, the old radio crackles and a woman's voice says: "I can hear you."

He shaves off his beard. He picks flowers. He runs through the ruins as fast as his legs will carry him, and there she is, standing in the open and waiting for him. They hold each other as if the world were starting again.

And she whispers into his ear: "Don't cry. They're watching." Then the sky switches on like the lights of a stadium, and the last two people on Earth find out that they were never alone.""",
"Look closely at the marks on his wall, and watch what he picks up together with the flowers. Then look at their hands at the end.",
"Do you think either of them meant it when they said I love you?",
"lasthuman lastmanonearth postapocalyptic scifi aliens survival", "last man on earth, last human, post apocalyptic story, alien story",
"""The last man on Earth hears a voice on the radio: "I can hear you." He shaves. He picks flowers. He runs to her. She hugs him and whispers: "Don't cry. They're watching." 📻 Then the sky switches on. Watch what he picks up with those flowers.""", "scifi")
P[13] = ("He Saved a Stranger. Then His Own Phone Buzzed.",
"""Thirty seconds on a countdown. A frightened boy, a silent crowd, and only one man who runs. Noah does not think about it. He grabs the boy's arm and holds on, although the boy is begging him not to: "Let go! Whoever saves me takes my place!"

"Don't be stupid!" Noah pulls him back, and the clock stops. The boy is safe. The crowd claps and cheers. For a moment he is the hero of the whole city.

Then a phone starts to buzz, and it is in Noah's own pocket. The clapping stops all at once. Every face in the crowd is looking at him now, and nobody moves. They all know the rule. He is the only one who did not.""",
"Count how many people move to help in the first seconds. Then ask yourself why the others are just standing there.",
"You know the rule. The clock is running. Do you still help?",
"countdown hero moraldilemma curse thrillerstory suspense", "countdown story, hero story, moral dilemma, short thriller",
"""Thirty seconds on the clock and only one man runs to help. The boy is safe. Everyone claps. Then a phone buzzes, and it's in HIS pocket. ⏳ Nobody claps any more. Count how many people moved in the first seconds. If you knew the rule, would you still help?""", "thriller")
P[14] = ("3 People Posed. The Photo Shows 4.",
"""A new house, a happy family, and an antique camera that came with it. Dad sets it up, everyone gets together, click. Three people posed for the picture. There are four people in it.

"But that's Grandma," says little Rose. Dad's face goes stiff. "Grandma died twenty years ago, sweetheart." Rose nods as if that were nothing new. "I know. She always stands behind you."

They take another photo, and the old woman is closer. Another one, and she is closer still. Dad breaks the camera, but the camera is not finished with him. It has one more picture to print, and there is something written on the back of it.""",
"There is one place in this house where Dad never goes. Find it, and you will know what he did.",
"An old camera comes with your new house. Do you keep it, sell it or throw it out of the window?",
"ghoststory hauntedcamera hauntedhouse creepyphoto grandma paranormal", "haunted camera, haunted house, ghost in photo, creepy photo",
"""Three people posed for the photo. There are FOUR in it. 📷 "But that's Grandma." "Grandma died twenty years ago, sweetheart." "I know. She always stands behind you." In every new photo she is closer. There is one place in the house Dad never goes. Did you find it?""", "ghoststory")
P[15] = ("He Laughed at a 30 Second Sentence",
"""Forty-seven victims. A courtroom full of families waiting for justice. The judge looks at prisoner 4471 and reads the sentence: "Thirty seconds in prison."

The families cannot believe it. Victor cannot believe it either. He laughs out loud. "Are you serious?" He still thinks it is a joke when they put the machine on his head and the clock starts.

A few seconds later he is not laughing any more. At thirty seconds the door opens, and a very old man with white hair crawls out and whispers something that only one woman in the room could know. "How long was it?" he asks. For the court it was half a minute. For him it was something else. And the judge has more than one file on the desk.""",
"Watch the mother in the front row at the moment he crawls out and speaks. Those words are not his.",
"Is this justice, or did the court become worse than he is?",
"scifi dystopia justice prison courtroom timestory", "prison sentence, justice story, dystopia, sci fi short",
"""47 victims. The judge gives him 30 seconds in prison. He laughs. Then the clock starts, and he stops laughing. After 30 seconds an old man crawls out. "How long was it?" "Thirty seconds." ⚖️ Watch the mother when he speaks. Is this justice or is it too much?""", "dystopia")
P[16] = ("My Son Talks to an Empty Chair",
"""Every afternoon little Sam sits down for tea with someone his mother cannot see. The cup moves. The chair moves. "Matt wants me to leave," says Sam. His mother tries to stay calm: "Tell him this is our house." Sam listens to the empty chair for a moment. "He says the same thing."

At night there are whispers in his room. "Matt... please don't forget me."

Then the picture changes. It is the same room, but the furniture is different, and somebody new is sitting there. From that moment on you will hear every line of this story in a completely different way.""",
"Look for a shadow in Sam's house. Any shadow at all, under a chair, a cup or a child.",
"Did you have an imaginary friend? And are you really sure which one of you was imaginary?",
"imaginaryfriend ghoststory sadstory emotional motherandson psychologicalhorror", "imaginary friend, psychological horror, sad ghost story, creepy kid",
"""Sam has tea with an empty chair every day. "Matt wants me to leave." "Tell him this is OUR house." "He says the same thing." 🪑 Then you see Matt's side of it. Look for one single shadow in Sam's house. Did you ever have an imaginary friend?""", "imaginaryfriend")
P[17] = ("He Survived Everything. Then Someone Came To Collect.",
"""Luke bends down to pick up a coin, and in that very second a bullet flies over his head. He laughs. "Lucky me!" He wins the lottery. He misses a flight, and that plane never arrives. His car is a wreck, and he climbs out without a scratch. Nothing in this world can touch him.

He throws his arms up and shouts at the sky: "Who loves me this much?!"

That night he comes home and gets an answer. Someone is sitting in his chair, in the dark, with Luke's own face and no colour left in it. "At birth, only one of us could live. I gave you my luck." And why has he come tonight, after all these years? Because luck was a loan.""",
"Do not watch Luke. Watch the crowds behind him, every single time he survives. Someone is always there.",
"Would you give your luck to someone you love, if you could never ask for it back?",
"luckiestmanalive lucky twins twinstory lottery fate", "luckiest man alive, twin story, lottery story, lucky man",
"""A bullet misses him. He wins the lottery. He walks away from a car crash. Nothing can touch the luckiest man alive. "Who loves me this much?!" That night, someone in his chair answers: "Me." 🍀 Now go back and check the crowd behind him every single time.""", "luckiestman")
P[18] = ("This Button Undoes Your Last Minute. Don't Press It.",
"""There is a small box with one button, lying on the sidewalk. Ethan spills his coffee, picks up the box and presses it. The coffee flies back into the cup. "Huh. It actually works."

So he uses it. For the coffee, for a bet, for every small mistake he makes. When a car comes straight at him, he presses it again and walks away. One minute back, every time, and it seems to cost nothing at all.

Then he hears footsteps behind him. A man in his jacket, with his face, hurt and covered in dust. And behind that man there is another one, and another one. "You thought you turned back time?" says the first. "You left us there.\"""",
"Look at the hand in the very first second of the video. Then look for that same hand again near the end.",
"One button, one minute back, and you know the price. What is the one minute you would still undo?",
"timeloop timetravel undobutton paradox scifi doppelganger", "time loop, time travel story, undo button, paradox",
"""One button. It undoes your last minute. Ethan uses it for a coffee, a bet and a car crash, and it costs him nothing. Then he turns around. 🔴 "You thought you turned back time? You left us there." Look at the hand in the very first second. Would you press it?""", "timeloop")
P[19] = ("He Paid a Stranger to Die for Him. She Signed First.",
"""Richard is rich, and Richard is dying. A private clinic offers him a way out: "The volunteer takes your disease. Their family receives ten million dollars." There is a contract on the table, and the name of the volunteer is blacked out. He hesitates for a moment. Then he asks where to sign.

He wakes up healthy. He goes home, and his wife runs to him with tears in her eyes: "I found the money for our son's treatment!"

He should be happy. But he never told her that there was money to begin with, and he never told her what happened to it. "How?" he asks. And before she answers, he already knows where he has seen that signature.""",
"Compare the signature on the contract with the handwriting on the note on the fridge.",
"Who made the bigger mistake: the one who kept quiet about the clinic, or the one who kept quiet about the money?",
"moraldilemma contract sadstory emotional family marriage", "moral dilemma, contract story, sad story, husband and wife",
"""A clinic can move your illness into a volunteer. Their family gets ten million dollars. He signs. He wakes up healthy. He goes home, and his wife is crying with joy: "I found the money for our son's treatment!" 🖊️ Now compare the signature with the note on the fridge.""", "sadstory")
P[20] = ("Her Phone Played a Video of Her Own Future",
"""Jade is alone in her room when a video starts to play on her phone. The girl in it has her hair, her hoodie, her headphones and her face. She looks as if she has not slept for weeks, and she is screaming: "Don't look behind you!"

Of course Jade looks. "You always look!" says the girl in the video. "Now someone will knock." And someone knocks.

"Your mom will call. Don't answer. That's not your mom." The phone rings. Every warning comes true, one after the other, and the girl on the screen gets more and more tired of saying them. How many times has she done this? And who is she really talking to? This one starts again exactly where it ends.""",
"Look at the reflection on the phone in the very first frame. That is not Jade's room.",
"Be honest: did you look behind you?",
"timeloop dontlookbehindyou creepyvideo cursedvideo phonehorror looping", "time loop, creepy video, don't look behind you, cursed video",
"""She opens a video and the girl in it is HER. "Don't look behind you!" She looks. "You always look! Now someone will knock." Knock, knock. 📱 Every warning comes true. Now look at the reflection in the very first frame. That is not her room. Did you look behind you?""", "timeloop")


def field(extra):
    """Tag field, 500 characters as YouTube counts them (a tag with a space gets quotes)."""
    out, size = [], 0
    for t in extra + FIELD:
        n = len(t) + (2 if " " in t else 0) + 1
        if t not in out and size + n <= 480:
            out.append(t); size += n
    return ", ".join(out)


def build(n):
    title, story, clue, ask, tags, words, tik, fifth = P[n]
    hashes = list(dict.fromkeys(["darkfiction", "scarystories", "plottwist"] + BLOCK + tags.split() + COMMON))
    line = " ".join("#" + h for h in hashes)
    desc = f"{story}\n\n🔁 WATCH IT TWICE\n{clue}\n\n💬 TELL ME IN THE COMMENTS\n{ask}\n\n{STYLE}\n\n{SERIES}\n\n{line}"
    full = f"{title} #shorts #darkfiction"
    tiktok = f"{tik}\n\n#roblox #minecraft #scarystory #plottwist #{fifth}"
    assert len(full) <= 100 and len(desc) <= 5000 and len(hashes) <= 55 and len(tiktok) <= 2200, n
    assert not re.search(r"[<>]", desc + full) and tiktok.count("#") == 5 and desc.count("#") == len(hashes), n
    return dict(n=n, title=full, description=desc, tags=field(words.split(", ")), tiktok=tiktok, hashtags=len(hashes))


if __name__ == "__main__":
    posts = [build(n) for n in range(1, 21)]
    if "--json" in sys.argv:
        print(json.dumps(posts, ensure_ascii=False)); sys.exit()
    for p in posts:
        f = ROOT / f"ep{p['n']:02d}" / "POST.md"
        head = f.read_text().split("**YouTube", 1)[0].rstrip()
        f.write_text(f"{head}\n\n**YouTube title**\n\n{p['title']}\n\n**YouTube description**\n\n```\n{p['description']}\n```\n\n"
                     f"**YouTube tags**\n\n{p['tags']}\n\n**TikTok**\n\n```\n{p['tiktok']}\n```\n")
        print(p["n"], "title", len(p["title"]), "description", len(p["description"]), "words", len(p["description"].split()),
              "hashtags", p["hashtags"], "tag field", len(p["tags"]), "tiktok", len(p["tiktok"]))
