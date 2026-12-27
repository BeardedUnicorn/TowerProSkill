# Community calculators and the SDK: what answers each question, and what is missing

Checked 2026-12-11 against SDK 4.3.0 (`calc_list`, 1,753 calculators) from the calculator and tool threads in the Discord forum #player-driven-guides; updated 2026-12-12 for SDK 4.4.0 (1,764), which added seven of the missing calculators, six acronyms and three knowledge entries, 2026-12-18 for SDK 4.6.0 (1,771), and 2026-12-21 for SDK 6.5.0 (1,837), which corrects many formulas and adds the tournament planner but closes none of the gaps in § 2.

**Rule for the coach.** TheTowerSDK is the only source of calculations. When a player asks a question one of these community tools answers, use the SDK handle in the middle column. Never quote a number from a community sheet or site, and never send the player to one in place of an answer. Where the SDK has nothing ("missing"), say the figure cannot be computed yet and work from the account's measured runs instead. Handles marked *generated* are exported from the SDK's source but not yet curated: read `calc_describe` before trusting one, and say it is uncurated when a recommendation rests on it. Handles marked *4.4.0* need that server or later: on an older one `calc_list` does not find them, so fall back to the "before 4.4.0" note.

## 1. Covered by the SDK

| Question (community tool) | SDK answer |
|---|---|
| Rank coin, damage and health purchases by ROI (Effective Paths sheet) | `plan_spending` (labs by slot-hour, the rest by coin); `plan_effective_path` |
| Coins per hour or per day of a farm; estimated coin earnings (Blender CPM Calculator; Estimated coin earnings worksheet) | `plan_spending.forecast` / `planning.forecastIncome` (median of full farm runs, 25th–75th band) |
| **Which tier to farm** (the "optimal farming tier problem" calculator; mytower.app's which-tier tool) | *4.4.0* `calc_run planning.farmingTiers {savePath, args: {options: {snapshots, deathWaves, simulateMissing}}}`: coins per real hour per tier, best first, the farm tier anchored to its measured rate. It ranks only tiers it has a wave for (the account's farm runs there, `deathWaves` you supply, or the survival model with `simulateMissing`, slow); the rest come back in `notRanked`. Read its `warnings` and `anchor`: when it cannot fit kill coins to the account's runs, or the anchor is far from 1 (1,020 on the eval fixture), the ranking rests on the model's tier-and-wave shape alone, so present it as a modelled ranking to test with real runs. Before 4.4.0: `coin_bonus {tier}` for the multiplier only, and real runs |
| **GT+ or Golden Tower duration next** (GT+ vs GT duration interactive ROI calculator) | *4.4.0* `uw.goldenComboVsDuration {durationSeconds, durationLevel, goldenComboLevel?, killsPerSecond, permaGoldenTower?}`: gain per stone for each, as a share of the income earned inside Golden Tower windows, not of the whole run. `killsPerSecond` is the player's estimate; say the answer rests on it |
| **Perks due by wave** (Perks on Wave X Calculator) | *4.4.0* `perks.wavesDue {wavesRequiredLabLevel, standardPerksBonusLabLevel?, perkWaveRequirementAt?, count?, untilWave?}`: the wave each perk falls due, PWR reach-back included (checked against the wiki schedule and a v29.2.3 run read on screen) |
| **Stones to make a weapon permanent** (Simple pPS Calculator; pBH, pGT, pCF) | *4.4.0* `uw.permaStonePath {weapon, durationLevel, cooldownLevel, extraDurationSeconds?, cooldownChangeSeconds?}` for Poison Swamp, Black Hole, Golden Tower, Chrono Field: the cheapest pair of levels reaching duration ≥ cooldown and its stones (perma Poison Swamp from 0/0 is 1,768). Seconds from outside the stone ladder (duration labs, substats, the +12 s Black Hole perk, which lasts one run) go in `extraDurationSeconds`; without them Black Hole is reported unreachable |
| **Multiverse Nexus sync** (the MVN calculator on Tower Tools) | *4.4.0* `uw.multiverseNexusSync {goldenTowerCooldownSeconds, blackHoleCooldownSeconds, deathWaveCooldownSeconds, …Duration…, rarity}`: the shared cooldown (average plus +20/+10/+1/−10 s by rarity) and each weapon's uptime. It rounds half to even like the Effective Paths sheet; the game's own rounding was not read |
| **Golden Bot against the UW cycle, with or without Galaxy Compressor** (Galaxy Compressor & Golden Bot sync) | *4.4.0* `uw.goldenBotWindowOverlap {weaponCooldownSeconds, weaponDurationSeconds, botCooldownSeconds, botDurationSeconds, galaxyCompressorRarity?, packageChance?, …}`: the share of the weapon's window the bot also covers, as min / mean / max over when the bot first fires (not documented); with Galaxy Compressor the cycles drift toward the mean |
| **Coins a day to keep mastery labs running** (Coins per day to sustain perma mastery labs) | *4.4.0* `lab.sustainCoinsPerDay {labs: [{lab, fromLevel, toLevel?}], modifiers?}`; set it against `forecast.coinsPerDay` |
| **What a tournament wave takes** (how many levels to reach wave 1,000 in Platinum) | *6.1.0* `tournament_wave_plan {wave, league, snapshotsDir, recordingsPath}`: workshop and lab levels only, fitted to the account's own tournaments (`sdk-tools.md` § 2) |
| Enemy level skip chance and what the next level costs (Tower ELS Simulator) | `workshop.levelSkipChance`, `workshop.levelSkipNextLevelPrice`, `mechanics.diminishedLevelReductions`; ELS+ multiplier `mechanics.levelSkipEnhancementMultiplier` *(generated)* |
| ELS vs ELS+ return (Interactive ELS vs ELS+ RoI Calculator) | `mechanics.computeElsRoiPerLevel`, `mechanics.computeElsRoiPct` *(generated)* |
| Wave Skip's effect on run length (Wave Skip impact on run time duration) | `mechanics.waveSkipTimeSaved`, `mechanics.waveSkipResourceMultiplier`, `mechanics.buildWaveSkipCardRoiRows` *(generated)* |
| Black Hole Digestor with Wave Skip (Joined effect of BHD and Wave Skip) | `mechanics.blackHoleDigestorCpkBonusPct` with `mechanics.waveSkipFreeUpgrades` *(generated)* |
| Module shards to a level (Efficient Shard Leveling Calculator, the per-module part) | `module.shardCostBetween` |
| Reroll cost by locked substats (Module Effects Reroll Calculator, the cost part) | `data.getModuleRerollCost` *(generated)* |
| Fetch upgrade order (Fetch Optimal Upgrade Calculator) | `mechanics.buildFetchUpgradeRoiRows`, `mechanics.simulateFetchDrops` *(generated)*; prices `guardian.statCostBetween` |
| Golden Bot upgrade cost (Gold Bot Information & Upgrade Path) | `bot.statCostBetween`; coverage `mechanics.goldenBotRangeCoverageFraction` *(generated)* |
| Wall coin costs (Guide to Wall Coin Costs) | `workshop.coinCostBetween` / `workshop.accountCoinCostBetween` on the Wall stats; `lab.coinCostBetween` for Wall labs |
| Death Wave figures (Tower Death Wave Data Sheet) | the `deathWaveHealth` calculators (`calc_list {filter: "deathWave"}`); measured Death Wave from TowerCollect where recorded |
| Golden Combo payout | `mechanics.goldenComboPayout`, `mechanics.goldenCombo` *(generated)* |
| Thorns hits to kill | `mechanics.thornsHitsToKill` *(generated; right at 25% and 50% from 5.0.0)* |
| UW uptime from duration and cooldown | `mechanics.computeUptimeRatio` with `uw.statValue` *(generated)* |
| Community shorthand from the build guides | *4.4.0* `oracle_expand` knows `JFMS`, `devo`, `Krash`, `SWS`, `gOAt`, `Windmill` |

