# SDK tools: planners, calculators and game tables

What to call to price, plan or look something up, and how to read the answer. Reading the export itself is in
`data-access.md`. Figures known to be off are in `sdk-accuracy.md`.

## Contents
1. The planners: parameters and fields
2. Reading the planners' answers
3. Game data, formulas and knowledge (no account data)
4. Tables and calculators worth knowing
5. Calculator quirks

## 1. The planners: parameters and fields

`*` = required. Arguments are checked strictly: the export is `path` here and `savePath` on `calc_run` and
`plan_effective_path`.

| Tool | Parameters | Returns / limits |
|---|---|---|
| `coin_bonus` | `path`, `tier` (number; default = the tier selected in the save), `overrides` (object merged one level deep over the answer's `input`), `scenarios` (SDK 3.0.0: `[{name*, tier, overrides, dissonanceWave {tier, wave}}]`) | The Battle tab's **Total Coin Bonus** row by row: `bonus {disableAds, starterPack, epicPack, activeCards, modules, difficultyTier, themes, relics, enhancement, dissonance, total}` — every row is a multiplier and `total` is their product — plus the `input` it was built from. With `overrides` the answer adds `whatIf {overrides, input, bonus, totalRatio}`: the new rows beside the old, and `totalRatio` = new total ÷ old total. An override key the `input` does not have is refused. With `scenarios` the answer adds `scenarios[{name, tier, total, ratioToNow, changedRows[{row, from, to}]}]`, each against the save as it is. See § 2. |
| `plan_spending` | `path`, `snapshotsDir` (folder of stored readings; `~` is expanded), `timeZone` (IANA name such as `America/Denver`; UTC when omitted), `horizonDays` (default 3, max 14), `survival` (boolean, default true; false is fast and leaves workshop levels unranked), `workshopTargets` (`[{stat, toLevel}]`; default each survival stat to its next hundred), `dissonantWave`, `cellFloor`, `maxBoost`, `boostPrices` (`{"1.5": 15, "2": 100}`, cells per hour for one slot, as read on the Labs screen) | SDK 3.0.0. What the next **coins** should buy and when; up to a minute with the survival model. `{path, now, coins, cells, forecast, coinModel, labQueue[], coinQueue[], notRanked[], buyList, labSchedule, boostPolicy, dissonance, notes[], warnings[]}`. A part that could not be made is left out, not `null`. Field by field in § 2 "Reading `plan_spending`". Never covers gems, stones, medals, purchases or in-run cash (from 3.1.0 `notRanked` says so and names `workshop.cashCostBetween`). |
| `survival_rank` | `candidates*` (`[{stat, toLevel}]`; `stat` is Health, Health Regen, Defense Percent, Defense Absolute, Recovery Amount, Max Recovery, Package Chance, Lifesteal, Death Defy, Enemy Attack Level Skip or Enemy Health Level Skip), `path`, `snapshotsDir`, `tier` (default: the tier of the latest farming run), `mode` (`afk` \| `active`), `seeds` (default 100, max 400), `fitRuns` (default 6, max 12), `fitSeeds` (default 8, max 24) | SDK 3.0.0. About half a minute. `{tier, mode, baseline {p10, median, p90}, ranked[{stat, fromLevel, toLevel, coins, meanWavesGained, wavesGainedError, medianWavesGained, wavesPerBillionCoins, deathWave {p10, median, p90}}], fit {leaveOneOutError, runsUsed, perRun[], skipped[{runDate, wave, reason}], calibration}, assumptions, notes[], warnings[]}`. `coins` is the Workshop price at the account's discount. Ranked by the mean from SDK 6.5.0 (by the median, without the first two gain fields, before). See § 2. |
| `tournament_wave_plan` | `wave*` (20–5000), `league` (default: the save's current league, which after a promotion or demotion is not the one the last runs were in: name it), `path`, `snapshotsDir` (folder or list), `recordingsPath` (SDK 6.4.0: TowerCollect's `out/tournament-recordings.json`), `conditions` (the Heat panel's names; omitted, every simulated run draws its own), `pastConditions` (`{"2026-12-19": ["More Enemies"]}`, by the UTC day a tournament opened), `nearerWaves` (at most 4; `[]` for none), `chance` (0.05–0.95, default 0.5), `coinsPerDay`, `labSlots` (1–5, default 5) | SDK 6.1.0. Up to a minute. The workshop and lab levels a tournament wave takes. `{league, today {p10, median, p90}, plans[{targetWave, reachable, purchases[{name, kind, fromLevel, toLevel, coins, labDays}], coins, labDays, days, deathWave, medianRange, secondMedian, chance, secondOpinion}], coinsPerDay, excluded[{name, reason}], fit {heldOutError, secondHeldOutError, runsUsed, recorded, perRun[], skipped[]}, notes[], warnings[]}`. See § 2. |
| `whats_due` | `path`, `snapshotsDir` (folder or list; the 60 newest files are read), `timeZone`, `horizonHours` (default 24, at most 168), `boostPrices` (cells per hour for one slot by multiplier), `asOf` (an ISO moment, for an answer that can be repeated) | SDK 6.7.0. What is due in the horizon, in seconds and with no survival model: `export`, `tower`, `labs`, `boosts`, `tournament`, `event`, `coins`, `due[]` in clock order and `unknown[]` to ask the player. Every time is `{utc, local, hoursFromNow}`. It prices and never ranks, and it is for check-ins: a full review still reads every reader and `battle_history`. Fields and traps: `check-in.md`. |

## 2. Reading the planners' answers

- **They see one Workshop preset**, the one in use in the export: `plan_spending`, `survival_rank`,
  `tournament_wave_plan`, `coin_bonus`, `next_unlocks` and `plan_effective_path` alike. For another preset do not quote
  their Workshop rows, coin bonus or unlocks. Price its levels from its own row with
  `workshop.accountCoinCostBetween {stat, fromLevel, toLevel}`; to rank them pass an export written with it in use (a
  recorded battle's export copy, or a fresh one after the player switches). A switch between two readings counts as a
  Workshop change, so the survival fit drops the runs between them: if it fits none, say that and give no wave gains.
  Labs, stones, gems, cards and modules are the account's, whichever preset is in use.
- **Reading `plan_spending`** (SDK 3.0.0). Every gain is **coins per day**.
  - `forecast`: `tier`, `coinsPerRun` / `coinsPerHour` / `cellsPerHour` / `coinsPerDay` / `cellsPerDay`
    (each `{p25, median, p75}`), `hoursPerDay`, `runsUsed`, `regimeBreaks[{after, before, reason, ratio}]`
    (`reason` is `coin-bonus` when two readings show the Total Coin Bonus stepped, `income-step` when only
    the runs show it), `pausedRuns[]`, `uptime[{days, hoursPerDay, share}]` (last day, last week, whole
    window), `warnings[]`. Only full farm runs after the last break set the rates: on one real account a
    pack bought the day before left `runsUsed: 4` of 30. With one run the three percentiles are equal.
  - `coinModel`: `passThrough` (the share of a coin-bonus gain that reaches recorded coins; every
    coin-bonus gain in the queues is multiplied by it), `runToRunSpread` (how far this account's runs
    differ with nothing changed: 1.56 on one account), `waveCoinDrift`, `pairs[]`, `sources[]`,
    `killCoinScale`. Its warnings explain whether a change in income was distinguishable from that spread.
  - `labQueue[]` / `coinQueue[]` rows: `candidate`, `kind` (`lab`, `workshop`, `enhancement`), `coins`,
    `slotHours`, `gainPerDay {low, likely, high}`, `paybackDays`, `gainPerSlotHour`, `gainPerCoin`,
    `totalCoins` / `totalSlotHours` (with `gates[{name, coins, slotHours}]` included), `permanent`,
    `model` (for a workshop row, `wave survival (+57 waves from 2088)`), `confidence` (on workshop rows
    it has equalled the survival fit's leave-one-out error; `null` elsewhere), `overlaps[]` (candidates
    whose gain band overlaps this one: the order between them is not established). From SDK 6.6.1 a lab row cut to
    what its coin source brought in the runs has `sourceBound {source, sourceShare, relativeChange,
    modelledGainPerDay}`, its `model` ends "held to the coins <counter> brought", and a top-level warning names the
    rows cut. `gainPerDay` is the cut figure: quote it. `coinQueue` rows are never cut (`sdk-accuracy.md` § 2).
  - From SDK 6.7.0 `forecast.hoursPerDay` and `uptime` leave Dissonant runs out, finished or in progress, and a
    forecast warning counts them: coins and cells a day are what farming brings.
  - **The lab queue is sorted by gain per slot-hour, not by payback.** On one account its first row was
    a lab costing 87B coins that pays back in 874 days, ahead of one paying back in 18. Read
    `paybackDays` and `totalCoins`, and the top-level warning naming labs "not scheduled" because the
    forecast cannot pay for them inside the horizon.
  - A workshop row with `gainPerDay` 0 and `paybackDays: null` gained no waves in the model — an
    "ignore for now", not a bug.
  - `notRanked[{candidate, reason}]`: locked labs with the milestone that opens them, unmet
    prerequisites, and what no model prices (Labs Speed and Labs Coin Discount, module slot levels,
    workshop unlocks such as the Wall, the Recovery Package enhancement, attack workshop levels).
    Labs Speed not being ranked says nothing about its worth: argue it from `meta-workshop-labs.md`.
  - `buyList {balance, items[{name, coins, cumulativeCoins, affordableAt {early, likely, late}}]}`: the
    coin queue bought in order from the coins on hand. Dates are UTC ISO strings.
  - `labSchedule {timeZone, labSpeed, rows[], swaps[]}`: rows with `start: null` are running now; the
    rest are what to start when each slot frees: `slot`, `lab`, `toLevel`, `start`, `finish`,
    `startLocal`, `finishLocal`, `coinsNeeded`, `balanceWhenSlotFreed`, `boost`. Without `timeZone` the
    local times are UTC and a warning says so: pass the player's zone (ask once, or use the session's).
  - `boostPolicy {policy[{slot, multiplier, cellsPerDay}], cellsPerDay, netCellsPerDay, daysToFloor,
    renewAt[], fallback[]}`. Prices are the wiki's unless `boostPrices` is passed; the warning says so.
    Ask the player to read one price on the Labs screen before relying on the budget.
  - `dissonance {tier, currentWave, currentBonus, rows[{wave, totalBonus, gain, gainPerDay, cost,
    cellsCost, paybackDays}], breakEvenWave}`: `cost` is one farm run's coins given up. The waves are a
    table, not a prediction.
  - It reads the selected tier's farm runs. `survival: false` adds a warning that workshop levels were
    not ranked.
  - It does not rank the Workshop's own coin rows (Coins / Kill Bonus, Coins / Wave) and does not say so in
    `notRanked`; its "Coins / Kill Bonus" row is the lab. Read those levels yourself: below the cap they are often the
    cheapest buy.
- **`snapshotsDir`** (`plan_spending`, `survival_rank`, `tournament_wave_plan`) takes one folder (from SDK 4.2.0, or a list of
  folders) and reads its `.json` files, not subfolders. Income reads the 60 most recently written; from
  4.2.0 the survival fit reads every file and keeps the first and last reading of each stretch with the
  same workshop and cards, so a folder of thousands of export copies (TowerCollect's `out/<run>/exports`)
  brackets every run. Before 4.2.0 the fit too saw only the 60 newest. Pass the player's folder
  (`~/.tower-coach/snapshots/<playerKey>`), not the snapshots root. Both the snapshot script's files and
  kept `tool_export.json` copies are accepted; `advice-log.md` is ignored. A folder with nothing usable
  is an `error` ("no usable readings"); then call again without it. Without it the tools assume every
  past run was played with today's account, and say so in `warnings`.
- **`survival_rank` after a run on another tier.** It ranks for the tier of the most recent farming run.
  After a push or test run on a tier the account does not farm, that tier has one or two runs with no
  reading around them and the call fails with "no run in this save could be fitted": pass `tier` with
  the farming tier (one account, 2026-12-08: the default picked Tier 13 and failed; `tier: 7` with the
  snapshot folder and 28 export folders fitted 8 runs at a 6.2% miss).
- **Reading `survival_rank`.** `toLevel` is the level to reach: a `toLevel` at or below the current level
  comes back with `coins: 0`, no waves gained and `wavesPerBillionCoins: null`. The rows are ranked by
  `meanWavesGained` (SDK 6.5.0), the same simulated runs with and without the upgrade: a gain under about twice its
  `wavesGainedError` is noise. Older servers rank by `medianWavesGained` alone (`older-servers.md`). `baseline` is the
  predicted death wave now. `fit.leaveOneOutError` is how far a held-out run's wave was missed on
  average: it is how far to trust the baseline wave itself. Read it with `runsUsed`: 3.6% from 4 runs on one
  account, where a fair test of 12 runs on 10 later ones gave 5.9%.
  `fit.skipped[]` names runs left out and why — usually "workshop or cards changed between the readings
  around this run", which more frequent snapshots cure. The model is fitted, not derived: it reads
  the Workshop screen's max health (labs, modules, relics, vault), auto-picked perks, the tier's Dissonant boost
  and Health bought with cash (SDK 6.0.0 to 6.4.1), takes every run as AFK, and cannot price orbs, thorns, the Wall,
  knockback, land mines, enhancements or damage upgrades. State a result as "the model
  fitted to your runs predicts", never as a game rule.
  - From SDK 6.6.1 a run stops each upgrade at its in-run ceiling (Health, Health Regen 6,000; the level skips 699),
    and a ranked row has `inRunCeiling {level, reachedByWave, shareOfRuns}` when at least half the baseline runs hold
    that stat at its ceiling before they end. Health with it gains nothing in a farm run; a level skip or Recovery
    Amount still gains. The buying rate comes from exports taken mid-run, so pass `snapshotsDir` (with TowerCollect's
    export folders when there are any); without them a warning calls Health's gain an upper bound.
  - It knows nothing of The Dome: for an account that owns it, call its wave gains provisional. Where the player has
    recorded death waves, quote those as how far runs get, not `survival.simulateRun`, which without a fit falls far
    short of real Tier 7 runs.
- **Give the survival fit readings that bracket each run.** A player who buys workshop levels between runs needs a
  reading just before and just after each one, which the snapshot folder alone rarely has (one account: 2 of 6 deaths
  fitted, 11.5% miss). When TowerCollect is present pass its export copies too: `snapshotsDir` takes a list
  (`[<player folder>, ...exportDirs]` from `towercollect_runs.py --export-dirs`), with `fitRuns: 12` (the same account:
  6 of 6 deaths, 7.6-8.8% miss, no bias). Do the same for `plan_spending`, whose workshop rows come from the same fit.
- **Reading `tournament_wave_plan`** (SDK 6.1.0). A model fitted to the account's own tournaments, then a greedy search.
  - `today.median` is where the account ends now in that league; set it beside the real placings before quoting the rest.
  - `plans[]`, nearest wave first; each list is whole, not added to the one before. `reachable: false` means every
    level it may buy still falls short: the league wave needs something it does not price. `purchases[]` with
    `kind: "lab"` are permanent. `coins` is not reduced by coins on hand; `days` is coins ÷ `coinsPerDay` plus lab time.
  - **Pass `coinsPerDay`** from `plan_spending.forecast.coinsPerDay.median`. The tool's own forecast read 130B a day
    from the save alone and 35B with snapshots, for the same account on the same day.
  - `fit.heldOutError` with `fit.runsUsed` is how far to trust it. Few runs flatter it: 2.3% from 4 runs, 8.5% from 20.
    Pass every snapshot and TowerCollect `exports/` folder that holds a tournament, and `recordingsPath` when there is one.
  - `medianRange` is where the list ends if damage counts for less or more; `secondOpinion` is a second model's own list,
    `secondMedian` where the first list ends under it. Costs far apart mean the cost is not known: say so.
  - `excluded[]` is as important as the list: UWs, bots, cards, modules, masteries, enhancements, orbs, thorns and the
    Wall are never priced, so the answer is "by workshop and labs alone", not "the best way there".
  - No `conditions` means a random draw per run. On tournament day name the Heat panel's; a misspelt one is refused with
    the list of names. It never says which **rank** a wave earns: that depends on the bracket.
- **`coin_bonus` is a multiplier on what a run earns, not income.** It contains the tier's coin bonus, so
  it changes with `tier` (x30.07 at tier 7 and x20.11 at tier 6 on one real account) — never compare
  totals across tiers without also comparing how far the run gets. It does **not** contain the in-run
  factors: Golden Tower, Black Hole, Death Wave, Spotlight, Golden Bot, perks. Rows at exactly 1 are levers
  the account has not pulled (no pack, `enhancement` not unlocked, no dissonant boost on this tier).
  Useful `overrides`: `{"coinsCard": {"equipped": true}}`, `{"relicCoinBonus": 0.2}`,
  `{"purchases": {"hasStarterPack": true}}` — state pack what-ifs as facts, never as a push to buy.
- **`coin_bonus` scenarios.** A scenario that only changes `tier` has come back with `ratioToNow: 1` and
  no `changedRows` while its `total` differed: compare its `total` with the top-level `bonus.total`
  yourself. A `dissonanceWave` at or below the tier's current Dissonant best changes nothing.
- **`plan_effective_path` starts from zero levels unless told otherwise.** Without `savePath` (or
  `levels`) its steps are shaped, not real (`startedFrom: "zero"`). `savePath` works for `economy` only;
  the answer then lists `unmapped` candidates and `unfilledConfig` inputs (perks, module sub-effects,
  relic and vault bonuses) left at defaults (from 6.9.0 also three assist-module rarity steps it cannot read, Black Hole
  Digestor, Galaxy Compressor and Multiverse Nexus: argue those yourself), and it prices time with the **peak** coins/hour. From SDK
  3.11.0 it reads the equipped cards with their masteries and the free-upgrade and Package Chance
  workshop values from the save; older builds left every card unequipped. From SDK 6.9.0 it follows the community workbook v5.13.02.04.
- **The `damage` variants cannot answer for an account.** They always start from a config with no weapon owned, whatever
  `levels` says: `stone` and `farm-time` come back with no steps. Kill Wall and Cash Bonus research, new in the damage model
  at 6.9.0, are out of reach through this tool. Argue damage from `meta-ultimate-weapons.md` and say no calculator ranked it.
- **Golden Combo on the economy stone path** (SDK 6.9.0). With every weapon owned and GT+ locked, "GT Golden Combo" level 0
  is the unlock at the next UW+ price (500 for the first), and its levels follow in the order their gain earns. It is a
  model of the combo at default inputs: read `unfilledConfig`, and weigh it against `uw.goldenComboVsDuration`. Below nine
  weapons it is in `excluded`. Older servers never offer it (`older-servers.md`).
- **The `health` variants start from a level 0 tower**, never the account's: their order says what a new tower gains, not
  what this one should buy. From SDK 6.9.0 naming any of `domeBlock`, `domeAmplification`, `domeCooldown` or
  `domePreservation` (-1 is locked) in `levels` plans for an owner of The Dome (`sdk-accuracy.md` § 2).
- `plan_effective_path`: `cost` and `roi` units are per variant (time, coins or stones) and it can report
  "prerequisite not met" for labs the account already has. Use the ordering, not the absolute values.

## 3. Game data, formulas and knowledge (no account data)

| Tool | Parameters | Notes |
|---|---|---|
| `list_exports` | `entry*` (`data`, `save`, `node`, `mechanics`, `formatting`, `wiki`, `knowledge`, `builders`, `calculators`, `charts`, `sheets`, `bot`, `save-decoder`, `contributions`, `assets`), `filter`, `offset` | 300 names per page. Never invent an export name; look it up here. |
| `get_export` | `name*`, `limit` (default 40, max 100) | Preview, 12,000-character budget. |
| `find_rows` | `name*`, `where`, `search`, `fields` (string[]), `offset`, `limit` (default 20, max 100) | Rows of one table. Object-keyed exports gain a `_key` column. Note the column parameter is `fields` here and `pick` on `read_save_field`. |
| `describe_schema` | `table` (omit to list tables) | Declared shape of a data table. |
| `calc_list` | `filter`, `offset`, `limit` (default 60, max 100) | ~1,800 calculators; always filter, and page with `offset` when `matched` exceeds `shown`. Save-reading ones are `save.*`. |
| `calc_describe` | `id*` | Params with units, invariants, linked oracle traps. |
| `calc_run` | `id*`, `args` (object — calculator parameters go **inside** `args`), `savePath` | `savePath` decodes the export and passes it as the calculator's `root` / `parsedRoot` parameter. Unknown top-level keys are refused — a calculator parameter placed beside `args` instead of inside it is an error. A large result comes back as a preview, not whole. |
| `calc_chart` | `chart` | Which calculators produce a chart's numbers. |
| `calc_graph` | `concept`, `filter`, `offset`, `limit` | What feeds a number. Paged. |
| `chart_rows` | `chart`, `args` (string[]), `offset`, `limit` (default 40, max 100) | Published table rows as formatted text; omit `chart` to list the 73 charts. Handy ids: `vault:v29:harmony` / `:power` / `:enemy` (the two `vault:upgrades-and-cost:*` charts are pre-v29), `tournaments:rewards:<league>`, `ultimate-weapons:unlocks:stone-ladder`, `ultimate-weapons:stone-costs:<weapon>`, `ultimate-weapons:stone-costs:max-costs` (SDK 6.9.0: stones to max every stat and the UW+ of each weapon from level 0, unlocks left out), `bots:upgrades-and-costs:<bot>`, `guardians:upgrades-and-costs:<chip>`, `modules:costs:upgrade-costs-by-level`, `labs:gems:rush-gems-by-time-left`, `tiers:coins:coin-bonus-by-tier`, `currencies:cells:elite-cells-by-tier`. Before SDK 2.0.0 the Golden, Thunder and Amplify bot charts all returned Flame Bot's rows. |
| `chart_series` | `series`, `family` (`lab`, `workshop`, `card`, `ultimate-weapon`, `bot`, `guardian`, `module`, `enhancement`, `vault-v29`, `vault`, `unlock-ladder`), `entity`, `offset`, `limit` (default 40, max 100) | One cost or value curve as plain `{x, y}` numbers by id, e.g. `lab:damage:cost` (SDK 2.0.0). Omit `series` to list ids, narrowed by `family` / `entity`. `vault-v29` is the current vault; `vault` is the pre-v29 trees. For a price to quote, a `…Between` calculator is one call; this is for showing the player a whole curve. |
| `form_calc` | `id`, `input` (object) | The site's form calculators. Omit `id` to list; an `id` alone returns its fields and defaults. Ids differ from `calc_list` handles. The 15 ids: `lab.research`, `uw.stones` (one stat from `currentLevel` to `targetLevel`, per-level and total — use it instead of summing `uw.stoneCost`), `uw.inner-land-mines`, `assist.stones`, `module.cost`, `bot.upgrade` (medals), `guardian.upgrade` (bits), `workshop.upgrade` (enhancements only), `dissonance.boost` (the multiplier from per-tier bests), `uptime.ratio` (UW duration ÷ cooldown), `damage.reduction`, `thorns.damage`, `economy.coins-per-kill`, `enemy.wave`, `drops.enemy`. |
| `plan_effective_path` | `family*` (`damage` \| `economy` \| `health` \| `regen`), `variant*` (damage: `lab-time`, `lab-coins`, `farm-time`, `stone`, `coin`, `keys`; economy: `time`, `coin`, `stone`; health: `lab-time`, `lab-coins`, `stone`, `coin`; regen: `lab-time`, `lab-coins`), `steps` (default 10, max 200), `savePath` (**economy only**), `levels` (object merged over all-zero), `scenarios` (SDK 3.0.0: `[{name, levels}]`, each merged over the starting levels) | Returns `steps[{step,name,level,cost,roi}]` and `excluded[{sheetName,reason}]`; with `scenarios`, also `scenarios[{name, steps[], excluded}]` (`excluded` is a count there) to compare rankings. From a save it also passes the account's enhancement levels and lab speed (SDK 3.0.0), and a maxed candidate is excluded as "at its maximum level". From SDK 4.0.0 the `health` paths leave the Death Wave Health lab out, with a reason in `excluded`, while the bonus is below its cap: a lab level raises only the cap. See § 2 on zero-start. |
| `patch_notes` | **one** of `query`, `introduced`, `version`, `from`+`to`, `recent` per call (given two, it answers one and says which; a `from` later than `to` is refused); plus `limit` (default 5, max 25), `full` (boolean; bodies are cut at 600 chars without it) | With no argument: archive range and latest versions. Use to check whether advice predates a patch. |
| `wiki_search` | `query*`, `limit` (default 10) | Real page titles. Network. |
| `wiki_page` | `title*`, `section`, `offset`, `refresh`, `sourceId` (`fandom` \| `gamevault`) | 12,000 characters per call; `next` → `offset`. Wiki text is CC-BY-SA. Network. |
| `define_term` | `term*`, `domain` | Glossary; `found: false` rather than a near miss. `ambiguous: true` → pass `domain`. |
| `oracle_expand` | `term*` | Acronym → closed set of expansions. Use before interpreting player shorthand. |
| `oracle_search` | `query*`, `limit` (default 10, max 50) | Find an entity by player-facing name. `oracle_traps`, `oracle_brief` and `oracle_footguns` answer `found: false` for a name they cannot place instead of taking the nearest entity, so search first when unsure of the id. |
| `oracle_get` | `id*` | One entity: meaning, units, relations, sources. |
| `oracle_traps` | `id*` (entity id or plain name) | How this mechanic has been got wrong before. |
| `oracle_brief` | `mechanic*` | Units, valid range, implementing exports, traps. |
| `oracle_footguns` | `mechanic` (optional filter) | Irreversible upgrades and known footguns. **Call before recommending any spend.** |
| `oracle_map` | `family`, `includeSources`, `detail` | A whole system. Without `family` it is very large. |
| `oracle_coverage` | `asOf` | What the oracle does and does not know. |
| `oracle_contradictions` | — | Sources that disagree. |
| `sdk_sandbox_run` | `mode` (`list` \| `export` \| `calc` \| `format` \| `decode`), `name`, `entry`, `id`, `input`, `value`, `savePath` | Scratchpad. `mode: "format"` with a number `value` writes game notation; with a string it parses it. Annotated as not read-only, so a client may prompt for it; rarely needed. |

## 4. Tables and calculators worth knowing

Checked against the build-1301 export on 2026-11-25. Tables are read with `find_rows {name, where,
fields}`; calculators with `calc_run {id, args}`.

| Question | Where the answer is | Notes |
|---|---|---|
| What has the account's relic collection added, per stat? | `read_save_field {extractor: "readRelicsFromSaveRoot", field: "relics", where: {state: "unlocked"}, pick: ["index"], limit: 100}`, then `calc_run workshop.relicBenefitByStat {args: {relicIndices: [...]}}` | Returns fractions by the game's stat name (`LabSpeed: 0.035` is +3.5%, `CoinBonus`, `TowerDamage`, …). Filter on `state`, not `unlocked`: mailed relics pay nothing. `LabSpeed` is the relic input `form_calc lab.research` needs. |
| What is a relic, and where does it come from? | `RELIC_GAME_TABLE` (`index`, `stat`, `benefit`, `rarity`, `unlockType`, `unlockCost`, `releaseDate`) | Same index as the save rows. |
| What does an event award, and is the pass worth it? | `EVENT_RELIC_SETS` (`where: {event: "<name>"}` or `search`) | Each relic's stat, benefit, medal threshold, `needsEventPass`, later shop price (medals) and rotating price (gems). |
| Stones, gems and keys per league and rank | `TOURNAMENT_REWARD_ROWS` (70 rows), or `calc_run data.getTournamentRewardsForLeague {args: {league}}` | Exact rank bands; never interpolate. |
| Weekly mission track | `DAILY_MISSION_WEEKLY_REWARDS` | Gems, medals, stones, guild tokens per 5..35 missions. |
| Milestone rewards and unlocks | `MILESTONE_REWARD_ROWS` (`where: {tier}`) | Standard and premium tracks, by wave. |
| Tier coin bonus, tier battle conditions | `TIER_COIN_BONUS_ROWS`, `TIER_BATTLE_CONDITION_ROWS` (`where: {tier}`) | Conditions start at Tier 14. |
| Vault v29 key prices | `calc_run vault.v29.upgradeKeysCost {args: {upgrade, level}}`, `vault.v29.upgradeKeysBetween {args: {upgrade, fromLevel, toLevel}}`, `vault.v29.categoryUnlockKeys {args: {tree, category}}`, `vault.v29.treeKeysRemaining {args: {tree, levels}}` (SDK 2.1.0) | `upgrade` is the row key the save uses, `v29:<tree>:<Category>:<Name>` (`v29:harmony:Cards:Additional Card Slot` 0→2 = 15 keys; the Cards category unlock = 5). `tree` is `harmony`, `power` or `enemy`. Pass `readVaultFromSaveRoot.v29.levels` as `levels` unchanged for what is left of a tree; with no `levels` it is the whole tree (Power: 11,505 keys). The first upgrade in a locked category also costs its unlock. `null` = a misspelt key or a level the row does not have, not "free". **`vault.nodeKeysCost`, `vault.nodeKeysBetween` and `vault.treeKeysRemaining` (no `v29`) price the trees as they were before v29 — never use them for a current account.** |
| Vault v29 values and requirements | `VAULT_V29_POWER`, `VAULT_V29_HARMONY`, `VAULT_V29_ENEMY`, or `chart_rows vault:v29:<tree>` | Two rows each: `categories` (unlock costs) and the upgrades (per-level keys and values). The oracle has no vault numbers. |
| A run of levels, one call | `calc_run` `uw.stoneCostBetween {weapon, stat, fromLevel, toLevel}`, `uw.unlockStonesBetween {ownedFrom, ownedTo}`, `uw.plusUnlockStonesBetween` (counts 0–10 from SDK 4.3.0: 0→10 is 13,355 and 19,450; 0–9 before), `lab.coinCostBetween` / `lab.durationDaysBetween {labKey, fromLevel, toLevel, modifiers}`, `bot.statCostBetween {botLabel, statName, fromLevel, toLevel}` (medals), `guardian.statCostBetween {guardianKey, statName, fromLevel, toLevel}` and `guardian.allStatCost {guardianKey, fromLevels}` (bits), `module.coinCostBetween` / `module.shardCostBetween {fromLevel, toLevel, discountPercent}`, `assist.stoneCostBetween {fromLevel, toLevel}`, `workshop.coinCostBetween`, `workshop.enhancementCoinCostBetween {stat, fromLevel, toLevel, discounts}` (SDK 2.0.0) | `fromLevel` is the level owned now. Each returns `null`, never a partial total, for a level its table does not price, an unknown name or `toLevel` below `fromLevel` — check the name before concluding a level does not exist. Lab `modifiers` carry `coinDiscountLabLevel` and `labSpeedLabLevel` (the other keys are in `calc_describe`); the days are one slot with no relic or boost, and a Labs Speed run is summed at its own rising level. `uw.stoneCostBetween` leaves out the unlock. |
| Bot costs and stat ladders | `BOT_UPGRADES_DATA` (`where: {name: "Golden Bot"}`), or `form_calc bot.upgrade` | Medal cost per level, stat base/step/max, lab caps, Bot+ ladder. |
| Module merges and reroll costs | `MODULE_MERGE_RECIPES`; `calc_run data.getModuleRerollCost {args: {lockedSubstats}}` | Reroll shards per roll by number of locked substats: 10 with none locked to 3,000 with seven (an SDK before 5.0.0 answers one lock too high). |
| Spotlight coverage | `calc_run spotlight.coverage {args: {quantity, angleDegrees}}` | Share of the field lit, capped at 1. Once it saturates, more Angle is worth nothing. |
| Which enemies a wave spawns | `calc_run mechanics.waveInfoSpawnChances {args: {tier, wave}}` → `{Basic, Fast, Tank, Ranged, Protector}` in % (SDK 3.1.2) | Follows the in-game Wave Info panel. The mix steps with the **wave**, not the tier: Basic 95 / Fast 5 at wave 1, 45 / 18 / 18 / 15 / 4 at wave 2,500. From Tier 12 the Protector share also rises with the tier (21% on Tier 24). The game's own rule on every tier from SDK 4.6.0 (before, measured on tiers 1–14 and wrong above); in a tournament pass `options: {tournament: true, league}`. The coin simulation does not use this mix yet (it measures coins per kill from the runs instead). |
| How many enemies a wave brings | `calc_run mechanics.expectedOrdinaryEnemiesPerWave {args: {input: {tier, wave, enemyBalanceMult, waveAcceleratorMastery, tournament, league}}}` → ordinary enemies (SDK 3.11.0) | The Wave Info panel's spawn rate × 2.65 (2.37 in a Gold tournament), fitted to the STATS tab's counts, not derived. `enemyBalanceMult` is `mechanics.enemyBalanceSpawnMultiplier {gameLevel}` with the card equipped (1.612 at any level from 4.0.0; measured at level 7 with Wave Accelerator also on), 1 without it. For enemies **spawned**, not destroyed: `mechanics.expectedSpawnedOrdinaryEnemiesPerWave {args: {input: {tier, wave, enemyBalance, waveAcceleratorMastery, tournament}}}` (SDK 5.0.0), 4–17% more, with the two cards apart. Tier 7 wave 1000 with the card: about 158. Counts are kills, so late in a run the tower falls behind and the real count is lower. |
| The Death Wave health bonus at a point in a battle | `calc_run mechanics.deathWaveHealthMultiplier {args: {input: {labLevel, taggedKills, bonusPerTaggedKill}}}` → `{multiplier, cap, atCap, taggedKillsToCap}` (SDK 4.0.0); the rate from `mechanics.deathWaveHealthBonusPerTaggedKill {tierOrLeague, options: {waveSkipShare}}`, the cap alone from `mechanics.deathWaveHealthCap {labLevel}` | 1 + rate × tagged kills, up to x(5 + 0.25 × lab level); it is the Health pop-up's "Bonus from Death Wave". Tagged kills are a run record's `taggedByDeathwave`, or STATS "Killed With Effect Active / Death Wave". The rate is 0.0005 ÷ (1 − the share of waves skipped), because a skipped wave adds the last wave's gain again (game files, SDK 5.0.0): pass the run's own `wavesSkipped ÷ wave` as `waveSkipShare` for any tier or league. Without it the function gives the measured 0.000626 on Tier 7 and 0.005 in Gold tournaments, and `null` elsewhere. Lab 18, 7,130 Tier 7 kills: x5.46 of a x9.5 cap, 13,578 kills to reach it. |
| Workshop coin price, as the buy button shows it | `calc_run workshop.upgradePrice {args: {stat, fromLevel, count, sectionDiscountPercent}}` → `{toLevel, levels, coins}` (SDK 2.0.0) | `fromLevel` = the level owned, `count` = 1, 5, 10 or 100, `sectionDiscountPercent` = that tab's Workshop Discount lab as a percentage (lab level 30 is 15). Each level is discounted and rounded on its own, then summed, as the x5 / x10 / x100 buttons do; `levels` below `count` means the upgrade ran out. Damage 100→110 at 15% = 835,703. For a long run at list price: `workshop.coinCostBetween {stat, fromLevel, toLevel}`. All 48 upgrades are priced. |
| What a workshop level gives | `calc_run workshop.statValue {args: {stat, level}}` → `{value, unit, coinCost, cashCost}` (SDK 2.0.0; `mechanics.workshopStatValue` before) | The game's value with its `unit` named (`amount`, `multiplier`, `fraction`, … — a `fraction` of 0.0055 is 0.55%), workshop alone — no lab, relic, card or module. `coinCost` is the list price of the **next** level (level → level + 1). `cashCost` is what the next level costs in cash inside a run once the run has gained `level` levels of the stat (free or bought) — not the Workshop or in-run level; for more than one level use `workshop.cashCostBetween`. `workshop.screenValue` builds the number the Workshop row shows from labs, relics, cards and modules, but wants a full input object: read `calc_describe` first. All 48 upgrades have a screen formula from SDK 5.0.0; before it, read Knockback Force, Rend Armor and the Wall in game. |
| A range of workshop levels at this account's discount, with the stat before and after | `calc_run workshop.accountCoinCostBetween {savePath, args: {stat, fromLevel, toLevel}}` (SDK 3.0.0) | → `{coins, listCoins, discountPct, valueBefore, valueAfter}`. Reads the tab's discount lab from the save and rounds each level as the game does (Health 1300→1400 at 15% = 3,661,257,391 against 4.31B list). Unlock prices are not priced here. |
| What an in-run upgrade card shows | `calc_run workshop.inRunCardValue {args: {input: {stat, level, labLevels, relicBenefitByStat, cards, modules, dissonantBoost}}}` → `{value, unit, formula, unread[]}` (SDK 4.1.0) | The stat as the battle's upgrade card writes it, before any perk: the Workshop screen's number at `level` (the **in-run** level, `inRun` in `readInRunLevelsFromSaveRoot`, not levels gained), with every card, mastery, module, enhancement, relic and vault level given to it (all 48 upgrades from SDK 5.0.0). The input is `workshop.screenValue`'s and is built by hand: `labLevels` by slug from `readLabLevelsBySlugFromSaveRoot` (`{"damage": 60}`), `relicBenefitByStat` from `workshop.relicBenefitByStat {relicIndices}` (unlocked, not mailed), `cards` as `[{slug, level, active}]` for the preset in use (`dmg`, `cash`; only `active: true` counts), `modules` as `[{category, rarityLabel, level, substatEffectIds}]` with only the substats in effect, `dissonantBoost` `{attack?, defense?}`; from 5.0.0 also `enhancementLevels`, `vaultLevels`, `selectedLabLevels` (the Range and Shockwave Size sliders) and `masteryLevel` on a card. Damage at in-run level 1505 with Damage lab 60 and the Damage card at 7 → 1,907,887 (a bare example: no relics or modules). **Read `unread`**: it names what the card shows that the input did not give (a lab slider taken at its researched level, an assist module's unique effect). Before 5.0.0 an entry starting `in-run:` meant the stat was not settled. Perks picked in the run multiply on top. |
| Which perk Auto Pick takes | `calc_run mechanics.autoPickedPerk {args: {offer, rankedPerks}}` (SDK 6.3.0) | `rankedPerks` is `readPerkChoicesFromSaveRoot.autoPickOrder` cut to the Auto Pick Ranking lab's level. With none of the offer ranked, it is the first option. |
| What a perk setup picks over a run | `calc_run perks.autoPickRuns {savePath, args: {untilWave, …}}` → `{plan, autoPickOn, preset, picks, perks[], effects[], warnings[]}` (SDK 6.6.0) | 200 seeded AFK runs of the game's offer rules. Only `untilWave` is required: use the wave the farm run usually reaches. With `savePath` the bans, Auto Pick order, first perks, perk labs and owned weapons are the export's; `preset: n` reads Perk Preset n (0 for the first) in place of the one in use. For a what-if give `bannedPerks`, `rankedPerks` or `firstPerks` (lists of perk indices, as `readPerkChoicesFromSaveRoot` gives them), `autoPickRankingLevel`, `firstPerkChoiceLevel`, `options` (2 to 4) or a perk lab level: each replaces the save's. Without `savePath` pass them all; one left out is read as an account without it and named in `warnings`. `plan` is what was played, with `rankedPerks` already cut to the Auto Pick Ranking level: read it before quoting. `perks[]` `{perk, name, rank, runShare, meanQuantity, firstWave {p10, median, p90}}` lists every ranked perk, taken or not, then each unranked perk a run took; `rank: null` means it was only ever taken as the first option of an offer with nothing ranked. `picks` `{perRun, rankedPerRun, firstOptionPerRun, firstPerkChoicePerRun}` counts how picks were settled. `effectsAtWaves: [wave, …]` (six at most, none past `untilWave`) adds `effects[]`: the perks held and the max health, regen, Defense Absolute, lifesteal, enemy damage, ranged damage, enemy health and boss health multipliers at each wave. `seeds` (200) and `baseSeed` (1): the same arguments give the same answer, so compare two setups on one `baseSeed`. `autoPickOn: false` means the export has Auto Pick off and this is what it would pick switched on. Limits: § 5. |
| Which tier to farm, by coins or by cells | `calc_run planning.farmingTiers` (SDK 4.4.0) and `planning.farmingTierCells` (SDK 6.8.0) `{savePath, args: {options: {tiers, deathWaves}}}` | One answer shape: `farmTier`, `best`, `rows[{tier, wave, waveSource, farmRunsOnTier, hoursPerRun, coinsPerHour or cellsPerHour, relativeToFarmTier}]`, `notRanked`, `anchor`, `warnings`. `tiers: [6, 7]` keeps test runs out; `deathWaves: {"6": 5700}` gives a tier the wave a full run is expected to reach. Do not pass `simulateMissing`: its waves on a tier not farmed are far too low. How to choose the waves: `meta-economy.md` § 2. |
| The wave on a neighbouring tier where enemies hit as hard | `calc_run mechanics.equalAttackWave {args: {input: {fromTier, fromWave, toTier, fromAttackSkipShare}}}` (SDK 6.8.0) | A first guess from attack alone, for a wave to try or to give `deathWaves`. `fromAttackSkipShare` is the run's `attackLevelSkips ÷ wave`. Limits: `sdk-accuracy.md` § 2. |
| What the random-weapon perk gives | `calc_run save.findGrantedUltimateWeaponStats {args: {ultimateWeaponIndex}}` (SDK 6.8.0) | The stats such a weapon comes with, by save index (0 Chain Lightning, 1 Smart Missiles, 2 Death Wave, 3 Chrono Field, 4 Inner Land Mines, 5 Golden Tower, 6 Poison Swamp, 7 Black Hole, 8 Spotlight). Wiki only; `null` for The Dome. |
| What one weapon hit does | `calc_list {filter: "weapon-hits"}` (11): `mechanics.weaponHitDamage`, `enemyMarksMultiplier`, `averageCritMultiplier`, `scatterAmpMultiplier`, `missileStackMultiplier`, `poisonTickMultiplier`, `swampRendMultiplier`, `flameBotBurn` (SDK 6.0.0, generated tier) | Read `oracle_get weaponHit` first. |
| Damage under the Vault's Damage Cap Slider | `calc_run mechanics.damageUnderCap {args: {damage, waveBaseHealth, setting}}` (SDK 6.3.0) | At most the wave's base enemy health × 10^(setting − 37); 37 is no cap. Off during Intro Sprint. |
| Which weapons reached the enemies of a run | `calc_run save.readRunWeaponReach {args: {record}}` with one `listImportableBattleRuns` row (SDK 6.3.0) | The share of enemies each weapon touched. It counts enemies, not hits: damage ÷ "enemies hit" is not damage per hit. |
| What missions pay | `calc_run data.eventMissionMedals {args: {goalsReached, boosted}}` (SDK 6.3.0) | 10 / 15 / 20 medals for the three goals, doubled by the event boost. |
| In-run upgrades, in cash | `calc_run workshop.cashCostBetween {args: {stat, fromLevel, toLevel}}` → cash (SDK 3.1.0) | What a run of in-run levels costs. `stat` is the Workshop table's name ("Health", "Damage"). Both levels count **levels gained this run** (SDK 3.7.1): every run prices each stat from row 0, whatever its Workshop level, and each level gained, free or bought, moves the row by one. So `fromLevel` is 0 before a run, or the stat's `gained` in `readInRunLevelsFromSaveRoot` for the run in progress; `toLevel` is `fromLevel` plus the levels to buy. Passing the Workshop level or `inRun` is the mistake to avoid: Damage at Workshop 805 would be priced from row 805, $425,396 a level, where the game charges $10. Health 0→100 = 147,982 cash; Damage 0→12 = 375 and 109→852 = 129,706,688, the prices the in-run panel showed (SDK 3.7.1). The game's base cash price: the Workshop discount labs are coin discounts and are not applied, and whether anything lowers a cash price is not verified. Free upgrades land some levels for nothing but move the row too: for a target counted in levels gained it is an upper bound on cash spent, and cash levels bought after free ones cost more. `null` = an unknown stat or a level past the table, not "free". Cash is not coins: never add or compare the two. |
| The account's lab speed and coin discount, ready for a calculator | `run_extractor readLabCostModifiersFromSaveRoot` → `{coinDiscountLabLevel, labSpeedLabLevel, labSpeedRelicPct}` (SDK 3.0.0) | Pass as `modifiers` to `lab.coinCostBetween` / `lab.durationDaysBetween`; saves reading the relics for `LabSpeed`. `labSpeedRelicPct` is a fraction despite the name (0.035 = +3.5%). |
| The run in progress | `run_extractor readCurrentRunProgressFromSaveRoot` → `{tier, wave, startedAt, realSeconds, gameSeconds, coinsSoFar, cellsSoFar}`; `readInRunLevelsFromSaveRoot` → `rows[{category, stat, workshop, inRun, gained}]`, `categories[{category, gained, fromFree, bought, freeCount}]`, `mode` (`afk` \| `active`) (SDK 3.0.0; `calc_run currentRun.progress` / `currentRun.inRunLevels` with `savePath` are the same) | `startedAt` is the latest the run can have begun: paused time is not counted. `bought` above zero on a tab means cash was spent there, so the run is `active` even if the player calls it AFK; judge per tab. A row's `gained` is the `fromLevel` that prices its next in-run level in cash. **Tournament or farm?** When `readTournamentsFromSaveRoot.playing` is true and its newest `records` entry has `rank: 0`, the run in progress is a tournament run: its `tier` is not a farming tier (a Gold tournament run read `tier: 5` on 2026-12-05), its coins are not farm income, and it takes no perks. |
| One step of the plan on its own | `calc_run` with `savePath`: `planning.forecastIncome`, `planning.affordableBy {args: {list: [{name, coins}]}}` (dates for your own shopping list, bought in order), `planning.rankSpends`, `planning.scheduleLabs`, `planning.cellBudget`, `planning.dissonancePayback`, `survival.simulateRun` (predicted death wave) (SDK 3.0.0) | `plan_spending` runs them in the right order and is the normal route. `calc_run` cannot pass a snapshot folder, so these see only the current export; read `calc_describe` for the `options` fields. `history.snapshot` / `.diff` / `.timeline` / `.stateAt` take whole snapshots as arguments and are reached through `snapshotsDir`, not `calc_run`. |

Cautions:
- Calculators marked `tier: "generated"` in `calc_list` (all 273 `save.*` handles and most `data.*` /
  `mechanics.*` ones) have a signature but no written purpose or checked invariants. Read
  `calc_describe` first; skip any that wants an internal config object.
- `epaths.coinFarmDays` divides by coins/hour × **23 hours a day** (a planning-sheet default), not by
  the account's real hours in runs. Do not use it for "how long to save for X": use `plan_spending`'s
  `buyList` dates or `planning.affordableBy`, or divide the price by `forecast.coinsPerDay.median`.
- `calc_describe` on the health, economy and coin-bonus models lists which inputs each includes and
  leaves out (SDK 3.0.0). Read it before quoting one of those models as the whole picture.

## 5. Calculator quirks

- **`perks.autoPickRuns` plays the offer rules and nothing more.** It gives picks, not coins or a death wave. It does not
  know that the game stops offering Defense Percent at 98% Defense, Bounce Shot before it is unlocked, or Land Mine
  Damage before Land Mines: pass those as `unavailablePerks` (perk 9, 4 and 6). It adds the perk of a weapon
  that Unlock a Random Ultimate Weapon gives only with `grantRandomWeapon: true` (SDK 6.8.0), drawn at equal odds among the
  weapons not owned, which is an assumption: say so. It plays Auto Pick only, never a pick made by hand. Every run is
  played to `untilWave`, whether or not the tower would live that long. Its shares are odds over simulated runs: say
  "in 200 simulated runs", and read `warnings`, which names a ranked perk that can never be offered.
- **Two calculator registries.** `calc_list` / `calc_run` handles and `form_calc` ids are separate; one is
  not valid in the other.
- `uw.stoneCost` / `uw.statValue` return `null` both for a wrong `weapon`/`stat` string and for a level with
  no price. Check the exact strings in `meta-ultimate-weapons.md` before concluding a level is unavailable (from SDK 6.8.0
  `calc_describe uw.statValue` lists every weapon's, and Golden Tower also takes "Bonus").
  `uw.stoneCost` prices one level; for a range use `calc_run uw.stoneCostBetween {weapon, stat,
  fromLevel, toLevel}` (the total, SDK 2.0.0) or `form_calc uw.stones {weapon, stat, currentLevel,
  targetLevel}`, which lists each level and the total (Golden Tower Cooldown 0→3 = 10 + 28 + 46 = 84 in
  all three). Its `statsForWeapon` gives the exact stat strings. The next weapon unlock is
  `next_unlocks.ultimateWeapon.stones` (or `calc_run uw.nextUnlockStoneCost`), not `uw.stoneCost`.
- Pricing: `form_calc` (omit `id` to list) is much lighter than `calc_describe` + `calc_run` for labs
  (`lab.research` → coins and hours), module costs, UW stones and bot/guardian upgrades. `calc_describe`
  answers are large; call it only when a handle's parameters are unclear. `module.stat` takes
  `{type, rarityLabel, level}`; a wrong key silently returns 1.
- `form_calc lab.research` needs the account's lab speed and coin discount as inputs
  (`readLabCostModifiersFromSaveRoot` has the three levels from SDK 3.0.0). Speed percent that
  matched `lab.durationDays` on a real save: ((1 + 0.02 × Labs Speed lab level) × (1 + lab-speed relic
  bonus) × slot boost − 1) × 100, where the relic bonus is `LabSpeed` from `workshop.relicBenefitByStat`
  (§ 4); coin discount from `calc_run lab.coinDiscount` with the Labs Coin Discount
  lab level. Verify one known lab (cost shown in game or a queued lab's duration) before pricing a list.
