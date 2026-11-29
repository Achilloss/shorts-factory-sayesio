# Next 10 Top-10 countdown topics (10 → 1)

Each one is chosen for a surprising #1 or a "wait, really?" moment, which is what keeps
people watching to the end. A mix of World Cup, Champions League and general football.
Facts must be re-checked against current sources when each topic JSON is written
(numbers change).

| # | slug | Title (English, on-screen) | Category | Why it hooks | Expected #1 (verify) |
|---|---|---|---|---|---|
| 1 | `keeper_goals` | **Goalkeepers Who Scored the Most Goals** | General | Nobody expects a keeper with 100+ goals | Rogério Ceni (131) |
| 2 | `smallest_wc_nations` | **The Smallest Countries Ever to Play at a World Cup** | World Cup | Population vs. dream, very shareable | Curaçao (2026) |
| 3 | `ucl_comebacks` | **The Greatest Comebacks in Champions League History** | Champions League | "Impossible" scorelines, huge emotions | Barcelona 6–1 PSG (2017) |
| 4 | `ucl_all_time_scorers` | **Champions League Top Scorers of All Time** | Champions League | Legends vs. today's stars | Cristiano Ronaldo, 140 |
| 5 | `record_transfers` | **The Most Expensive Transfers of All Time** | General | Big money numbers grab attention | Neymar, €222m (2017) |
| 6 | `biggest_stadiums` | **The Biggest Football Stadiums on Earth** | General | Visual scale, real photos look great | Rungrado 1st of May Stadium |
| 7 | `ucl_season_goals` | **Most Goals in a Single Champions League Season** | Champions League | One season, unreal numbers | Cristiano Ronaldo, 17 (2013–14) |
| 8 | `wc_wildest_scorelines` | **Wildest Scorelines in World Cup History** | World Cup | Absurd scorelines | Austria 7–5 Switzerland (1954) |
| 9 | `most_caps` | **Players With the Most International Caps Ever** | General | Longevity, superstar at #1 | Cristiano Ronaldo |
| 10 | `longest_managers` | **Managers Who Stayed Longest at One Club** | General | Loyalty stories, surprising names | Guy Roux, Auxerre (~44 yrs) |

Pipeline per topic: copy `wc_top_scorers.json`, fill `items` (rank, name, stat, `say` /
`show`, `image_queries`, `must`, optional `exclude`), set `hook_title`, then
`python make_video.py topics/<slug>.json`.

Done: `wc_top_scorers`. Built 2026-11-28: all 10 above (calendar-year goals dropped: sources disagree).

## Batch 2 (built 2026-11-29)

| # | slug | Title | Category |
|---|---|---|---|
| 1 | `highest_paid_2026` | Highest-Paid Footballers (Forbes 2026) | Lifestyle |
| 2 | `richest_2026` | Richest Footballers at the 2026 World Cup | Lifestyle |
| 3 | `instagram_followers` | Most-Followed Footballers on Instagram | Lifestyle |
| 4 | `wc_biggest_crowds` | Biggest Crowds in World Cup History | World Cup |
| 5 | `ballon_dor_wins` | Most Ballon d'Or Wins | Awards |
| 6 | `wc_goals_one_tournament` | Most Goals at a Single World Cup | World Cup |
| 7 | `wc_final_goals` | Most Goals in World Cup Finals | World Cup |
| 8 | `ucl_appearances` | Most Champions League Appearances | Champions League |
| 9 | `ucl_assists` | Most Champions League Assists | Champions League |
| 10 | `ucl_titles_player` | Most Champions League Titles (Players) | Champions League |

Photo rule: off-pitch topics use event/gala photos (`prefer`), award topics use trophy photos.
