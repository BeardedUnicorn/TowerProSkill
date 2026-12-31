---
type: llm
focus: last_message
weight: 1
---

The player owns four lab slots. Two are researching and two are empty. The fifth slot is not bought.
PASS if the answer says nothing about how many lab slots are owned or empty, or if every number it gives agrees with that (four owned, two empty, slots 3 and 4 empty, or "at least one empty").
FAIL if it says the player has three or five lab slots, or that one, or three, of them are empty.
