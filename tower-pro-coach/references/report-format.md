# The full coaching report

Read this when you write a full account review. A short question gets a short answer instead (SKILL.md, "Quick
questions" and Step 8).

**Before you write**, check that this session opened `account-assessment.md`, `sdk-accuracy.md`, `footguns.md` and at least
one `meta-…` file for the moves you are about to recommend. Open any that is missing now: advice without them is generic,
quotes figures known to be off, or misses that a move is permanent.

## Contents
1. Template
2. What each block needs
3. Pricing every move
4. Presets and permanence

## 1. Template

```markdown
# Tower coaching report — <date>

**Account at a glance** — stage, farming tier and median coins/hr + cells/hr, best tier/wave, tournament league,
the one-line diagnosis naming the single bottleneck.
<one line on versions: export date and game version, and the version these notes are checked against>

## Since last time
What changed, which earlier advice was followed, whether it paid off.

## Do these now
1. **<the move, exactly>** (<Workshop preset, if it is a Workshop buy>). Why it is the best use of that resource
   now. Cost: <price, and how long at current income>. Expect: <effect>. ⚠ Permanent, if it is.

## Save toward
- **<currency>**: <target>, <price>, <have / short by>. ⚠ Permanent, if it is.

## Lab queue
| Slot | Lab and level | Starts | Finishes (local time) | Coins to have ready | ⚠ |

## Stop / avoid
## Run review
## Gaps and open questions
```

## 2. What each block needs

- **Account at a glance**: the versions line is there even when the two are the same ("your export is v29.2.3; my notes
  are checked against v30.0.2").
- **Since last time**: only when a previous snapshot exists. Report every open item of the advice log.
- **Do these now**: one to three moves. Three is the ceiling. An optional or conditional extra ("if you'd rather…", "a
  cheap move to consider") is not a fourth entry: put it under "Save toward" for its currency, marked optional.
- **Save toward**: one line per currency that has a clear next target: stones, gems, coins, medals, cells, keys, bits,
  shards.
- **Lab queue**: what should run in each slot, in order, from `labSchedule` when the plan ran.
- **Stop / avoid**: what the account does now, or is tempted to do, that wastes resources, with the reason.
- **Run review**: how the last runs end, damage mix, any setting or preset worth changing.
- **Gaps and open questions**: what the export could not tell you, and what you need the player to confirm. With no goal
  in the profile, the last line asks for the goal and the spending, once. A forecast the advice rests on is logged
  (`advice_log.py forecast`) and said with the model's record on this account when it has one.

## 3. Pricing every move

- **Every move states its cost in words**, even when it is nothing: "Cost: free", "Cost: one 4-hour run with almost no
  coins", or for a lab "Cost: 3.2B coins and 5.1 days in the slot" from the calculators. A move without a stated cost
  reads as unpriced. The same holds for every coin, stone or lab target under "Save toward".
- **A figure, not a word.** "Cheap", "almost nothing" or "under a day" is not a price: "40 coins for level 1, 262K coins
  and 6.4 days to level 20". "I didn't price X" is not acceptable for anything an SDK calculator can price.
- **A move that is several purchases prices each one** (a build switch, "fill the idle lab slots"): name the labs with
  their coins and days, and the workshop levels a new build raises (`meta-farming-builds.md`, "Pricing a build switch").
- **A lab is priced over the whole run of levels.** "Level 1 costs 40 coins" alone reads as unpriced: name the level to run
  it to and price that in coins and days.
- **"Set X to 0" on the current workshop is a respec.** Give its price: the Workshop Respec lab if not researched, and the
  150 gems (the lab's own text; less with the Vault's discount). Doing it in another Workshop preset avoids the respec
  but is not free either: that preset starts empty and pays for its own levels and unlocks, and each switch moves the
  difference in coins spent (`meta-workshop-labs.md` § 6).
- **A build's workshop set-up**: price each stat it raises with `workshop.accountCoinCostBetween` (`savePath`). It is
  usually cheap, and the player wants to know that. Pass `stat` as `readWorkshopFromSaveRoot` keys it (`"Orb Speed"`,
  `"Shockwave Frequency"`, `"Thorns"`, `"Defense Percent"`).
- **A `null` price** means the name is wrong or the target is past the stat's last level: check the reader's key, and for
  "to max" use `workshop.upgradePrice {stat, fromLevel, count: 1000}`, which sells only the levels that exist and returns
  `toLevel` with the coins.
- **A guide that gives a value instead of a level** ("Shockwave Size 0.8", "Thorns 49%") is turned into a level with
  `workshop.statValue {stat, level}` first (`meta-farming-builds.md` § 3 has the Shockwave Size ladder).
- **A lab that `plan_spending` leaves unranked**, or marks as possibly locked behind a milestone, still has a price:
  `lab.coinCostBetween` and `lab.durationDaysBetween` price any lab whatever its gate (GT Duration 0→5: 16.2M coins, 12
  days). Quote that and add "check it is unlocked".
- **A workshop feature that may still be locked** (Orbs, Shockwave, the Wall) is priced from `next_unlocks` (its tab's next
  unlock), not left as "check it is unlocked".

## 4. Presets and permanence

- **Every Workshop level, enhancement or unlock names the preset it is for** ("Farm preset: Health 3,700 to 3,770"), in
  every section, whenever the account has presets. If that preset is not the one in use, add the switch: what it costs or
  gives back, from `workshop_presets.py`, and that the game allows it only between runs and only with the whole price in
  hand (`meta-workshop-labs.md` § 6). A player who reads "raise Health" with the other preset on screen buys it in the
  wrong one.
- **Every permanent purchase carries its own ⚠ on its own line**, in every section: each lab, each UW unlock, each UW stat
  level. In a table every permanent row has it, or the table has a "Permanent" column. The player may act on "Save toward"
  months after reading the rest. A warning on a block's heading or last line covers only that line.
