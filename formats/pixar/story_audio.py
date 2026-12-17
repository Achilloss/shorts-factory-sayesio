"""Voice + music + sfx for a Pixar-3D episode, plus the timeline the three.js scene and the encoder read.

    python formats/pixar/story_audio.py stories/ep3_yanlis_numara.py ep3
writes out/<slug>/audio.wav and out/formats/cine/<ep>_timeline.json
"""
import json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import make_story as M  # noqa: E402


def main(path, ep):
    st = M.load_story(path)
    M._ST = st
    out = os.path.join("out", st.SLUG)
    os.makedirs(out, exist_ok=True)
    scenes, total = M.build(st)
    for s in scenes:
        print(f"  {s['id']:9} {s['start']:6.2f}s  +{s['T']:.2f}s")
    print(f"total {total:.2f}s")
    M.mix_audio(scenes, total, os.path.join(out, "audio.wav"))
    chunks = M.caption_chunks(scenes)
    tl = dict(total=total, scenes=[dict(id=s["id"], start=s["start"], T=s["T"], part_t=s["part_t"],
                                        words=[dict(w=w["text"], t=w["t"], e=w["end"], part=w["part"], spk=w["spk"])
                                               for w in s["words"]]) for s in scenes],
              caps=[dict(text=c["text"], t=c["t"], end=c["end"]) for c in chunks],
              hook=list(getattr(st, "HOOK", ("", ""))), outro=list(getattr(st, "OUTRO", ("", ""))),
              slug=st.SLUG, title=st.TITLE)
    os.makedirs("out/formats/cine", exist_ok=True)
    json.dump(tl, open(f"out/formats/cine/{ep}_timeline.json", "w"), indent=1)
    with open(os.path.join(out, "description.txt"), "w") as fh:
        fh.write(f"{st.TITLE}\n\n{getattr(st, 'DESCRIPTION', '')}\n\n{st.HASHTAGS}\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
