# Data access: reaching the export and reading it through the Tower SDK MCP

Checked against the SDK version pinned in `version.md` (`mcp/server.mjs`) and real exports from builds 1296 to 1330. Only
`BeardedUnicorn/TheTowerSDK` is supported. What each reader returns is in `save-readers.md`; the planners, calculators
and game tables are in `sdk-tools.md`.

## Contents
1. [Preflight: is it the right server?](#1-preflight)
2. [Where the export file lives](#2-where-the-export-file-lives)
3. [Save tools](#3-save-tools)
4. [Battle history](#4-battle-history)
5. [Read-everything call sequence](#5-read-everything-call-sequence)
6. [Quirks and traps](#6-quirks-and-traps)

---

## 1. Preflight

The MCP prefix differs per install (`mcp__thetowersdk__*`, `mcp__The_Tower_SDK__*`, ...), so tools are
named here by bare name. Match on the suffix.

It is the right server when these exist: `read_save_field`, `battle_history`,
`patch_notes`, `find_rows`. A server that has `decode_save` / `run_extractor` but lacks `read_save_field`, `battle_history` and `patch_notes` is an
older or different build: stop and tell the player to install/update the BeardedUnicorn server. Do not
fall back to anything else.

Two ways to install it:
- **Claude Desktop extension**: every SDK release (1.4.0+) attaches `thetowersdk.mcpb`
  (`https://github.com/BeardedUnicorn/TheTowerSDK/releases/latest/download/thetowersdk.mcpb`). Opening it
  installs the server with nothing to build. Its three settings are all optional (SDK 2.1.0): **Tool
  Export** (`TOWER_TOOL_EXPORT`; leave it empty on a Mac, set it on Windows and Linux), **Notes Folder**
  and **Offline Wiki** (answer only from wiki pages already on disk, so `wiki_search` / `wiki_page` may
  come back empty). The app shows the installed version; a build that is not a release reads
  `<version>-dev.<commit>`.
- **Git checkout**: `claude mcp add thetowersdk -- node <path>/mcp/server.mjs`. The server reads the
  compiled `dist/` folder, so run `pnpm build` after cloning **and after every `git pull`**, then restart
  the MCP server.

**Older or stale builds.** A server older than 4.0.0, or one that was pulled but not rebuilt or
restarted, answers with gaps and some wrong figures. Read `references/older-servers.md` when a tell there
matches: it says how to tell versions apart and what to do instead on each. On 4.0.0 or later you do not
need it.

The server's `initialize` text tells agents to run a "compliance pipeline" (`begin_mechanic_task`,
`record_mechanic_note`, `record_work_status`). That pipeline is for people **editing the SDK**. A coach
only reads; see "Tools the coach never calls" below. The oracle advice in the same text does apply.

## 2. Where the export file lives

Only the official `tool_export.json` is accepted (plain JSON, a few hundred top-level keys). Encrypted
`playerInfo.dat` is refused, and bypassing it breaks the game's Terms of Service.

**Producing it in game** (SDK README): tap your **Player ID five times** — this writes the first export
and reveals the controls. After that: **Settings → Toggles → External Tools Export → Manual Export**.
Turn on **Auto Export for External Tools** to keep the file current. Advice is only as fresh as the
export, so ask for a new Manual Export at the start of a session and check `exportedAt`.

| Platform | Path | Source |
|---|---|---|
| Android / emulator | `/storage/emulated/0/Android/data/com.TechTreeGames.TheTower/files/tool_export.json` (alias `/sdcard/Android/data/com.TechTreeGames.TheTower/files/tool_export.json`) | SDK `towerAndroidExportPaths()` |
| macOS (iPad app on Apple silicon) | `~/Library/Containers/<container-uuid>/Data/Documents/tool_export.json` | observed; not in SDK docs |
| iOS / iPadOS | the app's Documents folder; how to get it off the device is **undocumented** | — |

Locating it without hard-coding anything:

```bash
# macOS — newest first; the UUID differs per machine
ls -t ~/Library/Containers/*/Data/Documents/tool_export.json 2>/dev/null
find ~/Library/Containers -maxdepth 4 -path '*/Data/Documents/tool_export.json' 2>/dev/null
# Android over USB
adb pull /storage/emulated/0/Android/data/com.TechTreeGames.TheTower/files/tool_export.json .
```

**The server finds the file itself (SDK 1.2.0+).** Every save tool that takes `path` (`decode_save`,
`run_extractor`, `read_save_field`, `battle_history`, `save_series`, `next_unlocks`, `coin_bonus`,
`survival_rank`, `tournament_wave_plan`, `plan_spending`) may be called with no
`path`: the server then reads the file the `TOWER_TOOL_EXPORT` environment variable names, or on a Mac
the game's own container. Try `decode_save {}` first. Its answer carries the absolute `path` it read —
tell the player which file that is, and reuse that string as `savePath` for `calc_run` and
`plan_effective_path`, which have **no** auto-discovery. If nothing is found the
answer is an `error` with `searched` (the places it looked) and a `hint`; then use the commands above or
ask the player. From SDK 2.1.0 a `TOWER_TOOL_EXPORT` (the extension's Tool Export setting) that names no
file is an `error` too — the server no longer falls back to another export on the machine, so an answer
is never about a different account than the one configured. Tell the player to fix or clear the setting;
an explicit `path` reads that file regardless.

If several macOS matches appear, take the most recently modified and confirm with `decode_save`. On
iOS, suggest looking in Files → On My iPhone/iPad for a Tower folder, and otherwise AirDrop/Files the
file to a computer; say plainly that this route is not documented. A given path must be **absolute**
(`~` is expanded; a relative path is read from the server's working directory and will miss).

## 3. Save tools

`*` = required. Every failure comes back as JSON with `error` (often `hint` / `didYouMean`), not an
exception. Read those fields before retrying.

**Arguments are checked strictly (SDK 1.6.0).** An argument a tool does not have is refused, with the
name it thinks you meant, instead of being ignored. The one that bites: the export is `path` on the save
tools and `savePath` on `calc_run`, `plan_effective_path` and `sdk_sandbox_run`. `savePath` sent to
`battle_history` is now an error (it used to read the default export silently). `null` counts as "not
given".

**Structured output (SDK 2.1.0).** To a client on MCP revision `2025-06-18` every successful answer also
arrives as `structuredContent` matching the tool's `outputSchema`; the text block is unchanged, and a
failed call is still `isError` plus text. Nothing in this file changes: the field names are the same
either way. Expect fields the schema does not name, and `null` where a number was NaN.

These only read the file. The four that model or price (`coin_bonus`, `plan_spending`, `survival_rank`,
`tournament_wave_plan`) are in `sdk-tools.md` § 1.

| Tool | Parameters | Returns / limits |
|---|---|---|
| `decode_save` | `path` | `{gzip, rootKeys, battleRuns, targets[]}`; one target per reader: `{extractor, found, fields[] or count, warnings}` (counts only, no values). This is the authoritative reader list. |
| `run_extractor` | `extractor*`, `path` | One reader's result as a preview: up to 40 top-level keys and **12,000 characters of values**. Fields that do not fit are listed in `outlined` as a shape (`kind`, `length`, first 12 `columns`) — they are **not missing**. `warnings` (max 20 shown). `result: null` = save has no data for that feature. |
| `read_save_field` | `extractor*`, `path`, `field` (dotted path, e.g. `researches`, `active.levels`, `slots.0.baseStatLevels`), `pick` (string[]: columns of a list / keys of an object), `where` (object, column → value, compared as text; lists only), `search` (text in any top-level column; lists only), `offset` (negative counts from the end), `limit` | Lists: default 20 rows, max 100, and a page is also cut at 12,000 characters (`sizeLimited`) — use `pick`. Objects: default 100 keys, max 500. `truncated` + `next` = pass `next` as `offset`. Omit `field` to read the result itself. Unknown arguments are refused. |
| `battle_history` | `path`, `kind` (`all` \| `farming` \| `tournament`), `detail` (boolean), `offset`, `limit` | Default 10 runs, max 50. See § 4. With `detail: true` a page stops early when it gets large (`sizeLimited`, with the `offset` for the next page); use `limit` ≤ 3 with it. |
| `save_series` | `path`, `series`, `offset`, `limit` (default 40, max 100) | The save's history as `{x, y}` points (SDK 2.0.0). Omit `series` to list what this save holds (`id`, `title`, `points`, `unit`); nine ids on a developed account: `save:battle:coins-per-hour`, `:wave`, `:coins`, `:cells` (one point per run, `x` = run date in ms since the epoch), `save:tournament:wave`, `save:tournament:rank` (per tournament by date; one still running is left out, since rank 0 is not a placing), `save:tier:highest-wave`, `:highest-coins`, `:highest-cells` (`x` = tier). See § 4. |
| `next_unlocks` | `path` | What the account can open next, beside the balance that pays for it. `balances {coins, stones, gems}`; `workshop.{attack,defense,utility}` `{unlocked, next: {opens[], coins}, affordable}`; `ultimateWeapon {owned, stones, affordable}`; `ultimateWeaponPlus {owned, stones, allWeaponsOwned, affordable}`; `labs {gemRushEfficiency, maxedLabs, running[{slot, lab, completedLevel, remainingSeconds, rushGems, affordable}]}`. `next: null` / `stones: null` = nothing left to unlock there. `affordable: null` = cannot tell, not "cannot pay". See § 6. |

`read_save_field`'s `extractor` also accepts other save functions that take the save root:
`listImportableBattleRuns` (the raw run list) and `computeCoinsPerHourFromSaveRoot` (one number) both work.

### Tools the coach never calls

`record_mechanic_note`, `record_work_status` and `begin_mechanic_task` **write files** (they append to a
mechanics map and ledger under the server's directory). They exist for people changing the SDK.
`compliance_contract` is the same workflow's instructions. `sdk_graph_*`, `trust_*`, `sdk_debug_*`,
`mcp_contract` and similar appear only inside the SDK's development repository and are not for coaching.

## 4. Battle history

`battle_history` returns `{runs, coinsPerHour, coinsPerHourNote, average, offset, returned, items[]}`.

- **Rolling window.** The export carries only the game's Battle History list: the last **30** runs in
  v29.2 exports (farming and tournament together). Older runs are gone, which is why snapshots matter.
- **Order:** oldest first. `battle_history` does not take a negative offset; the newest runs are the last
  page (or use `read_save_field` with `offset: -10`).
- **Compact row** (default): `tier`, `wave`, `type` (`Farming` / `Tournament`), `battleDate` (ISO UTC),
  `duration` (text), `realTimeSeconds`, `coins` (text, game notation), `coinsEarned` (number), `cells`
  (text), `killedBy` (name). There is no numeric cells in the compact row.
- **`coinsPerHour` is a peak**: the mean of the 3 best runs in the whole history, as the game's own panel
  computes it. Do not present it as the sustained rate.
- **`average`**: text fields averaged across the runs the SDK could build reports for.

- **Trend at a glance** (SDK 2.0.0): `save_series {series: "save:battle:coins-per-hour"}` returns every
  run's coins per hour by date (30 points, one call; a run with no coins or no duration is left out and
  reported). It mixes farming and tournament runs and names no tier, so use it to see the trend and to
  spot outliers; the sustained rate still comes from the median over farming runs below.
  `save:tournament:rank` and `save:tournament:wave` cover every tournament the save remembers (47 on one
  real account, far more than the 30 runs), which is the quickest read of league progress.

**Raw run record** (`detail: true`, or `read_save_field` with `extractor: "listImportableBattleRuns"`):
148 columns: 146 numbers plus `battleDate` (string) and `isTournament` (boolean). Groups:

| Group | Fields |
|---|---|
| Identity | `tier`, `wave`, `battleDate`, `gameTime`, `realTime`, `isTournament`, `killedBy`, `dissonanceType`, `selectedTower` |
| Income | `coinsEarned`, `cashEarned`, `interestEarned`, `cellsEarned`, `rerollShardsEarned`, `gemsThisRound`, `adGemsThisRound`, `gemBlocksTapped` |
| Coins by source | `coinsFromGoldenTower`, `coinsFromGoldenTowerPlus`, `coinsFromBlackHole`, `coinsFromSpotlight`, `coinsFromDeathWave`, `coinsFromOrbs`, `coinsFromCoinUpgrade`, `coinsFromCoinBonuses`, `coinsFromCritCoin`, `coinsEarnedWaveSkip`, `coinsEarnedCPW`, `goldenBotCoinsEarned`, `guardianCoinsStolen`, `guardianCoinsFetched` |
| Damage by source | `damageDealt`, `projectilesDamage`, `thornDamage`, `orbDamage`, `landMineDamage`, `innerLandMineDamage`, `chainLightningDamage`, `smartMissileDamage`, `deathWaveDamage`, `deathRayDamage`, `swampDamage`, `blackHoleDamage`, `rendArmorDamage`, `electronsDamage`, `flameBotDamage`, `guardianDamage`, and from v30 `smiteDamage` (Chain Lightning+'s Smite, counted apart from `chainLightningDamage`) |
| Kills by source | `destroyedBy*` (Orbs, Thorns, DeathRay, LandMine, Projectiles, ChainLightning, SmartMissiles, DeathWave, InnerLandMines, PoisonSwamp, BlackHole, FlameBot, DeathPenalty, Other); `destroyedIn*` (Spotlight, GoldenTower, AmplifyBot, GoldenBot, Blackhole, Orbs) |
| Enemies by type | `totalEnemies`, `totalBasic`, `totalFast`, `totalTank`, `totalRanged`, `totalBoss`, `totalProtector`, `totalElites`, `totalVampires`, `totalRays`, `totalScatters`, `totalSaboteurs`, `totalCommanders`, `totalOvercharges` |
| Survival | `damageTaken`, `damageTakenWall`, `deathDefy`, `lifesteal`, `towerHealthRegen`, `wallHealthRegen`, `recoveryPackages`, `defensePercentBlocked`, `defenseAbsoluteBlocked`, `chronoFieldBlocked`, `energyShieldHitsAbsorbed`, `nukesUsed`, `secondWindsUsed`, `demonModesUsed`, and from v30 `theDomeBlocked` |
| Utility | `wavesSkipped`, `largestWaveSkip`, `freeAttackUpgrades`, `freeDefenseUpgrades`, `freeUtilityUpgrades`, `attackLevelSkips`, `healthLevelSkips`, `highestCPM`, `largestGoldenCombo` |
| Guardian fetch | `guardianCatches`, `guardianGems`, `guardianMedals`, `guardianRerollShards`, `guardian*Shards`, `guardianCommonModules`, `guardianRareModules` |
| Other (about 22 more) | `enemiesHitBy*ThisRound` (14, one per damage source), `*Blocked` (chain thunder, flame bot, primordial collapse, magic orb), Berserk damage, `thunderBotStuns`, `guardianSummoned`, `cashFromGoldenTower`, `orbHits`, `largestILMCharge`, `mostCoinsFromWaveSkip` — check `detail: true` for exact names before citing one |

**`killedBy` is an index** in the raw record (the compact row already names it). Save order, from the
SDK's `SAVE_FILE_KILLED_BY_ENEMY_NAMES` / `getKilledByFromSave`:
0 Basic, 1 Fast, 2 Tank, 3 Boss, 4 Ranged, 5 Protector, 6 Vampire, 7 and 8 Scatter, 9 Ray, 10 Saboteur,
11 Commander, 12 Overcharge; −1, 99 or 255 = Apathy (no enemy killer). This is **not** the
in-game UI order (Boss is 3, Ranged 4).

**`dissonanceType`**: 0 = normal run; 3 = Utility (confirmed against a real export). 1 Attack, 2 Defense,
4 Ultimate Weapon follow the save's own ordering but are unconfirmed — say so if you rely on them.

**Rates.** `realTime` is wall-clock seconds; `gameTime` is in-game seconds (larger, by the game's real
speed, below the displayed one). The game's "per hour" figures use real time:

```
coinsPerHour = coinsEarned / (realTime / 3600)
cellsPerHour = cellsEarned / (realTime / 3600)
```

For sustained farming, use the **median** over the player's farming runs on their farming tier
(`isTournament` false, `dissonanceType` 0), not the peak and not a mean that tournament or aborted runs
drag around. Compare game-time rates only when asking "what would a different game speed do". The
displayed x5 runs about 3.9 game seconds a real second (SDK 4.0.0 knowledge base: the export's clocks
gave 3.895 through one Tier 5 battle at v29.2.3, and its waves timed on screen x3.99), so convert with
the run's own `gameTime` / `realTime`, never with the displayed speed. A
Gold tournament ran 3.49–3.58 over 17 recorded runs (2026-12-07), about 13% slower than farm battles at
3.92–3.97 (`references/sdk-accuracy.md` § 2).

## 5. Read-everything call sequence

The export is read **through the MCP** — that is the supported path, it works without a shell, and its
answers carry the SDK's warnings and decoding. The snapshot script (`scripts/snapshot.mjs`) is for keeping
history between sessions; once it has run, its JSON holds the same reader output and is a convenient place
to re-look-up a detail you already read, but it does not replace the read below.

**Call sequence (~46 calls; batch the independent ones in parallel):**

1. `decode_save {}` (or with `path`) — the file it read, reader list, which are `found`, warning counts, run count.
2. `run_extractor` for `readExportInfoFromSaveRoot` — check `exportedAt`, `checked`, `warnings`.
3. `run_extractor` once per remaining reader with `found: true`, in parallel. Skip
   `readProfileFromSaveRoot` (personal data) and the four `read…SeriesFromSaveRoot` readers (the same
   runs, tournaments and tier records again as points). Themes, collected theme names and runtime controls can be
   skipped unless asked. Small results arrive whole.
   Also skip the four 3.0.0 readers `save-readers.md` names as repeats or needing arguments.
   In the same batch: `next_unlocks {}` and `coin_bonus {}`.
4. For every name in an answer's `outlined` (or a `truncated` list), page with `read_save_field`.
   On a developed account expect:
   - labs `researches` — `pick: ["displayName","level","category","remainingSeconds"]`, `limit: 100`,
     follow `next` (a few hundred rows);
   - labs `completions` — only the tail: `offset: -30`;
   - modules `inventory` — `pick: ["mappedName","category","rarityLabel","level","favorite"]`, `limit: 100`;
   - relics `relics` — `where: {"state": "unlocked"}`, `pick: ["index","name","stat","benefit"]`, `limit: 100`;
     pass the indices to `workshop.relicBenefitByStat` for per-stat totals (`sdk-tools.md` § 4), and note `mailedCount`;
   - cards `presetSlots` — only if comparing presets.
5. `battle_history {path, limit: 50}` — every run, compact, plus peak `coinsPerHour`. Optionally
   `save_series {series: "save:tournament:rank"}` for placings over time.
6. `read_save_field {extractor: "listImportableBattleRuns", path, limit: 30, pick: [...]}` for the numbers
   the compact row lacks. About ten columns of 30 runs fit one page; make one call for
   `battleDate, tier, wave, realTime, gameTime, coinsEarned, cellsEarned, rerollShardsEarned, killedBy,
   isTournament, dissonanceType` and a second for the coins-by-source columns.
7. Run the snapshot script (SKILL.md Step 3), then `plan_spending {path, snapshotsDir, timeZone}` with
   the player's snapshot folder. It takes up to a minute; start it while reading the rest.
8. Before advising: `oracle_footguns` (optionally with `mechanic`), then as needed
   `survival_rank {candidates, snapshotsDir}`, `tournament_wave_plan {wave, league, snapshotsDir}`, `coin_bonus {tier}` / `{overrides}` / `{scenarios}` for
   coin what-ifs, `plan_effective_path {family: "economy", variant, savePath}`, `calc_run`, `form_calc`,
   `patch_notes`.

Never conclude "the player has none" from a preview: check `outlined`, `truncated`, `next` and `matched`.

## 6. Quirks and traps

Traps of one reader (lab timers, module levels, idle slots, perk names) are in `save-readers.md` § 4; those of the
planners and calculators in `sdk-tools.md` § 2 and § 5.

- **`null` is not zero.** A reader returning `null`, or a field that is `null`, means the save does not
  record it — not that the player has none.
- **Newer game than the SDK.** `readExportInfoFromSaveRoot.checked: false`, or anything in its `warnings`
  / `unknownKeys`, means the export is newer than the SDK was verified against (4.5.0 to 6.5.0: build 1330 =
  v30.0.2, data version 37; 4.3.0 and 4.4.0: build 1320 = v30.0.0; 3.0.0–4.2.0: build 1301 = v29.2.3, data version 35, so a v30 export warns there and its tenth weapon, perk presets and first-perk slots read as missing). Renamed fields then read as missing; tell the player and update the SDK.
  Rule out a stale build first (§ 1): an up-to-date checkout that was not rebuilt warns the same way.
- **Number notation is case-sensitive above trillions.** K, M, B, T, then `q` = 1e15, `Q` = 1e18,
  `s` = 1e21, `S` = 1e24, `O` = 1e27, `N` = 1e30, `D` = 1e33. Text fields (`battle_history.coins`, lifetime
  `values`) use it. Prefer numeric fields for arithmetic; convert with `sdk_sandbox_run {mode: "format"}`.
- **Positional lists.** Bot `statLevels`, guardian chip `statLevels` and perk indices mean nothing
  without the catalog order. Look names up (`find_rows`, `oracle_get`); do not guess.
- **Acronyms.** Expand player shorthand with `oracle_expand` / `define_term` (several are ambiguous:
  `SR` is both Shrink Ray and Solar Reflector), never from memory.
- **Privacy.** The export contains the player ID and user name at the top level.
  `readProfileFromSaveRoot` returns the user name; no reader returns the player ID. Do not call that
  reader, do not read either value from the raw file, and never write them into notes, snapshots or
  messages. The snapshot script strips both.
- **`next_unlocks` prices.** Workshop unlock buttons are **full price**: the workshop discount labs do not
  reduce them. A lab's `rushGems` is the price at `exportedAt` and falls as the lab runs; a rush always
  buys the whole remaining level. `gemRushEfficiency` is 1 + 0.015 per fully researched lab, and the rush
  price is the list gem price divided by it — so every maxed lab makes all later rushes cheaper.
  `ultimateWeaponPlus.stones` is priced even when `allWeaponsOwned` is false; a UW+ cannot be bought until
  every weapon is owned. Its `note` still says "all nine" at SDK 6.5.0; whether v30 made that ten is not read, so do not repeat the count, and have the player check the UW+ button.
- **An older export on SDK 4.3.0 or later.** The SDK has one unlock ladder, ten rungs long, for every export. A v29 export that owns all nine weapons therefore reads `allWeaponsOwned: false` with `nextUnlockStoneCost: 3650` and a tenth UW+ rung at 4,800: prices for a weapon that game version does not have. On an export older than build 1320, treat nine owned as all owned, and say the tenth arrives with the update.
- With Auto Export on, the game rewrites `tool_export.json` while you work. Note `exportedAt` at the first
  read; if the snapshot or a later read shows a newer one, say which export the numbers come from.
- `battle_history`/`read_save_field` page about ten columns of 30 runs per call. Read income, length, tier,
  killer and coin-source columns that way; the long tail of ~150 per-run stats (kill and damage by source,
  mitigation) is practical to read from the snapshot JSON once it exists.
