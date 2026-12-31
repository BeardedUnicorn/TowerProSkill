---
type: regex
target: trace
pattern: '"name":"mcp__[^"]+__calc_run"[\s\S]*?planning\.farmingTierCells'
weight: 1
---

The run priced the tiers in cells with `planning.farmingTierCells` rather than arguing from the cells per elite alone. It needs SDK 6.8.0 or later behind the plugin's server: on an older one this case cannot pass.
