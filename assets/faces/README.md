# Face pool

Heads for the cube-head characters. `pool/gN_RC.png` = grid N, row R, column C of the uploaded 3x2 sheets.
`python3 assets/faces/landmarks.py` finds eyes, mouth and brows for every image and writes `pool.json`;
an episode's `faces.py` then uses a head with `dict(pool="g4_12")`.

| grid | who |
|---|---|
| g1 | adult men, mostly bald (g1_02 short hair) |
| g2 | adults, bald: g2_00 older man, g2_01 young woman, g2_02 man, g2_10 woman, g2_11 young man (hair), g2_12 older woman |
| g3 | young men, longer hair |
| g4 | young men, short hair |
| g5 | young women |
| g6 | older women (g6_01, g6_10 glasses) |
| g7 | older men (g7_01, g7_10 glasses) |
| g8 | children (g8_00/02/11 boys, g8_01/10/12 girls) |

Used: episode 1 partner "Rick" = g4_12.

## Block-head pool (heads/) — use this for all new episodes
`heads/hG_RC.png`: whole heads (hair, ears, face) cut from the user's 3x2 grids in `heads/src/`
(h3 young men longer hair, h4 young men short hair, h5 young women, h6 older women, h7 older men,
h8 children; same people and positions as g3..g8). `python3 assets/faces/heads/heads.py` writes
`heads.json`. In a cast use `"head": "h4_12"`: engine/faces.py stretches each head row by row to fill
the cube front edge to edge (no backdrop at the sides or under the chin); the cube top/back take the hair colour.
Used: ep02 h8_00 h5_01 h5_00 h4_10 h7_02 · ep03 h3_10 h3_11 h7_00 h5_10 h8_11 h8_12

## Heads used (ep15–ep20)
- ep15: h3_12, h6_02, h5_11, h3_10, h7_01, h8_00, h4_01
- ep16: h8_11, h5_00, h4_10, h8_02, h5_12
- ep17: h3_00, h4_11, h5_10, h7_11, h6_10
- ep18: h4_01 (Ethan + all copies)
- ep19: h3_10, h5_01, h7_01, h8_00
- ep20: h5_12 (Jade + video Jade)
