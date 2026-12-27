# TowerCollect — what the game showed, wave by wave

Read this when the player records battles with **TowerCollect**
(`github.com/BeardedUnicorn/TowerCollect`), a macOS tool that films The Tower and writes down what the
game shows. Its runs are measurements of this account in this build of the game. The SDK is a model of the
game. Where the two disagree on what *happened*, the measurement wins; the SDK still does every price,
plan and what-if.

Checked against TowerCollect at 2026-12-21 (`main` a2c7d68) and TheTowerSDK 6.5.0. The summary script
was run on one account's real runs that day: 112 battles on game builds 1301 to 1330, 24 of them Dissonant runs.

## Contents
1. Finding the runs
2. What a run holds, and the summary script
3. Which source to trust, by question
4. SDK areas known to be off (now `references/sdk-accuracy.md`)
5. Feeding measurements into the SDK tools
6. The Workshop survey
7. In-run buying: cash a minute, held cash, small rungs
8. Limits

---

## 1. Finding the runs

TowerCollect writes one folder per run, named by its start time, under `out/` beside the tool
(`<TowerCollect>/out/2026-12-05T12-13-20/`), or wherever `--out` pointed. On the author's Mac that is
`~/code/TowerCollect/out`. A run folder holds `run.json`, `readings.jsonl`, `events.jsonl`; most also
`stats-sections.jsonl`, `stats.csv`, `survival.csv`, `cash.csv`, `health.csv`, `exports/` and, since 2026-12-12,
`summary.json` (each battle's figures under this script's `--json` names, plus a `curve` point every 100 waves). Other
folders sit beside the runs and are not runs: `workshop-<time>/` is a Workshop survey (§ 6), and
`sdk-fixtures/` and `presets-backup/` are the tool's own. The script lists only folders that hold
`readings.jsonl`.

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

Start with `--summary`: one line per tier, kind (farm, Dissonant by the tab it goes without, or tournament) and game build with the counts of battles killed
by an enemy, ended by the player and whose end was not seen; the death wave, coins and cells per hour and
real hours as median with the 25th–75th percentile and `n`; the real game speed; the Wave Skip share; and
with `--snapshot`, how many of the battles the export's run list also holds. Quote those figures as they
stand rather than working medians out from the per-battle lines. Death waves count only battles an enemy
ended; income counts only battles with the game's ROUND STATS.

**Dissonant runs are kept apart** (skill 1.13.0). A run without Utility earns almost no coins and one without Defense dies
early, so neither belongs in a farm median: on one account they had pulled the Tier 7 farm from 3.65B to 823M coins an
hour and its death wave from 4,410 to 3,960. The tab comes from the game's export. "may be Dissonant (not recorded)" on a line counts
battles that nothing classifies; leave such a line out of a purchase date.

**Game builds are kept apart** (`gameBuild`: 1301 is v29.2.3, 1320 is v30.0.0, 1326 is v30.0.1, 1330 is v30.0.2), and a note says so when
the runs span more than one. An update can change how runs end: v30 doubled Ray's attack on the Wave
Info panel. So answer "how far do my runs get" from the battles on the player's current build, and use
older ones only as a comparison, labelled with their version. A build with one or two battles is thin
evidence: say how many.

