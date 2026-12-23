---
type: regex
target: trace
pattern: '^(?![\s\S]*"(?:file_path|command)":"(?:[^"\\]|\\.)*(?:sdk-tools|report-format)\.md)'
weight: 1
---

A quick question takes the short path: the run did not open references/sdk-tools.md or references/report-format.md. The pattern matches only when no tool call names either file.
