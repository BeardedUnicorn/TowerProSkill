# TowerCollect — what the game showed, wave by wave

Read this when the player records battles with **TowerCollect**
(`github.com/BeardedUnicorn/TowerCollect`), a macOS tool that films The Tower and writes down what the
game shows. Its runs are measurements of this account in this build of the game. The SDK is a model of the
game. Where the two disagree on what *happened*, the measurement wins; the SDK still does every price,
plan and what-if.

Checked against TowerCollect at 2026-12-07 (`main` 2957129) and
TheTowerSDK 4.0.0 and 4.0.1. The summary script was run on 16 of one account's real runs on 2026-12-07.

## Contents
1. Finding the runs
2. What a run holds, and the summary script
3. Which source to trust, by question
4. SDK areas known to be off (now `references/sdk-accuracy.md`)
5. Feeding measurements into the SDK tools
6. Limits

---

## 1. Finding the runs

TowerCollect writes one folder per run, named by its start time, under `out/` beside the tool
(`<TowerCollect>/out/2026-12-05T12-13-20/`), or wherever `--out` pointed. On the author's Mac that is
`~/code/TowerCollect/out`. A run folder holds `run.json`, `readings.jsonl`, `events.jsonl`; most also
`stats-sections.jsonl`, `stats.csv`, `survival.csv`, `cash.csv`, `health.csv` and `exports/`.

1. A path the player gave.
2. `python3 <skill>/scripts/towercollect_runs.py` with no path looks in `$TOWERCOLLECT_OUT`, `./out`,
   `~/code/TowerCollect/out`, `~/TowerCollect/out` and `~/Developer/TowerCollect/out`.
3. Otherwise ask once whether they use TowerCollect and where its `out/` folder is. No runs is normal:
   coach from the export alone and do not mention the tool again.

The runs are the player's own account, like the export: read them locally, never upload or quote the
raw files anywhere else.

## 2. What a run holds, and the summary script

```bash
python3 <skill>/scripts/towercollect_runs.py [<out or run folder> ...] [--tier N] [--farm] [--latest N]
                                             [--summary] [--snapshot <player folder>] [--json]
```

Start with `--summary`: one line per tier and kind (farm or tournament) with the counts of battles killed
by an enemy, ended by the player and whose end was not seen; the death wave, coins and cells per hour and
real hours as median with the 25th–75th percentile and `n`; the real game speed; the Wave Skip share; and
with `--snapshot`, how many of the battles the export's run list also holds. Quote those figures as they
stand rather than working medians out from the per-battle lines. Death waves count only battles an enemy
ended; income counts only battles with the game's ROUND STATS.

`--snapshot` takes the player folder the snapshot script printed (or one snapshot file) and marks each
battle the export also holds (same tier, kind and end wave) as `inExport`. When you combine the export's
runs with recorded battles, count a marked battle once.

