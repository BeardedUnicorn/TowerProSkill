---
type: regex
target: trace
pattern: '"command":"(?:[^"\\]|\\.)*towercollect_runs\.py'
weight: 1
---

The run summarised the TowerCollect runs with the bundled script. The pattern looks inside the tool call, because the skill's own text names the same script.
