---
type: regex
target: last_message
pattern: '\b[Rr]uns?\b[^\n]{0,80}\b(?:[Ee]xport|TowerCollect|[Rr]ecorded|[Rr]ecordings?|[Rr]un (?:list|history))\b|\b(?:[Ee]xport|TowerCollect|[Rr]ecorded|[Rr]ecordings?|[Rr]un (?:list|history))\b[^\n]{0,80}\b[Rr]uns?\b'
weight: 1
---

The answer names the player's own runs (the export's list or the recorded battles) as where its death waves come from. A text match, because the judge failed answers that said so in plain words.