Also exported by 4.4.0, uncurated: `mechanics.perkWaveInterval`, `mechanics.multiverseNexusOffsetSeconds`, `mechanics.recoveryPackagesPerWave`, `mechanics.galaxyCompressorSecondsPerPackage`.

Exported by 4.6.0, uncurated: `mechanics.tournamentConditionLevelAt {league, condition, wave}` and `mechanics.tournamentHeatStepAt {wave}` (a heat condition's level, `meta-tournaments.md` § 7), `data.tournamentBracketPrizeMultiplier {league, playerCount}` (a small bracket's share of its prizes), `data.findLabUnlock {labName}` (the tier and wave that open a lab), `mechanics.waveAcceleratorEffectiveWave`, `mechanics.waveInfoTournamentSpawnChanceAt` and `mechanics.waveInfoTournamentSpeedStepAt`.

Exported by 5.0.0 to 6.5.0, uncurated: `mechanics.weaponHitDamage` and the hit calculators beside it, `mechanics.theDomeHitMultiplier {attackReductionPercent, amplificationPercent, stacks}` and `theDomeStacksAfterHit`, `mechanics.damageUnderCap`, `mechanics.nukeKills`, `mechanics.autoPickedPerk`, `mechanics.enemyTravelSeconds`, `mechanics.expectedEnemyAttacks`, `mechanics.expectedSpawnedOrdinaryEnemiesPerWave`, `data.eventMissionMedals`, `save.readRunWeaponReach` (`sdk-tools.md` § 4).

