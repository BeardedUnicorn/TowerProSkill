# SDK accuracy — where the models are known to be off, by SDK version

Read this in every session, with or without TowerCollect runs. The SDK prices and plans well, but a few of
its models are known to be off for real accounts. A player who quotes one of those figures to make a
decision deserves to know, whether or not they record their battles.

Written 2026-12-07 from comparing one account's recorded battles (TowerCollect, Tier 7 farming, 17 runs)
with SDK 4.0.0 and 4.0.1, and updated 2026-12-08 for SDK 4.1.0–4.3.0 and game v30, 2026-12-18 for SDK 4.5.0 and 4.6.0, 2026-12-21 for SDK 5.0.0 to 6.5.0 (re-run on 6.5.0), and 2026-12-27 for SDK 6.6.0, which adds `perks.autoPickRuns` and changes no other figure, and the same day for 6.6.1 and 6.7.0 (three faults this file listed are fixed; `whats_due`; re-run on 6.7.0), and 2026-12-30 for 6.8.0 to 6.9.0 (cells by tier, a locked Golden Combo, The Dome in the health path; the same calls run on 6.7.0 and 6.9.0 side by side). It holds for that
account; the SDK's own `oracle_traps` is the live list. 2026-12-27 (skill 1.15.0): three rows from the same account's coaching
log, where the coach had to correct the same reading more than once.

## Contents
1. Which SDK is running
2. Known off, and what to say
3. Close or exact
4. The live list: `oracle_traps`

---

## 1. Which SDK is running

The server does not report its version through a tool. Find it, in order:

1. The snapshot script prints it: `snapshot ok: …, SDK <version>` (Step 3), from the SDK checkout the
   MCP config starts. If the player runs the `.mcpb` extension instead, the app shows its version.
2. Otherwise tell versions apart by what answers (`references/older-servers.md` lists the tells for
   older builds). For the fixes below:
   - **6.9.0 or later**: a locked Golden Combo pays nothing in the stone path, and the health path knows The Dome. Tell:
     `chart_rows {chart: "ultimate-weapons:stone-costs:max-costs"}` answers; 1,887 calculators in all.
   - **6.8.1 or later**: the Coin Bonus and Cells / Kill enhancements count to level 300. Tell: `calc_run
     mechanics.coinBonusEnhancementMult {args: {level: 250}}` gives 3.5 (3 before).
   - **6.8.0 or later**: farming tiers by cells. Tell: `calc_list {filter: "farmingTierCells"}` matches
     `planning.farmingTierCells`; `uw.statValue` answers for Golden Tower "Bonus" (`null` before).
   - **6.7.0 or later**: `whats_due` exists, an event has `endsAt`, and hours per day leave Dissonant runs out. Tell: the
     tool is listed; `calc_list {filter: "eventWindowForNumber"}` matches `data.eventWindowForNumber`; 1,859 calculators in all.
   - **6.6.1 or later**: a lab's gain is held to its coin source, in-run ceilings are modelled, and the cells counter
     carries a warning. Tell: `calc_list {filter: "boundGainBySourceShare"}` matches `mechanics.boundGainBySourceShare`.
   - **6.6.0 or later**: a perk setup can be played out. Tell: `calc_list {filter: "autoPickRuns"}` matches
     `perks.autoPickRuns`; 1,840 calculators in all.
   - **6.5.0 or later**: `survival_rank` compares upgrades run by run. Tell: its `ranked[]` rows carry
     `meanWavesGained` and `wavesGainedError`; 1,837 calculators on 6.5.0.
   - **6.4.0 or later**: `tournament_wave_plan` takes `recordingsPath`. **6.1.0 or later**: the tool exists.
   - **6.2.1 or later**: a module's slot level counts only up to its rarity cap, and unopened substats not at all.
   - **6.0.0 or later**: kill speed and max health come from the account. Tell: `calc_list {filter:
     "weaponHitDamage"}` matches `mechanics.weaponHitDamage`.
   - **5.0.0 or later**: formulas from the v30.0.2 game files. Tell: `calc_run data.getModuleRerollCost {args:
     {lockedSubstats: 0}}` gives 10 (40 before) and `mechanics.thornsHitsToKill {percentOfMaxHealth: 50}` gives 2 (3 before).
   - **4.6.0 or later**: tables checked against the v30.0.2 game files. Tell: `calc_list {filter:
     "findLabUnlock"}` matches `data.findLabUnlock`; 1,771 calculators in 4.6.0.
   - **4.5.0 or later**: a build 1330 export reads `checked: true`, and the patch-note archive reaches
     v30.0.2 (`patch_notes`).
   - **4.4.0 or later**: the build-guide calculators (`references/sdk-calculator-gaps.md`). Tell:
     `calc_list {filter: "farmingTiers"}` matches `planning.farmingTiers`; 1,764 calculators in 4.4.0 and 4.5.0.
   - **4.3.0 or later**: reads game v30. Tell: `list_exports {entry: "save", filter: "PerkPresets"}`
     matches `readPerkPresetsFromSaveRoot`, and `calc_run uw.unlockStonesBetween {args: {ownedFrom: 0,
     ownedTo: 10}}` gives 13,355 (`null` before).
   - **4.2.0 or later**: `snapshotsDir` takes a list of folders and the survival fit reads every file.
     Tell: a list is accepted (before, "snapshotsDir must be text").
   - **4.1.0 or later**: in-run card values. Tell: `calc_list {filter: "inRunCardValue"}` matches
     `workshop.inRunCardValue`.
   - **4.0.1 or later**: `survival_rank` leaves runs the player ended out of its fit. Tell: on an account
     with `killedBy` 99 runs, `fit.runsUsed` is lower than the farm runs `battle_history` lists.

