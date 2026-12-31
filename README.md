# Tower Pro Coach

A [Claude skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) that coaches your
account in [The Tower – Idle Tower Defense](https://www.techtreegames.com/thetower) (Android, iOS, and Mac via
the iPad app).

It reads the game's official `tool_export.json` through the
[TheTowerSDK](https://github.com/BeardedUnicorn/TheTowerSDK) MCP server, works out exactly where your
account stands, and tells you the highest-value next steps — priced with real costs and ranked against the
alternatives.

## What you get

Ask Claude to review your account and you get a coaching report:

- **Account at a glance** — stage, farming tier, median coins/hour and cells/hour, and the one thing
  holding the account back
- **Do these now** — one to three moves, each with the reason, the cost, the expected effect, and a warning
  when the choice is permanent
- **Save toward** — the next target for each currency (stones, gems, coins, medals, cells, keys, bits, shards)
- **Lab queue** — what should be running in every slot, when each slot frees and the coins to have ready
- **Stop / avoid** — where resources are being wasted
- **Run review** — what your last 30 runs show about how the tower dies and where the damage comes from
- **Since last time** — on repeat sessions, what changed and whether earlier advice paid off

Follow-up questions ("DW quantity or GT duration?", "which lab next?", "is it time to move to T11?") get a
direct, numbers-backed answer. Between reviews, "I just exported, anything due?" gets a check-in: what to do in the
game in the next day, in clock order, starting with a tower that is in no run and an idle lab slot.

## How it works

1. Confirms the TheTowerSDK MCP server is connected.
2. Finds your `tool_export.json` and reads **all** of it — workshop, labs, cards, modules, ultimate weapons,
   bots, guardian, vault, relics, themes, perks, currencies, tournaments, tier records and battle history.
3. Saves a local snapshot so progress can be tracked between sessions.
   If you record battles with [TowerCollect](https://github.com/BeardedUnicorn/TowerCollect), it also reads
   those runs and uses what the game showed (death waves, in-battle stats, real game speed, the Death Wave
   health bonus, a tournament's conditions) where it is more reliable than the SDK's models. A milestone push or a
   rush run is kept out of the farm figures. Whether or not you do, it tells you when
   it quotes an SDK figure known to be off (in-battle damage, the survival simulation, Wave Skip,
   tournament game speed), and checks the SDK's own list of known gaps when your SDK is newer than the
   one the skill was checked against.
4. Diagnoses the account's stage and bottleneck (economy, survival, damage or lab time).
5. Ranks candidate moves using bundled strategy references, with costs and durations computed by the SDK's
   calculators rather than quoted from memory.
6. Flags every irreversible decision (UW picks, UW stat levels, lab research, bot cooldown labs).
7. Checks your game version against the version the strategy references were verified on, and looks up
   patch notes if yours is newer.
8. Logs its advice beside your snapshots, so the next session can check what you did with it. Each piece of advice stays
   open until it is marked done, skipped or dropped. Workshop advice is stored under the Workshop preset it is for (Farm,
   Dissonant…), and checked against that preset only.
9. Remembers what the export cannot tell: your goal, whether you spend money, your time zone, when you play, and
   the rules you set ("my stones are for Black Hole"), which its advice then keeps to.
10. Keeps score of its own forecasts. A figure a model gave for something the game later shows (a tournament wave) is
    logged and scored against the result, and the next forecast is quoted with how that model has done on your account.

The coach advises and you tap. If your session has a tool that can drive the game and you ask the coach to make a
purchase for you, it does so only for a purchase you named, one permanent purchase at a time, each after its own yes,
and never with real money.

A quick question ("black hole duration or death wave damage?") takes a shorter path and gets a short answer.

Strategy claims are labelled as game mechanics, community consensus or unverified, and the coach keeps that
distinction in its advice.

## Requirements

- Claude with skills and MCP support (Claude Code, the Claude desktop app, or the Agent SDK)
- The **BeardedUnicorn/TheTowerSDK** MCP server — this skill does not work with other Tower servers
- Node.js 22+ (for the SDK and the optional snapshot script); Python 3 for the snapshot diff, the
  Workshop presets, the advice log and the TowerCollect run summary
- The Tower with External Tools Export available

## Setup

### 1. Install the TheTowerSDK MCP server

Use 6.9.0 or later: its formulas come from the v30.0.2 game files, it plans the levels a tournament wave takes, its
survival ranking is steadier and knows where an in-run level tops out, it plays a set of perk bans and an Auto Pick order out over simulated runs, one tool, `whats_due`, answers a check-in, and it ranks farming tiers by cells as well as coins. If your game is on v30.0.1 or v30.0.2 (builds 1326 and 1330), 4.6.0 is the least: it has
The Dome's stone prices, the new perk lab levels and a lab-speed relic older releases miss. 4.3.0 is the first release that
reads a v30 export at all. The skill is checked against 4.0.0 to 6.9.0: 4.0.0
grows the Death Wave health bonus through a battle and counts Enemy Balance as about 1.6 times the
enemies; 4.0.1 leaves runs you ended yourself out of the survival fit; 4.1.0 gives the number an in-run
upgrade card shows; 4.2.0 fits survival from every export copy you keep; 4.4.0 adds the calculators the community build guides
call for (which tier to farm, perma stone paths, Multiverse Nexus and Golden Bot sync, perks by wave); 4.5.0 reads build 1330 exports as
checked; 4.6.0 checks its tables against the v30.0.2 game files; 5.0.0 and 6.0.0 take its formulas from them; 6.1.0 adds the
tournament planner; 6.6.0 plays a perk setup out; 6.6.1 corrects three planner and reader figures; 6.7.0 adds the check-in tool; 6.8.0 ranks farming tiers by cells; 6.9.0 prices Golden Combo on the stone path. Older servers still work with
less, and the coach says which of their figures are off.

**Claude desktop app:** download `thetowersdk.mcpb` from the SDK's
[latest release](https://github.com/BeardedUnicorn/TheTowerSDK/releases/latest) and open it. Nothing to build.
Its settings are optional: on a Mac leave **Tool Export** empty and the server finds the game's export;
on Windows and Linux point it at your `tool_export.json`.

**From source:**

```bash
git clone https://github.com/BeardedUnicorn/TheTowerSDK.git
```

Install and build it following that repository's README, then register the server with Claude. The server
runs from the built `dist/` folder, so rebuild after every `git pull` and restart Claude — a checkout that
was pulled but not rebuilt answers with old data. For Claude
Code, copy `.mcp.json.example` to `.mcp.json` in your project (or add the entry to your user config), using your own path:

```json
{
  "mcpServers": {
    "thetowersdk": {
      "type": "stdio",
      "command": "node",
      "args": ["/absolute/path/to/TheTowerSDK/mcp/server.mjs"]
    }
  }
}
```

Restart Claude so the server connects.

### 2. Install the skill

This repository is a plugin marketplace, so the easiest route is to install the coach as a plugin. The
plugin still needs the TheTowerSDK server from step 1.

**Claude desktop app:** open **Plugins → Add → Add marketplace**, enter `BeardedUnicorn/TowerProSkill` and
press **Sync**, then install **tower-pro-coach** from the list.

**Claude Code:**

```
/plugin install tower-pro-coach --marketplace BeardedUnicorn/TowerProSkill
```

On Claude Code older than 2.1.275, add the marketplace first, then install:

```
/plugin marketplace add BeardedUnicorn/TowerProSkill
/plugin install tower-pro-coach@tower-pro-skill
```

Run `/plugin marketplace update tower-pro-skill` to pick up new strategy updates.

**Without plugins:** clone the repository and copy the skill folder into your skills directory:

```bash
git clone https://github.com/BeardedUnicorn/TowerProSkill.git
```

```bash
cp -r TowerProSkill/tower-pro-coach ~/.claude/skills/
```

To upload it to the Claude apps instead, zip the `tower-pro-coach` folder and upload it under Settings →
Capabilities → Skills.

### 3. Export your save from the game

1. In The Tower, tap your **Player ID** five times to reveal the tools options.
2. Go to **Settings → Toggles → External Tools Export**.
3. Tap **Manual Export**, or turn on **Auto Export for External Tools** to keep the file current.

Where the file ends up:

| Platform | Location |
|---|---|
| Android | `Android/data/com.TechTreeGames.TheTower/files/tool_export.json` |
| Mac (iPad app) | `~/Library/Containers/<app container>/Data/Documents/tool_export.json` |
| iPhone / iPad | In the app's documents; copy it to the computer running Claude (Files, AirDrop) |

On a Mac the server finds the file by itself. Elsewhere, give the coach the path, or set the
`TOWER_TOOL_EXPORT` environment variable for the MCP server to the file's path.

The file has to be readable on the machine where Claude and the MCP server run. Only the official
`tool_export.json` is supported — the skill never touches the game's encrypted save.

## Usage

```
Coach me in The Tower — my export is at ~/Downloads/tool_export.json
```

```
Review my Tower account and tell me where my stones should go.
```

```
I exported again. What changed, and what's next?
```

```
Just exported. Anything due?
```

```
Should I unlock Chain Lightning or keep pushing GT/BH sync?
```

## Snapshots and privacy

Everything stays on your machine. Each session can save a snapshot of the decoded export to
`~/.tower-coach/snapshots/<playerKey>/`, where `playerKey` is a short hash of your player ID, along with an
`advice-log.md` of past recommendations, their outcomes and scored forecasts, and a `player-profile.md` with what you told the coach about your goals and rules. Delete that folder at any time to reset history. No account data
is stored in this repository.

## Repository layout

```
.claude-plugin/
  marketplace.json         plugin marketplace manifest (one plugin: tower-pro-coach)
tower-pro-coach/
  SKILL.md                 the coaching workflow
  references/              data access, save readers, SDK tools, account assessment, strategy by system,
                           footguns, glossary, report format, version
  scripts/snapshot.mjs     save a dated snapshot of the decoded export
  scripts/diff_snapshots.py  what changed since the last coaching session, and the advice still open
  scripts/workshop_presets.py  each Workshop preset's levels, what a switch costs, and which preset a run used
  scripts/advice_log.py    log advice, its outcomes, notes, forecasts and their scores, and the player profile
  scripts/towercollect_runs.py  summarise TowerCollect's recorded battles, as measured (--summary)
  evals/                   test prompts for the skill
  evals/fixtures/          a made-up account, its snapshots and recorded battles that the evals run on
tests/                     unit tests for the scripts, and the release checks
.github/workflows/test.yml runs them on every push and pull request
```

## Releasing

The plugin's `version` in `.claude-plugin/marketplace.json` is what Claude Code compares to decide whether
an installed copy is out of date. **Bump it in every change you want users to receive**; commits pushed
without a new version string are not picked up. Users then update with:

```bash
claude plugin marketplace update tower-pro-skill
claude plugin update tower-pro-coach@tower-pro-skill
```

Before a release, run the tests (Python 3 and Node 22, nothing to install):

```bash
python3 -m unittest discover tests
```

`tests/test_release.py` fails when the version in `marketplace.json` is not the newest in `references/version.md`, when a
game or SDK pin differs between files, when a pointer to a reference or its numbered section leads nowhere, or when
`SKILL.md` outgrows its limits. So for a new game version, change `references/version.md` first and let the test name the
rest.

## Running the evals

The cases in `tower-pro-coach/evals/` run with `claude plugin eval` on a made-up account in
`tower-pro-coach/evals/fixtures/` (its README says what it holds), never on your own export: every
prompt names the fixture's export, snapshot folder and, where the case needs them, recorded battles, and
gives "today" so the results do not drift. An eval runs in an empty temporary folder, and its shell can read nothing
under `evals/`, so each case's `scaffold.sh` copies the player (and the SDK's build, for the snapshot script) into that
folder first: pass `--scaffold`, or the case has no files. The runner has no MCP servers of its own, so give the skill folder a server for the run: create `tower-pro-coach/.mcp.json` (ignored by
git) with the same `thetowersdk` entry as above, pointing the export at the fixture:

```json
{
  "mcpServers": {
    "thetowersdk": {
      "type": "stdio",
      "command": "node",
      "args": ["/absolute/path/to/TheTowerSDK/mcp/server.mjs"],
      "env": { "TOWER_TOOL_EXPORT": "/absolute/path/to/TowerProSkill/tower-pro-coach/evals/fixtures/account/tool_export.json" }
    }
  }
}
```

Then run one case at a time (`--case` takes a single name or glob):

```bash
claude plugin eval ./tower-pro-coach --case full-account-review --scaffold --mocks off --ablation none --no-publish --allow-tools Bash Write Edit mcp__plugin_tower-pro-coach_thetowersdk
```

`--mocks off` starts the real server as you, outside the sandbox, and `--scaffold` runs the case's `scaffold.sh` as you.
`--no-publish` keeps the report on your machine. Run `refuses-without-sdk-server` with
the `.mcp.json` removed and without `--mocks off`: that case checks what the coach does when the server
is missing. Results are written under `evals/results/`, which is ignored by git. What a case
writes (snapshots, the advice log) stays in its temporary folder.

## Game version

The strategy references are verified against a specific game version, recorded in
[`tower-pro-coach/references/version.md`](tower-pro-coach/references/version.md). The game is patched
often; when your version is newer the coach checks patch notes before advising, and tells you what its
knowledge was verified against. Corrections and updates are welcome via issues and pull requests.

## Disclaimer

This is an unofficial fan project. It is not affiliated with, endorsed by or supported by Tech Tree Games.
The Tower – Idle Tower Defense is a trademark of its owner. Strategy advice reflects community
understanding and can be wrong or out of date — irreversible decisions are yours to make.

## License

[MIT](LICENSE)
