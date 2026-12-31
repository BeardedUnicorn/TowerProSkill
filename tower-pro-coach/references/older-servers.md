# Older and stale SDK servers

Read this only when the server is older than 6.9.0, or answers like a stale build. On 6.9.0 and later
nothing here applies. What newer SDKs fix is in `references/sdk-accuracy.md`.

**Version checks.** `next_unlocks` and `coin_bonus` exist from SDK 1.5.0. If they are missing, the server
is older: coach with the rest and tell the player an update adds unlock pricing and the coin-bonus
breakdown. **Stale build:** a checkout that was pulled but not rebuilt serves new tools over old data.
The signs are `next_unlocks` answering without `ultimateWeapon.stones` / `labs.gemRushEfficiency` and with
no `rushGems` on any running lab, or `readLabsFromSaveRoot` having no `gemRushEfficiency` field. Say so and
ask for a rebuild; until then treat those prices as unavailable, not as "nothing to unlock".
The same happens on every release: a 1.7.2 checkout that was pulled but not rebuilt still reads a v29.2.3
export (build 1301) as `checked: false`, "Game build 1301 is newer than 1296". Rebuilding fixes it; the
server process must also be restarted, because a running server keeps the old `dist/` loaded.
The snapshot script shows the same fault in a checkout: it prints the version from `package.json`, so
`SDK 4.3.0` beside a bare `build 1320` (no `v30.0.0`) and 47 readers means the checkout was pulled to
4.3.0 but its `dist/` was built before it. The MCP server may be a different install (the `.mcpb`
extension) and be current while the checkout is stale: say which one is behind.
**Which version is running:** from 2.1.0 the server writes one line to its log (stderr) at start:
`[thetowersdk] <version>: <n> tools, <n> prompts, export <path> | no export found, notes in <dir>`. A
player who can open the MCP log can read the version and whether the export was found from it. Without the
log, tell versions apart by what answers: `chart_rows {chart: "ultimate-weapons:stone-costs:max-costs"}` answers from 6.9.0, `calc_run mechanics.coinBonusEnhancementMult {args: {level: 250}}` gives 3.5 from 6.8.1 (3 before), `calc_list {filter: "farmingTierCells"}` matches `planning.farmingTierCells` from 6.8.0, `whats_due` exists from 6.7.0, `calc_list {filter: "boundGainBySourceShare"}` matches `mechanics.boundGainBySourceShare` from 6.6.1, `calc_list {filter: "autoPickRuns"}` matches `perks.autoPickRuns` from 6.6.0, `survival_rank` rows carry `meanWavesGained` from 6.5.0, `tournament_wave_plan` exists from 6.1.0 and takes `recordingsPath` from 6.4.0, `calc_list {filter: "weaponHitDamage"}` matches from 6.0.0, `calc_run data.getModuleRerollCost {args: {lockedSubstats: 0}}` gives 10 from 5.0.0 (40 before), `calc_list {filter: "findLabUnlock"}` matches `data.findLabUnlock` from 4.6.0, `patch_notes` reaches v30.0.2 from 4.5.0, `calc_list {filter: "farmingTiers"}` matches `planning.farmingTiers` from 4.4.0 (before it, the calculators `sdk-calculator-gaps.md` marks *4.4.0* are missing: use the fallback it gives), `list_exports {entry: "save", filter: "PerkPresets"}` matches
`readPerkPresetsFromSaveRoot` from 4.3.0, a list is accepted as `snapshotsDir` from 4.2.0,
`calc_list {filter: "inRunCardValue"}` matches one calculator from 4.1.0, `calc_list {filter: "deathWaveHealth"}` matches three calculators
from 4.0.0, `calc_run mechanics.enemyBalanceSpawnMultiplier {args: {gameLevel: 7}}` gives 1.612 from 4.0.0
(1.9 before), `list_exports {entry: "save", filter: "PerksPicked"}` matches
`readPerksPickedFromSaveRoot` from 3.9.0, `calc_describe workshop.cashCostBetween` says "levels gained this
run" from 3.7.1, `calc_list {filter: "cashCostBetween"}` matches one
calculator from 3.1.0, `plan_spending` and `survival_rank` exist from 3.0.0,
`calc_list {filter: "vault.v29"}` matches four calculators from 2.1.0, and `chart_series` /
`save_series` exist from 2.0.0.
**Older than 6.9.0:** `plan_effective_path {family: "economy", variant: "stone"}` pays a Golden Combo the account has not
unlocked and never lists it as a step. Without GT+, every `roi` reads too high (about 9% on one account) and Golden Tower
Duration most of all, so two close steps can stand in the wrong order; with every weapon owned, GT+ is missing from the
list: price it with `next_unlocks` and `uw.goldenComboVsDuration` and argue it from `meta-ultimate-weapons.md` § 9. The
`health` variants give every step an `roi` of 0, in list order: do not quote them.
**Older than 6.8.1:** the Coin Bonus and Cells / Kill enhancements count only to level 200 of 300. For an account past 200
`coin_bonus` fails or reads the row low (each level adds 0.01 to the multiplier).
**Older than 6.8.0:** there is no `planning.farmingTierCells`: compare cells an hour from real runs on both tiers.
`uw.statValue`, `uw.stoneCost` and `uw.maxLevel` return `null` for Golden Tower "Bonus" (use "Multiplier"), and
`perks.autoPickRuns` refuses `grantRandomWeapon`. `survival.simulateRun` has no `basis`.
**Older than 6.7.0:** there is no `whats_due`: for a check-in make the readings in `check-in.md` § 5. An event has no end
date (`readEventShopFromSaveRoot` has no `endsAt`): give one only when the player did. `forecast.hoursPerDay`, and so
coins and cells a day, count Dissonant runs as hours in a run: on one account that read 20.3 hours where 16.6 were farmed,
so take a day with a Dissonant run in it off before dating a purchase. The event shop reader gives a running event
whose relic text names no event the relics of an earlier year (New Year 2026-12: Party Popper, Champagne, Firework
Rocket, Gift Box, where the event has Rich Sapling, Best Wishes, New Plans and Golden Fortune): do not name such an
event's relics from it.
**Older than 6.6.1:** three figures are off (`sdk-accuracy.md` § 2 has each). `plan_spending` can rank a lab on a source
that brings few coins first (Gold Bot - Duration above all): hold every `labQueue` gain against its source's share of
coins in the run records. `survival_rank` credits Workshop Health, Health Regen and the level skips past their in-run
ceilings: read where the in-run level stood at death before pricing more. `earnedThisCycle.cells` includes cells spent
on boosts and no warning says so.
**Older than 6.6.0:** `perks.autoPickRuns` is missing, so nothing plays a perk setup out. Argue bans and the Auto Pick order
from the rules in `meta-economy.md` § 9 and from the perks a recorded battle took, and say it is reasoning, not a simulation.
**Older than 6.5.0:** `survival_rank` ranks by `medianWavesGained`, which is noisier and undervalues Health (300 Health
levels: 34 waves on the mean, 12 on the median), and its fit moves with the random seed. Treat two candidates within a
few dozen waves as a tie. 6.4.0 and older also predict later farming runs about 8% low: Health bought with cash was left out.
**Older than 6.4.0:** `tournament_wave_plan` has no `recordingsPath`; it fits from end waves alone. **Older than 6.1.0:** the
tool is missing. Say that no calculator gives the levels a tournament wave takes, and argue from past placings.
**Older than 6.2.1:** a module slot's level counts past its module's rarity cap, and substats in unopened slots count too. Max
health, Damage, Total Coin Bonus (the Generator row) and the coin queue read too high for such an account. Check it:
`readModulesFromSaveRoot.equipped[].level` against `module.levelCapForRarity`. **Older than 6.2.0:** Dissonant runs are fitted as
farming runs, perks are left out of the survival model, and the damage path offers the Ultimate Crit mastery lab to accounts
without Chain Lightning.
**Older than 5.0.0:** these answers differ from the game's own files. Use the figure given here:
- Thorns at 25% and 50% read one hit too many (4 and 2 are right). Rerolls are priced one lock too high, and with 7 locks as
  free (`meta-modules-cards.md` § 4). The Shatter Shards lab is 20% a level (the older catalog
  holds 0.2).