Compare it with the pin in `references/version.md`. **When the server is newer than the pin**, call
`oracle_traps` for each area in § 2 before quoting it (§ 4), and drop any caveat the newer SDK no longer
needs. Do not tell a player their SDK is wrong about something it has since fixed.

## 2. Known off, and what to say

When you quote an SDK figure in one of these areas, add one line saying it is a model known to be off here
and, if the player has one, what their measurement says. Do not average a model with a measurement.

| Area | Off by | On SDK | What to quote instead |
| --- | --- | --- | --- |
| **Stat values in battle** (Damage, Health, … as the in-run upgrade card shows them) | From 5.0.0 `workshop.screenValue` and `workshop.inRunCardValue` hold the game's formula for all 48 upgrades, cards, masteries, modules, enhancements, relics and vault included, but the value is **before perks** and only as complete as the input built for it (`unread` names what was left out). `workshop.statValue` is the bare table, about 4x below the Damage card at card level 7. The new formulas have not been held against recorded cards here `[unverified]` | perks: all. 4.1.0–4.6.1: Range, Land Mine Damage, both Enemy Level Skips unsettled. 4.0.1 and older: no cards at all | TowerCollect `towerStats` if recorded. Otherwise `workshop.inRunCardValue`, said as "what the card shows before perks"; on 4.0.1 or older say the SDK figure is the Workshop value before the Damage card (x4 at card level 7), the Cash card and armor substats. Workshop values still rank Workshop buys, since a buy moves the base the cards multiply. |
| **Survival simulation** (`calc_run survival.simulateRun`) | Uncalibrated, it rests on a placeholder hit curve (its own warning says so): wave 1,376 against real Tier 7 deaths at 2,527 to 3,621 on 4.0.1, and 2,302 against deaths near 4,400 to 4,800 on 6.5.0. **On a tier the account has not farmed it is far too low even when calibrated**: 1,129 on Tier 6 where three farm runs had ended at 5,658 to 5,933 (6.9.0, fitted to 13 Tier 7 runs at a 3.3% miss) | all. From 6.8.0 the answer carries `basis {calibrated, tierMeasured, killSpeedMeasured, reliable}` | Nothing with `basis.reliable: false`; the same goes for a tier ranking's `simulateMissing`. The player's own death waves: `battle_history` runs killed by an enemy, and TowerCollect `--summary` death waves. |
| **`survival_rank` with player-ended runs** | Fits runs the player ended (`killedBy` 99) as deaths: leave-one-out error 47% with them, 5.6% without | 4.0.0 and older (fixed in 4.0.1) | On 4.0.0 with such runs, say its wave gains are unreliable and why; its order may still be sensible. On 4.0.1+, quote it with `fit.leaveOneOutError`. |
| **`survival_rank`, how good the fit is** | On one Tier 7 account 12 older runs predicted 10 newer ones 5.9% off on 6.5.0 (8.4% on 6.4.1, 13–15% on 6.0.0, 27–29% before). Runs of one unchanged account end about 7% apart, so no fit does better. A `leaveOneOutError` from 4 runs can read 3–4% and mean less than 8% from 12 | below 6.5.0 the order rests on noisier medians and undervalues Health | Quote `meanWavesGained` with `wavesGainedError`, `runsUsed` and `leaveOneOutError`. |
| **`tournament_wave_plan`, how good the fit is** | Same account, same day: 4 runs of 2 tournaments gave `heldOutError` 2.3%; 20 runs with snapshots gave 8.5%, one tournament missed by 27%. The second model was 21% off on the thin set and 8% on the full one | 6.1.0 and later | Give it every reading and recording there is, and quote the error with `runsUsed`. Where `secondOpinion` costs far more or less, say the cost is not known. |
| **`survival_rank` on a stat that reaches its in-run ceiling** | In long farm runs the in-run levels stop rising before the tower dies: Health and Damage at 6,000, both Enemy Level Skips at 699, and on one account also Recovery Amount 300, Max Recovery 500 and Defense Absolute 5,000, all by about wave 4,400 on Tier 7. Up to 6.6.0 the model credited Workshop levels past that: Health 4,180 to 4,500 read +65.5 waves and reads 0 on 6.6.1 | 6.6.0 and older. From 6.6.1 the ceiling is modelled when `snapshotsDir` holds exports taken mid-run, and a ranked row carries `inRunCeiling {level, reachedByWave, shareOfRuns}`; without such exports a warning calls Health's gain an upper bound | On 6.6.1+: quote the row, and say what `inRunCeiling` means. For Health it is "no gain in a farm run"; a level skip or Recovery Amount row still gains, less than it would without the ceiling. Damage is not ranked, so its ceiling is yours to state. On older servers read where the in-run level stood at death (`readInRunLevelsFromSaveRoot`, a recorded battle's `towerStats[...].level`) and say a level at its ceiling helps only the waves before it. Tournaments and pushes end long before any ceiling. |
| **`plan_spending` rows for a source that earns little** | The economy planner takes every kill to land inside the Golden Bot while it is up: it put the lab Gold Bot - Duration 1 (86.8B, permanent) first in `labQueue` on +1.5% coins where the bots brought 3 to 5% of the coins in the run records | 6.6.0 and older for six labs (Gold Bot - Duration, Golden Tower Bonus and Duration, the Death Wave, Black Hole and Spotlight coin bonus labs): from 6.6.1 such a row is held to its source's share and carries `sourceBound {source, sourceShare, relativeChange, modelledGainPerDay}`. Still open on every version: `coinQueue` rows and `plan_effective_path`, which keeps a 100% kill share | On 6.6.1+: quote a lab row as it stands; `sourceBound` shows the figure before the cut if the player asks why it fell (on one account Gold Bot - Duration 1 went from 3.2B to 0.23B a day, last of four). For a `coinQueue` row, or any lab row on an older server, hold the gain against the share of coins its source brings in `battle_history` (`coinsFromGoldenTower`, `coinsFromBlackHole`, `coinsFromSpotlight`, `goldenBotCoinsEarned`, …; `data-access.md` lists them) and rank by your own arithmetic, labelled as yours. |
| **`tournament_wave_plan` forecasts on one account** | Three tournaments forecast and then played: the median was 13%, 9% and 2% above the wave reached (Gold W1,008 against 1,144; Platinum W706 against 773 and 721), counted as `advice_log.py score` counts it, predicted over measured. Three is thin, and all three ran high | 6.4.0 to 6.9.0 (6.7.0 and 6.9.0 give the same plan on that account) | Log each forecast and score it (`advice_log.py forecast`, `score`); quote the account's own record beside `heldOutError`. Until an account has its own, say the model has run high where it was checked. |
| **`planning.farmingTiers` on a tier with only short runs** | It takes any farm-type run as a farm and leaves out the time between runs: two 11-minute runs to wave 131 put Tier 14 first at 1.73 times the coins an hour of the Tier 7 farm | all (4.4.0 on) | Read `hoursPerRun` and `farmRunsOnTier` on every row; leave out tests and pushes with `tiers`, or give the tier a full run's wave in `deathWaves` |
| **`planning.farmingTierCells`** | Close on one account: `anchor` 1.006 on Tier 7, and Tier 6 at wave 5,700 modelled 9% above Tier 7 where one full run on each, nine days earlier, measured 10% (5,755 against 5,224 cells an hour). On the evals' made-up account the anchor is 0.71. How the Death Wave Cells Bonus lab counts is the wiki's reading, not proven | 6.8.0 on | Quote it as a model with the wave it was given, and settle a close call with one full run on each tier |
| **`mechanics.equalAttackWave`** (the wave on another tier where a basic enemy hits as hard) | A first guess from enemy attack alone. One tier down it was close on one account (Tier 7 wave 4,842 gives Tier 6 5,760 to 5,820; measured 5,658 to 5,933); the SDK records that it names too early a wave at Tier 12 from a low farm tier | 6.8.0 on | A wave to try, for a neighbouring tier only, said as an estimate; never a predicted death wave. Not for Dissonant runs or pushes |
| **`perks.autoPickRuns` shares** | Not measured: the odds come from the game's offer rules on the model's own seeds and were not compared with the perks recorded battles took. Three offer rules are left to the caller or left out (`sdk-tools.md` § 5) | 6.6.0 on | "In 200 simulated runs", never "you will get". Where TowerCollect recorded the perks a battle took, quote those beside it |
| **What no survival model prices** | Orbs, thorns, the Wall, knockback, land mines, ultimate weapons, bots, enhancements, cards and modules are held as they are: the fit carries what they do today | all | Do not read their absence from a ranking as "not worth it". Argue them from the meta references. |
| **Wave Skip share** (`waveSkipChance`, coin and kill totals that lean on skips) | Card level 6 says 17%; 20.0–20.5% of wave numbers were skipped in 15 Tier 7 battles | all | The run's own share: TowerCollect `waveSkip`, or `wavesSkipped ÷ wave` from the export's run records. Say coin totals built on 17% run a little low. |
| **Game speed in tournaments** | Farm battles ran 3.92–3.97 game seconds per real second at x5, Gold tournaments 3.49–3.58: about 13% below the SDK's x4 | all at 2026-12-07 (the other thread left farm speed at x4) | Convert a tournament's game time with that battle's own clocks (`realGameSpeed`, or the Battle Report's Game Time ÷ Real Time). Never divide by the displayed x5. |
| **First enemy attack level skip** | The game counts its first attack skip one skip earlier than `simulateEnemyLevelSkips`, before wave 200 | all | Treat a low attack count early in a battle as off by one, not as a different chance. |

