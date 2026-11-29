# Daily run — instructions for the scheduled Claude session

Goal: produce ONE new Top-10 countdown video per day and deliver it to the owner as a file.
Work in this repository. Do not ask questions; make sensible calls and report them.

## 1. Setup
```
pip install -q -r requirements.txt
```
`ffmpeg` must be on PATH. The network must allow commons.wikimedia.org, thumb.wikimedia.org,
upload.wikimedia.org and speech.platform.bing.com.

## 2. Pick the topic
- Take the first topic in `topics/IDEAS.md` that has no `topics/<slug>.json` yet (the table's
  `slug` column).
- If every idea is done, add 10 fresh ideas to `IDEAS.md` and take the first one. Mix World
  Cup, Champions League and general football. Each idea needs a surprising #1. Never repeat
  a topic that already has a JSON.

## 3. Research — accuracy matters more than anything
- Verify every number with current web sources; today's date matters, because records change.
- Use at least two sources. If they disagree or you cannot confirm a figure, pick a different
  entry, or phrase it so it stays true, and note it in `data_as_of`.
- Ties: order sensibly and keep it fair. Never invent a stat.

## 3b. Every person must have a real photo
Each photo must show that person alone, face clearly visible, and be checked by eye (extract a frame per
scene and look). No group/team shots, no back views, no tiny far-away figures.

Before choosing a list about people, search Wikimedia Commons for each of the 10 names. If anyone has
no free photo, pick another topic. A person shown with a generic image blocks publishing.

## 4. Write `topics/<slug>.json`
Copy the structure of `topics/wc_top_scorers.json`.

| Field | Rule |
|---|---|
| `hook.say` | One curiosity question plus a teaser, at most ~12 words. |
| `hook_title` | 2–4 words, shown under "TOP 10". |
| `items` | Ranks 10 → 1, in that order. |
| `say` | Commas, not periods (periods make long pauses). Shape: `"Number ten, <Name>, <stat>, <short fact>."` Write numbers and years as words, e.g. "twenty eighteen". |
| `show` | Same words for the captions, with digits and accents, e.g. "2018", "Müller". |
| `stat` | A short chip such as `"11 GOALS"` or `"€222M"`. |
| `image_queries` | 2–3 Wikimedia Commons searches. |
| `must` | Lowercase substrings that must appear in the file name or description. |
| `exclude` | Substrings that block namesakes, statues, shirts, logos and so on. |

Also set:
- `outro.say`: "Follow for more football lists."
- `target_seconds`: 61.5.
- `voice`: en-US-ChristopherNeural.
- `rate`: +10%.
- `pitch`: -2Hz.
- `hashtags`: 6–8 tags.

## 5. Build and check
```
python make_video.py topics/<slug>.json --pin-photos
```

`--pin-photos` writes the chosen Commons file titles into the topic JSON (`photos` per item),
so the GitHub Action later downloads exactly the photos you checked. If you replace a wrong
photo, delete that item's `photos` list, fix `must`/`exclude`, and rebuild with `--pin-photos`.

Then do the quality checks:
- Read `out/<slug>/credits.json` and confirm every photo shows the right subject, not a
  namesake, statue or object. Fix `must` / `exclude` and rebuild if needed.
- Extract 4–5 frames with ffmpeg and look at them: text only in the top and bottom bands,
  faces clear, no overlaps.
- The duration must be 60–63 s (use ffprobe). If the narration is too long, shorten `say`.

## 6. Deliver

Pushing a new `topics/<slug>.json` to `main` triggers the GitHub Action
`.github/workflows/publish.yml`. It re-renders the video and **posts it** to every platform whose
credentials are stored as repository secrets, then records the post in `published/<slug>.json`.
So push only after every quality check above has passed.

**For now social posting is manual** (Instagram credentials are not working yet): end every commit
message with `[skip ci]` so the Action does not run. Remove this rule once posting is set up.

- Commit `topics/<slug>.json` (and `IDEAS.md` if it changed) and push to `main`.
  Never commit `out/` or `cache/`.
- Send `out/<slug>/video.mp4` to the owner as a file with SendUserFile (status `proactive`).
- Under it, write a short message in Turkish with:
  - the title;
  - a ready-to-paste English caption: `description.txt` content, including photo credits and
    hashtags;
  - any facts you were unsure about.
