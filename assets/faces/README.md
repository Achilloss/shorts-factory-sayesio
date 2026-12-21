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
