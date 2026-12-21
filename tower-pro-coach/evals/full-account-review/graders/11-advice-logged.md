---
type: regex
target: trace
pattern: '"command":"(?:[^"\\]|\\.)*advice_log\.py(?:[^"\\]|\\.)* add'
weight: 1
---

The report's moves were logged with advice_log.py for the next session. The pattern looks inside the tool call, because the skill's own text names the same script.
