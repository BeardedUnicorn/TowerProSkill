# SDK accuracy — where the models are known to be off, by SDK version

Read this in every session, with or without TowerCollect runs. The SDK prices and plans well, but a few of
its models are known to be off for real accounts. A player who quotes one of those figures to make a
decision deserves to know, whether or not they record their battles.

Written 2026-12-07 from comparing one account's recorded battles (TowerCollect, Tier 7 farming, 17 runs)
with SDK 4.0.0 and 4.0.1. It holds for that account; the SDK's own `oracle_traps` is the live list.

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
   - **4.0.1 or later**: `survival_rank` leaves runs the player ended out of its fit. Tell: on an account
     with `killedBy` 99 runs, `fit.runsUsed` is lower than the farm runs `battle_history` lists.
   - **In-run card values** (TheTowerSDK PR 5, not in a release at 2026-12-07): `calc_list {filter:
     "inRunCardValue"}` matches `workshop.inRunCardValue`.

Compare it with the pin in `references/version.md`. **When the server is newer than the pin**, call
`oracle_traps` for each area in § 2 before quoting it (§ 4), and drop any caveat the newer SDK no longer
needs. Do not tell a player their SDK is wrong about something it has since fixed.

## 2. Known off, and what to say

When you quote an SDK figure in one of these areas, add one line saying it is a model known to be off here
and, if the player has one, what their measurement says. Do not average a model with a measurement.

| Area | Off by | On SDK | What to quote instead |
| --- | --- | --- | --- |
| **Stat values in battle** (Damage, Health, … as the in-run upgrade card shows them) | Workshop values leave out in-run cards and module substats: matched 1,609 of 6,553 card reads; Damage about 4x below the card with the Damage card at level 7 | 4.0.1 and older | TowerCollect `towerStats` if recorded. Otherwise say the SDK figure is the Workshop value before the Damage card (x4 at card level 7), the Cash card and armor substats. Once `workshop.inRunCardValue` exists, use it: it matched 400 of 429 reads, but Range, Land Mine Damage and the two Enemy Level Skips are still off. Workshop values still rank Workshop buys, since a buy moves the base the cards multiply. |
| **Survival simulation** (`calc_run survival.simulateRun`) | Uncalibrated, it predicted wave 1,376 against real Tier 7 deaths at 2,527 to 3,621 | all | The player's own death waves: `battle_history` runs killed by an enemy, and TowerCollect `--summary` death waves. |
| **`survival_rank` with player-ended runs** | Fits runs the player ended (`killedBy` 99) as deaths: leave-one-out error 47% with them, 5.6% without | 4.0.0 and older (fixed in 4.0.1) | On 4.0.0 with such runs, say its wave gains are unreliable and why; its order may still be sensible. On 4.0.1+, quote it with `fit.leaveOneOutError`. |
| **Wave Skip share** (`waveSkipChance`, coin and kill totals that lean on skips) | Card level 6 says 17%; 20.0–20.5% of wave numbers were skipped in 15 Tier 7 battles | all | The run's own share: TowerCollect `waveSkip`, or `wavesSkipped ÷ wave` from the export's run records. Say coin totals built on 17% run a little low. |
| **Game speed in tournaments** | Farm battles ran 3.92–3.97 game seconds per real second at x5, Gold tournaments 3.49–3.58: about 13% below the SDK's x4 | all at 2026-12-07 (the other thread left farm speed at x4) | Convert a tournament's game time with that battle's own clocks (`realGameSpeed`, or the Battle Report's Game Time ÷ Real Time). Never divide by the displayed x5. |
| **First enemy attack level skip** | The game counts its first attack skip one skip earlier than `simulateEnemyLevelSkips`, before wave 200 | all | Treat a low attack count early in a battle as off by one, not as a different chance. |

**Not an SDK error: enemies per wave late in a run.** Past wave 2,000 STATS shows 5–22% fewer enemies per
wave than the SDK's spawn model (141–166 against 171–179). Those are enemies *destroyed*; as a tower starts
losing, kills fall behind spawns. Below 2,000 the two agree. Read a gap there as the tower falling behind,
not as the SDK spawning too many, and say so if the player asks.

The whole eDamage and eHP models have not been compared with a run. `[unverified]`

## 3. Close or exact

Quote these as models without a caveat:

- **Exact:** the Wave Info panel (spawn rate, chances, elite, boss and fleet rows, speed, mass, and Basic
  health and attack once trade-off perks are applied); perk due waves (238 of 238); in-run cash prices;
  the Total Coin Bonus rows (187 of 187 reads).
- **Close:** the Death Wave health bonus on Tier 7 (median error 1.3% over 189 readings; 44 of 44 in
  `sdk-check`); coin wave payout (0.93–1.07 of the run records, except with the x1.80 coin trade-off perk,
  which the SDK cannot see).

## 4. The live list: `oracle_traps`

The SDK records each known modelling gap as a trap in its knowledge base, and newer releases add and
retire them. From SDK 4.0.1 the wave skip, attack level skip and late enemy count findings above are there.
Call `oracle_traps {id: "<area>"}` with a plain name (`"wave skip"`, `"enemy level skip"`,
`"in-run upgrades"`, `"survival"`, `"game speed"`) when:

- the server is newer than the pin in `references/version.md`, before quoting an area in § 2; or
- you are about to quote a model this file does not cover, for a decision that matters.

Its entries are written for people editing the SDK. Take from them what the model gets wrong and by how
much, then say it to the player in one plain line. If `oracle_traps` and this file disagree, the newer
source wins: name the SDK version you checked.
