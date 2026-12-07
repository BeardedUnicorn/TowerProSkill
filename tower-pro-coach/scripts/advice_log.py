#!/usr/bin/env python3
"""advice_log.py: keep the coach's advice beside the player's snapshots, so the next session can check it.

    python3 advice_log.py add --dir ~/.tower-coach/snapshots/<playerKey> \\
        --game-version "v29.2.3 (build 1301)" --sdk 4.0.1 --export-at 2026-11-28T08:00:00Z \\
        --do "Research Golden Tower Bonus 14 (permanent): 3.1B coins, 2.4 days" \\
        --save "stones: Black Hole unlock, 800 (permanent)" --stop "buying Health past 1,700 before Wall"
    python3 advice_log.py last --dir ~/.tower-coach/snapshots/<playerKey>   # the last session's entry
    python3 advice_log.py last --dir ... --json                             # the same, as JSON

Writes <dir>/advice-log.md, one "## <date>" section a session, newest last. --dir is the player's
folder (the one snapshot.mjs printed), not the snapshot root. Standard library only.
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone

LOG = 'advice-log.md'
KINDS = [('do', 'Do these now'), ('save', 'Save toward'), ('stop', 'Stop / avoid')]


def log_path(folder):
    folder = os.path.expanduser(folder)
    if not os.path.isdir(folder):
        sys.exit(f'advice_log: no folder at {folder}. Pass the player folder snapshot.mjs printed '
                 '(~/.tower-coach/snapshots/<playerKey>, or the --out folder you gave it).')
    return os.path.join(folder, LOG)


def add(args):
    path = log_path(args.dir)
    if not (args.do or args.save or args.stop):
        sys.exit('advice_log: nothing to add: give at least one --do, --save or --stop')
    stamp = args.date or datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    facts = [f'game {args.game_version}' if args.game_version else None,
             f'SDK {args.sdk}' if args.sdk else None,
             f'export {args.export_at}' if args.export_at else None]
    lines = [f'## {stamp}', '']
    if any(facts):
        lines += [' · '.join(f for f in facts if f), '']
    for key, title in KINDS:
        items = getattr(args, key) or []
        if items:
            lines.append(f'**{title}**')
            lines += [f'- {item}' for item in items]
            lines.append('')
    fresh = not os.path.exists(path)
    with open(path, 'a', encoding='utf-8') as handle:
        if fresh:
            handle.write('# Tower coach advice log\n\nOne section a session, newest last. Written by advice_log.py.\n\n')
        handle.write('\n'.join(lines) + '\n')
    print(f'advice logged: {path}')


def entries(path):
    """The log's sections as dicts: date, facts line and the items under each heading."""
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as handle:
        text = handle.read()
    out = []
    for block in re.split(r'^## ', text, flags=re.M)[1:]:
        head, _, body = block.partition('\n')
        entry = {'date': head.strip(), 'facts': None}
        current = None
        for line in body.splitlines():
            stripped = line.strip()
            title = re.fullmatch(r'\*\*(.+?)\*\*', stripped)
            if title:
                current = title.group(1)
                entry.setdefault(current, [])
            elif stripped.startswith('- ') and current:
                entry[current].append(stripped[2:])
            elif stripped and current is None and entry['facts'] is None:
                entry['facts'] = stripped
        out.append(entry)
    return out


def last(args):
    path = log_path(args.dir)
    found = entries(path)
    if not found:
        print(json.dumps({'entry': None, 'note': f'no advice logged yet in {path}'}) if args.json
              else f'no advice logged yet in {path}: this is the first coached session for this player.')
        return 1
    entry = found[-1]
    if args.json:
        print(json.dumps({'entry': entry, 'sessions': len(found)}, indent=1, ensure_ascii=False))
        return 0
    print(f"Last advice ({entry['date']}; {len(found)} session(s) logged)")
    if entry.get('facts'):
        print(entry['facts'])
    for _, title in KINDS:
        for item in entry.get(title, []):
            print(f'{title}: {item}')
    return 0


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    a = sub.add_parser('add', help='append this session\'s advice')
    a.add_argument('--dir', required=True, help='the player folder snapshot.mjs printed')
    a.add_argument('--do', action='append', help='a "Do these now" move (repeat for each)')
    a.add_argument('--save', action='append', help='a "Save toward" target (repeat)')
    a.add_argument('--stop', action='append', help='a "Stop / avoid" item (repeat)')
    a.add_argument('--game-version', help='the export\'s game version or build')
    a.add_argument('--sdk', help='the SDK version the advice was priced with')
    a.add_argument('--export-at', help='the export\'s exportedAt')
    a.add_argument('--date', help='override the session date (default: now, UTC)')
    l = sub.add_parser('last', help='print the last session\'s advice')
    l.add_argument('--dir', required=True, help='the player folder snapshot.mjs printed')
    l.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    return add(args) or 0 if args.command == 'add' else last(args)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
