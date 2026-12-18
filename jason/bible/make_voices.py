"""Voice audition: one in-character line per cast member, joined into one file."""
import asyncio, json, os, subprocess
import edge_tts
HERE = os.path.dirname(__file__)
B = json.load(open(os.path.join(HERE, "characters.json")))
LINES = {
 "jason": "Madam! You left this in the cab. It's all there, I counted it twice.",
 "ruth": "My boy counts his change and gives it back. That's how I raised him.",
 "ben": "Listen, I had the original. Had. Past tense, little brother.",
 "mark": "Relax, mate. The last page just says you received it. Sign and go.",
 "elena": "Mark, don't. Don't say a word.",
 "victor": "Did you get the signature?",
 "nina": "It's a clerical error, Jason. I'll look after your mum. Promise.",
 "leo": "I'll tell you how I cut the audio. But it wasn't my call.",
 "frank": "Son, we thought they'd sacked you too. Sit. Drink your tea.",
 "arthur": "My daughter described you very well. Now let me tell you why she needed a dead father.",
 "ellis": "They told me I'd be questioning the most honest man in London.",
 "celeste": "Relax. I lied to my partner too.",
}
async def go(cid, text, voice, rate, pitch, path):
    proxy = os.environ.get("HTTPS_PROXY")
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, proxy=proxy).save(path)
files = []
for cid, text in LINES.items():
    v = B["characters"][cid]["voice"]
    rate, pitch = (v["parts"]["1"] if "parts" in v else (v["rate"], v["pitch"]))
    p = os.path.join(HERE, "voices", f"{cid}.mp3")
    asyncio.run(go(cid, text, v["id"], rate, pitch, p))
    files.append(p)
lst = os.path.join(HERE, "voices", "list.txt")
open(lst, "w").write("".join(f"file '{os.path.basename(f)}'\n" for f in files))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",lst,"-af","apad=pad_dur=0.6","-c:a","libmp3lame","-b:a","160k",
                os.path.join(HERE,"voice_audition.mp3")], check=True, cwd=os.path.join(HERE,"voices"))
print("ok")