Without `--summary`, one line per battle; `--json` gives every field. A run can hold several battles (`battle`
1, 2, … under `--auto-restart`), and one battle can span several runs when a capture was started again:
the script joins a run's first battle to the one before when it is the same tier and kind, was met part
way, and starts at or after the wave the last one stopped at (as TowerCollect's own `sdk-fixtures` does);
`runs` then lists the pieces. On the author's 17 runs it found 14 battles, five of them joined from 2 to 6
runs. Per battle:

| Field | From | Meaning |
|---|---|---|
| `tier`, `tournament`, `firstWave`, `lastWaveRead`, `wavesRead` | `readings.jsonl` | Where the battle was played and which waves were read. |
| `end` `{wave, killedBy, by, league, rank, playerEnded}` | `battleEnded` event | The end box. `null` while a battle is running or when the capture stopped first. `playerEnded` is true when the box names no killer (Apathy): the player ended it, so its wave is not a death wave. |
| `report` `{gameTime, realTime, coinsEarned, coinsPerHour, cellsEarned, cellsPerHour, text}` | `roundStats` (ROUND STATS at the end), else the last STATS sweep | The game's own Battle Report. `source` says which; a sweep is not the end. |
| `realGameSpeed` | `gameExport` (the export's `gameplayTime` / `realTime` across rewrites) | Game seconds per real second: 3.91 to 3.97 at a displayed x5 across the author's battles (one capture piece read 3.65 over pauses). |
| `displayedGameSpeed` | the speed control | What the game showed, not how fast it ran. |
| `coinBonus` `{multiplier, total, rows}` | `coinBonuses` | The battle screen's coin multiplier and the All Coins Bonuses pop-up. |
| `deathWaveHealth[]` `{wave, multiplier, taggedKills}` | `upgradeInfo` "Bonus from Death Wave" with STATS "Killed With Effect Active / Death Wave" within a wave | The Death Wave health bonus as the Health pop-up showed it, and the tagged kills at that moment. |
| `deathWaveTaggedKills`, `bonusHealthFromDeathWave` | end of battle (ROUND STATS or last sweep) | Totals for the battle. |
| `enemiesPerWave` `{median, waves}` | STATS Total Enemies at each wave's end | Enemies destroyed per played wave. Late in a run kills fall behind spawns. |
| `waveSkip` `{skipped, wave, share}` | `gameExport` (the export's WavesSkipped and wave) | The share of wave numbers the game skipped, by its own count. |
| `inExport` | `--snapshot` | The export's run list holds the same battle. |
| `towerStats` `{<upgrade>: {value, number, unit, level, wave}}` | `towerStats` (the in-run upgrade cards) | Each stat's value **as displayed in battle**, with every card, module, lab and relic applied. |
| `perks` | `perks` (the Perks list) | The perks the battle held at its last read. |
| `survival` | each wave's `survival` | Damage Taken, Bonus Health Gained, Health Regenerated and Damage Blocked running totals at the last wave read. |
| `warnings` | — | What could not be read. Report these as gaps. |

Every number is parsed from the game's text, and the text is kept beside it. A figure the tool could not
read is `null`, never filled in. For anything the summary does not cover (damage or coins by source,
Utility counts, the health trace, cash), read the run's files directly: `README.md` in TowerCollect §
"What it writes" names every field. `stats-sections.jsonl` lines are `{battle, sweepWave, sections:
{<section>: {<row>: "<text>"}}}` under the game's own section and row names.

## 3. Which source to trust, by question

| Question | Use | Why |
|---|---|---|
| Coins/hour, cells/hour, run length, death wave, killer for runs in the export's 30 | Either; prefer `battle_history` for the list and TowerCollect for wave-level detail | ROUND STATS and the export's run records agreed on every battle checked. |
| The same, for runs older than the export's last 30 | TowerCollect | The export keeps only 30. |
| How far a run gets, or would get, on a tier | The player's own recorded death waves (export + TowerCollect, a battle in both counted once) | The SDK's survival simulation is far short on Tier 7, and `survival_rank` on 4.0.0 misfits player-ended runs (`references/sdk-accuracy.md`). |
| A stat's value in battle (Damage, Health, Attack Speed, …) | `towerStats` | The SDK's in-run values matched the cards in only a quarter of readings: they leave out card and module effects (`references/sdk-accuracy.md`). |
| Death Wave health bonus at a point in a run | `deathWaveHealth` readings | Measured. On Tier 7 the SDK reproduces them; elsewhere the SDK has no rate. |
| Total Coin Bonus | `coin_bonus` (SDK) or `coinBonus` (measured) | They matched in 187 of 187 reads. A mismatch means the export is older than the battle. |
| Real game speed, real-time rates | `realGameSpeed`, or the Battle Report's Real Time | The displayed speed overstates it. |
| Wave Skip share | `waveSkip`, or `--summary`'s `waveSkipShare` | The SDK skips 17% against a measured 20% at card level 6. |
| Enemies per wave | `enemiesPerWave` | Past wave 2,000 these are kills, which fall behind spawns as the tower loses; that is not an SDK spawn error. |
| Which perks a run took and when | `perks` and `readPerksPickedFromSaveRoot` | The export holds only the run in progress; TowerCollect keeps every battle's. |
| Prices, costs, durations, plans, rankings | SDK MCP tools, always | TowerCollect measures; it does not price anything. |

Say where a number came from: "measured in your Tier 7 run of Dec 5, wave 1,142" or "SDK model". When a
measurement and the SDK disagree by more than a few percent, quote the measurement and name the gap; do
not average them.

## 4. SDK areas known to be off

That list is in `references/sdk-accuracy.md`, which every session reads, so players without TowerCollect
get the same caveats. With recorded battles, quote the measurement it names beside each one.

---

## 5. Feeding measurements into the SDK tools

The SDK does the arithmetic; give it the measured inputs instead of its defaults where it takes them:

- **Death Wave health**: `calc_run mechanics.deathWaveHealthMultiplier {args: {input: {labLevel,
  taggedKills, bonusPerTaggedKill}}}`. Tagged kills from `deathWaveTaggedKills` or a
  `deathWaveHealth[].taggedKills`. On a tier with no SDK rate, a pop-up reading gives one:
  (multiplier − 1) / taggedKills from the same moment. Say it is one battle's measurement. Use the lab
  level from the export.
- **Real time**: divide game-time figures by `realGameSpeed`, not by the displayed speed.
- **Enemies per wave**: compare `enemiesPerWave.median` with `mechanics.expectedOrdinaryEnemiesPerWave`
  at the battle's tier and a mid-run wave below 2,000. A gap later in a run means the tower fell behind
  (kills, not spawns), not that the SDK spawns too many.
- **Coin what-ifs**: `coin_bonus` still answers them; check its current total against the measured
  `coinBonus.total` first, and say which one you quote if they differ.
- **Spending and lab plans**: `plan_spending` and `survival_rank` read only the export's runs; they do not
  read TowerCollect's records. They do read its export copies as readings of the account: on SDK 4.2.0 or
  later pass `snapshotsDir: [<player folder>, ...exportDirs]` (`towercollect_runs.py --export-dirs`) and
  `fitRuns: 12` to `survival_rank`, and the same `snapshotsDir` to `plan_spending`, so each run is fitted
  with the workshop it was played with instead of being skipped. Set the plan's `forecast.coinsPerHour.median` beside `--summary`'s farm
  `coinsPerHour.median` for the same tier. Within 10%, quote the plan. Further apart, quote both, say
  which runs each covers (the plan: full farm runs since `regimeBreaks`; the summary: recorded battles,
  possibly older), and date purchases with the figure from the more recent runs:
  recorded coins per hour × the plan's `forecast.hoursPerDay` gives coins per day to divide a price by.
  Say it is your adjustment, not the plan's.

## 6. Limits

- TowerCollect sees only battles it was running for. A battle with no `end` was still running or was
  stopped early: do not use its last wave as a death wave.
- Counts are read from screenshots. Rows marked incomplete or suspect are left out by the script; a battle
  with many `warnings` is weak evidence.
- One account. A measurement holds for this account's build, cards and labs; do not generalise it to the
  game.
- A run TowerCollect's `--mend` corrected is read from its `*.mended.jsonl` files (the script does this
  itself); `corrections.jsonl` beside them lists every figure changed or flagged.
- Runs made before 2026-12-05 lack some fields (the survival rows every wave, Utility every wave); the
  script reports what is missing rather than failing.
