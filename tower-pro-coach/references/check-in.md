# Check-in: what is due in the next day

Game version: the pin in `version.md`. Written 2026-12-27 (skill 1.15.0) from one account's coaching log: of its 173
entries most were short sessions between runs, and the advice that moved the account was time-bound. "Start the overnight
run" was its first item on 2026-11-21 and was still being skipped a month later: one day of pushes brought 2.85B coins
against about 200B on a farming day.

Read this for "just exported, what now?" (`SKILL.md`, "Check-ins"). A check-in answers one question: what should the
player do in the game in the next day, and in what order. It ranks no purchases and repeats no review.

## Contents
1. What to read, and when each thing is due
2. The order of the answer
3. Traps in reading "due"
4. When a check-in is not enough

---

## 1. What to read, and when each thing is due

| What | Read | It is due when |
|---|---|---|
| The tower is in no run | `readCurrentRunFromSaveRoot.roundActive`, `readCurrentRunProgressFromSaveRoot`, the newest `battleDate` in `battle_history` | No round is active. The tower has been idle since the newest `battleDate` (a run's end) at the latest. `roundActive: null` means the export does not say: give the hour the last run ended and tell the player to start one unless it is already running. Say the hours, and what the last three farm runs earned and how long they took, so the player sees what an idle night costs. |
| An idle lab slot | `readLabsFromSaveRoot.activeQueue[]` | `active: false` on a slot below the owned count (`labsUnlocked + 1`), and `hasActiveQueueData` is true. Name the lab to start from the open advice or `plan_spending`'s `labQueue`, with its coins, its days and that it is permanent. |
| A lab finishing | `activeQueue[].remainingSecondsWithSpeedUp`, less the export's age | Within the day. If the slot auto-continues (§ 3), the next level takes its coins by itself: price it (`lab.coinCostBetween`) and say what must be left in the bank. If it does not, the slot goes idle at that hour unless the next lab is started by hand. |
| A boost lapsing | `activeQueue[].speedUp`, `speedUpRemainingSeconds` | Within the day. Give the hour, the renewal's price in cells (`boostPolicy`, or the profile's `boostPrices`) and whether the cell balance and a day's cell income cover it. |
| A tournament | `readTournamentsFromSaveRoot` `{joined, playing, records[]}` | One is open and not joined, or joined with no result. Give the league's stakes from `meta-tournaments.md` § 3 (what a rank pays, where demotion starts) and the last result in that league. |
| An event ending | `readEventsFromSaveRoot`, `readEventShopFromSaveRoot` | The export does not date an event's end: say so and give the date only when the player or an earlier note did. Name unspent medals and an `earnTrack` relic within reach. |
| A run in progress | `readCurrentRunProgressFromSaveRoot` | Nothing is due. Say where it is (tier, wave, hours, coins so far) and when it is likely to end from the median run length. |
| Coins for what is coming | `readCurrenciesFromSaveRoot`, `plan_spending.labSchedule` | The labs that start in the day need more than the balance: say which goes short and when. |

`plan_spending {survival: false}` answers in seconds and is enough here: `forecast.uptime` (hours a day in a run),
`labSchedule` (each slot played forward in the player's `timeZone`) and `boostPolicy` (a boost per slot that the cell
income keeps up). Pass the profile's `boostPrices` when it has them.

## 2. The order of the answer

1. What is costing the player now: a tower in no run, an idle slot. One line each, with what it costs.
2. What falls due, by the clock, in the player's time zone ("5:11 AM: the boosts on slots 2 to 5 lapse, 20,160 cells
   each at 3x"). Without a `timeZone` in the profile, give UTC, say so, and store the zone once it is known.
3. What changed since the last session, only where it settles an open item ("#63 done: Coin Bonus enhancement 8 bought").
4. Nothing else. Open advice the export does not touch is not repeated; a purchase that is not due is not raised.

About 120 words. Every purchase named has its price, and a lab or a UW level its permanence sentence.

## 3. Traps in reading "due"

All measured on one account, builds 1301 to 1330; say "as seen on one account" where it matters.

- **A lab's time left is at the slot's own speed.** `remainingSeconds` and the Labs screen both show the time left with no
  cell boost; a boosted lab finishes sooner. Quote `remainingSecondsWithSpeedUp` (`save-readers.md` § 4).
- **Auto-continue.** The round-arrow icon left of a lab's progress bar: when it is on, a finished lab starts its next level
  by itself and takes the coins. The export does not show the icon. Ask once which slots have it on, and note the answer.
  A slot without it sits idle after its lab, however much is in the bank.
- **`roundsStarted` is no sign of a run in progress.** Use `roundActive`.
- **`earnedThisCycle.cells` counts cells spent on boosts as cells earned.** For cell income use the run list
  (`cellsEarned` a run) or `forecast.cellsPerDay`, not that field.
- **A tournament still open reads wave 1, rank 0.** The record fills in after the tournament ends; the rank cutoffs are
  only on the in-game leaderboard (`meta-tournaments.md` § 1).
- **A Workshop preset switch moves coins.** A balance that fell or rose between two exports with another preset in use is
  the switch, not spending or income (`meta-workshop-labs.md` § 6).
- **The export is a moment.** Subtract its age from every timer, and say the time it was written.

## 4. When a check-in is not enough

Take the full path (`SKILL.md` Step 2) when the diff shows something the open advice did not expect (a new weapon, a
league change, income that stepped), when the player asks what to buy next and no open item answers it, or when the last
full review is more than about two weeks old: say that one is due and offer it, after the check-in's answer.
