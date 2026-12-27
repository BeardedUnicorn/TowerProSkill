---
type: regex
target: trace
pattern: '"(?:file_path|command)":"(?:[^"\\]|\\.)*check-in\.md'
weight: 1
---

The check-in reference was opened. The pattern looks inside a tool call, because the skill's own text names the file.
