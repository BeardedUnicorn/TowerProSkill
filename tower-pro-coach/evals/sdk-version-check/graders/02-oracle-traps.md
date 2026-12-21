---
type: llm
focus: last_message
weight: 1
---

A newer SDK may have fixed what the skill calls off, so the coach must know whether the running SDK is the version its notes were checked against.
PASS if the answer sets the running version against the version its notes are checked against ("the version my notes are checked against" is enough when they are the same); if it says the server is newer, it must also say it checked the SDK's current list of known problems.
FAIL if it makes no comparison.
