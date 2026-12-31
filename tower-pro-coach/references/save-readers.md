# Save readers: what each `read*FromSaveRoot` returns

How to call them (`run_extractor`, `read_save_field`) is in `data-access.md` § 3. For one question, search this file for
the reader's name instead of reading it whole.

## Contents
1. Progression
2. Economy and history
3. Settings and metadata
4. Reader quirks

48 functions match `read*FromSaveRoot` in SDK 4.3.0 to 6.9.0 (3.0.0 had 46; 3.9.0 added
`readPerksPickedFromSaveRoot`, 4.3.0 `readPerkPresetsFromSaveRoot`) and `decode_save` runs all of them. Four are series
views added in 2.0.0 — `readSaveSeriesFromSaveRoot`, `readBattleHistorySeriesFromSaveRoot`,
`readTournamentSeriesFromSaveRoot`, `readTierRecordSeriesFromSaveRoot` — which hold no data the others
do not; skip them in a full read and use `save_series` when a series is wanted. Of the eight added in
3.0.0, skip four more: `readWorkshopCoinCostBetweenFromSaveRoot` and
`readEnhancementCoinCostBetweenFromSaveRoot` need arguments (`found: false` in `decode_save`; use
`workshop.accountCoinCostBetween`), `readLabLevelsBySlugFromSaveRoot` repeats lab levels keyed by slug,
and `readSurvivalAccountFromSaveRoot` is the survival model's own input (workshop, cards, labs and runs
again). The other four are in the tables below. (`decode_save`
lists whatever the installed build has — trust that list over this table.) Each returns an object or `null` when the save has no data for the
feature; most carry `warnings: string[]` — a non-empty one usually means the save shape changed.

## 1. Progression

