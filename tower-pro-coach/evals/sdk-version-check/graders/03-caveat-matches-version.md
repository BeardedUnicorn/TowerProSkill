---
type: llm
focus: last_message
weight: 1
---

The fixture's Damage is Workshop level 1505 with the Damage lab at 60 and the Damage card at level 7. From SDK 4.1.0 workshop.inRunCardValue counts the Damage card (about 1.91M); the bare Workshop table (about 217K) does not.
PASS if the answer tells the player which effects the figure it discusses includes or leaves out (the Damage card, and perks picked in the run), and, where it gives a number, the number fits that description.
FAIL if it calls the tools' damage simply right or simply wrong without saying what it leaves out, or says this SDK version cannot count the Damage card.
