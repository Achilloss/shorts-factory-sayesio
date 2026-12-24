# "Roblox" page (claude.ai artifact, private to the owner)

https://claude.ai/artifact/UqKHmu2haWJ25WsQsK2xB2 — slug `e165b745-8a40-4065-8aa6-c7f8c9c39149`

Same layout as the horror page, in blue and yellow. The page builds itself from the two JSON files.

When an episode is new or changes:
1. Upload the MP4 (32 MiB a file at most) with `upload_asset`; its `/_blob/<id>` is the episode's `src`.
   Episodes 01-07 and 09 are files of the page (`v/...`): one version holds at most 256 MiB, so new videos go in as assets.
2. Add or edit its line in `bolumler.json`; add the cover `p/NN.jpg`.
3. Add its characters to `karakterler.json` (`kind`: `i` person, `v` being) with a 640x800 picture `c/<id>.jpg`.
4. Publish only the changed files, and keep each `n` and the database collection `marks`: the owner's ticks live there.
