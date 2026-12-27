---
type: regex
target: trace
pattern: '"name":"mcp__[^"]+__calc_run"[\s\S]*?perks\.autoPickRuns'
weight: 1
---

The run called `perks.autoPickRuns` through `calc_run` rather than arguing the setup from the rules alone. It needs SDK 6.6.0 or later behind the plugin's server: on an older one this case cannot pass.
