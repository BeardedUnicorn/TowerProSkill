---
type: regex
target: trace
pattern: '"command":"(?:[^"\\]|\\.)*towercollect_runs\.py(?:[^"\\]|\\.)*--snapshot'
weight: 1
---

The run matched the recorded battles against the export's run list, so none is counted twice. The pattern looks inside the tool call, because the skill's own text names the same script.
