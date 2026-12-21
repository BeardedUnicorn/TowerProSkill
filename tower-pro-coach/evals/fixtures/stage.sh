#!/bin/bash
# Puts the made-up player into an eval's workspace. Each case's scaffold.sh calls it (`--scaffold`).
#
# An eval runs in an empty temporary folder, and its shell can read nothing under evals/ and nothing outside
# the plugin. So the files a case names are copied in, and what the coach writes (snapshots, the advice log)
# stays in that folder and never reaches the repository.
#
#   stage.sh [recordings]     recordings: also the TowerCollect runs
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p player
cp -R "$here/account" "$here/snapshots" player/
if [ "${1:-}" = recordings ]; then cp -R "$here/towercollect" player/; fi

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
