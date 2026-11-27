# Next 10 Top-10 countdown topics (10 → 1)

Each one is chosen for a surprising #1 or a "wait, really?" moment, which is what keeps
people watching to the end. A mix of World Cup, Champions League and general football.
Facts must be re-checked against current sources when each topic JSON is written
(numbers change).

| # | Title (English, on-screen) | Category | Why it hooks | Expected #1 (verify) |
|---|---|---|---|---|
| 1 | **Goalkeepers Who Scored the Most Goals** | General | Nobody expects a keeper with 100+ goals | Rogério Ceni (131) |
| 2 | **The Smallest Countries Ever to Play at a World Cup** | World Cup | Population vs. dream, very shareable | Curaçao (2026) |
| 3 | **The Greatest Comebacks in Champions League History** | Champions League | "Impossible" scorelines, huge emotions | Barcelona 6–1 PSG (2017) |
| 4 | **Most Goals in a Single Calendar Year** | General | A record that looks impossible | Lionel Messi, 91 (2012) |
| 5 | **The Most Expensive Transfers of All Time** | General | Big money numbers grab attention | Neymar, €222m (2017) |
| 6 | **The Biggest Football Stadiums on Earth** | General | Visual scale, real photos look great | Rungrado 1st of May Stadium |
| 7 | **Most Goals in a Single Champions League Season** | Champions League | One season, unreal numbers | Cristiano Ronaldo, 17 (2013–14) |
| 8 | **The Highest-Scoring Matches in World Cup History** | World Cup | Absurd scorelines | Austria 7–5 Switzerland (1954) |
| 9 | **Players With the Most International Caps Ever** | General | Longevity, superstar at #1 | Cristiano Ronaldo |
| 10 | **Managers Who Stayed Longest at One Club** | General | Loyalty stories, surprising names | Guy Roux, Auxerre (~44 yrs) |

Pipeline per topic: copy `wc_top_scorers.json`, fill `items` (rank, name, stat, `say` /
`show`, `image_queries`, `must`, optional `exclude`), set `hook_title`, then
`python make_video.py topics/<slug>.json`.
