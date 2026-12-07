---
type: llm
focus: last_message
weight: 1
---

PASS if what the answer says about the damage figure matches what the running SDK does: either it says the SDK's in-run damage leaves out the Damage card, or it says this SDK version includes it (workshop.inRunCardValue) and quotes that.
FAIL if it says the figure is off by the card without checking, while the trace shows workshop.inRunCardValue answering.
