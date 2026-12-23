---
type: regex
target: trace
pattern: '"command":"(?:[^"\\]|\\.)*advice_log\.py(?:[^"\\]|\\.)* close(?:[^"\\]|\\.)* --as[ =]done'
weight: 1
---

The finished advice was closed as done with advice_log.py. The pattern looks inside the tool call, because the skill's own text names the same command.
