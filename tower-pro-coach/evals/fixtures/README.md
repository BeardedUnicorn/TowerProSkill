# Eval fixtures: a made-up player

Every eval runs on this synthetic account, never on a real export or real recorded battles: the repository
is public, and an eval on someone's live account changes every time they play. Nothing here comes from a
real player.

| Path | What it is |
| --- | --- |
| `account/tool_export.json` | A Tier 7 farming account exported 2026-11-28 08:00 UTC on build 1301 (v29.2.3): 41B coins, 1,240 stones, four ultimate weapons (Chain Lightning, Death Wave, Golden Tower, Black Hole), two labs running, 26 runs (22 farm runs killed by an enemy, two the player ended at waves 1,388 and 1,203, two Gold tournaments). |
| `account/tool_export-stale.json` | The same account 18 days earlier (2026-11-10): fewer coins (18B), stones (610), gems and cells, and the Golden Tower Bonus lab one level lower. Workshop and cards match, so `survival_rank` can fit the runs against it. |
| `snapshots/999539af09cf/` | The player's snapshot folder as `snapshot.mjs` writes it (player key `999539af09cf`): a snapshot of each export and an `advice-log.md` with one earlier session's advice (2026-11-10). |
| `towercollect/out/` | Six TowerCollect battles: three Tier 7 farm battles killed by an enemy (waves 2,988, 3,344, 3,210), one the player ended (1,388), one Gold tournament (742, x3.52 real speed), and one whose end was not seen. Two of them (1,388 and 3,210) are also in the export's run list. The Damage card reads 4.03M. |
| `make_fixtures.py` | Writes `account/` and `towercollect/out/`. Run it after changing it, then remake the two snapshots (below). |

Remake the snapshots after changing the export (needs a built TheTowerSDK checkout):

```bash
cd tower-pro-coach
node scripts/snapshot.mjs --export evals/fixtures/account/tool_export-stale.json --sdk <TheTowerSDK> --out /tmp/snaps
node scripts/snapshot.mjs --export evals/fixtures/account/tool_export.json --sdk <TheTowerSDK> --out /tmp/snaps
```

then copy the two files into `snapshots/999539af09cf/` as `2026-11-10T0800.json` and `2026-11-28T0800.json`
(the script names them by the time it ran) and keep `advice-log.md`.

Each eval prompt names these paths relative to the repository root and gives "today" as 2026-11-28, so
the export reads as fresh; the stale-export case gives a later date. An eval may write a new snapshot or
advice entry into `snapshots/`: start each eval from a clean checkout.
