# Writing an episode (C++ toy-avatar format)

Each episode is `epNN/ep.json` (timing, captions, score, sfx) + `epNN/scene.cpp` (cast, sets, acting, shots) + `epNN/POST.md` (cast and post texts).
`ep02/` is the reference: read it whole first, then `episode.hpp` and `chars.hpp`, and the structs at the top of `engine.hpp`.

## Look and direction (owner's requirements)
- Vertical 1080x1920. 28 to 42 seconds. Everything is drawn by code; no photos or image files.
- Classic blocky avatar bodies and cylinder heads (built by `put()`). Original characters only, no known game or brand names in the picture.
- **Every character is distinct and vivid**: own skin tone (natural or bright toy colours are both fine), own outfit colours and pattern, 3D hair; some men with 3D beards (`beard = B_FULL / B_GOATEE / B_MOUSTACHE`); women get their own hairstyle, `face.female = true`, lip colour, an accessory. Vary them between episodes. Old people: `face.age = 1`, white hair, lean and a slight tremble.
- **No smiling faces** (`mouthCurve <= 0`). Faces act all the time: brows, lids, gaze, `eyeScale`, `tremble`, blinks (`blinkFace`), mouth driven by `talk("L1 L4", t)`. Bodies are never frozen: small breathing, head turns, gestures.
- **Hook** in the first 2 to 4 seconds: an arresting picture straight away, one big word or number (`hook.big`, at most 7 characters at the default `bigSize` 300; smaller size for longer) and a two-line hook text that opens a question without giving away the twist. Then the story.
- **Wide shots**: show the place and full bodies often; close-ups only for beats. Two consecutive close-ups at most. Cut every 1.2 to 3.5 s, always a slow push or drift. Trailer pace, no dead air, but every beat must be understandable with the sound off.
- English in-world text and captions. Dialogue is fixed: the existing WAVs in `../epNN/build/L*.wav` (texts and durations in `lines.json`). Do not re-record.
- The twist must read clearly in pictures, and the "BAŞA SAR" (rewatch) clue from the script must be visible, not underlined.
- Blood sparingly, no gore.
- **Sound is original per episode**: own `root`, `mode`, `pad`, `instr`, `motif`, `step`, `ambience`; no two episodes alike. Quiet effects, low continuous tension, no gong or blasts.

## Conventions
- Units: a standing adult is about 5.3 high (head centre y about 4.7), width 4 with arms. Child: `Pose.scale = 0.72`. y is up. `yaw` 0 faces +z; `yawTo(from, to)`. Arm/leg pitch negative = forward/up (-1.5 is straight ahead). Positive head pitch looks down.
- `put(S, "name", look, pose)` builds a character (never call `buildChar` directly: faces are kept by pointer). `BUILT["name"]` is what shot lambdas use.
- Rooms: `addRoom`; `sign(...)` for legible text (`|` = new line; `screen = true` for glowing screens; `pattern = 1` for text on the top face). `Part.alpha` for glass and ghosts. `Part.shape = 1` makes a vertical cylinder of radius h.x and half height h.y.
- `kf(t, {{time, value}, ...})` keyframes, `prog(t, a, b)` 0..1, `lerpV`, `faceCam`, `overShoulder`, `lookCam`, `breathe`.
- Portrait frame is narrow: horizontal field is only about 0.56 of the vertical one. Put people who must share a frame close together or in depth. fov 50 to 64 for wide.
- Cameras must be inside the walls of the room, not behind or inside a person, door or prop. This is the most common mistake.
- Light so that faces read on a phone: `hemiSky` about .07 to .12, a warm or cold spot with shadows, 2 to 4 point lights of colour. Coloured, moody, never murky or blown out.
- Leave the lower fifth free of vital things (captions sit at y about 1500 to 1590 of 1920) and the top 12 % too (hook text).

## Workflow
```
python3 tools/mkep.py epNN            # checks that lines do not overlap
tools/still.sh epNN 0.5 2.0 5.5 ...   # previews -> epNN/stills/sheet.jpg ; look at it, 6 to 8 times per sheet
python3 tools/audio.py epNN && python3 tools/subs.py epNN
```
Look at a still from **every** shot, at its start and end when it moves, and in the middle of every line. Fix anything hidden, cropped, unreadable, floating, or intersecting. Then:
`mkdir -p epNN/build && touch epNN/build/READY` puts it in the render queue. Do not run `make.sh` or `queue.sh`, and do not touch `engine.hpp`, `chars.hpp`, `episode.hpp`, `tools/` or other episodes (renders in the queue compile them). If something is missing there, build it inside your own scene file (`g_epMat` is a hook for custom materials). Do not commit; the lead does.
The machine has 4 cores shared with the renderer: keep the number of stills reasonable, one still.sh at a time.

## POST.md
```
**Cast** - one line per character: role, skin, hair, outfit colours
**YouTube** title (under 100 characters, with #shorts), description (2 to 3 sentences + 6 hashtags), tags
**TikTok** caption with 5 to 6 hashtags
```
All in English. Curiosity without spoiling the twist.

- No blood anywhere: no stains, pools, drops or bloodied clothes. Use another clue (a missing object, a card, dust, oil).
