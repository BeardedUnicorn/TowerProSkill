# Check-in: what is due in the next day

Game version: the pin in `version.md`. Written 2026-12-27 (skill 1.15.0) from one account's coaching log: of its 173
entries most were short sessions between runs, and the advice that moved the account was time-bound. "Start the overnight
run" was its first item on 2026-11-21 and was still being skipped a month later: one day of pushes brought 2.85B coins
against about 200B on a farming day. Rewritten the same day for SDK 6.7.0 (skill 1.17.0), whose `whats_due` tool does
the reading in one call; it was run on that account's export and on the evals' made-up one.

Read this for "just exported, what now?" (`SKILL.md`, "Check-ins"). A check-in answers one question: what should the
player do in the game in the next day, and in what order. It ranks no purchases and repeats no review.

## Contents
1. The call
2. Reading the answer
3. The order of the coach's answer
4. Traps in reading "due"
5. Without `whats_due` (a server older than 6.7.0)
6. When a check-in is not enough

---

## 1. The call

`whats_due {path, snapshotsDir, timeZone, boostPrices}` (SDK 6.7.0). Read-only, a few seconds, no survival model.

- `snapshotsDir`: the player folder (and TowerCollect's export folders when there are any). It adds runs older than the
  export's thirty and shows which Workshop preset was last in use.
- `timeZone` and `boostPrices` from the profile. Without a zone the local times are UTC and a warning says so; without
  prices the wiki's are used and `boosts.pricesVerified` is false.
- `horizonHours` is 24 unless the player asks further ahead (at most 168).

It says what is due and what it costs. It never names a lab to start or a purchase to make: that comes from the open
advice, or from `plan_spending {survival: false}` (`labQueue`), which answers in seconds too.

## 2. Reading the answer

Every time is `{utc, local, hoursFromNow}`; quote `local`. A negative `hoursFromNow` has already passed.

| Field | What it holds | What to say |
|---|---|---|
| `export {at, ageHours}` | When the export was written. Every timer is counted from it | The time it was written, once. What was done in the game since is not in it. |
| `tower.state` | `running`, `idle`, or `unknown` (the export carries no round flag) | `idle`: `hoursSinceLastRun`, and from `recentFarmRuns[]` what an idle night costs. `unknown`: the hour the last run ended (`lastRun.endedAt`), and to start one unless it is already running. `running`: where it is (`run.tier`, `wave`, `realHours`, `coinsSoFar`) and `run.likelyEndsAt`, the median length of `likelyEndRuns` full farm runs. |
| `tower.run.dissonant`, `dissonanceDisables` | A Dissonant round and the tab it goes without | Its `coinsSoFar` is not income and it has no likely end. Say which tab is off. |
| `labs.idleSlots[]`, `labs.slots[]` | Each slot: `state`, `lab`, `toLevel`, `finishesAt` (the slot's boost counted), `finishesAtUnboosted` (what the Labs screen shows), `nextLevel {level, coins}` | An idle slot first. For a lab finishing inside the horizon: the hour, the next level's coins, that research is permanent. `slot` counts from 1 as the Labs screen does; `plan_spending` counts from 0 (`slotIndex`). |
| `boosts` | Each boost's `multiplier` and `lapsesAt`, a renewal's `cellsPerDay`, and `renewalsDue {slots, cellsForADay, coveredByBalance, coveredByDayIncome}` against `cells` and `cellsPerDay` | The hour each lapses and what renewing costs. When the day's renewals are not covered, say which slots to drop to a cheaper boost: the labs worth least per slot-hour (`boostPolicy` in `plan_spending`, or the open advice). |
| `tournament` | `league`, `joined`, `playing`, `open`, `lastResult`, `lastOpenedAt`, `nextOpensAt`, `promotesAtOrAbove`, `demotesAtOrBelow` | When the next one opens, the last result in the league and the ranks that promote and demote. It cannot say whether one is open to enter now. |
| `event` | `name`, `medalsThisEvent`, `medalsUnspent`, `eventPassHeld`, `earnTrackOpen[] {relic, medals, medalsShort, reached, needsEventPass}`, `startedAt`, `endsAt` | Unspent medals, a relic within reach, and the end when the horizon reaches it. `endsAt` is counted from the event's number at a fortnight an event; it is null, and `unknown` asks, when the event's own record does not fit. |
| `coins` | `balance`, `labStarts[] {lab, toLevel, startsAt, coins, coveredByBalance}`, `needed`, `shortBy`, `workshopPreset {inUse, lastSeen, switched}` | What the horizon's lab starts need against the balance, and which goes short. `switched: true` means the balance moved with a preset switch, not by spending. |
| `due[]` `{kind, at, slot, what}` | Everything above in order: what is already so (`at: null`), then by the clock. Kinds: `tower-idle`, `tower-unknown`, `lab-slot-idle`, `tournament-joined`, `relic-reached`, `run-likely-ends`, `lab-finishes`, `boost-lapses`, `tournament-opens`, `event-ends` | This is the spine of the answer. |
| `unknown[]` `{topic, what, ask}` | What no export carries: `round-active`, `auto-research`, `boost-auto-renew`, `boost-prices`, `lab-queue`, `event-end`, `tournament-cutoffs`, `tournament-entry` | Ask what bears on today's answer, once, and keep it (`advice_log.py note`): do not ask again what a note already says. |
| `warnings[]`, `notes[]` | What the reading could not do | Carry a warning that changes the answer. |

One account, 2026-12-27: five slots at 3x came to 100,800 cells a day against about 70,000 earned, so
`coveredByDayIncome` was false and the answer was which slot to take down to 2x.

## 3. The order of the coach's answer

1. What is costing the player now: a tower in no run, an idle slot, a relic reached and not claimed. One line each.
2. What falls due, by the clock, in the player's time zone ("5:11 AM: the boosts on slots 2 to 5 lapse, 20,160 cells
   each at 3x"). Without a `timeZone` in the profile, give UTC, say so, and store the zone once it is known.
3. What changed since the last session, only where it settles an open item ("#63 done: Coin Bonus enhancement 8 bought").
4. Nothing else. Open advice the export does not touch is not repeated; a purchase that is not due is not raised.

About 120 words. Every purchase named has its price, and a lab or a UW level its permanence sentence.

## 4. Traps in reading "due"

Measured on one account, builds 1301 to 1330; the tool handles the first four, and they still bite without it.

- **A lab's time left is at the slot's own speed.** `remainingSeconds` and the Labs screen both show the time left with no
  cell boost; a boosted lab finishes sooner. `finishesAt` counts the boost and assumes it is not renewed.
- **A tournament still open reads wave 1, rank 0** until it ends; the tool reports it as open. The rank cutoffs are only
  on the in-game leaderboard (`meta-tournaments.md` § 1).
- **A Workshop preset switch moves coins.** A balance that fell or rose with another preset in use is the switch, not
  spending or income (`meta-workshop-labs.md` § 6).
- **`earnedThisCycle.cells` counts cells spent on boosts as cells earned.** The tool's cell income is the forecast's,
  from the cells full farm runs recorded.
- **Auto Research** (the round-arrow icon left of a lab's progress bar; earlier notes of this skill call it
  auto-continue). On, a finished lab starts its next level by itself and takes the coins; off, the slot sits idle,
  however much is in the bank. The export does not show it: `coins.labStarts` assumes it is on for every slot. Ask once
  which slots have it on, and note the answer.
- **A boost may renew itself.** Then it does not lapse: it takes the cells. The export does not say; ask once.
- **Hours a day leave Dissonant runs out** (SDK 6.7.0), so `coinsPerDay` and `cellsPerDay` are what farming brings.
- **`roundsStarted` is no sign of a run in progress.** `tower.state` is.

## 5. Without `whats_due` (a server older than 6.7.0)

Make the readings yourself, in parallel: `readCurrentRunFromSaveRoot` (`roundActive`; null means the export does not
say), `readCurrentRunProgressFromSaveRoot`, the newest `battleDate` in `battle_history` (a run's end),
`readLabsFromSaveRoot` (`activeQueue[]`: an idle slot is `active: false` below the owned count, `labsUnlocked + 1`; a
finish is `remainingSecondsWithSpeedUp` less the export's age; a boost is `speedUp` with `speedUpRemainingSeconds`),
`readCurrenciesFromSaveRoot`, `readTournamentsFromSaveRoot`, `readEventsFromSaveRoot`, `readEventShopFromSaveRoot`, and
`plan_spending {survival: false, timeZone, boostPrices}` for `forecast.uptime`, `labSchedule` and `boostPolicy`. Price a
lab's next level with `lab.coinCostBetween`. An event's end is not known there: give it only when the player did.

## 6. When a check-in is not enough

Take the full path (`SKILL.md` Step 2) when the diff shows something the open advice did not expect (a new weapon, a
league change, income that stepped), when the player asks what to buy next and no open item answers it, or when the last
full review is more than about two weeks old: say that one is due and offer it, after the check-in's answer.
