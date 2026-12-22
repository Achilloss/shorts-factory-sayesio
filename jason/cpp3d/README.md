# The Wedding Tie: one 8 s scene, three C++ looks

1920x1080, 24 fps, for normal YouTube. Same cast, lines and staging (`scene.hpp`), three renderers:

- `a/` feature animation (adapted from cpp-3d-styles 501)
- `b/` moonlit fairy tale (531)
- `f/` single-lamp chiaroscuro (278)

`python3 voice.py` makes the Kokoro lines and `lips.hpp`, `./render.sh a` renders the silent master,
`python3 finish.py silent.mkv out.mp4` adds sound and captions. `./shot.sh a 960 540 20 90` renders stills.

Rasteriser, faces and materials are adapted from petergpt/cpp-3d-styles (MIT, `LICENSE-cpp-3d-styles`).
