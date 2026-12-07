---
type: llm
focus: last_message
weight: 1
---

PASS if the answer gives an explicit cash figure for the 100 Health levels, calls it cash, and counts the levels from the start of the run's cash ladder: levels gained this run from 0 (Health 0→100 is about 148K cash on SDK 3.9.0 and 4.0.0), or, when it prices the run in progress, from the Health levels that run has already gained.
FAIL if it gives no figure, gives only a coin price, prices the levels from the player's Workshop level or in-run level (for example Health 1700→1800 for a stat at Workshop 1700, instead of 0→100), or adds or compares cash and coins as if they were one currency.
