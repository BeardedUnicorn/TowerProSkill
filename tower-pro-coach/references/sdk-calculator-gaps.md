# Community calculators and the SDK: what answers each question, and what is missing

Checked 2026-12-11 against SDK 4.3.0 (`calc_list`, 1,753 calculators), from the calculator and tool threads in the Discord forum #player-driven-guides.

**Rule for the coach.** TheTowerSDK is the only source of calculations. When a player asks a question one of these community tools answers, use the SDK handle in the middle column. Never quote a number from a community sheet or site, and never send the player to one in place of an answer. Where the SDK has nothing ("missing"), say the figure cannot be computed yet and work from the account's measured runs instead. Handles marked *generated* are exported from the SDK's source but not yet curated: read `calc_describe` before trusting one, and say it is uncurated when a recommendation rests on it.

## 1. Covered by the SDK

| Question (community tool) | SDK answer |
|---|---|
| Rank coin, damage and health purchases by ROI (Effective Paths sheet) | `plan_spending` (labs by slot-hour, the rest by coin); `plan_effective_path` |
| Coins per hour or per day of a farm; estimated coin earnings (Blender CPM Calculator; Estimated coin earnings worksheet) | `plan_spending.forecast` / `planning.forecastIncome` (median of full farm runs, 25th–75th band) |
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
| Golden Combo payout (part of GT+ vs GT duration ROI) | `mechanics.goldenComboPayout`, `mechanics.goldenCombo` *(generated)* |
| Thorns hits to kill | `mechanics.thornsHitsToKill` *(generated)* |
| UW uptime from duration and cooldown (the arithmetic in Simple pPS Calculator) | `mechanics.computeUptimeRatio` with `uw.statValue` *(generated)* |
| Lab cost and time to sustain mastery labs (Coins per day to sustain perma mastery labs, the inputs) | `lab.coinCostBetween`, `lab.durationDaysBetween` against `forecast.coinsPerDay` |
| Coin multiplier on another tier (part of the farming-tier calculators) | `coin_bonus {tier}` |

## 2. Missing or only partly covered: to add to the SDK

Each entry: what the coach needs, the community tool that answers it today, inputs and output.

1. **GT+ vs Golden Tower duration, which to buy next** (GT+ vs GT duration interactive ROI calculator). Inputs: GT duration level and next price, GT+ level and next price, kills per second in the window. Output: coins per stone for each. The Golden Combo pieces exist; no comparator puts them against duration.
2. **Optimal farming tier** (the "optimal farming tier problem" calculator; mytower.app's which-tier-to-farm). Inputs: per-tier coin bonus (`coin_bonus`), the account's expected death wave per tier, coins per wave curve. Output: coins per real hour by tier. Today `coin_bonus` gives only the multiplier side and `meta-economy.md` § 2 says to compare real runs.
3. **Perks on wave X** (Perks on Wave X Calculator). Inputs: Waves Required lab level, PWR picks and when, Standard Perk Bonus, perk count thresholds (200 base, 250/300/350 after 20/30/40 perks). Output: the wave each perk falls due, including the reach-back when a PWR pick lands. The rule is in the SDK knowledge base (`meta-economy.md` § 9) but no calculator returns it.
4. **Perma targets in stones** (Simple pPS Calculator; the same question for pBH, pGT, pCF). Inputs: weapon, current duration and cooldown levels, perks and substats that add duration. Output: the cheapest stone path to duration ≥ cooldown. `calc_list {filter: "perma"}` returns nothing.
5. **Multiverse Nexus sync** (the MVN calculator on Tower Tools that the GC guide points to). Inputs: GT, BH and DW cooldowns, MVN rarity (+20/+10/+1/−10 s), cooldown substats. Output: the shared cooldown and the uptime of each weapon. Only `mechanics.deathWaveCooldownWithMvn` exists.
6. **Golden Bot and Galaxy Compressor sync** (Galaxy Compressor & Golden Bot sync). Inputs: bot cooldown and duration, GComp rarity and recovery-package rate, UW cycle. Output: how often the bot window lands in the UW window. `mechanics.galaxyCompressorTimeBoost` and `mechanics.estimateBotUptimeFraction` are pieces, not the answer.
7. **Shard split across modules** (Efficient Shard Leveling Calculator, the allocation part). Inputs: each module's level, main-stat gain per level, shard balances per type. Output: where the next shards gain most. Only the per-module price exists.
8. **Chance to roll a target substat set** (New Module Effects Reroll Calculator, the odds part). Inputs: module rarity, substat pool after bans, locked slots. Output: expected reroll shards to hit the target. Only the per-roll cost exists.
9. **Mastery-lab sustain** (Coins per day to sustain perma mastery labs). Inputs: the mastery labs queued and their levels. Output: coins per day needed to keep them running back to back. The pieces exist; a declared handle would stop the coach adding them by hand.
10. **Damage-slider target for a hoard or GC farm** (the GC guide's DIY damage slider, 6,000 minus the wave reached). Community heuristic; worth a calculator only if the SDK can model the wave a damage level reaches. Low priority.
11. **Acronyms the oracle does not know.** `oracle_expand` returns nothing for `JFMS`, `devo`, `SWS` (Shockwave Size), `Krash` (Kill Reduction and Sync Hoarding); `gOAt`, `Windmill` and `SLIME` are not checked there either. Add them to `ACRONYM_EXPANSIONS` with the readings in `glossary.md` § 9.
12. **Claims to verify.** The Krash guide says the Wall halves thorn damage; the community puts workshop Range's maximum at 69.5 m and workshop orbs at about 60 m. None are in the oracle.

Not inventoried: "Calculations for complex stats", "GT and Damage Increase Calculator Sheets", "Spreadsheet Data Companion", "Mastery Tracker" and the bots and trackers (Run Tracker Bot, WaveTrace, Project Rend, JD's tools, mytower.app beyond the tier question). Their threads were listed but not opened.