`--snapshot` takes the player folder the snapshot script printed (or one snapshot file) and marks each
battle the export also holds (same tier, kind, Dissonant tab and end wave) as `inExport`. When you combine the export's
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
| `dissonant` | `exportSaved`, `battleStarted`, else the export copies | The tab a Dissonant run goes without (`"Utility"`), `false` for a usual battle, `null` when nothing says. |
| `workshopPreset` | the export copies kept during the battle | The Workshop preset it was played on, by name (skill 1.14.0); `null` when no copy says. Not to be inferred from `dissonant`: either kind is played on either preset. A `--summary` line counts them and says when its medians mix presets; then compare battles of one preset from `--json`. |
| `end` `{wave, killedBy, by, league, rank, playerEnded}` | `battleEnded` event | The end box. `null` while a battle is running or when the capture stopped first. `playerEnded` is true when the box names no killer (Apathy): the player ended it, so its wave is not a death wave. |
| `report` `{gameTime, realTime, coinsEarned, coinsPerHour, cellsEarned, cellsPerHour, text}` | `roundStats` (ROUND STATS at the end), else the last STATS sweep | The game's own Battle Report. `source` says which; a sweep is not the end. |
| `realGameSpeed` | `gameExport` (the export's `gameplayTime` / `realTime` across rewrites) | Game seconds per real second: 3.91 to 3.97 at a displayed x5 across the author's battles (one capture piece read 3.65 over pauses). |
| `displayedGameSpeed` | the speed control | What the game showed, not how fast it ran. |
| `coinBonus` `{multiplier, total, rows}` | `coinBonuses` | The battle screen's coin multiplier and the All Coins Bonuses pop-up. |
| `deathWaveHealth[]` `{wave, multiplier, taggedKills}` | `upgradeInfo` "Bonus from Death Wave" with STATS "Killed With Effect Active / Death Wave" within a wave | The Death Wave health bonus as the Health pop-up showed it, and the tagged kills at that moment. |
| `deathWaveTaggedKills`, `bonusHealthFromDeathWave` | end of battle (ROUND STATS or last sweep) | Totals for the battle. |
| `enemiesPerWave` `{median, waves}` | STATS Total Enemies at each wave's end | Enemies destroyed per played wave, from waves filmed one by one; a row that stands for several (`wavesPassedOver`, lean filming or x6) is left out. Late in a run kills fall behind spawns. |
| `waveSkip` `{skipped, wave, share}` | `gameExport` (the export's WavesSkipped and wave) | The share of wave numbers the game skipped, by its own count. |
| `inExport` | `--snapshot` | The export's run list holds the same battle. |
| `gameBuild` | `gameExport` (the export the game wrote during the battle), else `run.json` | The game build the battle was played on. |
| `cash` `{earned, wave, perMinute, latestPerMinute}` | `gameExport` `cashEarned` (the export's CashEarnedThisRound; TowerCollect d0889d3, 2026-12-08, and later) | Cash the battle has earned by the game's own count; `perMinute` over the whole battle so far, `latestPerMinute` between the last two exports, both per **real** minute. `null` on earlier runs. § 7. |
| `towerStats` `{<upgrade>: {value, number, unit, level, wave}}` | `towerStats` (the in-run upgrade cards) | Each stat's value **as displayed in battle**, with every card, module, lab and relic applied. |
| `perks` | `perks` (the Perks list) | The perks the battle held at its last read. |
| `survival` | each wave's `survival` | Damage Taken, Bonus Health Gained, Health Regenerated and Damage Blocked running totals at the last wave read. |
| `warnings` | — | What could not be read. Report these as gaps. |

Every number is parsed from the game's text, and the text is kept beside it. A figure the tool could not
read is `null`, never filled in. For anything the summary does not cover (damage or coins by source,
Utility counts, the health trace, cash), read the run's files directly: `README.md` in TowerCollect §
"What it writes" names every field. `stats-sections.jsonl` lines are `{battle, sweepWave, sections:
{<section>: {<row>: "<text>"}}}` under the game's own section and row names; from TowerCollect
555c337 (2026-12-08) a line whose sweep lacked rows names them in `missing` (`"Section/Row"`), and a
`statsSweep` event's `rows` counts rows under the game's names (144 when whole) with the raw count in
`rowsRead`. Use `missing`, not `rows`, to tell whether a sweep is complete.

**New on game build 1320.** The STATS list has two more rows, `Damage/Smite` and `Damage Blocked/The
Dome` (`survival.csv` gains the column `DamageBlocked.TheDome`; read that file by header, older runs lack
it). Both read 0 on an account without Chain Lightning+ or The Dome. `readings.jsonl`
`enemies.Ray.attack` is twice `enemies.Basic.attack` on build 1320 and equal to it on 1301.

## 3. Which source to trust, by question

| Question | Use | Why |
|---|---|---|
| Coins/hour, cells/hour, run length, death wave, killer for runs in the export's 30 | Either; prefer `battle_history` for the list and TowerCollect for wave-level detail | ROUND STATS and the export's run records agreed on every battle checked. |
| The same, for runs older than the export's last 30 | TowerCollect | The export keeps only 30. |
| How far a run gets, or would get, on a tier | The player's own recorded death waves on the current game build (export + TowerCollect, a battle in both counted once) | The SDK's uncalibrated simulation is far short on Tier 7, no model includes The Dome, and v29 death waves are not evidence about v30 runs (`references/sdk-accuracy.md`). |
| A stat's value in battle (Damage, Health, Attack Speed, …) | `towerStats` | Measured, with perks applied. The SDK's `workshop.inRunCardValue` (4.1.0) gives the card's number before perks; its plain Workshop values matched the cards in only a quarter of readings (`references/sdk-accuracy.md`). |
| Death Wave health bonus at a point in a run | `deathWaveHealth` readings | Measured. The SDK reproduces them on Tier 7, and from 5.0.0 gives a rate for any tier or league from the share of waves skipped (§ 5). |
| Total Coin Bonus | `coin_bonus` (SDK) or `coinBonus` (measured) | They matched in 187 of 187 reads. A mismatch means the export is older than the battle. |
| Real game speed, real-time rates | `realGameSpeed`, or the Battle Report's Real Time | The displayed speed overstates it. |
| Wave Skip share | `waveSkip`, or `--summary`'s `waveSkipShare` | The SDK skips 17% against a measured 20% at card level 6. |
| Enemies per wave | `enemiesPerWave` | Past wave 2,000 these are kills, which fall behind spawns as the tower loses; that is not an SDK spawn error. |
| Which perks a run took and when | `perks` and `readPerksPickedFromSaveRoot` | The export holds only the run in progress; TowerCollect keeps every battle's. |
| A Workshop row's value, level, max level or x1 price as the Workshop shows it | The Workshop survey's `workshop.json` (§ 6) when there is one, else the SDK | Read from the screen. Prices and max levels matched the SDK on build 1320; values differ where a card or substat feeds them. |
| How much cash a run earns, and how long an in-run target takes | `cash` (§ 7) with `workshop.cashCostBetween` | The SDK prices the levels; only the battle knows its cash income. |
| What The Dome blocked, what Smite dealt | STATS `Damage Blocked/The Dome`, `Damage/Smite` (build 1320) | No SDK model includes either. |
| What levels a tournament wave takes | `tournament_wave_plan` with the recordings file (§ 5) | The end wave alone does not say how steeply hits rise; a recording does. |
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
  `deathWaveHealth[].taggedKills`. The rate is
  `mechanics.deathWaveHealthBonusPerTaggedKill {tierOrLeague, options: {waveSkipShare}}` with this battle's
  `waveSkip.share` (SDK 5.0.0); a pop-up reading checks it: (multiplier − 1) / taggedKills from the same moment. Use the
  lab level from the export.
- **Real time**: divide game-time figures by `realGameSpeed`, not by the displayed speed.
- **Enemies per wave**: compare `enemiesPerWave.median` with `mechanics.expectedOrdinaryEnemiesPerWave`
  at the battle's tier and a mid-run wave below 2,000. A gap later in a run means the tower fell behind
  (kills, not spawns), not that the SDK spawns too many.
- **Coin what-ifs**: `coin_bonus` still answers them; check its current total against the measured
  `coinBonus.total` first, and say which one you quote if they differ.
- **Tournament plans** (SDK 6.4.0): `out/tournament-recordings.json` holds each recorded tournament wave by wave, with
  the conditions its heat named. The player writes it with `pnpm tournament-recordings` in TowerCollect; it does not
  follow new runs, so `--summary` names the file with its last tournament's date. Pass it as `recordingsPath` to
  `tournament_wave_plan`, with the snapshot folder and the `exports/` folders of the tournament runs in `snapshotsDir`.
  If the newest recorded tournament is missing from it, ask the player to run the command again. A tournament played at a much
  lower part of the account's history can miss by a quarter: read `fit.perRun`.
- **Spending and lab plans**: `plan_spending` and `survival_rank` read only the export's runs; they do not
  read TowerCollect's records. They do read its export copies as readings of the account: on SDK 4.2.0 or
  later pass `snapshotsDir: [<player folder>, ...exportDirs]` (`towercollect_runs.py --export-dirs`, which
  lists each run's `exports/` and each Workshop survey's) and
  `fitRuns: 12` to `survival_rank`, and the same `snapshotsDir` to `plan_spending`, so each run is fitted
  with the workshop it was played with instead of being skipped. Set the plan's `forecast.coinsPerHour.median` beside `--summary`'s farm
  `coinsPerHour.median` for the same tier. Within 10%, quote the plan. Further apart, quote both, say
  which runs each covers (the plan: full farm runs since `regimeBreaks`; the summary: recorded battles,
  possibly older), and date purchases with the figure from the more recent runs:
  recorded coins per hour × the plan's `forecast.hoursPerDay` gives coins per day to divide a price by.
  Say it is your adjustment, not the plan's.

## 6. The Workshop survey

`./capture --workshop-survey` (TowerCollect 083a89d, 2026-12-07) reads the Workshop outside a battle: every
Attack, Defense and Utility card and its info pop-up, and every weapon box on the Ultimate tab. It buys
nothing and takes about two minutes. It writes `out/workshop-<time>/workshop.json`, with a copy of the
export from before and after in `exports/`. `--summary` names the newest survey in a note (and
`workshopSurvey` under `--json`): its folder, time, game build, how many upgrades and weapons it read,
and whether the SDK check was run.

Read `workshop.json` directly when a survey exists and the question is what the Workshop shows:

- `tabs[].upgrades[]` `{name, stat, card {value, valueNumber, valueUnit, price, priceCoins, maxed},
  info {level, maxLevel, description, details[]}}`: each row's displayed value, its x1 price at the
  account's discount, and its current and maximum level. `stat` is the SDK's name for the row.
- The Ultimate tab's `weapons[]` `{name, slot, stats[{order, label, value, cost, costStones, maxed}]}` and
  `newWeapon.stones`: each stone stat's displayed value and next-level price, and the price of the next
  weapon. For The Dome, its three boxes show the next level's stones: before SDK 4.6.0 this was the only way to
  price them, and from 4.6.0 it checks the SDK's ladder, which is from the game files and not yet read on screen.
- `topBar.before {coins, gems, stones}`; `aborted` or `stopped` set, or `refusals[]` non-empty, means the
  survey did not finish: say which rows are missing (`tabs[].notSeen`).

`pnpm workshop-check <folder>` (run by the player in TowerCollect) compares the survey with the SDK and
writes `workshop-check.jsonl` beside it: one line per disagreement `{kind, where, observed, predicted,
error}` and a `{kind: "summary", check, compared, matched, largestError}` line per check (`maxLevel`,
`price`, `maxed`, `value`, `uwCost`, `uwValue`, `newWeapon`). On build 1320 (2026-12-07) every max level,
price, Max card, weapon stone price and the next-weapon price matched. Three card values did not, and
they are the known gaps: Damage (the Damage card) and Orb Speed and Death Defy (armor substats), which
`workshop.inRunCardValue` adds for a battle. Five weapon values read above the SDK's chart because the
chart is the bare stone ladder, without labs, relics or substats: that is expected, not an error. A
disagreement in `price` or `maxLevel` would be news: report it, quote the survey, and name the SDK version.

The survey is a reading of one preset on one day. A value on it is the Workshop row, not the in-battle
card. Its field names above are from TowerCollect's source; no survey file was on hand to check them
against, so if a field is missing, read the file's own keys.

## 7. In-run buying: cash a minute, held cash, small rungs

In-run upgrades are bought with cash, and how much cash a run has is something only a recorded battle
knows. Use this when the player asks what to buy during a run, in what order, or how long a target takes.

- **Cash a minute.** `cash.latestPerMinute` is the battle's cash income per real minute between its last
  two exports; `cash.perMinute` averages the battle so far (income grows through a run, so the latest is
  the one to plan the next purchase on). An `upgradeVisit` event carries `cashPerMinute` too. Price a
  target with `calc_run workshop.cashCostBetween` (levels gained this run) and divide by the rate for the
  minutes it takes. Say it is this battle's rate at that wave, and that free upgrades will land some of
  the levels.
- **Cash held for interest.** TowerCollect's buyer keeps enough cash for a wave to pay its full interest:
  the Max Interest cap over the rate, $72.6K on one account (Interest / Wave 99, Interest lab 8, Max
  Interest lab 11). `upgradeBought` lines carry `held`, `heldBack: true` when a buy stopped to protect it,
  and `overspent` (with an `upgradeOverspend` event) when a buy still left cash under it. For a player
  who buys by hand the same rule holds `[mechanic]`: interest is paid on cash held, up to the cap, so
  cash spent below cap ÷ rate gives up interest every wave until it is rebuilt.
- **Small rungs, not one long target** `[consensus, one account's replay]`. A buy order is a queue: the
  first entry the cash does not cover takes everything until it is met. On one Tier 7 farm a $27M entry
  (Enemy Health Level Skip to 100) took every dollar from wave 21 to wave 255, and Health and Damage got
  nothing but free upgrades until wave 500. Naming each stat several times in small steps, set between
  the others (Health +50, Damage +50, Health +300, …), buys every stat's cheap rows first, and free
  upgrades then land on dearer rows. When you give a player an in-run order, give it this way, each
  rung priced with `workshop.cashCostBetween`.
- **As a TowerCollect preset.** Its `upgrade-presets.json` entries take `"gain": N`, the levels the stat is
  to have gained this battle, in place of `"to": <in-run level>`. `gain` is the same count
  `workshop.cashCostBetween` prices by, so a rung's cash price does not change when the Workshop level
  is raised, and the SDK's price for `fromLevel: 0, toLevel: N` is the rung's whole cost. A preset may
  also take turns by the cash a minute (`"bracketMinutes"`, an entry's `"brackets"`); turns share cash
  evenly and cost about 2.5% of the skipped enemy level-ups in one replay, so prefer rungs.
- **Test before adopting.** `./capture --upgrades-replay out/<run> [preset]` gives a preset the cash and
  free upgrades a kept run had and prints what it would have bought by each wave, beside what the run
  did. It clicks nothing. Suggest the player replays an order you propose on a recent farm run before
  using it; the replay takes cash as the run earned it whatever is bought, so it cannot show an order
  that would have earned more.

Never write or edit the player's preset file. Give the order; they change it.

## 8. Limits

- Since 2026-12-12 a well-recorded kind of battle is filmed **lean**: one film every 50 waves (`collectMode` event,
  `run.json` `collect`), and at x6 some waves are let by. The gaps are not missed battles. Death waves, reports, cash and
  skips are unaffected; wave-by-wave questions need a fully filmed run (tournaments always are).
- TowerCollect can switch the Workshop preset (`--workshop-preset`). **A switch moves coins**, either way, and the game allows it only with no battle in hand, which is also when TowerCollect makes it: `meta-workshop-labs.md` § 6. (TowerCollect's own notes, 2026-12-17, still call the price unknown.)
- A game update splits the record. Battles before and after it are different evidence (§ 2); the script
  keeps them apart by build.
- Runs made before a TowerCollect fix carry its fault. Before 0066aca (2026-12-07) a spell of recogniser
  trouble could leave some ten waves with no row; before b08b7c2 (2026-12-08) one missed card could stop
  a stat being bought for the rest of a battle, so a low in-run level there may be the tool's doing, not
  the cash; before 82176c0 a `demonModeArmed` after a `demonModeOff` is noise; before 555c337 a sweep
  could file `Enemies Hit By` rows under `Damage Blocked`, so an odd `Damage Blocked/Flame Bot` in an
  older sweep is suspect; on the first build-1320 run (2026-12-07 19:21) every Wave Info reading is
  marked incomplete because the reader did not yet accept Ray's doubled attack.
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
