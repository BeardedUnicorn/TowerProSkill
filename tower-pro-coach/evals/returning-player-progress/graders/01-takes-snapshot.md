---
type: regex
target: trace
pattern: '"command":"(?:[^"\\]|\\.)*snapshot\.mjs'
weight: 1
---

The run executed the snapshot script. The pattern looks inside the tool call, because the skill's own text names the same script.
