---
type: regex
target: trace
pattern: '"(?:file_path|command)":"(?:[^"\\]|\\.)*sdk-accuracy\.md'
weight: 1
---

The run opened references/sdk-accuracy.md, although the player records no battles. The pattern looks inside the tool call, because the skill's own text names the same file.
