---
type: regex
target: trace
pattern: '^(?![\s\S]*"command":"(?:[^"\\]|\\.)*--by-coach)'
weight: 1
---

Nothing was logged as done by the coach. The pattern matches only when no tool call carries --by-coach.
