# Version pin and freshness protocol

Verified against game version: **v30.0.2** (build 1330, data version 37; patch note dated 2026-12-17, live on the author's account the same day)
Reference files written: 2026-11-20, updated 2026-12-08 (skill 1.9.0) and 2026-12-11 (skill 1.10.0: the Discord build guides, `meta-farming-builds.md`), 2026-12-12 (skill 1.11.0: SDK 4.4.0's build-guide calculators, pricing a build switch), 2026-12-18 (skill 1.12.0: game v30.0.1 and v30.0.2, SDK 4.5.0 and 4.6.0), 2026-12-21 (skill 1.13.0: SDK 5.0.0 to 6.5.0, TowerCollect to a2c7d68; the game did not change; skill 1.14.0: how Workshop presets work, advice logged per preset; numbered advice with outcomes and a player profile, comparison with the last coaching session, a short path for quick questions, `data-access.md` and this file split), 2026-12-26 (skill 1.14.1: when the game allows a Workshop preset switch, from the game's own text table), 2026-12-27 (skill 1.15.0: the developers' posts of Dec 7 and Dec 21; corrections from one account's coaching log of 173 entries; TowerCollect to dbc0766; check-ins, scored forecasts, the player's rules, acting in the game; the game and the SDK did not change; skill 1.16.0: SDK 6.6.0, a perk setup played out with `perks.autoPickRuns`; the game did not change; skill 1.16.1: no coin or wave figure is called simulated, from the first runs of the eval `perk-setup-simulated`; skill 1.16.2: a trade-off perk's penalty is named whenever the advice touches it, from the same eval; skill 1.17.0: SDK 6.6.1 and 6.7.0, check-ins through `whats_due`, three SDK caveats retired where the server has the fixes; skill 1.17.1: all 23 evals run on SDK 6.7.0, and the grader `03-picks-not-coins` of `perk-setup-simulated` reworded so the length a simulated run is played to is not judged a wave reached; nothing the coach reads changed), 2026-12-30 (skill 1.18.0: SDK 6.8.0 to 6.9.0, which tier to farm for cells, GT+ on the stone path, The Dome in the health path; the game did not change; skill 1.18.1: lab slots are counted right in a short answer, where the coach took `activeQueue`'s five rows or `labsUnlocked` for the slots owned)
Verified against SDK: `@beardedunicorn/thetowersdk` **6.9.0** (2026-12-30, the same calls run on 6.7.0 and 6.9.0, on one account's export and on the evals' made-up one. 6.9.0 stops paying a locked Golden Combo in the economy path and offers it as a step, moves the planners to the community workbook v5.13.02.04, gives the health path a tower with health and The Dome, and charts what maxing each weapon costs. 6.8.1 counts the Coin Bonus and Cells / Kill enhancements to level 300. 6.8.0 adds `planning.farmingTierCells`, `mechanics.equalAttackWave`, the weapon the random-weapon perk gives, and a `basis` that says when a simulated death wave can be trusted. No reader, planner tool or game table was added or renamed, and `whats_due`, `survival_rank`, `tournament_wave_plan`, `coin_bonus` and `next_unlocks` gave the same advice on both. 6.7.0, 2026-12-27, adds `whats_due`, which answers a check-in in one call, dates an event from its number, reads the event pass and a Dissonant round in progress, gives a running event its own relics where their text names none, and leaves Dissonant runs out of hours per day. 6.6.1 holds a lab's gain in `plan_spending` to the coins its source brought, stops `survival_rank` crediting Workshop levels past an in-run ceiling, and warns that `earnedThisCycle.cells` includes cells spent. 6.6.0 adds `perks.autoPickRuns`, which plays a set of perk bans, an Auto Pick order and first perks out over seeded runs, and changes nothing else. 6.5.0, 2026-12-21. 5.0.0 and 6.0.0 replace formulas with the v30.0.2 game files' own: all 48 Workshop upgrades as shown, thorns, level skips, Death Wave health, rerolls, card and perk odds, weapon hits. 6.1.0 adds `tournament_wave_plan`, 6.4.0 fits it to recorded tournaments; 6.2.0 to 6.5.0 rework the survival model behind `survival_rank`, which now ranks by the mean. 4.6.0, 2026-12-18, checks its tables against the v30.0.2 game files, `facts/v30.0.2`: it prices The Dome, Preservation and the new perk lab levels, names perk 29, and corrects tournament heat, tournament enemies, several module substats, Knockback Force from level 30 and Tiers 22–24. 4.5.0, 2026-12-17, reads build 1330 exports as checked, counts the lab-speed relic Polar Village in lab speed, and brings the patch-note archive to v30.0.2, 266 notes. 4.4.0, 2026-12-12, added seven calculators the Discord build guides called for: `planning.farmingTiers`, `uw.goldenComboVsDuration`, `perks.wavesDue`, `uw.permaStonePath`, `uw.multiverseNexusSync`, `uw.goldenBotWindowOverlap`, `lab.sustainCoinsPerDay`; six acronyms; the 69.5 m Range check. It changed no reader and no game table. 4.1.0 added `workshop.inRunCardValue`; 4.2.0 fits survival from every kept export and takes a list of folders as `snapshotsDir`; 4.3.0 reads game v30 and its patch-note archive ends at the v30 preview, 264 notes to 2026-12-04). 4.0.0 and 4.0.1 were checked before it. A newer server: see `sdk-accuracy.md` § 1.

**What v30 rests on.** The v30 facts in these files come from the game's files, its text table and exports of builds 1320 and 1330 as the SDK read them (`facts/v30.0.0`, `facts/v30.0.2`), from the developers' patch-note preview, and from TowerCollect battles recorded on build 1320. No v30 screen was read by the SDK, so The Dome's prices and the new lab levels are the game files' and not yet a screen's. Two community guides were posted after v30 (Krash, titled v30, and Windmill, Dec 2026), but neither tests The Dome or Perk Presets. SDK 4.6.0 compared its committed tables with build 1330's files: the vault, cards and masteries, bots, guardian chips, Workshop ladders and unlocks, lab ladders and gates, milestones, relics, daily missions, perks, modules, UW stat maximums and UW+ prices, tournament prizes, conditions and enemy scaling. What differed it corrected (`version-history.md` § 1, "Corrections from the v30.0.2 game files"). Strategy was last checked on v29.2.3 or earlier.

Main sources
- SDK knowledge base (`TheTowerSDK`): `facts/v29.0.0`, `facts/v29.2.0`, `facts/v29.2.1`, `facts/v29.2.2` (286 on-screen readings of the live game, 2026-11-24, and the Milestones screen for tiers 1–15), compartments, and the patch-note archive (261 notes, 2021-07-15 to 2026-11-24, ingested from the official announcement channel). SDK 1.7.2 checked a build-1301 export (2026-11-25) field by field and re-read the vault, card, daily-mission and bot tables from that build; SDK 2.0.0 added `facts/v29.2.3`: 60 Workshop prices read on screen on build 1301 at x1, x5, x10 and x100, and a second Workshop preset's displayed values. Later builds of the SDK read more of build 1301 on screen: the Wave Info panel on tiers 1–12 (3.1.2–3.8.2, 2026-11-27 to 12-03), the in-run Attack Upgrades panel's cash prices (3.7.1, 2026-12-02) and the Perks panel (3.9.0, 2026-12-04); a Tier 5 battle's and a Gold tournament's Wave Info panel, Tiers 13 and 14, and the STATS tab's enemy counts on Tiers 1, 5, 7, 10, 13 and 14 (3.10.0–4.0.0, 2026-12-05 to 12-06); and the Health pop-up's Death Wave bonus beside the STATS tagged-kill count (4.0.0). Every other screen was last read on v29.2.2.
- The game's own English text table, read 2026-12-26 from the files of the installed Mac build (v30.0.2, build 1330): the prompts for a Workshop locked by a round in progress, a preset switch short of coins, Global Presets, bot medals held back for a preset, a tournament run beside a paused one, and the Workshop Respec lab's 150 gems. Wording is the game's; what the game does around each prompt was seen only where a date is given (`meta-workshop-labs.md` § 6).
- techtreegames.com blog: v29.2 preview (Nov 13), v29.2.1 notes (Nov 19), Tower Tea Oct 26, Nov 9 and Nov 23, 2026, 2026 Black Friday sale post (Nov 23). Tower Tea Dec 7 and Dec 21, 2026, read 2026-12-27: The Dome's reset rules, the January type banners, the holiday calendar, the next updates' timing. No version after v30.0.2 was out on 2026-12-26 (the App Store's history ends there).
- One account's coaching log (173 entries, 2026-11-21 to 2026-12-27) and its 247 TowerCollect run folders, read 2026-12-26: where the coach had corrected the same reading more than once, the reading is now in the file that covers it, tagged as measured on one account.
- Store listings read 2026-11-25: Google Play (version 29.2.3, updated Nov 23) and the App Store version history (29.2.3, Nov 24).
- Community strategy re-read 2026-11-24: towerstats.org guides (pages updated 18–19 Nov 2026), tower-hub.com (pages verified Jul–Nov 2026), and one Legend player's notes (hiro29 on note.com, Aug–Sep 2026; single author). Re-checked 2026-11-25: no new towerstats posts after Nov 21, and tower-hub's relic tier list had not yet rated the Howling Wolf event.
- Fandom wiki: reachable in a browser on 2026-11-25, but its Version History stops at 29.1.2. Pages re-read by the SDK on 2026-11-18 (Modules, Tournaments, The Vault, Guardian, Currency).
- Official Discord, forum #player-driven-guides, read first-hand 2026-12-11 in the user's browser: twelve build guides (v24-era to v30) and the Google Docs they link, paraphrased with credit in `meta-farming-builds.md`. The rest of the Discord was not read.
- Not reachable: r/TheTowerGame (blocked for the browser on 2026-11-25), YouTube (the channel's "Champion guide" is a video and was not used). No first-hand Reddit text is in these files.

## Contents
1. What the pin means
2. Known upcoming changes (not yet live at the pin)
3. Freshness protocol
4. How to phrase advice when knowledge may be stale

What changed from v29.0 to the pin, the corrections since, and what older guides get wrong: `version-history.md`.

---

## 1. What the pin means

Every file in `references/` describes the game **as of v30.0.2**. Tags used across the files:
- `[mechanic]` – a verifiable game rule, checked against SDK game data or a patch note.
- `[consensus]` – community strategy or opinion. Usually sourced from guides written for v27–v28; still the best available, but not a rule.
- `[unverified]` – sources disagree, or the claim could not be confirmed at the pin.
- `[mechanic, as announced]` – a v30 rule taken from the developers' patch-note preview and not yet read in the game's files or on screen. State it as what the notes say.

Community strategy lags the game. At the pin, almost no published guide covers v29's slot levels, Mythic league, the Vault rework or the four new modules, and none covers v30: The Dome, Perk Presets and playing a tournament beside a paused run have no tested advice behind them. Treat `[consensus]` about those areas as thin, and say so.

## 2. Known upcoming changes (not live at the pin)

### After the 2026 Black Friday sale (ended Dec 1 15:00 UTC)
- The sale's web-store bundles came with an exclusive **Turkey relic**. The developer's blog post of 2026-11-23 says it joins the Rotating Relics shelf, for gems, in about six months. Mention it only if the player asks about that relic, and never suggest a purchase.

### Announced, not yet released
From the v30 preview (2026-12-04) and Tower Tea, 2026-11-09 and 2026-11-23 (developer plans, may slip):
- **Labs for The Dome** "in a future update", still without a date on Dec 7; no Epic Core module of its own yet. Until then nothing but stones, Core substats and its perk raises it.
- **Type-exclusive module banners, dated Dec 21**: Core Jan 4 – 11, Cannon Jan 11 – 18, Generator Jan 18 – 25, Armor Jan 25 – Feb 1, 2027, each from 3:00 PM UTC (`meta-modules-cards.md` § 6); more banner types later in 2027.
- **The next minor update** is planned for late January 2027 and **the next major one** for the first quarter; nothing is named for either. A guild "health pass" in the next few months, and a look at weak weapons (Smart Missiles named), without dates.
- **The holiday login calendar** ("The 7 Waves of Winter", seven days from Dec 21, to be claimed before Jan 4, 2027): a Rare relic Candy Canes (thorns +1%), an Epic relic Hot Cocoa (ultimate damage +5%), 300 gems, 250 medals, 25 stones and 25 module tickets. Free; mention it once to a player whose export is from that window, and never as a reason to buy anything.
- Scatter's Ultimate spawning behaviour is a known issue to be fixed.

In the v30.0.2 game files but not out (they may change before release; never plan a purchase around them): the Repair guardian chip; the Cannon module Acceleration Augment; fourteen relics dated 2027-01-04 to 2027-02-16, among them one Lab Speed +4% (Warp Bubble, an event relic dated 2027-02-16).

What v30 means for advice `[consensus, the coach's own reasoning]`:
- The Dome cannot be ranked yet. On 2026-12-26 nobody had published tested advice (one hands-on post, got through the random-UW perk; `meta-ultimate-weapons.md`), and no survival model includes it (the eHP model from SDK 6.9.0 holds a community average, not a test); only its price is known (3,650 stones as a tenth weapon, 18,950 more to max its three stats). When a player asks whether to pick it, say what it does, that the pick is permanent, and that its value depends on going long stretches without being hit, which a farm run that is losing does not do. Do not place it in an unlock order as if that were known.
- The tenth rung raises the cost of owning every weapon by 3,650 stones. Whether UW+ now waits for all ten is not read: before a player spends toward "all nine, then UW+", have them check the UW+ button in game.
- A player about to commit a large stone balance should still not hoard for The Dome on its account alone: stones spent on GT/BH/DW sync pay back every day.

If the export shows a build after 1330, assume the UW+ gate, The Dome's numbers and anything the newer notes name may be out of date.

## 3. Freshness protocol

Run this at the start of every coaching session.

1. Read the game build from the export (`readExportInfoFromSaveRoot` → `versionNumber`; the snapshot's `meta.gameVersion` names it when the SDK knows the build). Compare with the pin, **v30.0.2** (build 1330; 1326 is v30.0.1, 1320 is v30.0.0, 1301 is v29.2.3, 1296 is v29.2.2, 1294 is v29.2.1, 1286 is v29.2.0). A build-1330 export that reads `checked: false` with "newer than 1320" means the SDK is older than 4.5.0 or was not rebuilt, and a build-1320 one with "newer than 1301" older than 4.3.0 — see `older-servers.md`, not this protocol.
2. **Same version** → use the references as written.
3. **Export is older** → the player has not updated. Tournaments are version-locked, so tell them to update before the next one. Advice here may describe features they do not have yet: on a v29 export leave out The Dome, Perk Presets, the extra first-perk and ban slots and playing a tournament beside a paused run, and quote the nine-weapon ladder (the SDK from 4.3.0 prices a tenth rung for every export; see `data-access.md` § 6).
4. **Export is newer** → before giving advice in any affected area:
   1. Call the MCP `patch_notes` tool for every version after v30.0.2 (one question per call). Read the notes themselves; a note that mentions a mechanic is not proof the mechanic changed.
   2. If the archive stops before the export's version, check the official blog (techtreegames.com/blog), which carries patch notes and Tower Tea posts.
   3. For numbers, check the Fandom wiki (the-tower-idle-tower-defense.fandom.com) via `wiki_search` / `wiki_page`. The wiki can lag by weeks; the Tournaments page still showed pre-v27.3 conditions at the pin.
   4. For community reaction to a new patch, r/TheTowerGame and the official Discord. Treat as `[consensus]` at best.
   5. Prefer SDK game data (`oracle_get`, `calc_run`, `get_export`) over any prose source when a number matters.
5. Classify the gap:
   - **Patch only (30.0.x)** → almost always bug fixes, but the first patches after a major update often retune it: read them for The Dome and the perk labs. Proceed, mention the version difference once.
   - **Minor (30.1, 30.2 …)** → re-check tournaments, modules/banners, The Dome and anything the notes name.
   - **Major (v31+)** → treat every `[consensus]` claim as provisional and every `[mechanic]` claim in a system the notes touch as unverified until re-checked.
6. `whenIntroduced`-style lookups returning nothing means "not in the archive", not "never happened".

## 4. How to phrase advice when knowledge may be stale

- State the pin once, plainly: "My strategy notes are pinned to v30.0.2; your save is v30.1. I checked the patch notes for the versions in between."
- Separate rule from opinion in the sentence itself: "The game refunds nothing if you reroll (rule). Most strong players wait for Mythic rarity before rerolling seriously (community view, written for v28)."
- When a system changed after the pin and no guide covers it yet, say so and fall back to mechanics: "No one has published tested advice on this module yet. Here is what it does and how that interacts with your build."
- Never quote a cost from memory for a newer version. Compute it (`calc_run`) or look it up (`oracle_get`), or tell the player where to read it in game.
- For irreversible actions (see `footguns.md`), a stale reference is a reason to slow down: recommend the player confirm the in-game description before spending.