- Level skips count flat at 100 from 101 to 1,599 raw; the game counts 850 as 218 and 1,599 as 289.
- `mechanics.deathWaveHealthBonusPerTaggedKill` is `null` off Tier 7 and Gold: use 0.0005 ÷ (1 − share of waves skipped).
- Perk odds read 65 / 20 / 15 (68 / 20 / 12 is right). Card odds follow the panel where a pull does not (`meta-modules-cards.md` § 8).
- Knockback Force, Rend Armor and the Wall have no screen formula; Range, Land Mine Damage and both Enemy Level Skips are
  unsettled in `workshop.inRunCardValue`; Range past 80 m is raised instead of reduced.
- A tournament wave is timed at 13 s where it lasts 26, and Scatter Amp (until 6.0.0) squares its hits.
**Older than 4.6.1:** `plan_spending` prices the Coin Bonus enhancement from level 0 whatever is owned (always "level 1, 5B
coins"). Read the owned level from `readWorkshopFromSaveRoot` and price it with `workshop.enhancementCoinCostBetween`.
**Older than 4.6.0:** it was not checked against the v30.0.2 game files. Say which of these bears on the
advice, and that updating fixes it:
- The Dome has no stone ladder (`uw.stoneCostBetween` is `null` for it; totals in `meta-ultimate-weapons.md`
  § 2), and perk 29 is not in `PERK_IMPORT_CATALOG` (it is "The Dome Cooldown -20%").
- First Perk Choice 2–3, Ban Perks 9 and Presets 6 return `null` from `lab.coinCostBetween`, and
  `plan_spending` cannot rank them: prices in `meta-economy.md` § 9. Generator Effect Bans 2 reads 162.5 days
  where the game takes 125.
- Tournament heat: every random condition follows one wrong curve, and thorns are off in Silver, Gold and
  Platinum. Use the table in `meta-tournaments.md` § 7 or the Heat panel.
- Enemies: Tiers 22–24 are far too weak (100 to a million times), and the Wave Info mix, speed and mass are
  wrong above Tier 14 and in every tournament league but Gold.
- Several module substats (`meta-modules-cards.md` § 4), Knockback Force from level 30, and Bot Range from
  relics.
**Older than 4.5.0:** an export from build 1326 or 1330 reads `checked: false`, "newer than 1320"; the readers
still answer. The lab-speed relic Polar Village (+4%, the Tower's Workshop event, 2026-12-08) is left out of lab
speed, so `plan_spending` and `readLabCostModifiersFromSaveRoot` run labs slow for an account that owns it
(x2.247 against x2.333 on one account). `workshop.relicBenefitByStat` and `coin_bonus` count it and the
event's other relics correctly.
`patch_notes` ends at the v30 preview.
**Older than 4.3.0:** a game v30 export (build 1320, data version 37) reads `checked: false`, "Game build
1320 is newer than 1301". The readers still answer, but The Dome's slot draws a slot-count warning, the
perk presets and the second and third first-perk slots are not read, the unlock ladders stop at nine
(9,705 and 14,650; the tenth rungs are 3,650 and 4,800), and `patch_notes` ends at v29.2.3. Coach from it,
say once that the server predates the player's game version and what that leaves out, and quote the tenth
rung from `references/version.md`.
**Older than 4.2.0:** `snapshotsDir` takes one folder only and the survival fit sees its 60 newest files,
so a fit often brackets few runs: say how many (`fit.runsUsed`) and that it may be few.
**Older than 4.1.0:** no `workshop.inRunCardValue`; a stat's in-battle value is the Workshop value before
the Damage and Cash cards and the armor substats (`references/sdk-accuracy.md` § 2).
**Older than 4.0.1:** `survival_rank` fits runs the player ended (`killedBy` 99) as deaths, which badly
misfits it (47% leave-one-out error on one account, 5.6% without them): if the runs include player-ended
ones, say its wave gains are unreliable. A run the player ended showing up in `fit.perRun` or
`fit.skipped` is the tell.
**Older than 4.0.0:** eHP (`epaths.effectiveHealth`, `mechanics.effectiveHealth`, `plan_effective_path`
`health`) takes the Death Wave health bonus at the lab's cap, x(5 + 0.25 × level), from the first wave, and
the health paths offer the Death Wave Health lab; `survival_rank` leaves the bonus out everywhere; Enemy
Balance multiplies enemies by its cash value (x1.9 at level 7), 15–25% above the STATS tab. Older than
3.11.0, enemies per wave do not follow the Wave Info panel's spawn rate, and `plan_effective_path
{family: "economy", savePath}` leaves every card unequipped and the free-upgrade and Package Chance
values at defaults. Treat eHP and kill counts from these builds as too high.
**Older than 3.9.0:** no `readPerksPickedFromSaveRoot` (46 readers), and perk 9 is still named "Defense
Percent +4.00" without the "%".
**Older than 3.7.1:** `workshop.cashCostBetween` and `workshop.statValue` describe the cash row as the
level the stat stands at in the run. That description is wrong; the sum is unchanged, so pass levels
gained this run (`sdk-tools.md` § 4, "In-run upgrades, in cash") on any version.
**Older than 3.1.0:** no `workshop.cashCostBetween`, and `plan_spending` does not list in-run cash
purchases under `notRanked`. For a short run of in-run levels sum `workshop.statValue` `cashCost` one
level at a time (`level` = levels gained this run, from 0); for a long one, say the cash price needs the
update.
**Older than 3.0.0:** no `plan_spending`, `survival_rank`, `planning.*`, `survival.*`, `history.*` or
`currentRun.*` calculators, no `workshop.accountCoinCostBetween`, and `coin_bonus` / `plan_effective_path`
refuse `scenarios`. Work out income and uptime by hand (`data-access.md` § 4, "Rates", `account-assessment.md` §4), date a
purchase as price ÷ measured daily income, ask one `coin_bonus {overrides}` what-if per call, and build
the lab queue from `lab.durationDaysBetween`. Thirteen formatting handles were renamed in 3.0.0
(`formatting.formatCompact` → `format.compact`, …); the old names no longer resolve. The resource-drops
coin simulation (`simulateResourceDropsCoins`, `simulateWaveCoinRows`, `accumulateWaveEcon`) returns
different totals from 3.0.0 — a kill no longer pays more at a higher wave and a skipped wave spawns
nothing — so never set a figure from it beside one quoted from an older build.
**Older than 2.1.0:** no `vault.v29.*` calculators. The `vault.nodeKeysCost`, `vault.nodeKeysBetween` and
`vault.treeKeysRemaining` handles that build does have price the **pre-v29** trees: never quote them for
a current account. Read `VAULT_V29_*` with `find_rows` instead.
**Older than 2.0.0:** no `chart_series`, `save_series` or `…Between` range calculators (sum single levels,
or use `form_calc`), and four workshop handles have their old names: `mechanics.workshopStatValue` (now
`workshop.statValue`), `mechanics.standardElsCoinUpgradeCost` (`workshop.levelSkipNextLevelPrice`),
`mechanics.getWorkshopUtilityLevelSkipChance` (`workshop.levelSkipChance`) and
`data.computeWorkshopStatNumericValueAtLevel` (`workshop.tableValue`). On that build
`mechanics.workshopStatValue` answers in a planning sheet's units with no unit named (Enemy Level Skip
reads ten times too high, Recovery Amount a hundred times too low) and its level-skip price is one row
late: use its `coinCost` only, and suggest the update.
**Older than 1.7.2:** the same `checked: false` warning on build 1301. 1.7.2 found no field or reader
change in that build, so coach normally, say once that the SDK predates the player's game version, and
suggest the update.
**Older than 1.7.1:** `readEventShopFromSaveRoot` has no `earnTrack` field and its `relics[]` rows carry
`earnThreshold`. That build mixes the relics the event awards with the ones its shop sells; ask for an
update (or a rebuild) and until then do not tell the player which relics the event gives or at how many medals.