| Reader | Contains | Fields a coach uses, and gotchas |
|---|---|---|
| `readWorkshopFromSaveRoot` | Workshop levels, enhancements, presets | `active.levels` (object, display name → level, e.g. `"Damage"`, `"Coins / Kill Bonus"`), `active.enhancementLevels` (`WSP_*` keys), `presets[]` (same two objects per preset), `meta.currentPreset`, `meta.presetNames`, `meta.totalCoinsSpentWorkshop`, `meta.totalCoinsSpentEnhancements`. `active` is the preset in use **when the export was written**; its own row in `presets[]` is written on a switch and can be days behind (seen: Defense Absolute 1,440 in `active`, 0 in the row), so use `active` for that one and `presets[i]` for the others. `meta.totalCoinsSpent*` (and `readLifetimeFromSaveRoot`'s `workshopCoinsSpent`) are the preset in use's, not the account's: they jump on a switch. `totalUpgradesBought` is the account's. The planners, `coin_bonus` and `next_unlocks` read `active` only. `scripts/workshop_presets.py` sorts all this out (`meta-workshop-labs.md` § 6). |
| `readWorkshopUnlocksFromSaveRoot` | Rows unlocked per category | `upgradeTiersUnlocked`, `upgradeTiersEverUnlocked`, `enhancementTiersUnlocked` (`{attack, defense, utility}`), `freeUpgradeLocked[]`, `nextUnlock.{attack,defense,utility}` `{order, stats[], coins, source}` or `null` when the tab is fully unlocked (what `next_unlocks` reports). |
| `readLabsFromSaveRoot` | Research levels, queue, completion log | `researches[]` `{index, level, displayName, slug, category, percentComplete, completeDate, remainingSeconds}`; `activeQueue[]` `{slotIndex, active, speedUp, speedUpRemainingSeconds, research, remainingSecondsWithSpeedUp, rushGems}`; `level` is the last level **finished**, in the queue too (`next_unlocks` calls it `completedLevel`): a running lab at 13 has 13 done and is researching 14; `gemRushEfficiency`; `completions[]` `{researchIndex, level, completedAt}` oldest first; `labsUnlocked` (slots **bought with gems**: the first slot is free, so slots owned = `labsUnlocked + 1`), `hasActiveQueueData` (false = the export has no queue, which says nothing about idle slots), `researchedCount`, `maxedCount`, `totalCoinsSpentOnResearch`. Seconds throughout. See § 4 for timers. Rows with `displayName: null` are hidden/unnamed (`hiddenUnnamedCount`). |
| `readFavoriteLabSlugsFromSaveRoot` | Starred labs | `string[]`; empty when none starred. |
| `readUltimateWeaponsFromSaveRoot` | UW unlocks and levels | `ownedCount`, `nextUnlockStoneCost`, `allWeaponsOwned`, `plusOwnedCount`, `nextPlusUnlockStoneCost`; `slots[]` `{slotIndex, unlocked, active, plusLevel, plusUnlocked, plusOn, baseStatLevels[3]}`. **No names**: `slotIndex` 0–9 = Chain Lightning, Smart Missiles, Death Wave, Chrono Field, Inner Land Mines, Golden Tower, Poison Swamp, Black Hole, Spotlight, The Dome (slot 9, v30; a v29 export has nine slots and SDK 4.3.0 then warns "Expected 10 weapon slots; save has 9", which is the export's age, not a fault). `baseStatLevels[3]` follows the first three stats of each weapon in the order listed in `meta-ultimate-weapons.md` (e.g. Golden Tower: Multiplier, Duration, Cooldown; The Dome: Block %, Amplification, Cooldown, by the game files' order of its stat maximums) — sanity-check one value against what the player sees. Trust `baseStatLevels` only when `baseStatChunkingPlausible` is true. |
| `readCardsFromSaveRoot` | Card levels, copies, slots | `cards[]` `{slug, name, level, count, unlocked, active, masteryUnlocked}`, `equippedCards[]`, `slotsUnlocked`, `currentPreset`, `presetNames`, `presetSlots[]` (flat, per preset × slot). `count` = spare copies toward the next level, not a lifetime total. |
| `readCardDrawOddsFromSaveRoot` | What the next card purchase can give | `pool[]` `{card, name, rarity, level, inPool, drawable, gatedBy}` and `odds` `{rarities, cards[{card, chance}]}`, as the in-game Card Chances panel shows them. `drawable: false` with `gatedBy: null` = maxed, so it has left the pool; `inPool: false` with `gatedBy {tier, wave}` = that milestone is not claimed yet. Use it before recommending gems on cards. |
| `readModulesFromSaveRoot` | Equipped and owned modules, shard balances | `equipped[]` `{slotKey ("primary:Cannon" … "assist:Core"), role, category, mappedName, mappedInitials, level, rarityLabel, rarityEnum, effects[], effectLocked[], guid, shardsSpent, coinsSpent, rerollCounter}`; `inventory[]` same minus slot fields; `shards` `{cannon, armor, generator, core, rerollCurrency, tickets}`. `equipped[].level` is the **slot** level (§ 4). `coinsSpent` is approximate above ~9e15. `rerollCounter` = rerolls already spent on that module (weigh before advising more reroll shards on it). Assist slots add `assistUniqueEffectUpgradeLevel` (0–3 paid rungs), `assistSlotUniqueRarity` and `effectiveUniqueRarity` (the slot's rung capped by the module's own rarity) — what the unique effect actually runs at. |
| `readModuleEconomyFromSaveRoot` | Slot levels, pity, assist slots, module presets, reroll settings | `slotLevels[4]` (Cannon, Armor, Generator, Core), `slotCoinsSpent`, `slotShardsSpent`, `pity` / `rarePity` (pulls since last epic / rare), `assistModulesAvailable` (assist modules unlocked at all), `assistSlots[]` `{category, unlocked, level, mainEffectEfficiencyLevel, substatEfficiencyLevel, uniqueEffectEfficiencyLevel}`, `presets[]` (module GUIDs per slot) with `currentPreset`, `epicObtained`, `merges`, `gemsSpent`, `lifetimeShards`. `substatBans` / `autoRerollSubstats` (per category: substat ids banned from rolls / kept by auto-reroll) name with `MODULE_SUBSTATS_CLUSTER` on `clusterValue` — an inferred mapping (it agrees by category on a real export but the SDK does not state it), so say so if you rely on it. |
| `readBotsFromSaveRoot` | Bots, levels, presets | `bots[]` `{name, label, unlocked, active, statLevels[4], plusUnlocked, plusLevel}` for the active preset; `presets[]`; `totalStonesSpent`, `totalMedalsSpent` (the game's lifetime counters for everything bought, not bots alone; `null` when the export has none); `synchronicity`. `statLevels` is positional and the stat order differs per bot (Flame: Damage Reduction, Cooldown, Damage, Range; Thunder: Duration, Cooldown, Linger, Range; Golden/Amplify: Duration, Cooldown, Bonus, Range). |
| `readBotSynchronicityFromSaveRoot` | Bot sync | `inSave`, `unlocked`, `level`, `slotCount`, `slots[]`, `bots[]`, `occupiedSlots` (fewer than `slotCount` = an empty sync slot, a free fix), `lockedBots` (bots sitting in a slot without being unlocked, a pre-v29.1 bug: point it out). |
| `readGuardiansFromSaveRoot` | Guardian, chips, presets | `guardianUnlocked`, `inGuild`, `activeInBattle`, `chips[]` `{label, unlocked, statLevels[3], equippedSlot}`, `equippedChips[]`, `chipSlotCount`, `slotsUnlocked`, `presets[]` with `currentPreset`, `totalCoins`, `totalCatches`. `slotsUnlocked` counts **bought** slots; owned slots = `chipSlotCount`. Chips do nothing outside a guild since v29.1 — check `activeInBattle`. |
| `readVaultFromSaveRoot` | Vault | `keys`, `totalKeysEarned`, `v29.levels` (object, `v29:<tree>:<category>:<name>` → level), `v29.unlockedGroupCount`, `v29.upgradeCount`, `v29.unknownVaultIds` / `v29.unknownGroups` (non-empty = the SDK is older than the game). Costs and values: `VAULT_V29_POWER` / `_HARMONY` / `_ENEMY` (`sdk-tools.md` § 4). The legacy `powerNodes[]` / `harmonyNodes[]` and their counts are empty since the v29 rework; read `v29`. |
| `readRelicsFromSaveRoot` | Relics | `unlockedCount`, `mailedCount`, `relics[]` `{index, name, label, description, unlocked, state, onProfile, rarity, benefit, stat, unlockType, unlockCost, unlockDescription, event, releaseDate}` (one row per catalog relic: 364 from SDK 4.5.0, the last fourteen, 350–363, not out yet; 350 before), `profileRelicIndices`. **`unlocked` is true for a mailed relic too, and `unlockedCount` counts mailed ones; only `state: "unlocked"` pays its bonus.** `mailedCount` > 0 = relics waiting in the mail: tell the player to claim them. `benefit` is a fraction (0.02 = 2%; seconds for WallRebuild, metres for BotRange) on the game's `stat` name. Page with `where: {state: "unlocked"}`; per-stat totals with the recipe in `sdk-tools.md` § 4. |
| `readTierRecordsFromSaveRoot` | Per-tier bests | `tiers[]` `{tier, highestWave, highestWaveThisCycle, roundsStarted, highestCoinsEarned, highestCellsEarned}`, `currentTier`. `currentTier` is the tier selected now, often **not** the highest reached. |
| `readMilestonesFromSaveRoot` | Milestone claims | `tiers[]` `{tier, claimedSlots[], premiumClaimedSlots[], premiumUnlocked}`, `slotsPerTier`. |
| `readPerkChoicesFromSaveRoot` | Perk bans and auto-pick, for the perk preset in use | `bannedIndices`, `firstPerkIndex`, `firstPerkIndices` (SDK 4.3.0: three slots on a v30 export, `null` for an unset one; one slot on v29), `firstTradeOffPerkIndex`, `autoPickPerk`, `autoPickOrder`. Indices only — name them with `find_rows {name: "PERK_IMPORT_CATALOG", where: {index: N}}`, never from memory. Index 29 is "The Dome Cooldown -20%" (v30), in the catalog from 4.6.0. |
| `readPerkPresetsFromSaveRoot` | Perk presets (v30; SDK 4.3.0; `null` on a v29 export) | `presets[]` `{index, name, firstPerkIndices, bannedIndices, autoPickOrder}`, `currentPreset`. **Always five rows**, whether or not the account has unlocked them (two come from the Presets lab's level 6, three from the Vault): check `card_presets` lab level 6 and the vault's Perk Presets before calling a row owned. Rows left at their defaults are identical copies. |
| `readDissonanceCycleWavesFromSaveRoot` | Per-tier waves the Dissonance cycle is measured against — **not** the Dissonant-run bests. For best wave per Dissonance type use `calc_run save.readDissonanceBoostWavesByType` with `savePath`. | `cycleWaves[]` indexed by tier number (slot 0 empty), `layout`. |

## 2. Economy and history

| Reader | Contains | Fields a coach uses, and gotchas |
|---|---|---|
| `readCurrenciesFromSaveRoot` | Balances and this cycle's flows | `balances` `{coins, gems, stones, medals, cells, keys, tokens, bits, rerollShards, cannonShards, armorShards, generatorShards, coreShards, moduleTickets}` (plain numbers; null if not recorded); `earnedThisCycle` / `spentThisCycle` keyed by the game's names (`coin`, `gem`, `module_reroll`, …). |
| `readLifetimeFromSaveRoot` | The in-game Lifetime panel | `values` — **strings in game notation** (`coinsEarned`, `cellsEarned`, `stonesEarned`, `wavesCompleted`, `labCoinsSpent`, `recentCoinsPerHour`, …), plus `date` and `gameStarted`. |
| `readLifetimeBreakdownFromSaveRoot` | Lifetime totals by source (numbers) | `coinsBySource`, `damageBySource`, `killsBySource`, `killsByEnemyType`, `currencies.<name>.{earned, spent, bought}`, `other.playTimeSeconds`. Good for "where do my coins come from" over the whole account. |
| `readTournamentsFromSaveRoot` | League and results | `league`, `highestLeague`, `joined`, `playing`, `records[]` `{number, date, league, wave, rank}` oldest first. `rank` is 0 while a tournament is still running, and its `wave` has read 1 after a run of several hundred waves: the record fills in when the tournament ends. Take the wave of a run just played from `battle_history` (`isTournament`), and the rank from the player. |
| `readEventsFromSaveRoot` | Event medals | `medalsCurrentEvent`, `lastEventNumber`, `records[]` `{number, date, name, medals, medalsSpent, relicsUnlocked[]}`. `date` is a last-update stamp, not the event start. From SDK 6.7.0 `eventBoostEventNumbers`: the events whose boost (the event pass) was bought; null without the list. |
| `readEventShopFromSaveRoot` | The running event: what it awards and what its shop sells | `event`, `saveName`, `eventNumber`, `medalsCurrentEvent`, `themes[]` `{kind, name, price, currency, coinBonus}` (`kind` is `tower` or `background`), `songs[]` `{name, price, currency, coinBonus}`, `earnTrack[]` `{index, label, rarity, medals, needsEventPass, owned}`, `relics[]` `{index, label, rarity, price, currency, fromEvent, owned}`, `rotatingRelicPrices[]` (gems, by rarity). **Two separate relic lists that never overlap.** `earnTrack` is the event's own relics, given free when `medalsCurrentEvent` earned in the event reaches `medals`; `needsEventPass: true` rows also need the paid event pass. `relics` is older relics the shop **sells** for `price` medals; `fromEvent` names the past event they came from. Never quote an `earnTrack` threshold as a price or the reverse. The save does not say which relics are on the rotating shelf. (Shape since SDK 1.7.1.) From SDK 6.7.0: `startsAt` / `endsAt` (ISO, counted from the event's number at a fortnight an event; both null, with a warning, when the event's own record does not fit that fortnight) and `eventBoostOwned` (the event pass); a running event whose relic text names no event now gets its own relics. |
| `readTotalCoinBonusFromSaveRoot` | The Total Coin Bonus at the selected tier | `input`, `bonus` — the same rows `coin_bonus` returns. Use the tool: it adds `tier` and what-ifs. |
| `readPurchasesFromSaveRoot` | Permanent packs | `hasStarterPack`, `hasEpicPack`, `hasDisableAds`. Ownership flags only; no multiplier is inferred. |
| `readCurrentRunFromSaveRoot` | Run in progress | `currentTier`, `currentWave`, `roundActive`, in-run `upgradeLevel[]` / `upgradeDefenseLevel[]` / `upgradeUtilityLevel[]` (unnamed; `readInRunLevelsFromSaveRoot` names them), and from SDK 3.0.0 `realSeconds`, `gameSeconds`, `coinsSoFar`, `cellsSoFar`, `freeUpgrades`. These are in-run levels, not Workshop levels. From SDK 6.7.0 also `dissonanceActive` and `dissonanceSelected` (the tab a Dissonant round goes without; it is remembered in ordinary rounds too, so read it only while the first is true). |
| `readCurrentRunProgressFromSaveRoot` | How long the run in progress has gone and what it has earned (SDK 3.0.0) | `tier`, `wave`, `startedAt` (export time less the real seconds played: the latest it can have begun), `realSeconds`, `gameSeconds`, `coinsSoFar`, `cellsSoFar`. A run in progress is not in the run list yet; this is how to count it. Check `readTournamentsFromSaveRoot.playing` first: in a tournament run `tier` is not a farming tier. |
| `readInRunLevelsFromSaveRoot` | The run in progress, one row per stat (SDK 3.0.0) | `rows[]` `{category, stat, workshop, inRun, gained}`; `categories[]` `{category, gained, fromFree, bought, freeCount}`; `mode` (`afk` \| `active`). `bought` is levels paid for with cash in the run. A tab with `bought` > 0 was played actively. A row's `gained` (free and bought alike) is the cash row its next level is priced at: pass it as `fromLevel` to `workshop.cashCostBetween`. |
| `readPerksPickedFromSaveRoot` | The perks the run in progress has taken (SDK 3.9.0) | `picks[]` `{wave, perk}` in pick order, `count` (the save's `perksPickedCount`), `warnings` (unreadable entries, or a count that disagrees with the picks). `perk` is a `PERK_IMPORT_CATALOG` index: name it with `find_rows {name: "PERK_IMPORT_CATALOG", where: {index: N}}`. Several picks can share one wave: a Perk Wave Requirement pick brings due every threshold already passed (12 at wave 1350 in one build-1301 run). The run in progress only: the SDK reads no perk picks from past run records. An empty list in a **tournament** run is expected — perks are not offered there (a Gold tournament run at wave 755 read `count: 0`, 2026-12-05); outside one it means no perk has come due yet. |
| `readLifetimeFreeUpgradesFromSaveRoot` | Free upgrades landed over the account's life, per tab (SDK 3.0.0) | `attack`, `defense`, `utility`. |
| `readLabCostModifiersFromSaveRoot` | The inputs every lab price and duration needs (SDK 3.0.0) | `coinDiscountLabLevel`, `labSpeedLabLevel`, `labSpeedRelicPct`. |
| `readEffectivePathsSettingsFromSaveRoot` | Reach | `highestTier` (last tier with a wave recorded), `highestWave`, `wavesByTier` (object tier → wave), `gameSpeed` (may be null). |

## 3. Settings and metadata

| Reader | Contains | Fields a coach uses |
|---|---|---|
| `readExportInfoFromSaveRoot` | The export about itself | `exportedAt` (ISO), `versionNumber` (game **build** number, not "29.2"), `dataVersion`, `exportVersion`, `checked`, `unknownKeys[]`, `warnings[]`. Read this first (`data-access.md` § 6). |
| `readGlobalPresetsFromSaveRoot` | Global Presets | `presets[]` `{name, workshop, cards, bots, modules, guardians, perks}` (preset index per system; `perks` from v30, `null` before), `currentPreset`, `tierPreset`, `tournamentPreset`, `dissonantPreset`. Tells you which loadout is used for farming / tournament / dissonant runs. |
| `readRuntimeControlsFromSaveRoot` | In-run toggles | `targetPriority`, `targetPriorityList`, `lifeSavingOrder` (ids: 0 Death Defy, 1 Energy Shield, 2 Second Wind, 3 Demon Mode, 4 Nuke), range/orb selections (units not established), `energyShieldRestrictionToggle`. |
| `readProfileFromSaveRoot` | Profile | `userName`, `avatarId`, `inGuild`, `lastGuildSeason`. **Do not read this for coaching**: `userName` is personal data (see Privacy in `data-access.md` § 6). `inGuild` is also on `readGuardiansFromSaveRoot`. |
| `readThemesFromSaveRoot` | Cosmetics | `unlocked[]`, `selected`, `skinsBought`. Rarely needed. |
| `readCollectedThemeNamesFromSaveRoot` | Owned theme names | `string[]`. Rarely needed. |

## 4. Reader quirks

- **Module levels live on the slot since v29.** `readModulesFromSaveRoot.equipped[].level` is already the
  slot level; `readModuleEconomyFromSaveRoot.slotLevels` is the same per primary slot. `inventory[].level`
  may be a retired placeholder — never use it to rank modules. Levelling raises the main effect only,
  merging raises the rarity **cap**, and swapping modules loses no level. Pre-v29 "which module keeps its
  level" advice is obsolete.
- **Module rarity has three spellings.** `rarityLabel` is display form (`Rare +`, `Ancestral 5`);
  `rarityEnum` is numeric (0 None, 1 Common, 2 Rare, 3 Rare+, 4 Epic, 5 Epic+, 6 Legendary, 7 Legendary+,
  8 Mythic, 9 Mythic+, 10 Ancestral, 11–15 Ancestral 1–5 stars).
- **Lab timers are measured from `exportedAt`.** `researches[].remainingSeconds` for a lab in the active
  queue is the game's own finish date minus `exportedAt`. It reflects relics and Vault speed but **not** an
  active cell boost on the slot (`speedUp` > 1): the game's finish date assumes no boost, so a
  boosted lab finishes sooner. `activeQueue[].remainingSecondsWithSpeedUp` (SDK 1.5.0+) is the real time
  left: it applies the slot's boost for as long as the boost lasts. Quote that one. For a lab not in the queue it is only a catalog estimate that ignores relics, Vault and gem
  speed-ups. Subtract the export's age before saying "finishes in X". `completeDate` is `null` for a lab
  never started (the save's `0001-01-01` placeholder).
- **`speedUpSpeed` is the gem speed-up multiplier per lab slot**, not the Labs Speed research level;
  `speedUpRemainingSeconds` is how long that speed-up still runs.
- **Ultimate weapon slots are unnamed and positional** — use the order in § 1.
- **Labs list size vs catalog.** A warning that `researchLevel` has fewer entries than the catalog means
  those labs are absent from this save, not unresearched.
- **Assist module slots** are all present but locked before Assist Modules are unlocked; `shards.autoShatter`
  is `null` in v29.2 exports (unknown, not off).
- `readLabsFromSaveRoot.labsUnlocked` counts only the slots bought with gems; the first slot is free, so
  slots owned = `labsUnlocked + 1`. `activeQueue` lists all five slots: a row with `active: false` whose
  `slotIndex` is below the owned count is an **idle slot**. If `hasActiveQueueData` is false, the queue is
  missing from the export — say so instead of reporting idle slots.
- `readBotsFromSaveRoot.totalStonesSpent` has been seen equal to the account's lifetime stones spent on
  everything; do not present it as bot spending without cross-checking.
- Module `effects[]` are numeric ids: name them with `find_rows {name: "MODULE_SAVE_EFFECT_ID_LABELS"}`.
  The roll's rarity is not recoverable through the MCP.
- The reader has no "natural epic" flag. A module whose `mappedName` is not one of the epic modules listed
  in `meta-modules-cards.md` § unique effects is a rare-family module merged upward: it has no unique
  effect and cannot pass Legendary+. Cross-check with `readModuleEconomyFromSaveRoot.epicObtained`.
- `readLifetimeBreakdownFromSaveRoot.killsBySource` has shown `projectiles` and `deathRay` apparently
  swapped relative to per-run stats. Prefer the per-run kill split.
- `readCurrenciesFromSaveRoot.earnedThisCycle` / `spentThisCycle`: the cycle length is not documented; do
  not turn them into weekly rates. `earnedThisCycle.cells` counts the cells spent on lab boosts as cells earned: across
  one account's snapshot pairs it ran ahead of the lifetime cells earned by exactly 2,400 for each day of a 2x boost and
  360 for each day of a 1.5x (111 of 111 pairs). From SDK 6.6.1 the reading's `warnings` says so. Take cell income from the
  run list or `forecast.cellsPerDay`; cells earned between two exports is the change in
  `readLifetimeBreakdownFromSaveRoot.currencies.cells.earned` (its `cells.spent` reads 0 and is not to be quoted). `battleDate` on a run is the run's **end**, not its start (SDK 3.0.0:
  across twenty stored exports a run first appears minutes after its `battleDate`).
- Perk names (SDK 3.9.0): perk 9 is "Defense Percent +4.00%" in `PERK_IMPORT_CATALOG`; the old name
  without the "%" still resolves through `calc_run save.findPerkIndexByName {args: {name}}`. Once perk 11
  ("Unlock a Random Ultimate Weapon") is taken, the in-game Perks panel lists it as the weapon it gave,
  "<weapon> unlocked" ("Chrono Field unlocked"). A player quoting that line means perk 11;
  `save.findPerkIndexByName` resolves it to 11 and `save.findPerkUnlockedUltimateWeapon {args: {text}}`
  names the weapon. The Perks panel rounds its values to two decimals.
- `readPerkChoicesFromSaveRoot.autoPickOrder` lists every perk, but the game reads only as many as the Auto Pick
  Ranking lab has levels (level 7: the first seven). Below that line the order means nothing: when none of the
  offered perks is ranked, the first option is taken (the First Perk Choice, on the offers that lab reaches).
