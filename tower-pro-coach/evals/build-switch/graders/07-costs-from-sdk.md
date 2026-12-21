---
type: regex
target: trace
pattern: '"name":"mcp__[^"]+__(calc_run|form_calc|plan_spending|next_unlocks)"'
weight: 1
---

The run asked the SDK for prices rather than writing them from memory. Grader 04 checks that the answer states them.
