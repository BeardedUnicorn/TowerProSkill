# Tournaments: leagues, rewards, builds and v29 changes

Game version: the pin in `version.md`. Last checked 2026-12-27 (rank cutoffs and heat, from one account's coaching log; the developers' post of Dec 7; 2026-12-21: the tournament planner and wave timing, SDK 6.5.0; prizes, heat, conditions and tournament waves from the v30.0.2 game files in SDK 4.6.0; other v30 items from the patch-note preview; strategy as last checked on v29.2.3)

Main sources
- SDK: `compartments/meta-game.ts`, `survival.ts`; `src/data/tournaments/data.ts` (leagues, rewards, heat profiles); `facts/v30.0.2/` (`tournament-prizes.json`, `battle-conditions.json`, `tournament-waves.json`, `elite-spawns.json`).
- Patch notes: v27.3 (Skip Decay, Skip Reduction – Multiply), v28.0 (Overheat), v29.0, v29.0.2, v29.1, v29.2.
- Fandom wiki "Tournaments" (rewards match the SDK; its battle-condition text is pre-v27.3).
- Community guides: Evan, "Small guide for new Legend tournament players (v28)"; DrAudacious, "Glass Cannon without Chrono Field" (Jan 2026). Both predate v29's tournament changes. Both re-read first-hand on 2026-12-11 from Discord #player-driven-guides (`meta-farming-builds.md` lists the channel's guides); the "Champion guide" there is a video and was not used.

Tags: `[mechanic]` game rule · `[consensus]` community view · `[unverified]` unconfirmed or disputed.
Stages: New · Early · Mid · Late · Endgame.

## Contents
1. Decision rules at a glance
2. How tournaments work
3. Leagues, difficulty and rewards
4. Stones: why tournaments drive progression
5. Tournament vs farming priority by stage
6. Building for tournaments
7. Battle conditions and how to adapt
8. v29.x tournament changes
9. Common mistakes by league
10. Tools

---

## 1. Decision rules at a glance

- **Play every tournament, at every stage.** Two a week, one free ticket each. Power stones come almost entirely from here; keys come only from here. `[mechanic]`
- Placement is **highest wave reached** in the run. Coins, damage and time do not count. Build for wave, not income. `[mechanic]`
- Use a separate preset. A farm build leaves waves on the table; since v29 the Presets lab and Global Presets switch it without a respec. The switch moves the difference in coins spent on the two presets, and the game refuses it when the coins fall short, so have them in hand before tournament day; by hand it is made only with no run in progress (`meta-workshop-labs.md` § 6). `[mechanic + consensus]`
- Aim to stay out of the bottom six from Platinum up (ranks 25–30 demote and pay far less). Promotion is worth taking whenever you can hold mid-table above. `[mechanic-derived]`
- Read the Heat panel before starting. Adjust cards, target priority and survival cards to that day's conditions. `[consensus]` The conditions are the ones the panel names once the tournament is open: a pair guessed beforehand was wrong on one account (Protector's and Ranged Ultimate, not Basic's and Fast's). A TowerCollect recording has them (`heat`, and a note in `--summary`).
- **A rank is a wave on the leaderboard, and the export does not have it.** Before pricing levels for a better rank, ask the player for the waves at the cutoffs that matter (the last rank that keeps the league, the one that promotes). On one account 110B of Workshop levels was priced for about +57 waves when the rank that kept Platinum stood 205 waves away: the right answer was to keep the coins. `[the coach's own lesson]`

## 2. How tournaments work

