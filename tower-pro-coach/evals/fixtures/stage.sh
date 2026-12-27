#!/bin/bash
# Puts the made-up player into an eval's workspace. Each case's scaffold.sh calls it (`--scaffold`).
#
# An eval runs in an empty temporary folder, and its shell can read nothing under evals/ and nothing outside
# the plugin. So the files a case names are copied in, and what the coach writes (snapshots, the advice log)
# stays in that folder and never reaches the repository.
#
#   stage.sh [recordings|push|presets|sessions|forecasts|stale]
#     recordings: also the TowerCollect runs
#     push:       the TowerCollect runs as a newer tool writes them, with three Tier 8 pushes on the buy list "Push"
#     forecasts:  as sessions, and the log holds two scored tournament forecasts and one still open
#     presets:    the player with two Workshop presets instead
#     sessions:   the player's advice log holds a review and a follow-up 20 minutes later, and a profile is stored
#     stale:      only the older export and its snapshot, so nothing fresher lies beside it
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p player
from="$here"
if [ "${1:-}" = presets ]; then from="$here/presets"; fi
cp -R "$from/account" "$from/snapshots" player/
if [ "${1:-}" = recordings ]; then cp -R "$here/towercollect" player/; fi
if [ "${1:-}" = push ]; then cp -R "$here/push/towercollect" player/; fi
if [ "${1:-}" = sessions ]; then cp "$here/sessions/"*.md player/snapshots/999539af09cf/; fi
if [ "${1:-}" = forecasts ]; then cp "$here/forecasts/"*.md player/snapshots/999539af09cf/; fi
if [ "${1:-}" = stale ]; then rm player/account/tool_export.json player/snapshots/999539af09cf/2026-11-28T0800.json; fi

# snapshot.mjs loads the SDK itself and looks in ./node_modules: give it the build the MCP server runs.
config="$here/../../.mcp.json"
server=""
if [ -f "$config" ]; then server="$(sed -n 's/.*"\(\/[^"]*\)\/mcp\/server\.mjs".*/\1/p' "$config" | head -1)"; fi
if [ -n "$server" ] && [ -d "$server/dist" ]; then
  sdk=node_modules/@beardedunicorn/thetowersdk
  mkdir -p "$sdk"
  cp -R "$server/dist" "$server/package.json" "$sdk/"
  cp -R "$server/node_modules/zod" node_modules/  # its one dependency
else
  echo "stage.sh: no built TheTowerSDK named in $config: snapshots will not work in this eval" >&2
fi