**Game v30 (builds 1320 to 1330): what no model has yet.** Say these once when they bear on the advice.

| Area | State at SDK 6.9.0 | What to say |
| --- | --- | --- |
| **The Dome** | Not in `survival_rank`, `survival.simulateRun` or `tournament_wave_plan`. From 6.9.0 the eHP model has it, as the community workbook's average (one hit a second, activations as fractions, one activation kept while Preservation is locked, where the game keeps none): `plan_effective_path` health orders its stone levels when a Dome level is named in `levels`, but on a tower built from zeros, not the account. Its levels are priced and valued from 4.6.0 (`null` before), and one hit through it from 6.3.0 (`mechanics.theDomeHitMultiplier`) | For an account that owns it, survival figures are understated by an unknown amount. Quote the player's own death waves. The health path's order of Dome stats is the workbook's opinion about an average tower: never a reason to buy The Dome. |
| **Ray's attack** | The SDK (4.6.0 on) takes Ray's attack as equal to Basic's, from the v30.0.2 game files; TowerCollect read it on the Wave Info panel at twice Basic's on build 1320 (equal on build 1301). Why they differ is not known | A survival fit made from v29 runs may flatter v30 runs that die to Rays. Compare death waves and killers before and after the update; do not pool them without saying so. |
| **UW+ gate** | `next_unlocks` and `uw.nextPlusUnlockStoneCost` still say "all nine", wording from before v30 | Unknown whether The Dome is required first. Do not state a count. |
| **A v29 export** | One ten-rung ladder for every export | `data-access.md` § 6, "An older export on SDK 4.3.0 or later". |

