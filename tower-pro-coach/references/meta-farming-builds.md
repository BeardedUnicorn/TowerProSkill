# Meta: Farming builds (the community's named builds, their gates and their setups)

Game version: the pin in `version.md`. Written 2026-12-11 (skill 1.10.0) from the community guides below, each checked against the SDK where it states a game rule; updated 2026-12-21 (thorns, half coins and the masteries' reach from the v30.0.2 game files in SDK 6.5.0; the guides not re-read).

Main sources
- Discord, The Tower server, forum **#player-driven-guides**, read 2026-12-11 in a browser. The build guides chosen there, with the version each was written for:

| Guide (thread title) | Author | Posted | Written for | Format |
|---|---|---|---|---|
| Minion's Early Game Guide | minion | 2026-07-07 | v28.3, updated v29.1 | Google Doc |
| Guide to gOAt: OA Orb Devo (eHP Focus) | iKamiKaze | 2026-08-31 | v29.0.1 | published Doc |
| Guide to Mines of More OA / Windmill – Hybrid Blender with OA | iKamiKaze, Reish Galuta | 2026-12-04 | v30 era (posted after v30) | thread posts |
| Krash – Hoarding Guide (Devo but it's Dead) | Doc header "Cypher" (author not stated) | 2026-11-24 | v30 in its title; parts still say v29 | Google Doc |
| Orbdevo | not named in the Doc | 2024-10-07 | not stated (pre-v28) | Google Doc |
| High Range (90m–100m) Blender Build | thread starter | 2025-06-18 | not stated (v27 era) | thread post |
| SlowJ Devo | rymar68 | 2026-10-21 | not stated (v29 era) | video plus posts; one Platinum player |
| General Orbless Guide ("Orbless Guide") | not named | 2025-03-02 | not stated (v26–27 era) | published Doc |
| Glass Cannon – Reverse Orb Devo | Kitchen Salt | 2026-03-21 | v27, v28 section added | Google Doc |
| Guide to Glass Cannon without Chrono Field (T14+) | Dr. Audacious | 2025-12-03, edited Jan 2026 | not stated; mastery/assist era | Google Doc |
| Legend tournament: guide for Legend League beginners | Evan the Rat | 2025-06-22 | v28 | Google Doc (tournament content is in `meta-tournaments.md`) |
| Champion guide | Noobodytest | 2025-08-23 | — | YouTube video only; **not read**, nothing here comes from it |

- SDK oracle and calculators (SDK 4.3.0, and 4.4.0 for the calculators and checks it added from this file's gap list) for every `[mechanic]` below.

Tag legend: `[mechanic]` = game rule checked against the SDK. `[consensus]` = community strategy, here always naming its guide. `[unverified]` = a guide states it as fact and the SDK does not confirm it. `[older]` = written before v28 (no Dissonance, Overheat or v29 presets). Stage keys S0–S5 are in `account-assessment.md`.

How to use this file. A build is a recommendation only once its **gate** is met. Read the gate from the export (UWs owned and their cooldowns, module rarities, masteries, labs, card slots, vault upgrades) and price what is missing with the SDK (`uw.stoneCostBetween`, `lab.coinCostBetween`, `plan_spending`). Builds are community opinion. They come from single authors, are tested on their own accounts, and often disagree with each other. Every time a build is named in advice, say whose guide it comes from (by name, for example "the Krash guide") and what version or date it was written for, as the table above gives it. Never present a build as the way the game works.

**Pricing a build switch.** A switch is several purchases, and each one the answer tells the player to make carries its own cost, or "free":
- Stone levels (sync, BH size, Spotlight angle): `uw.stoneCostBetween`, from the current level to the target.
- Labs: coins **and** days in the slot, `lab.coinCostBetween` and `lab.durationDaysBetween` (or `form_calc lab.research`), for the whole run of levels the step asks for, not only the first level. "Fill the idle slots" is not a step until it names the labs and their price.
- The build's workshop set-up (raise Thorns to 49%, add orbs, Shockwave Size, Health and Regen): `workshop.accountCoinCostBetween {stat, fromLevel, toLevel}` with `savePath`, per stat raised, summed. Taking stats the build holds at 0 off the current set-up needs a respec: 150 gems each time, by the lab's own text (`meta-economy.md` § 7). In a second Workshop preset instead, every level and unlock the build uses is bought from 0 there, paid from the coins that leaving the current preset gives back, so price the whole set-up against that refund; switching back takes it again, and either switch waits for the run in progress to end (`meta-workshop-labs.md` § 6).
- Presets lab level 2 when the build needs a second workshop preset (35M coins plus its research time).
- The trial itself: a few runs below the blender's income. Say so as a cost in runs, measured against the median from `plan_spending.forecast`.
Do not hand the player a follow-the-guide list ("then set Thorns 49%, orbs, Shockwave 0.8") without these prices.

**Before you write**, run the set-up's prices, even when the switch is weeks away or you say "not yet". A second preset's price does not depend on anything unknown: its levels start at 0, so call `workshop.accountCoinCostBetween` with `fromLevel: 0` (not the level the current preset has) for each stat the build raises and give the sum. "I haven't priced the set-up yet" or "I can do that next" is a missing price, not a caveat. Then read the answer back: every lab, stat or weapon it tells the player to buy, fillers for an idle slot and "keep levelling it" included, has a target level and a figure beside it. "Almost nothing" is not a figure.

## Contents
1. The two ideas every farm build is made of
2. The build map (which build, at what gate, what comes next)
3. Shared mechanics the builds rely on
4. Build cards
   4.1 Early game: Turtle → Blender (Minion)
   4.2 Krash, formerly Devo, and its variants
   4.3 Orbdevo `[older]`
   4.4 gOAt: OA Orb Devo (eHP)
   4.5 Windmill / Mines of More OA: hybrid blender with OA
   4.6 High Range Blender `[older]`
   4.7 SlowJ Devo
   4.8 Orbless
   4.9 Glass Cannon: Reverse Orb Devo
   4.10 Glass Cannon without Chrono Field (T14+)
5. Where the guides disagree
6. Questions these builds raise and the SDK tool that answers each

---

## 1. The two ideas every farm build is made of

- `[mechanic]` Coin multipliers stack only on kills inside their windows: Golden Tower and Black Hole while active, Death Wave on tagged enemies, Spotlight in its beam (`meta-economy.md` § 1). An enemy killed outside them is worth almost nothing late in a run.
- `[mechanic]` Each enemy group has its own limit on how many are alive at once: 120 normal, 10 bosses. `[unverified]` For elites and fleets the wiki has changed: in August 2026 20 elites and 150 in all, on 2026-12-30 8 of each elite type plus up to 20 Scatter splits, and fleets outside the normal 120; neither was checked in the game (SDK oracle `enemy`, 6.8.0). What happens to a spawn past the limit is not known. A tank is worth 4 base coins, a boss 5 (oracle `enemy.tank`, `enemy.boss`).
- `[consensus]` So every farm build answers two questions (Orbless guide; Krash guide):
  1. **How does the tower survive?** eHP (health, regen, Defense %, Wall), glass cannon (stuns and shields, no health), or perma Black Hole.
  2. **Where do kills happen?** "Blender" kills everything as it arrives. "Devo"/"Krash" holds stats low so enemies, ideally tanks, pile up, then dies them together while GT, BH and DW are up. "Orbless" kills only inside the Spotlight beam while GT and BH overlap.
- `[consensus]` Hoarding is the word for keeping enemies alive and near the tower until the windows open. "Trimming" is killing the cheap enemies (basics) so the 120-enemy cap fills with tanks. Thorns, a small shockwave and orb placement do the trimming in most hoard builds (Orbdevo, Krash, gOAt).

## 2. The build map

| Build | Survives by | Kills where | Gate (read it from the export) | Tier band (author's) | Next |
|---|---|---|---|---|---|
| Turtle (4.1) | Defense Absolute + Thorns | as they arrive | none | T1–T3 | Blender |
| Blender, early (4.1) | knockback, bullets, lifesteal | as they arrive | about 200 waves of Turtle | to ~T10 | Krash pre-Wall or Orbdevo once GT+BH are synced |
| Krash pre-Wall / Orb Devo (4.2) | eHP | hoard, kill in GT/BH/DW | BH owned, GT+BH synced (natural or MVN), BH ≥ 40 m, Presets lab level 2 | T1 up; 6,000+ wave runs | Krash post-Wall |
| Orbdevo (4.3) `[older]` | eHP | Extra Orbs through the BH centre | GT+BH synced, Extra Orbs card, ~10–20B LTC | low–mid | Wall / Orbless |
| gOAt (4.4) | eHP + Wall | OA ring and orbs | Orbital Augment, Wall labs (regen 15+, fortification 20+, thorns 8+), BH ~50 m (42 m with Primordial Collapse), 9+ card slots | T1–T12 | Windmill |
| Krash post-Wall / Wall Devo (4.2) | eHP + Wall | hoard | Wall unlocked and its labs (thorns 13–16, fortification 10–15) | mid | FUm Krash |
| FUm Krash (4.2) | eHP + Wall | hoard, Free Upgrades on | Free Upgrades mastery (lock stats), BHD | mid–late | Orbless / GC |
| Windmill (4.5) | hybrid eHP | min-range OA + mines | T19 W40 (assists), Armor assist, ILM + ILM Stun lab, Ancestral OA, SD, BHD, FU mastery, IS and WA masteries maxed | stuck at T11 W10k / T12 W7k → T14 | Glass cannon |
| High Range Blender (4.6) `[older]` | eHP | orbs on hoarded enemies in UW windows | GT/BH sync, BH 50–60 m, range 90–100 m | to ~W3000 of a run | — |
| SlowJ Devo (4.7) | eHP + slows | Spotlight, PS, ILM | one player's build | Platinum player | — |
| Orbless (4.8) | Wall, pBH or GC | Spotlight beam only | GT+BH synced with BH2 and >50% uptime, GT ×16+, BH Coins lab max, SL3 at 40°+ and ×20+ | runs of 7,000+ waves | — |
| Reverse Orb Devo (4.9) | glass cannon, Chrono Field | hoard outside range, kill in BH | pCF ≥ 75% slow, CF range max, FU mastery 2, RPC mastery, Assist Core, UW cooldown ≤ 120 s, 17–21 card slots, BH ≥ 40 m | T13–T14 | — |
| GC without Chrono Field (4.10) | glass cannon, no CF | scaled damage, CL | ILM stun labs, Ancestral SD, SL3 at 55°, ES charges max, a damage scaler, BH 46 m; T18 W300 → assists | T14–T17 | — |

`[consensus]` The ladder towerstats gives (`meta-economy.md` § 12) and this map agree in shape: eHP first, then a hoard/devo build once GT and BH are synced, then Wall, then Orbless or glass cannon late. The Discord guides add the steps in between (gOAt, Windmill) and the glass-cannon routes with and without Chrono Field.

## 3. Shared mechanics the builds rely on

- `[mechanic]` Thorns return a share of an enemy's max health when it hits the tower: 99 workshop levels to 99%, halved against bosses (49.5%). 99% is a hard cap (oracle `thorns`, `tower.hardCap`). The points where one fewer hit kills a normal enemy are 11, 12, 13, 15, 17, 21, **25**, 34 and **50%** (67% is the next one for bosses, three hits): 25% kills in 4 and 50% in 2, because damage equal to max health kills; 10% and 20% fall a hair short in the game's rounding and take 11 and 6; 34% and 49% both take three (v30.0.2 game files; `calc_run mechanics.thornsHitsToKill {percentOfMaxHealth, isBoss}`, right from SDK 5.0.0). Minion's guide says 26 and 51: one point more than needed. A Protector, and an enemy inside its radius, takes 30 points less than the thorns figure before the Protector Damage Reduction lab; a fleet enemy loses only 15% of that share of the health it has **left**.
- `[consensus]` Krash still prefers 49% to 34%: its Black Hole does about 52% to a Protector per 27 s activation, which leaves it under 49%, so two thorn hits finish it (the guide's figures). Orbdevo raises thorns through the run and stops at 36–49% (a three-hit ending).
- `[unverified]` Krash says the Wall halves thorn damage. No source supports it, and SDK 4.4.0 records it on oracle `wall` as an unverified warning (the Wall Thorns lab makes the Wall deal 1–20% of the tower's thorns, which is something else). Do not quote it as a rule.
- `[mechanic]` Black Hole's base cooldown is 200 s. Taking Golden Tower's cooldown to 200 s, ten levels, costs 910 stones (`uw.statValue`, `uw.stoneCostBetween`), the "natural sync" price Minion quotes. Golden Tower's cooldown can go to 100 s while BH and DW reach 50 s, so 2:1 ratios are the usual long-term targets (oracle `cooldownSync`).
- `[mechanic, game files]` **An enemy that has lived three or more waves pays half its coins** (v30.0.2, `facts/v30.0.2/kill-coins.json`). Three waves are about 105 game seconds (26 real seconds at x5). What follows `[the coach's reasoning, untested]`: with GT and BH on a 200 s cooldown, whatever spawned early in the gap is already at half pay when the window opens, so shorter shared cooldowns and trimming the old hoard are worth more than they look, and holding enemies across two windows never pays. Whether skipped waves count towards the three is not known. Kills during Intro Sprint pay no coins at all.
- `[consensus]` GT duration about BH duration + 12 s, so the Black Hole Duration perk (+12 s) does not leave BH outlasting GT (Orbdevo, Krash; also the Notion hub, `meta-economy.md` § 4).
- `[mechanic]` Workshop Range's maximum is 69.5 m (SDK 4.4.0, oracle `range`). `[consensus]` The Range lab takes it to about 75 m at level 4 and 90 m at level 15–16 (gOAt, Krash). Workshop orbs sit at a 60 m minimum and follow range at less than 1:1 (`[unverified]`, wiki only, oracle `orb`). A Black Hole has to be wide enough to cover the kill zone: 40 m minimum, 50–60 m for the 90 m variants, 44–48 m to cover a 30 m range for Orbless and 46 m at 35 m for the GC guide.
- `[mechanic]` Assist modules unlock at the Tier 19 Wave 40 milestone. The slot costs 1,000 stones, and the rarity ladder costs 3,600 more (oracle `assistModule`). The GC and Windmill guides gate on it. The GC guide calls T18 W300 the real hurdle, after which T19 W50 comes easily.
- `[mechanic]` Card masteries unlock once 30 cards are maxed and the T16 W100 milestone is claimed, and the card must be equipped (oracle `cardMastery`). Free Upgrades mastery is a count of workshop stats locked so free upgrades never buy them (1–10). Damage mastery runs from ×1.4 at level 0 to ×5 at level 9 (oracle mastery traps). The Legend guide quotes both figures without saying which level each belongs to.
- `[mechanic]` Super Tower mastery makes 35% of the Super Tower bonus apply to ultimate weapons; without it Super Tower, like Demon Mode, multiplies bullets only. `[mechanic, game files]` The Ultimate Crit mastery raises **Chain Lightning's** crit chance and no other weapon's, whatever its text says: do not buy it for Smart Missiles, Inner Land Mines or Poison Swamp. Flame Bot and Land Mines get nothing from the Core module (SDK 6.0.0, oracle `weaponHit`). Berserker's mastery raises its cap to ×500 only for a window after Death Defy (oracle traps).
- `[consensus]` Locking stats needs either Free Upgrades mastery or leaving the stat never-unlocked, which the Krash guide does with the Presets lab level 2 (35M coins, `[mechanic]` in `meta-economy.md` § 10).
- `[consensus]` Shockwave Size is the most-tuned stat in hoard builds: small enough not to push the hoard into the orbs between windows, big enough to shuffle it. Values differ by build and frame rate: gOAt 1.0–1.05 at 60+ FPS and 0.9–0.95 below 50 FPS; Krash 0.8 pre-Wall and 1.1 post-Wall; Orbdevo about 1.4; Windmill 1.6, locked; Orbless 1.35; Reverse Orb Devo 2.35 with range and shockwave labs at 0. Low frame rates make the shockwave reach further (gOAt, Orbdevo).
- `[mechanic]` To price a guide's Shockwave Size, turn it into a workshop level: the workshop alone gives 0.6 plus 0.05 a level, to 2.35 at level 35 (`workshop.statValue {stat: "Shockwave Size", level}`). So 0.8 is level 4, 1.1 level 10, 1.35 level 15, 1.6 level 20, and 2.35 is the workshop maximum. The Shockwave Size lab adds on top of that (Krash keeps the workshop at 0.8 and adds lab level 6 for 1.1). Price the levels with `workshop.accountCoinCostBetween`. Thorns go up 1% a level, so 49% is level 49.

## 4. Build cards

### 4.1 Early game: Turtle → Blender (Minion's Early Game Guide, v28.3 → v29.1) `[consensus]`

- **Turtle (first days, T1):** Defense Absolute and Thorns carry T1. Unlock the Cash, Coin and Defense workshop tabs early. The guide also says Defense Absolute is bad once you leave T1–T3, so ban it from perks then.
- **Blender:** after about 200 waves of turtle, knockback plus high bullet counts plus lifesteal kill everything as it arrives. Push tiers on it, then farm a lower tier for thousands of waves once Protectors appear.
- **What to buy:** Damage and Attack Speed first, then Defense % and Thorns, cheap Utility. Enemy Level Skips are a must when affordable (the guide quotes ~1B coins). The Wall waits until about 50B coins a day. Krash says 200–500B and Orbdevo 200–300B (§ 5).
- **Labs:** never rush them. Game Speed, Lab Speed and Coins per Kill first, plus one-time unlocks such as Perks. Extra Black Hole (15B coins) is a must when reached. Never research bot cooldown labs (they are permanent, `footguns.md` A4).
- **UWs:** unlock order Golden Tower, Black Hole, Chain Lightning, Spotlight, Death Wave, Inner Land Mines, Poison Swamp, Chrono Field, Smart Missiles last. Sync GT to BH's 200 s (910 stones, § 3) and never break the sync with a cooldown level. Avoid spreading stones over UW upgrades early.
- **Gems:** No Ads first if the player pays (it also grants the ×1.5 ad coin bonus, `[mechanic]`), then lab slots and cards; Enemy Balance first, then Coins. Medals only on relics and themes. Never exchange medals.
- **Perks:** PWR, then coins, then survival. Take the coin trade-off only on farm runs. Ban Interest, Defense Absolute once past T3, and the trade-offs that end runs.
- **When advising an S0–S2 player:** the order matches `meta-workshop-labs.md` §§ 2 and 8 except the Wall threshold. Price the Wall unlock against coins per day from `plan_spending.forecast` before quoting any of the three.

### 4.2 Krash (Kill Reduction and Sync Hoarding), formerly "Devo" (Krash guide, v30) `[consensus]`

The guide's name for what players have called devo: deliberately limit kills so a large horde of tanks builds up, then wipe it in synced GT + BH + DW windows, with Spotlight as a further multiplier. Target runs of 6,000+ waves. Start one or two tiers below the tier a blender farms, then test one up and one down and compare coins per hour.

**Setup common to all variants**
- Workshop: kill stats stay at 0 (multishot, rapid fire, bounce shot, knockback chance, land mine damage); Damage is kept low early. Max Health, Regen, Defense %, Orb Speed, Shockwave Frequency and, once affordable, Enemy Attack Level Skip. Cash and coin utilities free to max. Range 75 m (workshop max + Range lab 4 + workshop orbs) or 90 m (Range lab 15–16, no Extra Orbs card, BH 50–60 m).
- Labs (the guide's tiers): first Extra Black Hole, BH Damage, BH Coins, Standard Perk Bonus, Health and Regen, GT Duration; then Lab Speed and Coins/Kill to about level 75, Defense % to 23 (98% with relics and substats), Garlic Thorns, the Death Wave labs, Spotlight Coins, GT Bonus last of the UW coin labs; then level skips, Extra Orb Adjuster, perk labs; Wall labs after the Wall.
- UWs: sync GT/BH/DW by Multiverse Nexus (easy, takes the core slot) or naturally (the guide calls natural sync stronger long term: it frees the core for Primordial Collapse). GT duration 12 s over BH. BH 40 m minimum, 50 m+ later. Spotlight angle 40–50° and SL3 are good stopping points; SL4 is expensive.
- Modules: Core MVN (subs GT cooldown, DW cooldown, DW quantity, SL angle, GT duration, GT bonus, BH duration/size) or Primordial Collapse (BH duration and size over cooldown subs, which are hard to match). Generator Galaxy Compressor (package chance, EALS, CPK, cash), Singularity Harness with a synced Golden Bot, or Black Hole Digestor for FUm. Armor Wormhole Redirector before the Wall, Sharp Fortitude after. Cannon Gilded Sniper for coins, without the range substat.
- Cards: Coins, Critical Coin, Enemy Balance, Wave Skip, Wave Accelerator, Extra Orbs, Cells; Health, Regen, Extra Defense; Cash and RPC; situational Land Mine Stun, Free Upgrades, Plasma Cannon, Slow Aura.
- Perks: pick PWR, coin trade-off, Game Speed, BH Duration, GT Bonus, +1 Death Wave, Coins, the 50/50 damage trade-off, the regen trade-off, Cash, Defense %, Regen, Health. Ban Free Upgrades (except FUm), the cash-per-wave, enemy-speed, enemy-health and ranged trade-offs, Land Mine Damage, Interest and Orbs.
- Bots and guardian: Golden Bot first. The guide syncs it at a 120 s bot cooldown against a 240 s UW cycle and says not to touch bot cooldown labs early (permanent). Summon synced to the trio is the farming guardian, Fetch second.
- In the run: Health, Regen and EALS take cash first. Keep one or two rows of basics around the tower and let the tanks stack. When enemy scaling outruns survival (around waves 3,000–4,000), either turn Free Upgrades on and blend until death, or stay in Krash with Land Mine Stun.

**Variants**
| Variant | Gate | What changes |
|---|---|---|
| Standard / pre-Wall (Orb Devo) | none beyond the common gate | Shockwave Size 0.8, Thorns 49%, BH 40 m+, range 75 m, workshop orbs; MVN or PC, GComp, WHR |
| Post-Wall (Wall Devo) | Wall unlocked; Wall Thorns 13–16, Fortification 10–15+, Regen 10–15, Wall Health high | Shockwave 1.1 (keep the workshop at 0.8 and add Shockwave Size lab 6), Thorns max, BH 50–60 m; SH generator, SF armor. Switch only once the Wall stays up; do not max Thorns the day the Wall unlocks |
| FUm Krash | Free Upgrades mastery (level 2 also locks Knockback Chance) | Post-Wall plus BHD; lock Knockback Chance, Shockwave Size and Orbs; unban Free Upgrades; ban the enemy-health and ranged trade-offs. The guide's route: gem-rush the mastery to level 1, or level 0 then 1 then 2 |
| Reckless Krash (no FUm) | none | BHD without locks: 75 m range, orbs at 60 m, target Tank so knockback holds tanks outside the orb line; take the knockback trade-off around wave 3,000–4,000, not earlier. The guide advises against it unless the player likes micromanaging |
| Land Mine Stun add-on | LM radius and chance max, Thorns 90–99% | when trimming falls behind, Vampires overwhelm a pre-Wall tower, Rays kill a post-Wall one, or Protectors slow the farm; it costs a card slot and can lower coins/hour if turned on too early |

### 4.3 Orbdevo (Orbdevo guide, Oct 2024) `[older]` `[consensus]`

The precursor of Krash, kept because coaches still meet it. Stack tanks between GT+BH windows, then kill the stack with Extra Orbs crossing the Black Hole centre.
- Gate: GT and BH synced with their coin labs (DW synced is better; MVN works), Extra Orbs card, about 10B LTC (15–20B recommended). Impossible with perma or near-perma BH, because nothing stacks.
- Workshop: range 69.5 m; attack speed and every chance stat at 0, workshop orbs low; Health and Regen are the defence; Shockwave about 1.4; Thorns from 3–4%, raised through the run in steps (11, 16, 21, 26, 36%) up to at most 49% unless spawns are very fast.
- BH must kill Protectors: max BH Damage lab, and BH duration 25 s+ with the perk for two cycles.
- Modules: GComp or SH, SF or WHR, MVN for sync. Avoid Death Penalty, Black Hole Digestor (no free upgrades in this build), Om Chip and Magnetic Hook (each kills or moves enemies outside the bonuses).
- End of run: compare orbdevo to death, blending just before death, and blending early (1–2k waves in) on coins and cells per hour.

### 4.4 gOAt: OA Orb Devo, eHP focus (iKamiKaze, v29.0.1) `[consensus]`

An alternative to the usual Sharp Fortitude Wall eHP farm for early-mid players (T1–T12). Orbital Augment's ring sits just outside the Wall and trims enemies, and Land Mine Stun gathers elites (Rays especially) so Death Wave tags them for cells.
- Gate: Orbital Augment; Wall Regen 15+, Wall Health goldboxed, Wall Fortification 20+, Wall Thorns 8+; BH about 50 m (42 m with Primordial Collapse); at least 9 card slots. The FUm variant needs 2 locks at mastery level 1.
- OA substats: Defense %, Regen %, Wall Health % first, then Shockwave Frequency, Land Mine Chance, Land Mine Radius.
- Range 75 m (Range lab 4) or 90 m (lab 16). Lower only if UW cooldowns are under 70 s with more than 40 s of uptime. Below 69.5 m there is too little hoarding room.
- Cards: Enemy Balance, Coins, Wave Accelerator, Wave Skip, Cells; Defense %, Health, Regen, Land Mine Stun (all but required). Extra Orbs only when farming below 75 m.
- Perks: ban the enemy-health, ranged and enemy-speed trade-offs, which end eHP runs. Variants also ban Free Upgrades and Orbs.
- Thorns schedule: start at 5% and add 5% every 1,000 waves. Max Thorns 100–200 waves before the expected death. Kept at 8–10% it over-hoards from about wave 6,500.
- Variants: traditional devo; a max-everything AFK variant (lower coins/hour); FUm OA (the author's best option, locking Shockwave Size and Thorns).
- Trade-off the author admits: about 500–1,000 fewer waves than the Sharp Fortitude build, and fewer cells per hour.

### 4.5 Windmill / "Mines of More OA": hybrid blender with OA (iKamiKaze and Reish Galuta, Dec 2026) `[consensus]`

The authors' step after gOAt, for a player stuck around T11 W10k who cannot push T12 past W7k, and the bridge toward glass cannon.
- Gate: T19 W40 cleared (assist modules) and the Armor assist slot; Inner Land Mines owned with the ILM Stun lab; Ancestral Orbital Augment, Space Displacer as the armor assist, Black Hole Digestor; Free Upgrades mastery (one lock); Intro Sprint and Wave Accelerator masteries maxed.
- How it works: min-range OA covers the inside of tower range; orb and Chain Lightning kills spawn land mines (ILMs through the SD assist) whose stuns hold enemies just outside range rather than on the Wall; attack speed and knockback keep normal enemies off, so the tower tanks only elites and bosses; Shockwave Size locked at 1.6 parks enemies just outside range so they do not shuffle during BH.
- Workshop: lock Shockwave Size at 1.6 (and Range at 30 m without BHD). Attack tab at 0 for Range, Bounce Shot Range and, to start, Damage; never unlock Rend; max the rest. Attack+ only far enough to unlock Attack Speed+, then all into it. Defense max except Shockwave Size; Utility max; Utility+ only Coin+, Cell+, FU+, ELS+.
- Modules: Gilded Sniper best (Shrink Ray fine, never Death Penalty); BHD generator (Infinity Threshold second); OA + SD assist armor (Defense %, regen %, wall health %, land mine chance/radius, knockback); MVN or Primordial Collapse core. Reish found PC better on T14 and Dimension Core on T15, still debated.
- Cards (about 18 slots): Enemy Balance, Coins, Cells, IS#, WA#, FU#, RPC#, Wave Skip, Extra Orbs, Critical Coin; Health, Regen, Defense %, Land Mine Stun, Second Wind (fleets), Slow Aura; Attack Speed, Super Tower#, Damage, Berserker, Critical Chance.
- Perks: as eHP; ban the knockback trade-off; never take the enemy-speed or enemy-health trade-offs; the ranged trade-off is fine with high attack speed and knockback.
- Second Wind recharge lab to at least 1,000 waves to survive T14 fleets.
- Author's result (one account): from T11 at about 330T coins/hour to T14 at about 500T, plus T14 Dissonance. A co-author saw similar coins/hour at first and more cells, then more of both after WA mastery. Not measured by the SDK.

### 4.6 High Range (90–100 m) Blender (thread post, Jun 2025) `[older]` `[consensus]`

Max the workshop, then Range card at 6–7★ or Range lab 18–23 for 90–100 m range, so enemies hoard outside the workshop orb line and die to orbs when GT/BH (synced, BH 50–60 m) fire. Keep damage low to hoard earlier: unequip the Damage card and cannon module; target Tanks first. The author says it works from wave 1 to about 3,000, after which enemy speed outruns attack speed and Slow Aura.

### 4.7 SlowJ Devo ("Slows and Juggling", rymar68, Oct 2026) `[consensus, one Platinum player]`

Slow everything (the enemy-speed trade-off, Negative Mass Projector, Extra Orbs, knockback) and juggle enemies until GT and BH sync, with Poison Swamp grinding bosses and Spotlight plus Om Chip finishing elites, protectors and bosses. Devo'd stats: Critical Chance, Damage, Super Crit Chance, Rend Armor, Land Mine Damage. ILM would stun bosses better. Another player called it a high-range blender. Mention it only if the player asks about it.

### 4.8 Orbless ("Orbless Guide", undated, v26–27 era) `[consensus]`

Kills happen only inside the Spotlight beam while GT and BH overlap, so every kill carries every window. It earns most on runs of 7,000+ waves (also `meta-economy.md` § 12, from tower-hub and towerstats).
- Readiness: a devo'd workshop that can still max every needed stat but Rend and ELS; perk labs at 4 options and 4 bans (Standard Perk Bonus 25, Improve Trade-off 10 ideal); auto-pick does **not** work, because perks must be delayed. GT/BH synced with a second Black Hole and above 50% uptime (perma desired; a non-ancestral MVN needs more uptime); GT ×16+; BH Coins lab maxed; BH covering the whole range (44–48 m at 30 m); Spotlight 3 beams at 40°+ and ×20+, SL Coins lab maxed. The author holds SL4 until about 60°, because with SL3 one beam always sits on a BH and SL4 leaves gaps.
- Survival: a Wall (Regen 10+, Thorns 11, Defense % 23 lab, ancestral armor with Defense %), perma BH (Ranged enemies must be disabled), or glass cannon with max Chrono Field (rays and bosses remain the problem).
- Killing styles, mixable within a run: **bullet** (Spotlight bonus on bullets; target priority 2 "In Spotlight"; Rend Armor, DPM, Astral Deliverance with minimum bounce range); **Chain Lightning** (start with bullets, turn CL on later, CL damage no more than ~596× until tested); **Spotlight Missiles** (maxed SM labs, Missile Amplifier; the most AFK style and the only one the author thinks pairs with glass cannon); **ILM+ ("SLIME")** is deferred to another guide, which was not read here. Land mines only supplement.
- Modules: Astral Deliverance (no attack-speed substat); Anti-Cube Portal by far the best armor (the author says Ancestral extends a run by 1,000+ waves; Shockwave Frequency first); GComp for a finished build at about 60%+ uptime, SH with a synced Golden Bot below; MVN core unless GT/BH are already far upgraded. Never Death Penalty, Space Displacer, Om Chip or Dimension Core: each kills or moves enemies outside the beam.
- The run: (1) no damage cards, damage UWs off except DW, take PWR and coin perks, buy ELS only; (2) optional devo phase after the DW ring falls; (3) orbless phase, upgrades untouched but ELS; (4) add damage carefully when enemies outgrow it, since too much brings back kills outside the beam; (5) switch killing style when one stops working (for example bullet → SLM → bullet → CL), using card swaps, which can be undone; (6) end when income falls below the run's average, or blend for cells if that still pays.

### 4.9 Glass Cannon: Reverse Orb Devo (Kitchen Salt, v27 + v28) `[consensus]`

For a player with Chrono Field (or close) who wants glass-cannon farming on T13–T14. "Reverse" because the hoard sits **outside** tower range: basics, fasts and protectors are held and trimmed, and tanks die only when the Black Hole pulls them into the orbs.
- Ready when the tower reaches T18 W300 as glass cannon (the author's benchmark).
- Gate: Recovery Package mastery; Free Upgrades mastery 2; perma Chrono Field at 75%+ slow without Galaxy Compressor, CF range maxed; 17–21 card slots; Second Wind blast and recharge labs from T14; Energy Shield charges max; Extra Orb card; BH 40 m+; boss orb hit lab; Assist Core unlocked (a Dimension Core assist is required); UW cooldown 120 s or less (82 s nice), by MVN or naturally; Golden Bot sync later.
- The author's order before CF, against most advice: GT/BH/DW sync, then Chain Lightning, then SL3, then CF.
- Setup: defense workshop maxed; all level-skip spending on EHLS, none on EALS; FU-mastery locks on Orbs, Bounce Shot range, Bounce Shot chance or targets, and Range (unless BHD); Defense+ emptied into Damage+. Range and Shockwave Size labs at 0, so the 2.35 workshop shockwave parks enemies at the end of maxed CF range. Armor: ACP, OA or SD with Death Defy, Shockwave Frequency, LM radius, never the Orbs or Shockwave Size substats. Generator BHD or SH. Core MVN with a DC assist (CF speed reduction, DW quantity, SL angle first).
- Cards: Critical Coin beat Critical Chance in the author's test (about 10% more coins), so the 21st slot goes to it. Land Mine Stun over Slow Aura. Intro Sprint and Super Tower only after their masteries; Demon Mode only after Vault Auto DM. Second Wind handles T14 fleets: the tower dies and the blast clears the fleet.
- Perks: ban Orbs (breaks the hoard); the ×1.65 damage / ×8 boss health trade-off stays banned until Energy Net mastery level 4.
- Runs: about 4 hours before v28; with Utility Dissonance boosts the author farms 8+ hour runs, three a day.

### 4.10 Glass Cannon without Chrono Field, T14+ (Dr. Audacious, Dec 2025 / Jan 2026) `[consensus]`

The author's argument: card masteries and assist modules make glass cannon possible without perma Chrono Field. pCF90 costs about 7,100 stones (the guide's figure) for value that comes late; the author reached Legend top 1,000 with no stones in CF. Not for towers below the bottom of Legend.
- Rule of thumb from a 2026 player survey: most players switch around 100q LTC and 40k LTS ("not a hard rule").
- Minimum: ILM labs for stun, blast radius and rotation; Ancestral Space Displacer as main armor; SL3 at 55° including the substat; Energy Shield charges maxed; a damage scaler (Vault Damage Slider; a "DIY slider" of workshop Damage plus free upgrades; or FU-mastery-locked Crit Chance); enough damage development (Damage, Demon Mode, Super Tower masteries, Core Assist); BH 46 m. WA and IS masteries all but required for T14+.
- Should have: Core Assist, assists generally (T18 W300 is the hurdle), Second Wind recharge 750+ waves for T14 fleets, the Vault orb slider.
- Sync, preferred: orb slider plus synced economy UWs (natural or Myth/Anc MVN). Perma is the alternative: 33 s BH duration at 50 s cooldown with Ancestral GComp. The author calls GComp perma BH a coin loss against sync.
- Farm workshop: max thorns, knockback, orbs and orb speed, shockwave frequency, land mines, Death Defy, wall rebuild. Leave Health, Regen, Defense %, Defense Absolute, lifesteal, land-mine damage and wall health at 0. Range at minimum or 35 m, Bounce Shot Range minimum, Rend locked. Utility max except ELS, buying all the EHLS possible.
- Modules: Amplifying Strike best (near-full uptime on its ×5 when farming past max elite spawns); SD armor (ACP alternative); BHD for sync; MVN core, DC assist (its 60% CL-hits-target effect); Om Chip assist before SL4, Harmony Conductor after SL4 with perma Poison Swamp. Assist quantity substats only past their breakpoints (CL quantity 25%, DW quantity 34% efficiency).
- Cards, must use: Wave Accelerator, Enemy Balance, Intro Sprint (after mastery), Coins, Wave Skip; Energy Shield, Second Wind; Attack Speed, Damage, Berserker, Ultimate Crit. Then Super Tower, Demon Mode, Plasma Cannon, Energy Net, Free Upgrades, Extra Orbs, RPC, LMS, Slow Aura, Critical Chance, Critical Coin, in that order.
- Perks: ban the 50/50 and both knockback trade-offs (and the ×1.5 damage / ×8 boss health one until Energy Net mastery). PWR, then the coin trade-off, then trade-offs that hit all enemies, then CL and SL perks.
- Target priority: Closest on T14–T16; Fast > Ranged > Closest from T17, where Tank's Ultimate appears outside tournaments.
- DIY damage slider (free-upgrade version): test a run, set workshop Damage to 6,000 minus the wave reached (4,500 waves → 1,500), raise by 100 after an early death. The Crit Chance version does not suit overnight farming; the author says to farm a lower tier on eHP overnight instead.

## 5. Where the guides disagree

| Question | Positions | How the coach settles it |
|---|---|---|
| When to unlock the Wall | Minion ~50B coins/day; Orbdevo 200–300B; Krash ~500B traditionally, ~200B for newer players, plus ~1,000 gems and 1T coins in reserve | Coins per day from `plan_spending.forecast`; Wall labs priced with `lab.coinCostBetween`; `meta-economy.md` § 12 notes early Wall as a known mistake |
| Natural sync vs MVN | Krash: natural sync is stronger long term (frees the core). Others use MVN as a stand-in | Price the natural route with `uw.stoneCostBetween` against the stones on hand; `footguns.md` B3 |
| Extra Orbs vs workshop orbs in Krash | The pre-Wall variant uses workshop orbs; post-Wall makes Extra Orbs optional (with its mastery) | The account's mastery and card slots |
| Chrono Field before glass cannon | Reverse Orb Devo requires pCF 75%+; Dr. Audacious skips CF entirely; the Legend guide puts CF after attack speed, damage masteries and ILM | Stones on hand and the account's masteries; both are permanent stone spends (`footguns.md` A2) |
| Shockwave Size | 0.8 to 2.35 depending on build and FPS (§ 3) | Follow the chosen build's guide; tell the player to test on their device |
| Bounce Shot Range lock in Windmill | iKamiKaze locks it; Reish says it need not be | Optional; depends on the core assist (PC vs DC) |
| What "devo" means | Krash: the legacy name for Krash. The glossary also records older readings | Use the guide's own name and say which build is meant |

## 6. Questions these builds raise and the SDK tool that answers each

| Question | SDK answer |
|---|---|
| Is GT/BH synced; what does sync cost in stones? | `uw.statValue` (cooldowns and durations at the account's levels), `uw.stoneCostBetween` |
| What Multiverse Nexus would do to the trio | `uw.multiverseNexusSync` (SDK 4.4.0): shared cooldown and each uptime at the module's rarity |
| Stones to perma BH / GT / PS / CF (Orbless wants perma GT/BH; GC perma routes) | `uw.permaStonePath` (SDK 4.4.0); pass the +12 s BH perk and labs as `extraDurationSeconds` |
| Golden Bot synced to the UW cycle (Krash 120 s against 240 s; GComp drift) | `uw.goldenBotWindowOverlap` (SDK 4.4.0) |
| When perks fall due in a run (Orbless delays perks; PWR first) | `perks.wavesDue` (SDK 4.4.0) |
| How much of the field does Spotlight cover at this angle and quantity? | `calc_run spotlight.coverage {quantity, angleDegrees}` (it saturates) |
| ILM quantity and cooldown at a level (the 2:30 cooldown target) | `ilm.quantity`, `ilm.cooldownSeconds` |
| Which tier to farm for this build | `planning.farmingTiers` (SDK 4.4.0, `savePath`): coins per real hour by tier; give `deathWaves` for the tiers a new build is expected to reach, since it ranks only tiers with a wave. For cells `planning.farmingTierCells` (SDK 6.8.0). Before 4.4.0, `coin_bonus {tier}` and real runs (`meta-economy.md` § 2) |
| Coins a run of this build earns per day; whether a build change paid | `plan_spending.forecast` and `coinModel` (spread between runs), over several runs, never one |
| Workshop levels and labs a gate still needs | `workshop.accountCoinCostBetween`, `lab.coinCostBetween`, `lab.durationDaysBetween`, `next_unlocks` |
| Assist efficiency, stone cost of assist steps | oracle `assistModule.efficiency`; `calc_list {filter: "assist"}` |
| Thorns hits to kill at a percentage | `calc_run mechanics.thornsHitsToKill {percentOfMaxHealth, isBoss}` (generated tier; one hit too many at 25% and 50% before SDK 5.0.0); 99% cap, bosses half |
| Where the Black Hole meets the range line; Golden Bot coverage | `mechanics.blackHoleRangeLineDistance`, `mechanics.goldenBotRangeCoverageFraction` (generated tier: read `calc_describe` first) |
| Not in the SDK | DIY damage slider target, shard split across modules, substat roll odds (`sdk-calculator-gaps.md` § 2) |
