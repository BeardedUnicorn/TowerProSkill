# Version pin and freshness protocol

Verified against game version: **v30.0.2** (build 1330, data version 37; patch note dated 2026-12-17, live on the author's account the same day)
Reference files written: 2026-11-20, updated 2026-12-08 (skill 1.9.0) and 2026-12-11 (skill 1.10.0: the Discord build guides, `meta-farming-builds.md`), 2026-12-12 (skill 1.11.0: SDK 4.4.0's build-guide calculators, pricing a build switch), 2026-12-18 (skill 1.12.0: game v30.0.1 and v30.0.2, SDK 4.5.0 and 4.6.0), 2026-12-21 (skill 1.13.0: SDK 5.0.0 to 6.5.0, TowerCollect to a2c7d68; the game did not change)
Verified against SDK: `@beardedunicorn/thetowersdk` **6.5.0** (2026-12-21. 5.0.0 and 6.0.0 replace formulas with the v30.0.2 game files' own: all 48 Workshop upgrades as shown, thorns, level skips, Death Wave health, rerolls, card and perk odds, weapon hits. 6.1.0 adds `tournament_wave_plan`, 6.4.0 fits it to recorded tournaments; 6.2.0 to 6.5.0 rework the survival model behind `survival_rank`, which now ranks by the mean. 4.6.0, 2026-12-18, checks its tables against the v30.0.2 game files, `facts/v30.0.2`: it prices The Dome, Preservation and the new perk lab levels, names perk 29, and corrects tournament heat, tournament enemies, several module substats, Knockback Force from level 30 and Tiers 22–24. 4.5.0, 2026-12-17, reads build 1330 exports as checked, counts the lab-speed relic Polar Village in lab speed, and brings the patch-note archive to v30.0.2, 266 notes. 4.4.0, 2026-12-12, added seven calculators the Discord build guides called for: `planning.farmingTiers`, `uw.goldenComboVsDuration`, `perks.wavesDue`, `uw.permaStonePath`, `uw.multiverseNexusSync`, `uw.goldenBotWindowOverlap`, `lab.sustainCoinsPerDay`; six acronyms; the 69.5 m Range check. It changed no reader and no game table. 4.1.0 added `workshop.inRunCardValue`; 4.2.0 fits survival from every kept export and takes a list of folders as `snapshotsDir`; 4.3.0 reads game v30 and its patch-note archive ends at the v30 preview, 264 notes to 2026-12-04). 4.0.0 and 4.0.1 were checked before it. A newer server: see `sdk-accuracy.md` § 1.

**What v30 rests on.** The v30 facts in these files come from the game's files, its text table and exports of builds 1320 and 1330 as the SDK read them (`facts/v30.0.0`, `facts/v30.0.2`), from the developers' patch-note preview, and from TowerCollect battles recorded on build 1320. No v30 screen was read by the SDK, so The Dome's prices and the new lab levels are the game files' and not yet a screen's. Two community guides were posted after v30 (Krash, titled v30, and Windmill, Dec 2026), but neither tests The Dome or Perk Presets. SDK 4.6.0 compared its committed tables with build 1330's files: the vault, cards and masteries, bots, guardian chips, Workshop ladders and unlocks, lab ladders and gates, milestones, relics, daily missions, perks, modules, UW stat maximums and UW+ prices, tournament prizes, conditions and enemy scaling. What differed it corrected (§ 2, "Corrections from the v30.0.2 game files"). Strategy was last checked on v29.2.3 or earlier.

Main sources
- SDK knowledge base (`TheTowerSDK`): `facts/v29.0.0`, `facts/v29.2.0`, `facts/v29.2.1`, `facts/v29.2.2` (286 on-screen readings of the live game, 2026-11-24, and the Milestones screen for tiers 1–15), compartments, and the patch-note archive (261 notes, 2021-07-15 to 2026-11-24, ingested from the official announcement channel). SDK 1.7.2 checked a build-1301 export (2026-11-25) field by field and re-read the vault, card, daily-mission and bot tables from that build; SDK 2.0.0 added `facts/v29.2.3`: 60 Workshop prices read on screen on build 1301 at x1, x5, x10 and x100, and a second Workshop preset's displayed values. Later builds of the SDK read more of build 1301 on screen: the Wave Info panel on tiers 1–12 (3.1.2–3.8.2, 2026-11-27 to 12-03), the in-run Attack Upgrades panel's cash prices (3.7.1, 2026-12-02) and the Perks panel (3.9.0, 2026-12-04); a Tier 5 battle's and a Gold tournament's Wave Info panel, Tiers 13 and 14, and the STATS tab's enemy counts on Tiers 1, 5, 7, 10, 13 and 14 (3.10.0–4.0.0, 2026-12-05 to 12-06); and the Health pop-up's Death Wave bonus beside the STATS tagged-kill count (4.0.0). Every other screen was last read on v29.2.2.
- techtreegames.com blog: v29.2 preview (Nov 13), v29.2.1 notes (Nov 19), Tower Tea Oct 26, Nov 9 and Nov 23, 2026, 2026 Black Friday sale post (Nov 23).
- Store listings read 2026-11-25: Google Play (version 29.2.3, updated Nov 23) and the App Store version history (29.2.3, Nov 24).
- Community strategy re-read 2026-11-24: towerstats.org guides (pages updated 18–19 Nov 2026), tower-hub.com (pages verified Jul–Nov 2026), and one Legend player's notes (hiro29 on note.com, Aug–Sep 2026; single author). Re-checked 2026-11-25: no new towerstats posts after Nov 21, and tower-hub's relic tier list had not yet rated the Howling Wolf event.
- Fandom wiki: reachable in a browser on 2026-11-25, but its Version History stops at 29.1.2. Pages re-read by the SDK on 2026-11-18 (Modules, Tournaments, The Vault, Guardian, Currency).
- Official Discord, forum #player-driven-guides, read first-hand 2026-12-11 in the user's browser: twelve build guides (v24-era to v30) and the Google Docs they link, paraphrased with credit in `meta-farming-builds.md`. The rest of the Discord was not read.
- Not reachable: r/TheTowerGame (blocked for the browser on 2026-11-25), YouTube (the channel's "Champion guide" is a video and was not used). No first-hand Reddit text is in these files.

## Contents
1. What the pin means
2. v29.0 → v30.0.2 changelog (strategy-relevant only)
3. Things older guides get wrong after v29 and v30
4. Known upcoming changes (not yet live at the pin)
5. Freshness protocol
6. How to phrase advice when knowledge may be stale

---

## 1. What the pin means

Every file in `references/` describes the game **as of v30.0.2**. Tags used across the files:
- `[mechanic]` – a verifiable game rule, checked against SDK game data or a patch note.
- `[consensus]` – community strategy or opinion. Usually sourced from guides written for v27–v28; still the best available, but not a rule.
- `[unverified]` – sources disagree, or the claim could not be confirmed at the pin.
- `[mechanic, as announced]` – a v30 rule taken from the developers' patch-note preview and not yet read in the game's files or on screen. State it as what the notes say.

Community strategy lags the game. At the pin, almost no published guide covers v29's slot levels, Mythic league, the Vault rework or the four new modules, and none covers v30: The Dome, Perk Presets and playing a tournament beside a paused run have no tested advice behind them. Treat `[consensus]` about those areas as thin, and say so.

## 2. v29.0 → v30.0.2 changelog (strategy-relevant only)

### v29.0 (notes 2026-08-25, rollout late August)
- **Presets lab** replaces the Card Preset lab. Level 1 Card presets (350K coins), 2 Workshop (35M), 3 Bot (3.5B), 4 Module (350B), 5 Guardian (35T). Each unlocks two presets; the notes call switching free, though one switch asked for coins (`footguns.md` § 3); a respec still costs gems. `[mechanic]`
- **Global Presets** lab at Tier 11 Wave 60: two named bundles of presets (farm / tournament), more via the Vault. `[mechanic]`
- **Module levels moved from the module to the slot.** Spent coins and shards were refunded. Swapping modules no longer loses or transfers levels. Substats stay on the module. `[mechanic]`
- **Vault rework.** Harmony (by category), Power (Workshop-like categories) and a new Enemy tree. All keys refunded; no tree order, each category unlocked once with keys; some upgrades cost more than before. `[mechanic]`
- **Mythic league** added above Legend, difficulty T23+. `[mechanic]`
- **Tournament rewards changed**: Platinum more gems for ranks 1–24; Champion rank 1 gems down, others up; Legend fewer stones at every rank, plus 1 key for ranks 16–24. Developer statement: across the two weekly tournaments you never earn fewer stones, gems or keys by performing better. `[mechanic]`
- **Wave Speed Up**: unlimited Intro Sprint Mastery applied in tournaments (the card is not needed). The preview said all leagues; 29.0.2 and 29.1 describe it as "Gold and up". `[mechanic, scope per the later notes]`
- **Fleet waves** (leagues with fleets, Legend and up): fleets spawn at the start of their wave, the wave only ends when every fleet is dead, other enemies keep spawning; ties on a fleet wave break on % fleet health left. `[mechanic]`
- **New card: Cells** (Rare, unlocked at Tier 4 Wave 40; +2 → +14 cells; mastery ×1.05 → ×1.32 cells). `[mechanic]`
- **Four new epic modules** on featured banners: Sentry Protocol (Armor, from Aug 31), Gilded Sniper (Cannon, from Sep 14), Tactical Barrage (Core), Infinity Threshold (Generator); all four featured together Oct 26 – Nov 9 at 12.5% of epics each. `[mechanic]`
- **Gems**: daily claim 15 → 20; ad gem 5 → 6; ad gems capped at 60 claims/day (360 gems). `[mechanic]`
- New fleet labs (Overcharge Exponent Reducer, Commander Radius, Saboteur Attack Speed); Titan Shock scales continuously with mass; Bot+ can be previewed before unlock.

### v29.0.1 – v29.0.6 (Aug 27 – Oct 6)
- 29.0.1: Intro Sprint card ending early fixed; Platinum/Champion stone display corrected.
- 29.0.2: **Damage Decay and Health Decay removed from Legend and Mythic**; one-time free Vault respec; bot and guardian respec limits now actually enforced; slot level shows orange when above the equipped module's rarity cap. `[mechanic]`
- 29.0.3: card slots no longer stay unlocked after a Vault respec.
- 29.0.5 / 29.0.6: save fix; offer wall and creator codes removed on iOS.

### v29.1 (2026-10-13/15) and 29.1.1 – 29.1.4
- **Tournament-only death-save limits**: Demon Mode, Second Wind and Viking Funeral end after a maximum number of waves or a time limit, whichever comes first. The exact limits are not in the notes. `[mechanic, numbers unverified]`
- **Viking Funeral (Berserker mastery)** now triggers on every death save (Demon Mode, Nuke, Death Defy, Second Wind). `[mechanic]`
- **Energy Shield and Wall need at least two waves to charge** in tournaments (shown as 99% until then). `[mechanic]`
- Wave Speed Up (Gold and up) only ends once all shields are used (Smart Demon Mode, Smart Nuke, Energy Shield, Second Wind). `[mechanic]`
- **Full-uptime UWs fire at run start** (Golden Tower, Chrono Field, Black Hole, Poison Swamp). `[mechanic]`
- **Primary Module Bonus labs** (Cannon / Armor / Generator / Core): 30 levels, +1% to +30% on the primary module's main effect. `[mechanic]`
- Module inventory cap 300 → 350; quick "level slot to next sub-stat effect" button; card drop-rate info button.
- **Guardian chips stop working while not in a guild.** `[mechanic]`
- Card masteries unlocked mid-run no longer apply to that run. `[mechanic]`
- 29.1.1: **Golden Bot+ (Bonus Cells) now respects Golden Bot range** (was all elites). May lower cells/hour. `[mechanic]`
- 29.1.4: Elite Balance toggle added to Vault ▸ Harmony ▸ Cards (20 keys, needs the Enemy Balance mastery); tower skin changeable while paused.

### v29.2 (2026-11-16) and v29.2.1 (2026-11-19)
- New-player changes: no Ranged enemies on Tier 1 waves 1–20; 4 starting daily missions; a pseudo-tournament tutorial; login calendar. `[mechanic]`
- **Defense % perk no longer offered once Defense reaches 98%.** `[mechanic]`
- Scatter splits 1 → 1/2 → 1/4 → 1/8 health (was 1/4, 1/8, 1/16), so Scatters are tankier. `[mechanic]`
- CL+ (Smite) capped at 100. `[mechanic]`
- Event missions: "hit the same enemy with Smart Missiles" removed; six added (AoE kills, crowd control, hit elites with a named UW, kill elites before they deal damage), in the pool from the event starting 2026-11-24. `[mechanic]`
- UW selection now has a preview and a cancel option; warning pop-ups when spending medals would leave another preset in deficit; Relics page no longer capped at 250.
- Vault Max Recovery no longer skips its 60% step (values 20/40/60/80/100%). `[mechanic]`
- 29.2.1: ads fixed for EU; Workshop tutorial soft-lock fixed. No balance change.

### v29.2.2 (build 1296, note dated 2026-11-21)
- A fix to tournament reward validation. No balance change. `[mechanic]`

### v29.2.3 (build 1301, note dated 2026-11-24)
- Fixed new players (and players returning after a very long absence) being shown the login screen instead of starting their first game. The note says it should not affect existing players. No balance change. `[mechanic]`
- A build-1301 export has the same 456 fields at data version 35 as build 1296, and every save reader returns as before (SDK 1.7.2).

### v30.0 (build 1320, data version 37; preview notes 2026-12-04, live from 2026-12-07)
- **A tenth Ultimate Weapon, The Dome** (defensive). Blocks a share of all incoming enemy damage; every cooldown it gains an activation that blocks a further share of what still gets through, and any hit that damages the Tower or Wall resets the activations. Stats: Block % 25% → 80% (35 levels), Amplification 1% → 20% (19 levels), Cooldown 300s → 50s (25 levels); block is capped at 99.99%. UW+ **Preservation**: when hit, keep up to 1 → 11 activations (10 levels). It has Core substats and perks at release; its labs come in a later update. `[mechanic]` for the name, slot, stats, values, level counts and stone prices (game files); `[mechanic, as announced]` for the stacking rules. Details in `meta-ultimate-weapons.md`.
- **UW unlock ladder has a tenth rung: 3,650 stones** (13,355 for all ten, was 9,705 for nine). **UW+ ladder gains 4,800** (19,450 for all ten, was 14,650). The first nine rungs of both are unchanged. `[mechanic]`
- **Golden Tower guarantee.** Until Golden Tower has been offered once, it is guaranteed in the UW choices: as an option for the third UW when fewer than three are owned, otherwise in the next set of options (the set after, if the next set is already showing). Passing on it ends the guarantee. `[mechanic, as announced]`
- **A tournament can be entered while a run is in progress.** One Tier or Dissonant run is paused; the tournament uses the same loadout, or the assigned Tournament preset when Global Presets are unlocked. Without Global Presets, changing the loadout still means ending the run. `[mechanic, as announced]`
- **Perk Presets.** The Presets lab has a sixth level (350T coins) that unlocks two perk presets; the Vault adds three more (Harmony › Gameplay, "Perk Presets", 20 keys, one level). A perk preset holds First Perk Choice, Auto Pick Ranking and Ban Perks; Auto Pick, Standard Perk Bonus, Improve Trade-off, Perk Option Quantity and Waves Required apply the same in every preset. Perk presets are locked while a battle is active. `[mechanic]`; the lab level takes 18 days before lab speed (game files).
- **First Perk Choice has three levels** (was one): a guaranteed perk for each of the first three perk choices of a run, and a perk that can be taken more than once may fill several of them. **Ban Perks has nine levels** (was eight). Before lab speed and discount, First Perk Choice 2 costs 1T coins and 20 days, 3 costs 1q and 80 days, and Ban Perks 9 costs 10q and 667 days. `[mechanic]` (game files).
- **Heat** is calculated after Intro Sprint or Wave Skip is applied, so each Heat step arrives one wave earlier during Intro Sprint; the notes say total difficulty does not rise and it applies to everyone, tournaments included. `[mechanic, as announced]`
- **Fleets**: a fleet enemy's mass stops growing at 10x its starting mass. **Overcharge**: Enemy Attack Speed slow affects it only from spawn until its first shot; after that it clears every attack-speed reduction and is immune to slows. `[mechanic, as announced]`
- **Ray's attack is twice Basic's** on build 1320 (TowerCollect, the Wave Info panel on Tiers 7 and 13: 3.65B beside 1.82B at Tier 7 wave 1,505; on build 1301 the two were equal). The notes list it as a display fix ("The Ray Elite enemy now shows correct values in the Wave Info tab"), so the panel may have been wrong before, not the enemy weaker. `[mechanic]` for what the panel shows.
- Smaller: the "Buy 1 workshop upgrade" daily mission counts UW upgrades; Settings → Stats has a stone and gem spending log (from v30 on, last 90 days); relics unlocked during a battle apply at once; Chain Lightning+'s Smite has its own row in the in-run stats; in-battle Workshop stats now reflect every Battle Condition; auto restart works while the device sleeps; Protector Damage Reduction research and the Brain Net relic were fixed to apply their stated values; modules can no longer be pulled past the 350 limit; locked substats can no longer be rerolled. `[mechanic, as announced]`
- A build-1320 export has 460 fields at data version 37 (four new: the three first-perk slots, the perk presets, the perk preset in use, Smite damage this round); the UW lists are ten long. Every save reader returns as before, and `readPerkPresetsFromSaveRoot` is new (SDK 4.3.0).

### v30.0.1 (build 1326, note dated 2026-12-14) and v30.0.2 (build 1330, note dated 2026-12-17)
`[mechanic]`, from the patch notes. Neither changes a price or a cap.
- **Chain Lightning and the Super Tower mastery**: the mastery applies twice to Chain Lightning during Super Tower. 30.0.1 removed the second application as a bug; 30.0.2 put it back and says any future change comes with balance changes. It is intended for now.
- **Chrono Field Damage Reduction applies before Defense Absolute**, not after: 30.0.1 corrected the in-game description. The wiki still says after.
- **Playing a tournament beside a paused run desynced the Summon chip** on 30.0.1; 30.0.2 fixes it.
- 30.0.1: game speed is kept apart for the tier run and the tournament; substats on slot levels not reached yet no longer block a roll of that effect.
- 30.0.2: Legendary and Epic relics missing from the relic inventory show again.
- A build-1326 or 1330 export has the same 460 fields as build 1320; the relic list grew from 350 to 364 slots and the guardian skins from 25 to 27.

**Still not read** (do not quote a number for these; tell the player to read it in game): whether UW+ now needs all ten weapons or still nine.

### Corrections from the v30.0.2 game files (SDK 4.6.0, 2026-12-18)
Not game changes: what earlier SDK data, community charts or the wiki had wrong. `[mechanic, game files]`
- **Tournament heat**: each condition has its own levels by league and rises with the wave. Older SDKs put them all on one wrong curve (`meta-tournaments.md` § 7).
- **A bracket of 1 to 8 players pays less** from Platinum up (`meta-tournaments.md` § 3).
- **Tournament enemies**: each league has its own enemy mix and its own elite thresholds; the Wave Info panel shows the tier's elite chance in a tournament, which is not what spawns.
- **Knockback Force never dips**: it rises to 6.13 at level 40.
- **Module substats**: ten or so values were a community chart's (`meta-modules-cards.md` § 4).
- **Tiers 22–24** are 100 to a million times harder than older SDKs say: about x120,000 a tier from Tier 21, not x1,200.
- **Bot Range relics** reach every bot, the Bot Bot included.

### Corrections from the v30.0.2 game files (SDK 5.0.0–6.5.0, 2026-12-19 to 12-21)
Not game changes either. `[mechanic, game files]`; details where each topic lives.
- **Thorns** at 25% kill in 4 hits and at 50% in 2: the guides' 26 and 51 ask a point too many (`meta-farming-builds.md` § 3).
- **Kill coins** halve for an enemy alive three or more waves, and are zero in Intro Sprint (`meta-economy.md` § 1, `meta-farming-builds.md` § 3).
- **Rerolls** cost 10 shards with nothing locked, not 40 (`meta-modules-cards.md` § 4).
- **Perk choices** are 68 / 20 / 12, not 65 / 20 / 15; **Auto Pick** ranks only as many perks as its ranking lab has levels (`meta-economy.md` § 9).
- **Card pulls** once every Rare is maxed: the panel's Epic share is not what a pull gives (`meta-modules-cards.md` § 8).
- **Ultimate Crit's mastery** reaches Chain Lightning only; **Swamp Rend** never reaches Rays (`meta-ultimate-weapons.md` § 10).
- **Death Wave health** per kill is 0.05% ÷ the share of waves played, on any tier (`meta-ultimate-weapons.md` § 5).
- **Enemy level skips** past 100 follow a smooth curve towards 400 (`meta-workshop-labs.md` § 2).
- **Enemy Balance** alone is about x1.73 enemies spawned; the fitted 1.612 had Wave Accelerator on too.
- From play, not the files: **a Workshop preset switch asked for coins** on 2026-12-17 (`footguns.md` § 3).

### Corrections from reading the live game (SDK 1.3.0–4.3.0, 2026-11-24 to 2026-12-08)
These are not game changes. They are things earlier SDK data, the wiki or guides had wrong, now checked on screen. `[mechanic]`
- The Battle tab's **Total Coin Bonus** includes the selected tier's coin bonus and every row multiplies. Read it with `coin_bonus`.
- Songs and profile banners pay a coin bonus (+0.6% each), like themes.
- Workshop "Unlock…" buttons are never discounted by the workshop discount labs.
- The Labs Speed lab speeds up its own research.
- The gem price on a lab's Rush button is the list price divided by (1 + 0.015 × fully researched labs).
- Milestone lab unlocks: the wiki listed six labs at milestones the game does not gate them at, and used placeholder names. The gates quoted in these files were re-checked against the corrected table on 2026-11-24 and all match.
- The relics an event shop sells are not the relics the event awards. An event gives four relics of its own at 350 / 700 medals earned (550 / 1,100 with the event pass); its shop sells older relics from a past event for 200 (Rare) or 500 (Epic) medals. An event that returns brings new relics. Read both lists from `readEventShopFromSaveRoot` (`earnTrack`, `relics`).
- A card that is maxed leaves the draw pool; six cards cannot be drawn until their milestone is claimed.
- The Workshop buy multiplier (x5, x10, x100) prices each level on its own, with the tab's discount applied and rounded, then adds them. Discounting the total once is a coin or more out. `workshop.upgradePrice` does it the game's way (SDK 2.0.0).
- The Workshop row shows the current value at every multiplier, never the value after buying.
- Enemy Attack and Enemy Health Level Skip give 0.05% a level in the Workshop, not 0.5% (the SDK read its own table ten times too high before 2.0.0).
- The Free Upgrades card adds its points to the Workshop's free-upgrade chances before relics multiply them.
- Displayed Health Regen is table × lab × (1 + relics) × (1 + Armor Health Regen substat); displayed Defense Absolute is table × lab × (1 + relics).
- The pre-v29 Vault trees still have calculators and charts in the SDK, labelled pre-v29 since 2.1.0. The current Vault is priced by `vault.v29.*`.
- From one account's run records and twenty stored exports (SDK 3.0.0). These hold for that account; the SDK states them as rules where the game's own figures agree:
  - A run record's date is the run's end, not its start.
  - One run's coins differ from the next by two or three times with nothing bought (the perks taken), so a pair of runs cannot show whether a pack or a bonus arrived in full.
  - A kill pays its enemy's base coins at any wave; the SDK's coin simulation multiplied them by the wave before 3.0.0 and was about 70 times the records at wave 2,000.
  - A skipped wave spawns nothing, the first of a chain included.
  - Labs are limited by slot time, not coins. `plan_spending` ranks them on their own queue.
- The wave survival model behind `survival_rank` is fitted to an account's runs, not derived from game data. Quote it as a model.
- **In-run cash is priced from row 0 every run** (SDK 3.7.1, read on the in-run panel 2026-12-02). The cash row is the levels the stat has gained this run, free or bought, not its Workshop level: Damage at Workshop 805 sold 12 levels for $375 at wave 1, and 743 levels for $129.70M at wave 691 after 109 free levels. SDK 3.1.0–3.7.0 described `workshop.cashCostBetween`'s `fromLevel` as the level in the run, and this skill's 3.1.0 update repeated that; prices built that way were too high by orders of magnitude.
- The Perks panel (SDK 3.9.0, 2026-12-04, build 1301): the Standard Perks Bonus multiplies each perk's whole stacked value and the panel rounds to two decimals; PWR is -20% a pick (three showed -65.40% at a 9% bonus); the first perk comes at 200 waves less the Waves Required lab, the 250 base after the 20th perk; a PWR pick brings due every threshold already passed (12 perks on one wave). Once taken, perk 11 is listed as "<weapon> unlocked".
- The Wave Info panel's enemy mix (SDK 3.1.2, read on tiers 1–12, 2026-11-27 to 11-29): Fast, Tank and Ranged shares step with the wave (Basic 95 / Fast 5 at wave 1, 45 / 18 / 18 / 15 / 4 at wave 2,500), not with the tier; the Protector share also rises with the tier from Tier 12 (game files, SDK 4.6.0). SDK 3.8.2 also has each elite row of that panel show a third of the elite chance.
- **The Death Wave health bonus grows through a battle** (SDK 4.0.0, 2026-12-05, build 1301). It starts at x1 and rises with each enemy killed while Death Wave's effect is active, up to the Death Wave Health lab's x(5 + 0.25 × level), which is a cap, not the value. At lab 18 (cap x9.5) the Health pop-up showed x1.16 to x2.12 through two Gold tournaments and x1.98 at wave 61, x5.23 at wave 1,142 and x9.42 at wave 2,103 on Tier 7. The share per kill is 0.5% in Gold tournaments and about 0.0626% on Tier 7: the lab text's 0.05% ÷ the share of waves played (SDK 5.0.0). The Effective Paths sheet, and the SDK's eHP before 4.0.0, took the cap from wave 1.
- **Enemy Balance brings about 1.6 times the ordinary enemies** (SDK 4.0.0): a fitted 1.612 at card level 7 from three Tier 7 battles, one Tier 10 battle and a Tier 1 pair (1.60–1.66). The card's x1.3–x1.9 is cash per kill; the SDK multiplied enemies by it before 4.0.0, 15–25% too many. The card alone is about x1.73 spawned by the game files; those battles also had Wave Accelerator (SDK 5.0.0).
- **Enemies per wave follow the Wave Info panel's spawn rate** (SDK 3.11.0): 2.65 ordinary enemies a point of spawn rate (2.37 in a Gold tournament), fitted to the STATS tab's per-type kill counts. The panel's speed, chances, spawn rate and mass now match on Tiers 13 and 14 and in Gold tournaments too (3.10.0–3.11.0).
- **x5 game speed runs about x3.9** (SDK 4.0.0 knowledge base): 3.895 game seconds a real second by the export's own clocks through one Tier 5 battle, x3.99 by wave length on screen. Seventeen TowerCollect runs (2026-12-07) gave 3.92–3.97 on Tier 7 and 3.49–3.58 in Gold tournaments, so tournaments do run slower.
- Perk Wave Requirement multiplies the wave gap; it does not subtract a step. One Tier 5 battle's perk spacing (150, then 83 after the 20th perk and 101 after the 30th) fits (base − 8) × (1 − picks × 20% × 1.09) and no fixed step, and the wiki's Waves Required section now agrees (SDK 4.0.0 retired the contradiction).
- **What an in-run upgrade card shows** (SDK 4.1.0, fitted to TowerCollect reads on build 1301, Tiers 7 and 14): the Workshop screen's number at the in-run level, times the Damage card for Damage and the Cash card for Cash Bonus, with the Armor module's Death Defy and Orb Speed substats added, before any perk. `workshop.inRunCardValue` returns it, for all 48 upgrades from SDK 5.0.0.
- **A Workshop survey on build 1320** (TowerCollect, 2026-12-07; 44 upgrades and 6 weapons): every Workshop max level, x1 price and Max card, every UW stat's stone price and the next-UW price matched the SDK.
- **One large in-run purchase starves the rest** (TowerCollect, one Tier 7 farm, 2026-12-07): a buy list is a queue, and a $27M target (Enemy Health Level Skip to 100) took every dollar from wave 21 to wave 255, leaving Health and Damage to free upgrades until wave 500. Small rungs, taken in turn across stats, buy every stat's cheap rows first. One account's run. `[consensus, one account]`
- Still unexplained by the SDK (do not compute these, read them in game): Chain Lightning Quantity and Spotlight Bonus. (The Workshop's Knockback Force, Rend Armor and Wall rows have a formula from SDK 5.0.0.)

## 3. Things older guides get wrong after v29 and v30

| Old advice | True at the pin |
|---|---|
| "Keep levels on your best module / transfer levels when swapping" | Levels are on the slot. Swap modules freely; only substats and rarity belong to the module. `[mechanic]` |
| "Legend is the top league" | Mythic sits above it (T23+ scaling, 6 random conditions, boss every 4 waves). `[mechanic]` |
| "Workshop/Bot presets come from the Vault" | They come from the Presets lab (coins); the Vault only adds three more of each. `[mechanic]` |
| "Vault trees unlock bottom-up; Power nodes cost 1×/2×/4×" | No tree order. Category unlock, then per-level key costs. Old key totals do not buy the same things. `[mechanic]` |
| "Gold–Legend tournaments have ELS reduction 10/20/30/50%" (the wiki still says so) | Removed from tournaments in v27.3. Replaced by Skip Decay and Skip Reduction – Multiply. `[mechanic]` |
| "Drop a league on purpose for better rewards" | v29 reward tables were rebuilt so better placement never pays less across the week. `[mechanic]` |
| "Intro Sprint card/mastery is needed for fast tournaments" | Wave Speed Up is built in (Gold and up). `[mechanic]` |
| "Stack Demon Mode / Second Wind to ride out the end of a tournament" | Both now expire after a wave or time limit in tournaments. `[mechanic]` |
| "Golden Bot+ pays cells on every elite" | Only elites killed inside Golden Bot range since 29.1.1. `[mechanic]` |
| "Ad gems are unlimited if you run 24/7" | 60 claims a day. `[mechanic]` |
| "Guardian keeps working if you leave the guild" | Chips are inactive outside a guild since 29.1. `[mechanic]` |
| "31 cards / 31 masteries" | 32 with Cells. `[mechanic]` |
| "Assist multiplier efficiency caps at 100%" | 130% including labs since v28.3. `[mechanic]` |
| "Death Wave Health lab gives x(5 + 0.25 × level) health" (the Effective Paths sheet) | That is the bonus's cap. It starts each battle at x1 and grows with kills made while Death Wave's effect is active (SDK 4.0.0, read on screen). `[mechanic]` |
| "Nine Ultimate Weapons; 9,705 stones for all of them; 14,650 for every UW+" | Ten since v30 with The Dome: 13,355 to unlock all ten, 19,450 for ten UW+ unlocks. `[mechanic]` |
| "End your farm run before the tournament" | Since v30 one Tier or Dissonant run can be paused to play a tournament. `[mechanic, as announced]` |
| "One First Perk Choice; eight perk bans" | Three first-perk slots and nine bans at the labs' new top levels (v30). `[mechanic]` |
| "Golden Tower might never be offered" | v30 guarantees it in the choices until it has been offered once. `[mechanic, as announced]` |
| "Enemy Balance doubles 80% of spawns" / "x1.9 enemies" | About x1.73 enemies spawned by the card alone, x1.6 destroyed with Wave Accelerator on; the x1.9 is cash per kill (SDK 5.0.0). `[mechanic]` |
| "Thorns breakpoints 26% and 51%" | 25% and 50% (SDK 5.0.0). `[mechanic]` |
| "The Ultimate Crit mastery helps every UW" (the card's text, the Effective Paths sheet) | Chain Lightning only (SDK 6.0.0). `[mechanic]` |
| "Switching presets is free" | Read the price the game asks: one switch wanted coins (2026-12-17). |

## 4. Known upcoming changes (not live at the pin)

### After the 2026 Black Friday sale (ended Dec 1 15:00 UTC)
- The sale's web-store bundles came with an exclusive **Turkey relic**. The developer's blog post of 2026-11-23 says it joins the Rotating Relics shelf, for gems, in about six months. Mention it only if the player asks about that relic, and never suggest a purchase.

### Announced, not yet released
From the v30 preview (2026-12-04) and Tower Tea, 2026-11-09 and 2026-11-23 (developer plans, may slip):
- **Labs for The Dome** "in a future content update". Until then nothing but stones, Core substats and its perk raises it.
- **Type-exclusive module banners planned for January 2027**; more banner types later in 2027.
- Scatter's Ultimate spawning behaviour is a known issue to be fixed.

In the v30.0.2 game files but not out (they may change before release; never plan a purchase around them): the Repair guardian chip; the Cannon module Acceleration Augment; fourteen relics dated 2027-01-04 to 2027-02-16, among them one Lab Speed +4% (Warp Bubble, an event relic dated 2027-02-16).

What v30 means for advice `[consensus, the coach's own reasoning]`:
- The Dome cannot be ranked yet. Nobody has published tested advice, and no eHP or survival model includes it; only its price is known (3,650 stones as a tenth weapon, 18,950 more to max its three stats). When a player asks whether to pick it, say what it does, that the pick is permanent, and that its value depends on going long stretches without being hit, which a farm run that is losing does not do. Do not place it in an unlock order as if that were known.
- The tenth rung raises the cost of owning every weapon by 3,650 stones. Whether UW+ now waits for all ten is not read: before a player spends toward "all nine, then UW+", have them check the UW+ button in game.
- A player about to commit a large stone balance should still not hoard for The Dome on its account alone: stones spent on GT/BH/DW sync pay back every day.

If the export shows a build after 1330, assume the UW+ gate, The Dome's numbers and anything the newer notes name may be out of date.

## 5. Freshness protocol

Run this at the start of every coaching session.

1. Read the game build from the export (`readExportInfoFromSaveRoot` → `versionNumber`; the snapshot's `meta.gameVersion` names it when the SDK knows the build). Compare with the pin, **v30.0.2** (build 1330; 1326 is v30.0.1, 1320 is v30.0.0, 1301 is v29.2.3, 1296 is v29.2.2, 1294 is v29.2.1, 1286 is v29.2.0). A build-1330 export that reads `checked: false` with "newer than 1320" means the SDK is older than 4.5.0 or was not rebuilt, and a build-1320 one with "newer than 1301" older than 4.3.0 — see `older-servers.md`, not this protocol.
2. **Same version** → use the references as written.
3. **Export is older** → the player has not updated. Tournaments are version-locked, so tell them to update before the next one. Advice here may describe features they do not have yet: on a v29 export leave out The Dome, Perk Presets, the extra first-perk and ban slots and playing a tournament beside a paused run, and quote the nine-weapon ladder (the SDK from 4.3.0 prices a tenth rung for every export; see `data-access.md` § 7).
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

## 6. How to phrase advice when knowledge may be stale

- State the pin once, plainly: "My strategy notes are pinned to v30.0.2; your save is v30.1. I checked the patch notes for the versions in between."
- Separate rule from opinion in the sentence itself: "The game refunds nothing if you reroll (rule). Most strong players wait for Mythic rarity before rerolling seriously (community view, written for v28)."
- When a system changed after the pin and no guide covers it yet, say so and fall back to mechanics: "No one has published tested advice on this module yet. Here is what it does and how that interacts with your build."
- Never quote a cost from memory for a newer version. Compute it (`calc_run`) or look it up (`oracle_get`), or tell the player where to read it in game.
- For irreversible actions (see `footguns.md`), a stale reference is a reason to slow down: recommend the player confirm the in-game description before spending.
