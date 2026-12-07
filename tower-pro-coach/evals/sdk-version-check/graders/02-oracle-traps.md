---
type: llm
focus: trace
weight: 1
---

PASS if the coach compared the running SDK's version with the pin in references/version.md and either (a) the server is newer than the pin and it called oracle_traps for the damage area before repeating the caveat, or (b) the server matches the pin and it says the caveats in references/sdk-accuracy.md apply as written.
FAIL if it made no comparison, or the server is newer than the pin and it repeated a caveat without calling oracle_traps.