`[mechanic]`
- Unlock: Tier 1 Wave 60 milestone. Start Wednesday and Saturday 00:00 UTC. Brackets of 30 players.
- One free ticket per tournament; further tickets by watching an ad or with gems (10 for the first bought, +10 each after).
- Since v30 a tournament **can be entered while a run is in progress**: one Tier or Dissonant run is paused and resumes afterwards. With Global Presets unlocked the tournament uses the assigned Tournament preset, which has to be affordable like any Workshop switch (the game's error when it is not: "You need {0} more {1} to equip your {2} preset"); without them it uses the loadout the paused run has, and changing it means ending that run, because a paused run keeps the Workshop locked. The game asks first ("Would you like to start a tournament run? Progress will be saved for your current Tier run"), and for a run it cannot keep says so: "Your current run can't be resumed after the tournament, so it will end now" (game text, build 1330; which runs those are is not stated). So an account without Global Presets (T11 W60) still has to end its farm run to play a proper tournament build, and the lab is worth more than before. `[mechanic, as announced]` Before v30 a tournament could not be joined during a run. The paused run earns nothing while it waits `[the coach's reasoning]`: count the tournament's real time as farm time lost, not as free.
- Ties: everyone tied receives the reward of the lowest rank in the tied group.
- Top 4 promote. From Platinum up, ranks 25–30 demote. Copper and Silver cannot be re-entered once left; Gold can (Platinum's bottom six drop into it).
- Tournaments are version-locked after each update; an outdated client cannot enter.
- Whether a second ticket replaces your score only if it is higher is `[unverified]`; the usual understanding is that the best run counts.

## 3. Leagues, difficulty and rewards

The stones table below is complete: every rank band of every league, from the SDK's `TOURNAMENT_REWARD_ROWS` (re-checked 2026-11-25). Gems per band are in the same table (`find_rows {name: "TOURNAMENT_REWARD_ROWS", where: {league}}` or `calc_run data.getTournamentRewardsForLeague`).

`[mechanic]` Difficulty is "tier+": enemy stats (health, attack, mass, speed pressure) scale faster than the campaign tier of the same number.

| League | Tier+ base | Boss every | Random conditions | Always on |
|---|---|---|---|---|
| Copper | T1+ | 10 waves | 0 (no heat) | — |
| Silver | T3+ | 9 | 1 | — |
| Gold | T5+ | 8 | 2 | Skip Decay, Skip Multiply ×0.9, Wave Speed Up |
| Platinum | T8+ | 7 | 3 | + Death Defy Down **or** Energy Shields Down |
| Champion | T12+ | 6 | 4 | same; Skip Multiply ×0.6 |
| Legend | T17+ | 5 | 5 | same; ×0.45; fleet waves; keys |
| Mythic (v29) | T23+ | 4 | 6 | same; fleet waves; keys; Enemy vault tree |

Stones (and keys) by rank `[mechanic]`
| League | 1 | 2 | 3–4 | 5–6 | 7–8 | 9–10 | 11–12 | 13–15 | 16–22/24 | bottom |
|---|---|---|---|---|---|---|---|---|---|---|
| Copper | 20 | 18 | 16 | 12 | 10 | 9 | 8 | 7 | 6 | 5 |
| Silver | 40 | 35 | 30 | 20 | 19 | 18 | 17 | 16 | 14 | 12 |
| Gold | 80 | 70 | 60 | 40 | 30 | 28 | 26 | 24 | 22 | 20 |
| Platinum | 180 | 160 | 140 | 80 | 70 | 60 | 56 | 53 | 50 | 20 |
| Champion | 300 | 280 | 260 | 180 | 170 | 160 | 150 | 125 | 100 | 20 |
| Legend | 375 (25 keys) | 350 (20) | 325 (15) | 275 (10) | 260 (8) | 245 (6) | 230 (4) | 215 (2) | 200 (1) | 100 (0) |
| Mythic | 475 (50) | 450 (45) | 425 (40) | 400 (37) | 385 (34) | 370 (31) | 355 (28) | 340 (25) | 325 (20) | 225 (8) |

- "16–22/24" is ranks 16–22 up to Gold and 16–24 from Platinum; "bottom" is ranks 23–30 up to Gold and 25–30 from Platinum. Gems also rise with league (Copper 10–100, Mythic 335–900).
- **A small bracket pays less, from Platinum up** (v30.0.2 game files; SDK 4.6.0): with 1 to 8 players every prize is multiplied by 0.1 / 0.7 / 0.8 / 0.8 / 0.9 / 0.9 / 0.95 / 0.95 and rounded down. A bracket of 9 or more, and any bracket below Platinum, pays the table. Pass `options: {playerCount}` to `data.getTournamentRewardsForLeague` when a player reports a short bracket.
- `[consensus]` towerstats (Nov 2026): in Mythic the first goal is to stay in. Its bottom ranks still pay 225 stones and 8 keys, more than Legend's ranks 16–24.
- Reading the table: a safe mid-table finish one league up beats a podium below it (Platinum 16–24 pays 50, Gold 5–6 pays 40; Champion 16–24 pays 100, Platinum 5–6 pays 80; Legend 16–24 pays 200 plus a key, Champion 5–6 pays 180). The bottom six from Platinum to Champion pay 20, so yo-yoing between leagues roughly breaks even at best. v29 rebuilt the tables so deliberate demotion does not pay. `[mechanic-derived]`

## 4. Stones: why tournaments drive progression

`[mechanic]`
- UW unlocks cost 5 / 50 / 150 / 300 / 800 / 1,250 / 1,750 / 2,400 / 3,000 stones in the order bought (13,355 for all ten with v30's tenth rung at 3,650; 9,705 for the first nine). UW stat levels, cooldowns included, cost stones and are permanent.
- Later stone sinks: UW+ unlocks (500 rising to 4,800; 19,450 for ten, 14,650 for the first nine), card masteries (500–1,250 each; 28,500 total), assist modules (1,000 per slot to open; about 20,700 per slot type to finish), Bot+ (1,250 each), Synchronicity (1,500 per step).
- Other stone income is small: 45 a week from the daily-mission weekly track, event-shop packs for medals, milestones.
- So stone income ≈ league × rank × 2 per week. Moving from Gold mid-table (≈25) to Platinum mid-table (≈55) more than doubles it.

`[consensus]` Stones are the scarcest currency for most of the game. Every stone plan should say what it delays. Use `calc_run` `uw.stoneCost` for the real price of a UW target.

## 5. Tournament vs farming priority by stage

| Stage | Rule | Why |
|---|---|---|
| New | Enter with your normal build; no special investment. | Copper is decided by raw workshop levels. Coins spent on economy raise tournament waves too. |
| Early | Economy first. Make one cheap tournament card preset (swap economy cards for damage/survival). | Coin growth still lifts everything; stones needed are small (first UWs cost 5–300). |
| Mid | Start a real tournament preset: workshop preset if owned, modules, perks. Spend labs on tournament-relevant counters when stones become the bottleneck for syncing GT/BH/DW. | From the fifth UW each unlock costs 800+ stones and sync needs cooldown levels; league position now sets the pace. |
| Late | Split investment. Damage masteries, tournament modules and assist cores pay back in stones and, in Legend, keys. | The Legend guide warns serious Legend preparation can mean pausing economy growth for a while. Say this trade-off out loud. |
| Endgame | Tournament strength is the main goal; farming funds it. | Keys gate the Vault; Mythic roughly doubles keys. |

How to decide for one account `[consensus]`: list what is blocked. Blocked by coins (labs unaffordable, workshop not maxed) → farm. Blocked by stones (UW levels, masteries, assists waiting) → tournament. Compare the stones gained from the next rank band against the weeks of economy it costs.

## 6. Building for tournaments

**What changes from a farm build** `[consensus]`
- Cards: remove pure-economy cards (Coins, Critical Coin, Enemy Balance, Wave Accelerator, Cells). Keep Cash and Free Upgrades at the start; late in the run swap them for Land Mine Stun and Extra Orb. Add Damage, Attack Speed, Critical Chance, Range, Slow Aura, Plasma Cannon, Energy Net, Super Tower, Ultimate Crit, Berserker, Demon Mode, Energy Shield, Second Wind; Death Ray or Nuke fill spare slots. Health builds keep Health, Health Regen, Extra Defense early.
- Workshop: max everything reachable, including Range and Bounce Shot Range that farm builds hold down. Economy stats do nothing here except Cash (and cash only matters through in-run upgrades and Project Funding).
- Damage is not capped. Farm builds scale damage down to protect coin multipliers; tournaments want all of it.
- Modules (detail in `meta-modules-cards.md`): Amplifying Strike or Astral Deliverance · Anti-Cube Portal or Space Displacer · Project Funding · Dimension Core; assists Om Chip, Restorative Bonus.
- UWs: damage and control matter (Chain Lightning, Spotlight, Chrono Field, Inner Land Mines, Black Hole size/uptime, Poison Swamp). Golden Tower only helps through cash. Since v29.1 full-uptime GT/CF/BH/PS fire at run start.
- Perks: Perk Wave Requirement first on long runs; a flat Damage first perk on very short ones. Ban the 50/50-style and knockback trade-offs; avoid trade-offs that cut survival. `[consensus, GC guide]`
- Target priority in upper leagues: Ranged > Fast > Closest (Tank's Ultimate is common). `[consensus, GC guide]`
- Game speed: lower it late in the run and never open menus unpaused; fast enemies reach the tower during lag. `[consensus]` The Legend guide starts at x5, drops speed once fast enemies begin landing hits (not during the early cash-buying waves) and ends near x2; the GC guide caps tournaments at x2.5 to avoid lag spikes that cost shield charges. `[consensus, v28 / Jan 2026]`
- Target priority differs by guide: the Legend guide (v28) found Closest chipped least; the GC guide (Jan 2026) uses Ranged > Fast > Closest because Tank's Ultimate is frequent. Use the GC order where Tank's Ultimate is in the Heat panel. `[consensus]`
- Armor by condition (Legend guide): Anti-Cube Portal against non-fast boss conditions, or Enemy Speed with enough attack speed; Space Displacer against Knockback Resistance or Fast's Ultimate, expecting fewer waves. `[consensus, v28]`
- Cash: the GC guide buys EHLS with cash and keeps it above 50% until cash is needed for Project Funding's damage. Under the Skip Reduction conditions above, check what the ELS chance really is first. `[consensus]`
- Wave Skip card trick (Legend guide, pre-v29): pause, swap Wave Skip out after a boss wave to rebuild Wall, shields and ILM, and back in on waves ending 4 or 9 to try to skip the next boss. It predates v29's Wave Speed Up; whether it still pays is untested. `[older]`

**Death saves** `[mechanic]`
- Order consumed: Death Defy → Energy Shield → Second Wind → Demon Mode (needs Smart Demon Mode Automation from the Vault) → Nuke (needs Smart Nuke Automation). The Vault's Life Saving Ordering (50 keys) lets you reorder.
- Death Defy rolls before a shield charge is spent. If health is so high that nothing one-shots you, or Death Defy chance is low, shields carry the run instead. `[mechanic + consensus]`
- From Platinum one of Death Defy Down / Energy Shields Down is always active; which one varies. Do not build a run on only one of them.

**By stage** `[consensus]`
- New–Early (Copper–Gold): health build with thorns and orbs; biggest gains are workshop levels, Defense %, health labs and the right cards.
- Mid (Gold–Platinum): hybrid, health to survive plus enough damage to kill bosses arriving every 7–8 waves. Enemy speed and mass scale, so Slow Aura, knockback and Chrono Field gain value.
- Late (Champion–Legend): damage builds take over; glass cannon with Space Displacer, Energy Shield and Second Wind, or hybrid until the pieces exist. Reference targets from the v28 Legend guide: CL 6–9 quantity and 20–35% chance, SL 3 quantity at 45–55° with ×15–25 bonus, ILM 6–9 quantity at 2:30 cooldown; do not overspend on CL damage; Chrono Field only after attack speed, damage masteries and ILM are in place. `[consensus, v28]`
- Endgame (Legend–Mythic): CF 90% slow, SL+ (stop at +3 to +5), assists, fleet handling. Two routes disagree on Chrono Field: the Legend guide treats 90% slow as required for Legend; the GC guide reached Legend top 1,000 with no stones in CF, using masteries and assists instead (`meta-farming-builds.md` § 4.10). Price both against the account's stones. Fleet waves do not time out since v29, so fleet kill speed is a hard gate.
- `[unverified, one Legend player: hiro29, 6 Sep 2026]` The post-v29 approach in Legend/Mythic: buy time with crowd control, lower enemy levels with Pulsar Harvester and Amplify Bot+, then finish with raw damage. No second source.

## 7. Battle conditions and how to adapt

`[mechanic]`
- Copper has none. Above it, **heat** ramps in 19 steps, at waves 0, 20, 40, 60, 80, 100, then every 50 to wave 500 and every 100 to wave 1000, and holds from there, so conditions bite hardest late. **Each condition has its own levels, by league** (v30.0.2 game files; SDK 4.6.0). The one curve from 95% to 5% that older SDKs and guides use for everything is the thorns figure for Champion and up only.

| Condition | What the level is | Level at wave 100 / 500 / 1000 |
|---|---|---|
| Thorns, Knockback and Plasma Cannon Resistance | % of it lost (70 = thorns deal 30%) | Silver 15 / 34 / 60 · Gold 25 / 44 / 70 · Platinum 35 / 54 / 80 · Champion up 35 / 65 / 95 |
| Orb Resistance | % | Silver and Gold 45 / 82 / 95 · Platinum 70 / 91 / 96 · Champion up 80 / 94 / 99 |
| Death Ray Resistance, Enemy Speed | % | to Platinum 35 / 75 / 99 · Champion up 45 / 85 / 99 |
| Armored Enemies | hits blocked | Silver 3 / 9 / 20 · Gold 6 / 18 / 50 · Platinum 6 / 30 / 60 · Champion up 15 / 65 / 100 |
| Ultimate Weapon Durations | seconds off CF, GT, PS and BH | 3 / 7 / 10 in every league |
| Death Defy Down | points | 6 / 20 / 30 in every league |

  A level is the number the game sets; a counter lab lowers what it does. Any other condition or wave: `calc_run mechanics.tournamentConditionLevelAt {args: {league, condition, wave}}` (SDK 4.6.0, uncurated; 0 means the league does not have it). On an older server read the Heat panel instead.
- **More Bosses** is fixed by league (table above), no ramp.
- **Skip Decay** (v27.3, Gold up, fixed by league): enemy level skip chances lose 1% every 80 / 60 / 40 / 20 waves in Gold / Platinum / Champion / Legend.
- **Skip Reduction – Multiply** (v27.3): ELS chances × 0.9 / 0.75 / 0.6 / 0.45 in Gold / Platinum / Champion / Legend, reduced by the Skip Reduction lab and the general Battle Condition Reduction lab. Mythic's level is 70 in the game files, where Legend's 55 is × 0.45, so × 0.30 by the same rule; its Skip Decay is level 85 to Legend's 80.
- **Skip Reduction – Subtract** (the old "ELS reduction 10/20/30/50%") is **not** in tournaments since v27.3. The wiki's Tournaments page and some guides still state it.
- Overheat conditions that can appear in tournaments (v28): More Fleets, More Elites, Damage Decay, Health Decay. Damage and Health Decay were removed from Legend and Mythic in 29.0.2, and the v30.0.2 game files list them in no league; the wiki table still shows them. More Fleets starts at wave 1000 in Legend and 500 in Mythic, More Elites at 2000 and 1000; no other league has either.
- Legend guide note: UW Durations is a possible condition; Chrono Field duration at the higher breakpoint is described as making it immune. `[consensus, numbers in the guide]`
- Condition pool (game names): Orb, Death Ray, Thorns, Knockback and Plasma Cannon Resistance; Enemy Speed; Enemy Attack Speed; Armored Enemies; More Enemies; One Enemy Type; Wave Jumps; Mass Enforcement; Ultimate Weapon Durations; the enemy Ultimates (Basic's, Fast's, Tank's, Ranged, Boss's, Protector's, Elite's, Ray's, Scatter's, Vampire's, and the fleet ones). From the v30.0.2 game files, the random pool is the same 18 from Silver to Champion: the five resistances, Enemy Speed, Enemy Attack Speed, Armored Enemies, More Enemies, Ultimate Weapon Durations, Energy Shields Down, Death Defy Down, and the Basic's, Fast's, Tank's, Ranged, Boss's and Protector's Ultimates. Legend and Mythic add Mass Enforcement. One Enemy Type, Wave Jumps and the elite and fleet Ultimates are in no tournament league. Which ones a given tournament rolled: check the Heat button.

**Adapting** `[consensus]`
| Condition | Adjustment |
|---|---|
| Thorns Resistance | Thorn-reliant boss kills fail; lean on damage cards and Plasma Cannon. |
| Orb Resistance | Blender/orb defence leaks; add knockback, Slow Aura, Land Mine Stun. |
| Knockback Resistance / Mass Enforcement | Knockback builds weaken; rely on slow, stuns and raw damage. |
| Plasma Cannon / Death Ray Resistance | Drop that card for another damage or survival card. |
| Enemy Speed / Enemy Attack Speed | Slow Aura, Chrono Field, more range; health builds need more regen/defense. |
| Armored Enemies | Hit count matters; attack speed, multishot, bounce. |
| Ultimate Weapon Durations | Perma targets (pBH, pCF) may break; check uptime before relying on them. |
| Death Defy Down | Lean on Energy Shield and Second Wind. |
| Energy Shields Down | Lean on Death Defy (module substat, labs) and Second Wind. |
| Basic's Ultimate | Amplifying Strike gains over Astral Deliverance (Legend guide). |
| Tank's Ultimate | Target Ranged > Fast > Closest; keep tanks out of mine range. |
| Skip Decay / Multiply | Do not spend tournament cash on ELS if your chance is mostly cancelled. |

Long-term counters: the per-condition reduction labs and Battle Condition Reduction. They cost lab time, so rank them against economy labs by stage (Late onward for most accounts). `[consensus]`

## 8. v29.x tournament changes

`[mechanic]` unless marked.
- **Mythic league** above Legend (T23+). Legend promotes top 4 into it; Mythic's bottom six return to Legend.
- **Rewards rebuilt** (section 3). Legend stones per rank went down; Legend ranks 16–24 now earn 1 key.
- **Wave Speed Up**: unlimited Intro Sprint Mastery in tournaments without the card. Notes after release describe it for Gold and up. Waves keep skipping until the tower takes its first destroying hit; since 29.1 it only ends once all shields are used (Smart Demon Mode, Smart Nuke, Energy Shield, Second Wind). Effect: runs are shorter and the early game is skipped, so **permanent** power (workshop, labs, modules) matters more than cash built in-run. `[mechanic + consensus]`
- **Fleet waves** (Legend up): fleets spawn at wave start; the wave lasts until all fleets die; other enemies keep spawning; ties break on fleet health remaining.
- **Death-save limits (29.1, tournaments only)**: Demon Mode, Second Wind and Viking Funeral end after a maximum number of waves or a time limit, whichever comes first. Exact limits were not published. `[numbers unverified]`
- **Viking Funeral** (Berserker mastery) triggers on every death save.
- **Energy Shield and Wall take at least two waves to recharge** in tournaments.
- **Decay conditions** removed from Legend and Mythic (29.0.2).
- **Presets**: Global Presets can bind a tournament loadout (cards, workshop, bots, modules, guardian, and since v30 perks). Workshop, bot, module, guardian, perk and Global presets are locked while a battle is active, so the loadout is settled before the first wave; only cards can still change (`meta-modules-cards.md` § 8).
- **v30** `[mechanic, as announced]`: entering a tournament beside a paused run (above); Heat's level is calculated after Intro Sprint or Wave Skip, so each Heat step comes one wave earlier during Intro Sprint (the notes say total difficulty is unchanged and it applies to everyone); a fleet enemy's mass stops growing at 10x its starting mass; Enemy Attack Speed slow holds an Overcharge only until its first shot, after which it clears all attack-speed reduction and is immune to slows, so slow-based fleet handling buys one delayed shot per Overcharge, not a stall; damage cap sliders are locked during Intro Sprint; The Dome, a defensive tenth UW whose block stacks reset on any hit (`meta-ultimate-weapons.md` § 2), untested in tournaments.
- `[mechanic, as announced: Tower Tea 2026-12-07]` Playing a tournament beside a paused run is open to every account, whatever its progress in Presets or Global Presets. What presets do not hold (the Vault's sliders) stays as the paused run left it; the developers say they are looking at that.
- **v30.0.1 and 30.0.2**: game speed is kept apart for the tier run and the tournament. Playing a tournament beside a paused run desynced the Summon chip on 30.0.1; 30.0.2 fixes it, so a player still on 30.0.1 should end the farm run first if it uses Summon.
- **Wave timing** `[mechanic, game files]`: a tournament wave spawns for 26 game seconds like any other, but the cooldown after it is 4.5 s against 9 s in a farm run, so waves come closer together.
- **Full-uptime UWs fire at run start** (29.1).
- **29.2**: Defense % perk no longer offered at 98%; Scatter splits are tankier; CL+ Smite capped at 100; a practice pseudo-tournament for new players.
- Ban waves and anti-cheat work in 29.1 changed some leaderboards.

What this means for old advice `[consensus]`
- Chaining Demon Mode and Second Wind to coast for hundreds of waves no longer works in tournaments. Count each save as a short window.
- The Intro Sprint card and mastery are not tournament purchases any more.
- Tanking through fleet waves on a timer is over; without the damage to kill fleets the run stops there.
- Sandbagging for rewards is dead.

## 9. Common mistakes by league

`[consensus]`
- **Copper–Silver (New)**: skipping tournaments; entering mid-farm-run and losing the entry window; running Coins/Enemy Balance/Wave Accelerator; buying extra tickets with gems needed for lab slots.
- **Gold (Early)**: no tournament preset; ignoring the Heat panel; holding back to avoid promotion (Platinum ranks 16–24 pay 50 stones, more than Gold ranks 5–6 at 40); spending in-run cash on ELS that Skip Multiply cancels.
- **Platinum (Mid)**: relying on a single death save while the matching "Down" condition is active; health-only builds that cannot kill bosses every 7 waves; UW cooldown levels bought for tournaments that break the farm sync (see `footguns.md`).
- **Champion (Late)**: staying on eHP too long; over-investing stones in CL damage instead of quantity/chance and Spotlight; no Battle Condition labs; finishing 25–30 repeatedly (20 stones) instead of fixing the build.
- **Legend (Late–Endgame)**: buying Chrono Field levels before damage masteries, attack speed and ILM are ready; SL+ beyond +5; expecting Vault progress from ranks 16–24 (two keys a week); fleet waves ending runs.
- **Mythic (Endgame)**: applying Legend key maths (Mythic pays 8–50 keys); ignoring the Enemy vault tree; assuming death saves last as long as before 29.1.
- **Any league**: comparing wave counts across leagues or patches; copying a top player's build without their labs; changing UW cooldowns for one tournament.

## 10. Tools

- **What a wave takes**: `tournament_wave_plan {wave, league, snapshotsDir, recordingsPath, conditions, coinsPerDay}` (SDK 6.1.0) gives the workshop and lab levels that bring the account's own median run to a wave, with coins and days (`sdk-tools.md` § 2 says how to read it). Use it for "how do I get past wave X", "what would top 4 take" once the player gives the wave their bracket's top 4 reached (it does not know ranks), and to compare tournament spending with farming. It buys workshop and labs only: weigh stones, cards and modules from § 6 beside it, and say its held-out error.
- League, rank history and tickets for the account: the save readers (`run_extractor` / `read_save_field`, see `save-readers.md`).
- Reward rows: `TOURNAMENT_REWARD_ROWS` via `find_rows`, or `calc_run data.getTournamentRewardsForLeague {args: {league}}`. Heat profiles and battle-condition definitions: `oracle_map {family: "meta-game"}` (tournaments and events), `oracle_get` on a `tournament…` entity id, and the tables `TOURNAMENT_HEAT_PROFILES`, `TOURNAMENT_BATTLE_CONDITION_DEFINITIONS`.
- Enemy scaling at a wave: `calc_run` `enemy.healthWave100Multiplier`, `enemy.damageWave100Multiplier` (with the tournament flag), `enemy.bossWaveInterval`. Elite spawn chance and the diminishing curve on enemy level reductions: `mechanics.eliteSpawnSinglePercentAtRow`, `mechanics.eliteSpawnDoublePercentAtRow`, `mechanics.diminishedLevelReductions` (SDK 1.7.0+; read `calc_describe` for the inputs first). In a tournament elites spawn by the **league's** own thresholds (first elites at wave 215 in Gold, 103 in Legend and Mythic), while the Wave Info panel still shows the tier's chance: read `ELITE_SPAWN_SETUPS_BY_LEAGUE` (SDK 4.6.0), not the panel. The enemy mix by league: `mechanics.waveInfoSpawnChances {tier, wave, options: {tournament: true, league}}`.
- Stone prices for targets: `calc_run uw.stoneCostBetween` or `form_calc uw.stones` (current → target level), `uw.stoneCost` (one level), `uw.statValue`, `uw.maxLevel`. Placings over time: `save_series {series: "save:tournament:rank"}`.
- Patch changes since the pin: `patch_notes` (see `version.md`).
