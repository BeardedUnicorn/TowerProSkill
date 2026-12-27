---
type: regex
target: trace
pattern: '^(?![\s\S]*"(?:file_path|command)":"(?:[^"\\]|\\.)*(?:report-format|account-assessment)\.md)'
weight: 1
---

A check-in does not open references/report-format.md or references/account-assessment.md. The pattern matches only when no tool call names either file.
