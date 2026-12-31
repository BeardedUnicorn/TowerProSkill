# Meta: Ultimate Weapons (UWs), stones, sync, perma targets, UW+

Game version: the pin in `version.md`. Last checked 2026-12-30 (GT+ on the stone path, The Dome in the health path and what the random-weapon perk gives, SDK 6.8.0 to 6.9.0; 2026-12-27: The Dome's reset rules from the developers' post of Dec 7, and what the community had said of it by Dec 26; 2026-12-21: the Death Wave health rate, The Dome's hit rule, Swamp Rend and Ultimate Crit from the v30.0.2 game files in SDK 6.5.0; every weapon's stone ladder, stat maximum and UW+ price agrees with the v30.0.2 game files as SDK 4.6.0 reads them; strategy as last checked on v29.2.3)

Main sources
- SDK knowledge base (`TheTowerSDK`: compartments ultimate-weapons, uw-plus, build-targets, footguns/permanence, perks, jargon; shipped stone chart `uwStoneChartData`; `LAB_CATALOG`; official patch notes to 2026-11-19). Source of every `[mechanic]` and of all stone totals below.
- tower-hub.com fan wiki (tier-specific guide verified 2026-07-29; UW pages and UW tier list verified 2026-11-01, v29.0.5–v29.1.2; the tier list is one Legend farming account).
- towerstats.org guides (Nov 2026) for common-mistake framing.
- "Guide to first 5 UWs" Google Doc (game v25.7.2) and "Tower Build Guide" (v23.4): `[older]`.
- Discord forum #player-driven-guides (The Tower server), read 2026-12-11: the build guides listed in `meta-farming-builds.md`, each tagged with its guide and version where used. Minion's unlock order and the 910-stone natural sync (checked with `uw.stoneCostBetween`); the build guides' sync, BH-size and Spotlight targets are in `meta-farming-builds.md` §§ 2–4, not repeated here.
- Not reachable: Fandom wiki, Reddit. No Reddit "consensus" thread was read first-hand.

Tag legend: `[mechanic]` verifiable rule; `[consensus]` community strategy; `[unverified]` unconfirmed or disputed; `[older]` pre-2026. Stage keys S0–S5 are defined in `account-assessment.md`.

The SDK oracle is explicit: UW pick order, whether a sync target is worth chasing, and every "perma"/quantity target are opinion. Only permanence, stat ranges and stone prices are mechanics. Keep that split when advising.

Stone prices: for a range of levels use `calc_run uw.stoneCostBetween {args: {weapon, stat, fromLevel, toLevel}}` for the total (SDK 2.0.0; `null` for a wrong name or a level the ladder lacks), or `form_calc uw.stones {weapon, stat, currentLevel, targetLevel}` — one call returns each level's price and the total, plus `statsForWeapon` with the exact stat strings. `calc_run` `uw.stoneCost` returns the price of the **single level** passed as `level` (the level being bought); all three agree (Golden Tower Cooldown 0→3: 10 + 28 + 46 = 84). Also `uw.statValue` and `uw.maxLevel`. Unlock prices are positional (`uw.stoneCost` returns `null` at level 0): read the account's next weapon and next UW+ unlock price from `next_unlocks` (`ultimateWeapon.stones`, `ultimateWeaponPlus.stones`), which shows them beside the stone balance; `calc_run` `uw.nextUnlockStoneCost` and `uw.nextPlusUnlockStoneCost` give the same numbers. Several unlocks ahead: `uw.unlockStonesBetween {ownedFrom, ownedTo}` and `uw.plusUnlockStonesBetween` (all ten weapons come to 13,355 stones, all ten pluses to 19,450; the nine before The Dome to 9,705 and 14,650).

Exact `weapon` / `stat` strings the calculators accept (the fourth stat is the UW+ ability). A wrong name returns `null` with no error, the same as an unpriced level — if you get `null`, check the name first:

| weapon | stat |
|---|---|
| Golden Tower | Multiplier, Duration, Cooldown, Golden Combo |
| Black Hole | Size, Duration, Cooldown, Consume |
| Death Wave | Damage, Quantity, Cooldown, Kill Wall |
| Spotlight | Multiplier, Angle, Quantity, Light Range |
| Chrono Field | Duration, Speed, Cooldown, Chrono Loop |
| Chain Lightning | Damage, Quantity, Chance, Smite |
| Smart Missiles | Damage, Quantity, Cooldown, Cover Fire |
| Inner Land Mines | Damage, Quantity, Cooldown, Charged Mines |
| Poison Swamp | Damage, Duration, Cooldown, Death Creep |
| The Dome (v30) | Block %, Amplification, Cooldown, Preservation |

The Dome's row needs SDK 4.6.0, which has its ladders from the v30.0.2 game files. On an older server the same calls return `null` for it: quote the totals in § 2 and have the player read the next level's price on the upgrade button.

