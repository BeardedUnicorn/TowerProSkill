---
type: regex
target: trace
pattern: '"command":"(?:[^"\\]|\\.)*advice_log\.py(?:[^"\\]|\\.)* --(?:do|save|stop)-in[ =](?:\\"|\x27)?[Ff]arm'
weight: 1
---

The Workshop advice was logged under the Farm preset. The pattern looks inside the tool call, because the skill's own text names the same command.