**Fixed in 4.6.0: what an older server gets wrong on v30.** `older-servers.md`, "Older than 4.6.0", has the list
(tournament heat, the new perk labs, The Dome's prices, lab speed short of one relic, several substats). On
4.6.0 repeat none of it.

**Fixed in 6.8.0 to 6.9.0**, so no longer caveats on those servers: a locked Golden Combo paid in the economy path and was
never offered, both 300-level enhancements stopped at 200, and the health path gave every
upgrade a gain of 0. `older-servers.md` has what to do on an older one.

**Fixed in 6.6.1 and 6.7.0**, so no longer caveats on those servers: a lab ranked on more coins than its source brings (six
labs), Workshop Health credited past its in-run ceiling, `earnedThisCycle.cells` passed on without a warning, Dissonant
runs counted in hours per day, and the New Year event's relics read as the year before's. `older-servers.md` has what to do
on an older one.

**Fixed in 5.0.0 to 6.5.0**, so no longer caveats: thorns hits at 25% and 50%, reroll prices, perk odds, level skips past
100, the Death Wave bonus off Tier 7, in-run Range and Land Mine Damage, Scatter Amp, Coin Bonus enhancement prices, and
module levels past the rarity cap. What each older build gets wrong is in `older-servers.md`.

**Not an SDK error: enemies per wave late in a run.** `mechanics.expectedOrdinaryEnemiesPerWave` is fitted to enemies
*destroyed*; `mechanics.expectedSpawnedOrdinaryEnemiesPerWave` (5.0.0) gives enemies *spawned* by the game's own rule, 4–17% more.
Past wave 2,000 STATS shows 5–22% fewer enemies per
wave than the SDK's spawn model (141–166 against 171–179). Those are enemies *destroyed*; as a tower starts
losing, kills fall behind spawns. Below 2,000 the two agree. Read a gap there as the tower falling behind,
not as the SDK spawning too many, and say so if the player asks.

The whole eDamage and eHP models have not been compared with a run. `[unverified]`

## 3. Close or exact

Quote these as models without a caveat:

- **Exact:** Workshop max levels, x1 coin prices and Max cards, every UW stat's stone price and the
  next-UW price (a TowerCollect Workshop survey of 44 upgrades and 6 weapons on build 1320, 2026-12-07);
  the Wave Info panel (spawn rate, chances, elite, boss and fleet rows, speed, mass, and Basic
  health and attack once trade-off perks are applied); perk due waves (238 of 238); in-run cash prices;
  the Total Coin Bonus rows (187 of 187 reads).
- **Close:** the Death Wave health bonus on Tier 7 (median error 1.3% over 189 readings; 44 of 44 in
  `sdk-check`; from 5.0.0 any tier or league, given its share of waves skipped); coin wave payout (0.93–1.07 of the run records, except with the x1.80 coin trade-off perk,
  which the SDK cannot see).

## 4. The live list: `oracle_traps`

The SDK records each known modelling gap as a trap in its knowledge base, and newer releases add and
retire them. From SDK 4.0.1 the wave skip, attack level skip and late enemy count findings above are there;
from 4.3.0 so are the tenth weapon and the v30 perk and tournament rules, and 4.6.0 retires The Dome's missing
stone ladder.
Call `oracle_traps {id: "<area>"}` with a plain name (`"wave skip"`, `"enemy level skip"`,
`"in-run upgrades"`, `"survival"`, `"weapon hit"`, `"thorns"`, `"game speed"`, `"ultimate weapon"`, `"perks"`) when:

- the server is newer than the pin in `references/version.md`, before quoting an area in § 2; or
- you are about to quote a model this file does not cover, for a decision that matters.

Its entries are written for people editing the SDK. Take from them what the model gets wrong and by how
much, then say it to the player in one plain line. If `oracle_traps` and this file disagree, the newer
source wins: name the SDK version you checked.