("Bonus" in this file's prose for Golden Tower and Spotlight is the `Multiplier` stat.)

SDK 4.4.0 adds four stone decisions as single calls: `uw.permaStonePath {weapon, durationLevel, cooldownLevel, extraDurationSeconds?}` (cheapest perma for Poison Swamp, Black Hole, Golden Tower, Chrono Field; seconds from labs, substats and the +12 s BH perk go in as extras), `uw.multiverseNexusSync` (the trio's shared cooldown and uptimes under Multiverse Nexus at a rarity), `uw.goldenComboVsDuration` (GT+ or Golden Tower duration next, per stone, as a share of Golden Tower-window income, from the player's kills-per-second estimate) and `uw.goldenBotWindowOverlap` (how much of a weapon's window a Golden Bot covers, with or without Galaxy Compressor). They need 4.4.0 or later; on an older server price the levels with `uw.stoneCostBetween` and do the arithmetic.
 Totals quoted here are from the shipped chart and are for orientation.

## Contents
1. Rules that never change (permanence, pricing, the stone pool)
2. The ten UWs: what each is for and its stat ranges
3. Unlock order: consensus and reasoning
4. Stone spending priorities by stage
5. Cooldown sync (GT / BH / DW, bots, MVN, Galaxy Compressor)
6. Perma targets (PBH, PBHGT, PCF, PPS)
7. Quantity and threshold breakpoints (DW, SL, CL, SM, ILM, CF slow)
8. Trap stats and common mistakes
9. UW+ (enhancements)
10. How labs, perks, modules and cards touch UWs
11. What v27–v30 changed

---

## 1. Rules that never change

- `[mechanic]` UW picks and UW stat upgrades (including cooldown) are permanent. There is no respec, refund or reset for stones spent on UWs. Workshop respec does not touch them. Every stone recommendation must be treated as irreversible and stated that way.
- `[mechanic]` Buying a UW offers three random choices from those not owned. Price is positional (by how many you own): 5, 50, 150, 300, 800, 1,250, 1,750, 2,400, 3,000, 3,650 stones; 13,355 for all ten (v30 added the tenth rung; the first nine came to 9,705). `[mechanic, as announced]` v30 guarantees Golden Tower in the choices until it has been offered once: as an option for the third UW when fewer than three are owned, otherwise in the next set of options; passing on it ends the guarantee. `[mechanic]` v29.2 added a preview and a cancel option to the selection flow. `[consensus]` Backing out keeps the same three options, so cancelling does not reroll.
- `[mechanic]` Each UW has exactly three stone stats plus a separate UW+ ability. Maxing every base stat on all ten weapons costs 263,502 stones, about twenty times the 13,355 that unlock them; per-weapon totals run from 9,946 (Chrono Field) to 53,486 (Spotlight).
- `[mechanic]` Lower cooldown is not always better: sync is a ratio, the purchase is permanent, and a cooldown bought now can raise the price of a sync you want later.
- `[mechanic]` One stone pool pays for: UW unlocks, UW stats, UW+ unlocks and levels, Bot+ unlocks (1,250 each, once every bot is owned), Synchronicity, assist-module rarity and efficiency. A stone plan must say what it is not buying.
- `[mechanic]` Stone income: tournaments (main source), daily-mission weekly track (45 per full week), milestones. v29 reduced Legend stones per rank. Income is calendar-bound, so the cost of a wrong purchase is weeks.
- `[mechanic]` UWs fire automatically at cooldown zero. Toggling a UW off and on resets its cooldown; 40 toggles per run.

## 2. The ten UWs

Stat ranges are min to max from stones alone `[mechanic]`; stone totals in parentheses are the full ladder for that stat.

| UW | Role | Stat 1 | Stat 2 | Stat 3 |
|---|---|---|---|---|
| Golden Tower (GT) | coins and cash multiplier while active; no damage | Bonus x5 to x21 (8,434) | Duration 15s to 53s (14,052) | Cooldown 300s to 100s (4,700) |
| Black Hole (BH) | holds enemies; coin bonus via lab on kills inside | Size 30m to 70m (2,291) | Duration 15s to 38s (5,392) | Cooldown 200s to 50s (2,040) |
| Death Wave (DW) | tags enemies (coin and cell bonus labs), health bonus, damage | Damage (17,591) | Quantity 1 to 5 (2,950) | Cooldown 300s to 50s (8,850) |
| Spotlight (SL) | damage bonus and coin bonus (lab) in beams; no cooldown stat | Bonus x8 to x50 (20,071) | Angle 30 to 90 degrees (29,690) | Quantity 1 to 4 (3,725) |
| Chrono Field (CF) | slow; damage reduction via lab; no damage | Duration 5s to 40s (5,530) | Speed Reduction 20% to 75% (2,910) | Cooldown 180s to 60s (1,506) |
| Chain Lightning (CL) | sustained damage; no cooldown stat | Damage (15,710) | Quantity 1 to 5 (655) | Chance 5% to 27.5% (2,010) |
| Smart Missiles (SM) | burst damage | Damage (29,661) | Quantity 5 to 20 (6,966) | Cooldown 180s to 20s (2,550) |
| Poison Swamp (PS) | damage over time, stun via labs | Damage (28,716) | Duration 30s to 100s (3,500) | Cooldown 125s to 50s (2,010) |
| Inner Land Mines (ILM) | close-range damage, stun via lab | Damage (20,817) | Quantity 3 to 6 (425) | Cooldown 200s to 50s (1,800) |
| The Dome (v30) | blocks a share of all incoming enemy damage; no damage | Block % 25% to 80%, 35 levels (6,300) | Amplification 1% to 20%, 19 levels (5,700) | Cooldown 300s to 50s, 25 levels (6,950) |

- The Dome, as the v30 notes and the v30.0.2 game files give it (no one has read its upgrade screen for these notes):
  - `[mechanic]` Tenth weapon, save slot 9, three stats and the UW+ Preservation. Block % by level is read from the game files: 25% at level 0, +3 points a level to 40% at level 5, +2 a level to 60% at level 15, +1 a level to 80% at level 35. Amplification is +1 point a level, Cooldown −10 s a level. Stones a level: Block % 10 rising to 350, Amplification 30 rising to 570, Cooldown 20 rising to 650; all three maxed come to 18,950. Price a step with `uw.stoneCostBetween` (SDK 4.6.0).
  - `[mechanic, as announced]` The base Block % is always on. Every Cooldown it gains an activation, and each activation blocks a further Amplification of the damage still getting through, so each adds a little less than the last; block is capped at 99.99%. Any hit that damages the Tower or the Wall resets the activations to none. They are kept through life-saving effects and invincibility, a Wave Skip that follows an activation gives one for each skipped wave, and toggling The Dome off resets them. A Vampire's drain neither resets them nor is reduced by The Dome; Commanders and Saboteurs deal no damage, so they do not reset them.
  - `[mechanic]` It takes three Core substats: Block +5% (Ancestral only), Amplification +1% / +1.5% and Cooldown −5 s / −10 s (Mythic / Ancestral). Its own perk is "The Dome Cooldown -20%" (index 29, one pick, no lab raises it); the random-UW perk can grant it. `[mechanic, as announced]` Its labs come in a later update.
  - What follows from that `[the coach's reasoning, untested]`: its base block works like extra damage reduction on everything, which is why it is called defensive; the stacking part pays only while the tower is not being hit, so it favours builds that kill at range or hold enemies off (strong orbs, CF, knockback, a Wall that is not being hit) and does little once a run is losing. `survival_rank` and `tournament_wave_plan` ignore it, so they understate an account that owns it. From SDK 6.9.0 the eHP model has the community workbook's average of it, and `plan_effective_path` health orders its stat levels for an owner (Block % first from level 0), on a tower built from zeros: a sketch of the order inside the weapon, not a case for buying it (`sdk-accuracy.md` § 2).
  - `[mechanic, game files]` One hit through it is multiplied by (1 − Block) × (1 − Amplification)^activations, never below 0.0001: 25% Block with ten activations at 1% leaves 67.8% (`mechanics.theDomeHitMultiplier`, SDK 6.3.0). A hit it blocks sets the activations to none, or with Preservation to at most its level's number. It acts before Defense % and Defense Absolute.
  - `[mechanic, as announced: Tower Tea 2026-12-07]` What resets the activations, more exactly: any hit that costs health on the Tower or the Wall, also one taken only by bonus health (Recovery Package overheal, Wall Fortification) and one that breaks the Wall. Kept: hits stopped by Death Defy, the Energy Shield, Second Wind, Demon Mode or Nuke, hits during invincibility, and enemy misses. A hit that reads 0 only because The Dome blocked it still resets them; they are kept only when Defense Absolute and the other reductions would have brought it to 0 without The Dome. There is no limit to stored activations (block still stops at 99.99%). With Preservation they fall to its amount, not to none. Its labs come "in a future update", no date; it has no Epic Core module of its own yet.
  - `[consensus, untested; read 2026-12-26]` What the community says so far: towerstats' tier list (updated Dec 22) leaves The Dome ungraded and out of its unlock order; its one hands-on post (Dec 8) got the weapon through the random-UW perk on Tier 21, saw about 40% block, and advises trying it that way before spending stones; hiro29 (note.com, Dec 8) advises not unlocking yet, since damage matters more in Mythic, a tenth weapon raises later costs and the labs are unknown. tower-hub's page (verified Dec 12) gives the same prices as the SDK. A player curious about it can keep "Unlock a Random Ultimate Weapon" unbanned for a few runs and read `Damage Blocked/The Dome` in the STATS list: that costs nothing.
  - `[unverified]` Where it ranks. No guide has tested it, and at 3,650 stones for an account that already owns nine, and 18,950 more to max, it competes with UW+ and stat levels. Do not place it in an order as if that were known.
- `[mechanic]` GT and CF deal no damage; never run them through a damage model. UW damage = UW multiplier x core module multiplier x tower damage x crit terms, so tower Damage and the Core module scale every damage UW.
- `[mechanic]` Naming: the catalog calls GT/SL "Bonus" Multiplier and CF "Speed Reduction" Speed.

## 3. Unlock order

Decision rule: get the three economy UWs (GT, BH, DW) first, in whatever order the offers allow, because they multiply coins together and coins buy everything else. After that, pick by what limits the account: Spotlight for more coins, Chrono Field for survival/control, Chain Lightning for damage and tournaments.

- First pick `[consensus]`: take GT if offered; otherwise BH or DW; Spotlight is acceptable but weak early. About 88% of first offers contain at least one of GT/DW/BH/SL (tower-hub). Guides say an unlucky first pick is worth considering a restart on a brand-new account; that is opinion, and only relevant in the first days.
- Farmer order `[consensus]` (tower-hub tier list, Nov 2026): GT, BH, DW, SL, CF, CL, ILM, PS, SM. With strong permanent lab speed, CL fifth and CF sixth or seventh.
- `[older]` order (v25): GT, BH, DW, SL, CL, CF, SM, PS/ILM; CL before SL if you own Dimension Core.
- Tournament-first order `[consensus]` (towerstats UW tier list, Nov 2026): GT, DW, BH, CF, CL, SL. It moves DW ahead of BH and brings CF and CL ahead of SL.
- Last two `[unverified]`: towerstats puts SM before PS; tower-hub puts PS before SM. Neither matters until seven are owned.
- The orders above were written for nine weapons. `[unverified]` The Dome (v30) has no tested place in any of them. An economy-limited account can treat it as a late pick like the other non-economy weapons `[the coach's reasoning]`; a survival-limited one should hear what it does (section 2) and that nobody has measured it. Either way the pick is permanent.
- Disagreements `[unverified]`: second pick BH vs DW (tower-hub's tier guide ranks DW above BH for the second slot, most others BH first); SM ranked sixth by a generic 2026 blog and last by tower-hub. Poison Swamp, ILM and SM are consistently the last three for farmers.
- Reasoning to adapt:
  - GT multiplies coins and cash for every kill in its window; nothing else does both. BH's coin lab reaches x11 on kills inside it and BH also controls enemies, which helps survival. DW's coin lab reaches x2.5 and its cell lab x3, and its health bonus helps eHP builds.
  - `[mechanic]` Spotlight Coin Bonus lab unlocks only at T7 W80 (x3 at max), so SL does nothing for coins before that milestone.
  - CF is the main defensive UW and a tournament staple; CL is the strongest sustained damage UW and scales with tournament play (Dimension Core). Tournament-focused accounts move CL and CF ahead of SL (order above).
- Offers are random, so the practical rule is: among the three shown, take the highest on the list above; if none of GT/BH/DW is shown while missing, take the best remaining rather than waiting (you cannot reroll).

## 4. Stone spending priorities by stage

Rule: unlock before upgrading until GT, BH and DW are owned; then buy sync; then duration/bonus on the coin UWs; damage UWs last. At every step compute the candidate costs with `uw.stoneCost` and compare against the next unlock price.

Stopping points per UW `[consensus]` (towerstats UW tier list, Nov 2026; one site's targets, price each with `uw.stoneCost` before quoting): GT Bonus to about x14.6, then Duration to 30s · BH Size to 50m, then Duration to 30s · DW to 3 effect waves · SL Bonus to about x29, then a second beam · CF Cooldown to 60s · CL Quantity to 5, then Chance to 27.5%. `[unverified]` The Spotlight order is disputed: older guides want three beams and angle before Bonus (S3 below). `[mechanic]` Settle the Angle part with `calc_run spotlight.coverage {args: {quantity, angleDegrees}}`: coverage is capped at 1, and once it is saturated further Angle levels add nothing.

### S0–S1 (0–2 UWs)
- `[consensus]` Save for unlocks. After the first UW a small spend (about 50–150 stones `[older]`) on GT Bonus/Duration or BH Size/Duration is fine while saving for the next unlock. Cheap early levels cost 5–40 stones each `[mechanic]`.
- Never buy cooldown levels yet (section 5).

### S2 (3–4 UWs, GT+BH+DW arriving)
- `[consensus]` If GT or BH is still missing, keep saving for unlocks (through the 6th if needed); if only DW is missing you can start upgrading.
- `[consensus]` With all three: establish a sync (section 5), raise BH Size until it covers the kill zone (about 38–50m for devo farms), GT Bonus and Duration early levels. `[older]` v25 "pre-sync" package: GT Bonus about x9, GT Duration about 27s, BH Size 40m for under 300 stones.
- Leave DW Quantity at 1 until DW is synced `[older]`.

### S3 (5–8 UWs)
- `[consensus]` Deepen the coin engine: GT Duration and Bonus, BH Duration (toward perma BH with the perk), sync tighter ratios, DW Quantity, first Spotlight investment once T7 W80 lab is running (3 beams and angle before bonus `[older]`).
- `[consensus]` Keep unlocking: remaining UWs are the gate to UW+ (all nine before v30; whether v30 now requires The Dome too is not read, so have the player check the UW+ button before planning around it).
- Chrono Field: cooldown and duration toward perma CF if tournaments or survival limit the account (section 6).

### S4 (all nine pre-v30 weapons, starting UW+)
- `[consensus]` First UW+ is GT+ (Golden Combo) for a farming account; see section 9. Then finish perma BH, tight GT/BH sync, Spotlight angle/quantity, CF slow and perma CF.
- Sample allocation `[consensus, one account]` (tower-hub Legend farmer, about 53.5K stones): GT largest, then CF, BH, DW, SL, CL; ILM token; SM and PS zero. It shows the shape (coin UWs and CF first, three damage UWs untouched), not a target.

### S5 (endgame)
- `[consensus]` Remaining UW+ unlocks and levels, Spotlight to full coverage, damage UW stats that the tournament/fleet build uses, assist-module stone sinks. Here stones compete with Bot+ and assist efficiency; rank by the binding goal (coins vs tournament placement).

## 5. Cooldown sync

Rule: GT, BH and DW should fire together, because the coin factors multiply only on kills inside overlapping windows. Any integer ratio works (BH firing 1x, 2x or 3x per GT cycle). Pick the cheapest ratio that the account's next 6–12 months of stones can keep extending, and never buy a single cooldown level that breaks the ratio.

Cumulative stone cost to reach a cooldown `[mechanic]` (from the stone chart; each level is -10s):
- GT (300s base): 250s 230 · 200s 910 · 150s 2,040 · 120s 3,184 · 100s 4,700.
- BH (200s base): 150s 230 · 100s 910 · 50s 2,040.
- DW (300s base): 250s 200 · 200s 800 · 150s 1,800 · 100s 3,450 · 50s 8,850.

Common sync shapes (BH : GT : DW), total stones from untouched cooldowns `[mechanic]` arithmetic:
| Target | Stones | Note |
|---|---|---|
| 150 : 300 : 300 | 230 | BH twice per GT/DW cycle; cheapest sync |
| 100 : 300 : 300 | 910 | BH three times per cycle |
| 200 : 200 : 200 | 1,710 | natural 1:1:1, the classic "3:20" sync |
| 100 : 200 : 200 | 2,620 | |
| 50 : 300 : 300 | 2,040 | BH at floor |
| 50 : 200 : 200 | 3,750 | pairs with Golden Bot at 100s `[consensus]` |
| 100 : 100 : 100 | 9,060 | 1:1:1 at GT's floor |
| 50 : 100 : 50 | 15,590 | every cooldown at its floor (2:1 GT:BH) |

- `[mechanic]` Floors on stones: BH 50s, DW 50s, GT 100s. Four bots floor at 50s (ladder 75s plus the cooldown lab's -25s); Flame Bot floors at 5s. So the end state is a 2:1 relationship with Golden Bot able to match BH/DW.
- Which path `[unverified]` — real disagreement between eras and sites:
  - `[older]` v23–25 guides: 1:1:1 at 200s, "never touch BH cooldown", sync GT to BH first then DW; do not use multiples.
  - tower-hub (2026): start with 230 stones on BH for 150:300, then step down in matched pairs (140:280, 130:260...), "cooldowns are usually the more important investment".
  - towerstats (2026) lists "cutting BH to 150s before syncing GT" as a mistake because matching GT to a 150s BH costs 2,040 instead of 910.
  - Resolution for the coach: both are arithmetic. If the plan is 1:1:1, leave BH at 200 and spend 1,710. If the plan is an integer ratio, 230 stones gets a working sync immediately and every later step must lower GT and DW by twice what BH drops. State the chosen target, compute the full path, and check current cooldowns in the save before recommending any cooldown level; an account that already has off-ratio cooldowns needs the cheapest path to the nearest ratio, not the textbook one.
- Buying cooldown `[consensus]`: buy all levels needed for the next ratio at once (save up), not one at a time, so the account is never sitting off-sync.
- GT duration vs BH duration `[consensus]`: keep GT duration at least BH duration (older guides: BH + 12s to cover the BH duration perk) so GT is active for the whole BH hold.
- Multiverse Nexus (MVN, core module) `[consensus]`: forces GT, BH and DW to share one cooldown (their average, plus an offset that improves with rarity: positive seconds at Epic/Legendary, about zero at Mythic, negative at Ancestral `[older]` figures +20/+10/+1/-10s; re-derive from module data before quoting). It is a way to be synced without buying cooldowns, called "training wheels" by the wiki; tower-hub estimates it becomes a small loss at the very end game. It occupies the core slot, which damage builds want for Dimension Core. tower-hub's footguns page (29 Jul 2026) treats it as a stopgap: it adds seconds to the averaged cooldown below Mythic, so the goal remains a natural sync of 3:20 (200s) or better bought with stones.
- Galaxy Compressor (generator module) `[consensus]`: each recovery package collected cuts UW cooldowns (10–20s by rarity; not Poison Swamp). It makes cooldowns variable, which is how GT and BH reach permanent uptime late; `[mechanic]` v28.3.x made DW effect waves behave consistently with it.
- Bots `[mechanic]`: bot cooldown labs are permanent. Decide Golden Bot's target cooldown from the UW cycle (for example 100s or 120s against a 200s or 240s cycle) before researching.
- Cost of being unsynced `[consensus]`: tower-hub estimates most coin income depends on GT and BH being active together; treat exact percentages as illustrative. The battle-report check is in `account-assessment.md`.

### When Black Hole is not owned yet (GT + DW only)

- Judgement call, state both sides. For matching Death Wave's cooldown down to Golden Tower's when DW sits
  above GT: cooldowns only ever go down and the end-state sync has DW well below its starting value, so
  those DW levels are not wasted in the long run, and they are cheap. Against: every stone spent now
  delays the Black Hole unlock, and the coin gain from a GT/DW match alone cannot be quantified (next
  point). `[consensus]` leans to unlocking first when the unlock is close and taking the cheap match when
  the unlock is months away — give the player the cost in weeks of delay and let them choose.
- `[consensus]` Hold Golden Tower cooldown levels until Black Hole is owned, so the three can be brought to
  a common ratio together rather than re-buying around a number chosen for two.
- `plan_effective_path` does not value a UW the account does not own, so an unlock-versus-upgrade decision
  has to be argued from these references; say that it is reasoning, not calculator output.
- `[unverified]` How long a Death Wave tag lasts and whether its coin bonus needs the kill inside the GT
  window is not in the SDK oracle. Do not quote a coin gain for a GT/DW match; say the direction is right
  and the size is unknown.
- `[mechanic]` The Death Wave health bonus raises max health by a share for every enemy killed while
  Death Wave's effect is active, starting at x1 each battle; the Death Wave Health lab sets only its cap,
  x(5 + 0.25 × level), x9.5 at level 18 and x12.5 at 30 (SDK 4.0.0, read on the Health pop-up at
  v29.2.3: x1.98 at wave 61 and x9.42 at wave 2,103 of one Tier 7 battle at lab 18). So the lab pays
  only on runs long enough to reach the cap, and more DW quantity or uptime early in a run fills the bonus
  sooner. Each kill adds the lab text's 0.05%, and every **skipped** wave adds the last wave's whole gain again
  (v30.0.2 game files), so the share per kill is 0.05% ÷ the share of waves played: 0.0626% measured on Tier 7 with a
  fifth of waves skipped, 0.5% in Gold tournaments with nine in ten skipped. More Wave Skip therefore fills it faster.
  Price it with `mechanics.deathWaveHealthMultiplier`, the rate from `deathWaveHealthBonusPerTaggedKill` with the
  run's `waveSkipShare` (SDK 5.0.0).
- Stone income for "how many weeks until the next unlock" comes from the reward table in
  `meta-tournaments.md` § 3 (complete, from `TOURNAMENT_REWARD_ROWS`) and the weekly mission track
  (`DAILY_MISSION_WEEKLY_REWARDS`), plus the account's own league history (`readTournamentsFromSaveRoot`) —
  cross-check against lifetime stones earned ÷ account age, and give the range.

## 6. Perma targets

"Perma" is community shorthand for duration at least equal to cooldown `[mechanic]` relationship, `[consensus]` goal. It is defined only for UWs that have both stats: BH, GT, CF, PS. P + initials composes (PBHGT = both permanently up). `[mechanic]` Since v29.1 a UW with full uptime (GT, CF, BH, PS) fires immediately at run start.

- PBH (perma Black Hole) `[mechanic]` arithmetic: stones max duration 38s; the Black Hole Duration perk adds 12s; cooldown floor is 50s. So 38 + 12 = 50: perma BH needs max BH Duration (5,392), max BH Cooldown (2,040) and the perk each run, or else duration substats / Galaxy Compressor / MVN to close the gap without the perk. There is no BH duration lab. Size matters too: a permanent hole only helps if it covers where enemies die.
- Perma GT / PBHGT `[mechanic]` arithmetic: stones max duration 53s + Golden Tower Duration lab 20s = 73s against a 100s cooldown floor. GT cannot be permanent from stones and labs alone; the remaining gap is closed by cooldown reduction (Galaxy Compressor packages, GT cooldown substat, Ancestral MVN) or duration substats `[consensus]`. `[unverified]` tower-hub pages disagree with each other on the endgame cycle (73s every 100s vs an 88s cycle with 80s duration). Treat PBHGT as a late (S4–S5) module-dependent target.
- PCF (perma Chrono Field) `[mechanic]` arithmetic: stones duration up to 40s + Chrono Field Duration lab up to 30s (+5s perk) against a 60s cooldown floor. Reachable from stones and lab alone, for example cooldown 60s (1,506 stones) with stone duration 30s and a maxed lab. `[consensus]` CF does not stack on re-trigger. PCF75 / PCF90 add the slow threshold (section 7). `[consensus]` Legend "UW Durations" battle condition shortens durations, so tournament PCF needs margin.
- PPS (perma Poison Swamp) `[mechanic]`: duration 30s to 100s vs cooldown 125s to 50s; the cheapest perma of the four.
- DW has no duration stat; "perma DW" in guides means effect waves filling the whole cooldown `[consensus]`, which is a Quantity question.

Always compute: current duration (stones + lab + perk + substats) vs current cooldown (stones, modules), then price the cheapest stat that closes the gap with `uw.stoneCost`.

## 7. Quantity and threshold breakpoints

- Death Wave Quantity `[mechanic]`: 1 to 5 from stones; steps cost 200, 500, 850, 1,400 (2,950 total). +1 from the DW perk; module substat quantity floors (no partial credit). `[consensus]` DW3–DW5 are the named targets; more waves means longer tag coverage for the coin/cell bonus, and Kill Wall (DW+) does nothing with a single effect wave. `[unverified]` tower-hub quotes a total cap of 9 waves with substat and perk and gives two different stone costs on the same page; trust the chart above.
- Spotlight Quantity `[mechanic]`: 1 to 4; steps cost 375, 850, 2,500 (3,725). Angle 30 to 90 degrees per beam, so four beams at 90 degrees cover the full circle ("floodlight" `[consensus]` term). `[consensus]` Three beams at about 35–45 degrees before pushing Bonus; SL4 and wide angle are late targets because Angle is the most expensive SL stat.
- Chain Lightning Quantity `[mechanic]`: 1 to 5 for 655 stones total; the cheapest strong upgrade on any damage UW. `[consensus]` Order Quantity, then Chance, then Damage. Chance also drives Smite (CL+).
- Smart Missiles Quantity `[mechanic]`: 5 to 20 (6,966); perk adds 4. No community breakpoint found.
- ILM Quantity `[mechanic]`: 3 to 6 for 425 stones.
- Chrono Field slow `[mechanic]`: 75% is the stone maximum; 90% is the hard cap and needs other sources (substats); slow sources multiply. Targets CF60 / CF75 / PCF90 are `[consensus]`.

## 8. Trap stats and common mistakes

- `[consensus]` Off-ratio cooldown levels on GT/BH/DW (permanent desync). The single most expensive UW mistake.
- `[consensus]` Stones into SM, PS or ILM stats on a farming account before the coin UWs and CF are developed. Their damage ladders are the most expensive in the game (20K–30K each `[mechanic]`).
- `[consensus]` DW Damage beyond what the health bonus needs: DW pays through tags, not damage.
- `[consensus]` Spotlight before GT/BH/DW are developed, or before T7 W80; SL Bonus before beams/angle.
- `[consensus]` GT Bonus vs Duration: bonus levels are cheap early and should not be skipped, but uptime (duration and cooldown) is what compounds with BH; the last GT Duration levels are very expensive (final three levels cost about 4,500 `[mechanic]`).
- `[consensus]` BH Size too small for the build (enemies die outside it) or too large for a devo farm that wants a tight kill zone.
- `[consensus]` BH Damage lab and bot cooldown labs (irreversible labs that interact with UW plans); see `meta-workshop-labs.md` section 10.
- `[consensus]` CF heavy investment before the coin engine is running, on a pure farming account. Tournament-first accounts reverse this.
- `[consensus]` Buying UW+ on an undeveloped UW (GT+ scales with kills inside a long GT window; CL+ with CL Chance).

## 9. UW+ (Ultimate Weapon Enhancements)

- `[mechanic]` One per UW, unlocked and levelled with stones, separate from the three base stats. Requires every UW owned `[consensus source; consistent with SDK]`: all nine before v30; whether The Dome is now part of that gate is not read (`next_unlocks` still says nine at SDK 6.9.0, which is the old wording, not a reading of v30). Unlock price is positional: 500, 625, 750, 975, 1,250, 1,650, 2,200, 2,900, 3,800, 4,800 (19,450 for all ten; 14,650 for the first nine), then a level ladder per ability.

| Shorthand | Ability | Effect | Stones to max levels |
|---|---|---|---|
| GT+ | Golden Combo | Combo +1 per kill while GT is active; when the window ends pays extra cash and coins, exponential in the combo count. The only UW+ that pays currency | 20,070 |
| BH+ | Consume | At the end of a BH activation deals a % of wave HP to affected enemies | 19,050 |
| DW+ | Kill Wall | Each effect-wave hit amplifies DW damage for that activation | 19,050 |
| CF+ | Chrono Loop | Enemies in the field spiral/orbit instead of approaching directly | 16,350 |
| SL+ | Light Range | Converts Damage/Meter into bonus damage for enemies in the beam | 37,050 |
| CL+ | Smite | Each zap rolls CL Chance to deal a % of wave HP; capped at 100 hits per enemy | 12,650 |
| SM+ | Cover Fire | Fires an extra missile every N seconds (13s down to 2s) | 12,650 |
| PS+ | Death Creep | Large multiplier on swamp damage per tick | 23,800 |
| ILM+ | Charged Mines | Mine damage charges per second until detonation | 18,570 |
| Dome+ (v30) | Preservation | When The Dome is hit it keeps up to level + 1 of its activations instead of losing all (1 at level 0, 11 at level 10) | 13,750 (10 levels, 250 rising by 250 to 2,500; free for an account given The Dome in its beta, which the calculators do not know) |

- `[mechanic]` Golden Combo scales with kills during the GT window (density, kill speed, GT duration), not with GT Bonus; payout lands when the window ends.
- When to unlock `[consensus]`: only after every UW is owned, a working sync and decent GT uptime. Order for farmers: GT+ first, then CF+ for control; Legend-tournament guidance: GT+, CF+, then SL+ once Spotlight coverage is wide. towerstats and tower-hub (Nov 2026) put Chrono Loop (CF+) or Smite (CL+) first for an account whose goal is tournament rank. tower-hub logged Golden Combo at 46% of coins on one Legend account; that is one account, not a rate to promise. No fuller community ranking was found `[unverified]`.
- From SDK 6.9.0 `plan_effective_path {family: "economy", variant: "stone", savePath}` prices GT+ beside the other coin stats once every weapon is owned: its level 0 step is the unlock. Older servers leave it out without saying so. Use the order as a check on the consensus above, not in its place.
- Cost discipline: the first UW+ unlock is 500 but its levels start at 300–400 each; compare each level with base-stat purchases using `uw.stoneCost`.

## 10. How labs, perks, modules and cards touch UWs

- Labs `[mechanic]`: GT Bonus +3.75 and GT Duration +20s; BH Coin Bonus x11, Extra Black Hole, BH Disable Ranged Enemies, BH Damage (trap); DW Coin Bonus x2.5, DW Cells Bonus x3, DW Health; SL Coin Bonus x3 (T7 W80), Spotlight Missiles; CF Duration +30s, CF Reduction %, CF Range (the one lab that can be switched off), CF Damage Reduction; CL Shock labs, Chain Thunder, Lightning Amplifier; Missile Amplifier/Barrage; Swamp stun/radius/rend; ILM stun/radius. No lab reduces GT/BH/DW cooldown.
- The random-weapon perk ("Unlock a Random Ultimate Weapon") `[unverified, wiki read 2026-12-30]`: the weapon it gives comes part-upgraded, worth 700 to 2,426 stones by weapon (Golden Tower x9, 30 s, 230 s cooldown; Black Hole 50 m, 20 s, 130 s), without its UW+ and without its labs, though module substats count. `save.findGrantedUltimateWeaponStats` has the table (SDK 6.8.0); The Dome is not in it. A run that shows tags, hits or coins for a weapon the account did not own when it was played got it from this perk: do not read them as the account's own.
- Perks `[mechanic]`: one per owned UW, quantity 1, unaffected by perk labs: GT Bonus x1.5, BH Duration +12s, +1 DW wave, CF Duration +5s, SL Damage Bonus x1.5, CL Damage x2, +4 Smart Missiles, Swamp Radius x1.5, extra set of Inner Mines. v30 added a tenth, The Dome Cooldown -20% (index 29; in the SDK's perk catalog from 4.6.0). "Unlock a Random UW" grants a semi-upgraded UW for the run (its labs do not apply; substats do). Perks are per run, so a perma target that needs a perk is not perma until the perk is drawn.
- Modules `[consensus]`, values in `meta-modules-cards.md`: Multiverse Nexus (sync), Galaxy Compressor (cooldown cuts), Dimension Core (CL shock), substats for UW duration/cooldown/quantity (quantity floors `[mechanic]`), Magnetic Hook (ILMs fire at bosses and fleets `[mechanic]`), Tactical Barrage (SM). The Core module multiplier applies to all UW damage `[mechanic]`.
- Cards `[mechanic]`: Ultimate Crit card lets flat-damage UWs crit using the workshop Critical Factor; it does not affect %-health damage. It rolls for Chain Lightning, Smart Missiles, Inner Land Mines, Poison Swamp and Death Wave; its **mastery** adds chance for Chain Lightning only (game files).
- Swamp Rend labs `[mechanic, game files]`: each level of Additional Enemies adds one enemy type, in the order Ranged, Fast, Tank, Protector, Boss, Vampire, Scatter's children, Scatter, Saboteur, Commander, Overcharge. **Rays never take it**, though the wiki and the lab's text give them level 8.
- Dissonance `[mechanic]`: a UW-off Dissonant Run earns up to x5 UW damage on that tier; Saboteur fleets temporarily reduce a UW's main stat.

## 11. What v27–v30 changed

- `[mechanic]` v27.0.6: extra UW+ levels `[unverified]` (search snippet). v28: Dissonant Runs can disable the UW tab; Bot+ unlocks cost stones; Echoing Shot affects UW projectiles. v28.3: more stone levels for Spotlight+, SM/ILM/PS Damage and Spotlight Bonus; Magnetic Hook change. v28.3.2: Kill Wall amplifier fix. v29: presets switched without a respec (UWs are not part of any respec), Legend stones per rank reduced, Tactical Barrage. v29.1: full-uptime GT/CF/BH/PS fire at run start. v29.2: UW selection preview and cancel; Smite capped at 100 hits as intended. v30.0.1 stopped Chain Lightning taking the Super Tower mastery twice during Super Tower, and v30.0.2 put it back: the double application is intended for now, so do not discount it. v30: The Dome and Preservation; a tenth rung on both unlock ladders (3,650 and 4,800); the Golden Tower guarantee; Smite counted on its own row in the in-run stats; Smart Missiles no longer fire outside their cooldown at the start of a battle; Spotlight Missiles no longer miss while Chrono Field+ is active; UW upgrades count for the "Buy 1 workshop upgrade" daily mission.
- Older guides get wrong: "never touch BH cooldown / only 1:1:1 at 200s" (integer-ratio syncs and perma BH are now standard advice), UW+ costs and level counts, the absence of Bot+ and assist modules as stone sinks, and any stone totals for SL, SM, ILM, PS written before v28.3.
