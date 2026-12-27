# Eval fixtures: a made-up player

Every eval runs on this synthetic account, never on a real export or real recorded battles: the repository
is public, and an eval on someone's live account changes every time they play. Nothing here comes from a
real player.

| Path | What it is |
| --- | --- |
| `account/tool_export.json` | A Tier 7 farming account exported 2026-11-28 08:00 UTC on build 1301 (v29.2.3): 41B coins, 1,240 stones, four ultimate weapons (Chain Lightning, Death Wave, Golden Tower, Black Hole), two labs running, 26 runs (22 farm runs killed by an enemy, two the player ended at waves 1,388 and 1,203, two Gold tournaments, filed under Tier 5 as the game does). |
| `account/tool_export-stale.json` | The same account 18 days earlier (2026-11-10): fewer coins (18B), stones (610), gems and cells, and the Golden Tower Bonus lab one level lower. Workshop and cards match, so `survival_rank` can fit the runs against it. |
| `snapshots/999539af09cf/` | The player's snapshot folder as `snapshot.mjs` writes it (player key `999539af09cf`): a snapshot of each export and an `advice-log.md` with one earlier session's advice (2026-11-10). |
| `towercollect/out/` | Seven TowerCollect battles: three Tier 7 farm battles killed by an enemy (waves 2,988, 3,344, 3,210), one the player ended (1,388), one Gold tournament (742, x3.52 real speed), one Tier 7 Dissonant run with Utility off (1,980, 1.30M coins: a farm median that includes it is wrong), and one whose end was not seen. Two of them (1,388 and 3,210) are also in the export's run list. The Damage card reads 4.03M. |
| `presets/` | A second player (key `2c84ef0c413d`) with two Workshop presets, for `workshop-preset-advice`: `account/tool_export.json` (2026-11-28) has Dissonant in use, `tool_export-farm.json` (2026-11-26) has Farm. Farm is the account above's Workshop and has cost 96.4B coins, Dissonant 71.2B, so going back to Farm costs 25.2B of the 41B in hand. `snapshots/` holds both and an advice log with one session on each preset; the Farm advice (Health 1,700 to 1,800) was not followed. |
| `sessions/` | For `follow-up-memory`: an `advice-log.md` with a review (2026-11-10 09:00 UTC) and a follow-up 20 minutes later, and a `player-profile.md`. `stage.sh sessions` copies both over the main player's log. Written with `advice_log.py`. |
| `push/towercollect/out/` | For `push-runs-not-farm`: the same seven battles as a newer TowerCollect writes them (each names its buy list; the tournament has its heat, its league and a Second Wind) and three Tier 8 milestone pushes on the buy list "Push" (waves 612, 655, 641; about 124M coins an hour against the farm runs' 573M). `stage.sh push`. |
| `forecasts/` | For `forecast-scored`: the `sessions/` log and profile, then two tournament forecasts scored about 8% high (790 against 731, 800 against 742) and one open (840), which the export's tournament of 2026-11-26 (wave 768) settles. Written with `advice_log.py`. `stage.sh forecasts`. |
| `make_fixtures.py` | Writes `account/`, `presets/account/`, `towercollect/out/` and `push/towercollect/out/`. Run it after changing it, then remake the two snapshots (below). |

Remake the snapshots after changing the export (needs a built TheTowerSDK: a checkout, or the installed
`.mcpb` extension's folder):

```bash
cd tower-pro-coach
node scripts/snapshot.mjs --export evals/fixtures/account/tool_export-stale.json --sdk <TheTowerSDK> --out /tmp/snaps
node scripts/snapshot.mjs --export evals/fixtures/account/tool_export.json --sdk <TheTowerSDK> --out /tmp/snaps
```

then copy the two files into `snapshots/999539af09cf/` as `2026-11-10T0800.json` and `2026-11-28T0800.json`
(the script names them by the time it ran) and keep `advice-log.md`. The two of `presets/` are made the same way,
from `tool_export-farm.json` (`2026-11-26T0800.json`) and `tool_export.json` (`2026-11-28T0800.json`).

`stage.sh` copies `account/`, `snapshots/` and, for the cases that record battles, `towercollect/` into the eval's own
working folder as `player/`, and the SDK build named in `tower-pro-coach/.mcp.json` into `node_modules/` so
`snapshot.mjs` finds it. Each case's `scaffold.sh` calls it, which needs `--scaffold` on the command line: without it the
coach's shell can read none of this, and a case fails for want of files. A new case needs the same `scaffold.sh` and
`context: {scaffold_script: scaffold.sh}` in its `case.yaml` (the runner ignores the key outside `context`).

Each eval prompt names the paths under `player/` and gives "today" as 2026-11-28, so the export reads as fresh; the
stale-export case names the older export. Nothing an eval writes comes back here.
