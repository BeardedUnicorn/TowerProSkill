# TowerCollect — what the game showed, wave by wave

Read this when the player records battles with **TowerCollect**
(`github.com/BeardedUnicorn/TowerCollect`), a macOS tool that films The Tower and writes down what the
game shows. Its runs are measurements of this account in this build of the game. The SDK is a model of the
game. Where the two disagree on what *happened*, the measurement wins; the SDK still does every price,
plan and what-if.

Checked against TowerCollect at 2026-12-07 (`main` bfda87c, with the `sdk-handoff` branch 24cdeba) and
TheTowerSDK 4.0.0. Accuracy notes in § 4 come from comparing 17 of one account's runs with the SDK on
2026-12-07; that comparison was still being written up, so treat its figures as provisional. `[unverified]`

## Contents
1. Finding the runs
2. What a run holds, and the summary script
3. Which source to trust, by question
4. SDK areas known to be off, and how to say so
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
python3 <skill>/scripts/towercollect_runs.py [<out or run folder> ...] [--tier N] [--farm] [--latest N] [--json]
```

One line per battle by default; `--json` gives every field. A run can hold several battles (`battle`
1, 2, … under `--auto-restart`), and one battle can span several runs when a capture was started again:
the script joins a run's first battle to the one before when it is the same tier and kind, was met part
way, and starts at or after the wave the last one stopped at (as TowerCollect's own `sdk-fixtures` does);
`runs` then lists the pieces. On the author's 17 runs it found 14 battles, five of them joined from 2 to 6
runs. Per battle:

| Field | From | Meaning |
|---|---|---|
| `tier`, `tournament`, `firstWave`, `lastWaveRead`, `wavesRead` | `readings.jsonl` | Where the battle was played and which waves were read. |
| `end` `{wave, killedBy, by, league, rank}` | `battleEnded` event | The end box. `null` while a battle is running or when the capture stopped first. |
| `report` `{gameTime, realTime, coinsEarned, coinsPerHour, cellsEarned, cellsPerHour, text}` | `roundStats` (ROUND STATS at the end), else the last STATS sweep | The game's own Battle Report. `source` says which; a sweep is not the end. |
| `realGameSpeed` | `gameExport` (the export's `gameplayTime` / `realTime` across rewrites) | Game seconds per real second: 3.91 to 3.97 at a displayed x5 across the author's battles (one capture piece read 3.65 over pauses). |
| `displayedGameSpeed` | the speed control | What the game showed, not how fast it ran. |
| `coinBonus` `{multiplier, total, rows}` | `coinBonuses` | The battle screen's coin multiplier and the All Coins Bonuses pop-up. |
| `deathWaveHealth[]` `{wave, multiplier, taggedKills}` | `upgradeInfo` "Bonus from Death Wave" with STATS "Killed With Effect Active / Death Wave" within a wave | The Death Wave health bonus as the Health pop-up showed it, and the tagged kills at that moment. |
| `deathWaveTaggedKills`, `bonusHealthFromDeathWave` | end of battle (ROUND STATS or last sweep) | Totals for the battle. |
| `enemiesPerWave` `{median, waves}` | STATS Total Enemies at each wave's end | Enemies destroyed per played wave. Late in a run kills fall behind spawns. |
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
| How far a run gets, or would get, on a tier | The player's own recorded death waves (export + TowerCollect) | The SDK's survival simulation is far short on Tier 7 (§ 4). |
| A stat's value in battle (Damage, Health, Attack Speed, …) | `towerStats` | The SDK's in-run upgrade values leave out in-run card and module effects (§ 4). |
| Death Wave health bonus at a point in a run | `deathWaveHealth` readings | Measured. On Tier 7 the SDK reproduces them; elsewhere the SDK has no rate. |
| Total Coin Bonus | `coin_bonus` (SDK) or `coinBonus` (measured) | They matched exactly in the check. A mismatch means the export is older than the battle. |
| Real game speed, real-time rates | `realGameSpeed`, or the Battle Report's Real Time | The displayed speed overstates it. |
| Enemies per wave | `enemiesPerWave` beside `mechanics.expectedOrdinaryEnemiesPerWave` | The SDK's figure is fitted to these same counts; the run is this account's. |
| Which perks a run took and when | `perks` and `readPerksPickedFromSaveRoot` | The export holds only the run in progress; TowerCollect keeps every battle's. |
| Prices, costs, durations, plans, rankings | SDK MCP tools, always | TowerCollect measures; it does not price anything. |

Say where a number came from: "measured in your Tier 7 run of Dec 5, wave 1,142" or "SDK model". When a
measurement and the SDK disagree by more than a few percent, quote the measurement and name the gap; do
not average them.

## 4. SDK areas known to be off, and how to say so

As of SDK 4.0.0 and the 2026-12-07 comparison (provisional, one account, mostly Tier 7 and Gold
tournaments) `[unverified]`:

- **Survival simulation** (`calc_run survival.simulateRun`): a Tier 7 account that reaches waves 2,500 to
  3,500 is predicted to die near wave 1,300. Do not quote its death wave. `survival_rank` is fitted to
  the account's own runs and its ranking still stands, but read `fit.leaveOneOutError` and say a gain is a
  model's. Where the player has recorded runs, give their measured death waves as the answer.
- **In-run upgrade values** (`workshop.statValue` and the upgrade-card values the SDK composes): they omit
  in-run card and module effects, so Damage read off the SDK was about 4 times below the card the game
  showed. For "what is my damage/health in battle" use `towerStats`. The SDK's workshop values are still
  right for what a Workshop level adds before those effects, which is what prices and ROI compare.
- **Exact matches**, safe to quote from either source: the Total Coin Bonus rows; the Death Wave health
  bonus on Tier 7 (`mechanics.deathWaveHealthMultiplier` with the rate 0.000626); ROUND STATS against the
  export's run records; and the Wave Info panel, which the SDK reproduces row for row on the Tier 7
  battles TowerCollect recorded (SDK 4.0.0 fixtures).

When you quote an SDK figure in one of the areas above, add one line saying it is a model known to be off
here and what the measurement says. Re-check this section when a newer SDK or the comparison's report
lands: these notes will go stale.

## 5. Feeding measurements into the SDK tools

The SDK does the arithmetic; give it the measured inputs instead of its defaults where it takes them:

- **Death Wave health**: `calc_run mechanics.deathWaveHealthMultiplier {args: {input: {labLevel,
  taggedKills, bonusPerTaggedKill}}}`. Tagged kills from `deathWaveTaggedKills` or a
  `deathWaveHealth[].taggedKills`. On a tier with no SDK rate, a pop-up reading gives one:
  (multiplier − 1) / taggedKills from the same moment. Say it is one battle's measurement. Use the lab
  level from the export.
- **Real time**: divide game-time figures by `realGameSpeed`, not by the displayed speed.
- **Enemies per wave**: compare `enemiesPerWave.median` with `mechanics.expectedOrdinaryEnemiesPerWave`
  at the battle's tier and a mid-run wave; a large gap usually means the tower fell behind (kills, not
  spawns) or a card changed.
- **Coin what-ifs**: `coin_bonus` still answers them; check its current total against the measured
  `coinBonus.total` first.
- **Spending and lab plans**: `plan_spending` reads the export's runs; it does not read TowerCollect. If
  the player's recent recorded income differs from the plan's `forecast.coinsPerDay`, say so and quote
  both.

## 6. Limits

- TowerCollect sees only battles it was running for. A battle with no `end` was still running or was
  stopped early: do not use its last wave as a death wave.
- Counts are read from screenshots. Rows marked incomplete or suspect are left out by the script; a battle
  with many `warnings` is weak evidence.
- One account. A measurement holds for this account's build, cards and labs; do not generalise it to the
  game.
- Runs made before 2026-12-05 lack some fields (the survival rows every wave, Utility every wave); the
  script reports what is missing rather than failing.