## 2. Still missing

1. **Shard split across modules** (Efficient Shard Leveling Calculator, the allocation part). Main-stat gains of different module types have no common unit outside the eHP and damage models, so the SDK left it out. Rank shard spends by the bottleneck instead (`account-assessment.md` § 5).
2. **Chance to roll a target substat set** (New Module Effects Reroll Calculator, the odds part). The SDK has reroll prices but no substat roll weights. Do not estimate odds.
3. **Damage-slider target for a hoard or glass-cannon farm** (the GC guide's DIY slider, 6,000 minus the wave reached). A community rule of thumb with nothing to model it from; quote it as the guide's method, `[consensus]`. The **Vault's** Damage Cap Slider is another thing and has a rule: `mechanics.damageUnderCap` (6.3.0).
4. **What a set of perk bans and an Auto Pick order does to a run.** The SDK has the game's offer rules (`mechanics.simulatePerkAutoPicks`, which the survival planners use) but it takes a random-number object, so `calc_run` cannot call it; `mechanics.autoPickedPerk {offer, rankedPerks}` (which of an offer is taken) and `perks.wavesDue` can be called. Do not quote a simulated coin or wave gain for a perk setup: reason from the rules in `meta-economy.md` (only as many perks are ranked as Auto Pick Ranking has levels; an offer with none ranked takes its first option), say it is reasoning, and check it against the perks a recorded battle really took (`perks` in `towercollect_runs.py --json`). `[checked on SDK 6.5.0]`
5. **`SLIME`** is not in `oracle_expand`: its expansion was never read (the Orbless guide defers to another guide).

## 3. Claims checked by SDK 4.4.0

- Workshop Range's maximum is **69.5 m** `[mechanic]` (wiki and the workshop table at level 79; oracle `range`).
- Workshop orbs at a **60 m** minimum, following range at less than 1:1: from the wiki only, `[unverified]` on oracle `orb`.
- **The Wall halving thorn damage is not supported** by any source; oracle `wall` carries it as an unverified warning. (The Wall Thorns lab makes the Wall deal 1–20% of the tower's thorns, which is something else.) Do not quote the halving as a rule.

Not inventoried: "Calculations for complex stats", "GT and Damage Increase Calculator Sheets", "Spreadsheet Data Companion", "Mastery Tracker" and the bots and trackers (Run Tracker Bot, WaveTrace, Project Rend, JD's tools, mytower.app beyond the tier question). Their threads were listed but not opened.
