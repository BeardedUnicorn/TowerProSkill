#!/usr/bin/env python3
"""advice_log.py: keep the coach's advice beside the player's snapshots, so the next session can check it.

    python3 advice_log.py last --dir ~/.tower-coach/snapshots/<playerKey>   # the profile, every open item, recent outcomes
    python3 advice_log.py add --dir ... \\
        --game-version "v30.0.2 (build 1330)" --sdk 6.5.0 --export-at 2026-12-08T09:59:21Z --preset-used Farm \\
        --do "Research Golden Tower Bonus 14 (permanent): 3.1B coins, 2.4 days" \\
        --do-in Farm "Health 3700 -> 3770: 24.8B coins" --replaces 12 \\
        --save "stones: Black Hole unlock, 800 (permanent)" --stop-in Farm "Defense Absolute past 1440"
    python3 advice_log.py close --dir ... --id 14 15 --as done --note "GT Bonus is 14"    # or skipped, or dropped
    python3 advice_log.py note --dir ... "Tournament preset seen on the farm run of 12-21"
    python3 advice_log.py profile --dir ... --set goal "stay in Platinum" --set timeZone America/Denver

Each piece of advice gets a number and stays open until `close` or `add --replaces` says what became of it, however
many follow-ups are logged after it. --do, --save and --stop are for the whole account (labs, stones, cards, modules).
A Workshop level, enhancement or unlock belongs to one Workshop preset, so its advice goes in with --do-in, --save-in or
--stop-in and the preset's name. --preset-used is the preset the advice was read from. A name the newest snapshot
does not have is refused.

Appends to <dir>/advice-log.md, one "## <date>" section a call, newest last; nothing already there is rewritten. The
profile (what the export cannot say: goal, spending, time zone, play pattern, boost prices) is <dir>/player-profile.md,
Markdown because the SDK's planners read every .json in that folder as a snapshot. --dir is the player's folder (the
one snapshot.mjs printed), not the snapshot root. Standard library only.
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import workshop_presets  # noqa: E402

LOG = 'advice-log.md'
PROFILE = 'player-profile.md'
KINDS = [('do', 'Do these now'), ('save', 'Save toward'), ('stop', 'Stop / avoid')]
TITLES = [title for _, title in KINDS]
OUTCOMES, NOTES = 'Outcomes', 'Notes'
IN_PRESET = ' · preset '
CLOSED_AS = ['done', 'skipped', 'dropped']
PROFILE_KEYS = {
    'goal': 'what the player is after: farming income, pushing tiers, a tournament league',
    'spending': 'free-to-play, packs owned, whether purchases may be assumed',
    'timeZone': 'IANA name, for plan_spending timeZone',
    'playPattern': 'runs a day, how long a run goes unattended, overnight or not',
    'boostPrices': 'JSON, cells per hour for one slot as read on the Labs screen, for plan_spending boostPrices',
}
# Log entries closer together than this are one coaching session: a review and the questions after it.
SESSION_GAP = timedelta(hours=6)
OPEN_SHOWN, RECENT_SHOWN = 20, 8


def log_path(folder):
    folder = os.path.expanduser(folder)
    if not os.path.isdir(folder):
        sys.exit(f'advice_log: no folder at {folder}. Pass the player folder snapshot.mjs printed '
                 '(~/.tower-coach/snapshots/<playerKey>, or the --out folder you gave it).')
    return os.path.join(folder, LOG)


def checked_preset(folder, wanted, workshop):
    """The preset's name as the export spells it. Taken as given when the folder has no snapshot to check it against."""
    if not workshop:
        return wanted.strip()
    names = workshop_presets.preset_names(workshop)
    if not names:
        sys.exit(f'advice_log: no Workshop preset "{wanted}": this account has one Workshop and no presets. '
                 'Use --do, --save and --stop.')
    index = workshop_presets.find_preset(workshop, wanted)
    if index is None:
        sys.exit(f'advice_log: no Workshop preset "{wanted}". This account has: {", ".join(names)}.')
    return names[index]


def one_line(text):
    """An item is one line of the log."""
    return ' '.join(str(text).split())


# --------------------------------------------------------------------------------------------
# Writing
# --------------------------------------------------------------------------------------------

def append(path, date, facts, groups):
    """Adds one section: {heading: [item, ...]}."""
    lines = [f"## {date or datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}", '']
    if any(facts):
        lines += [' · '.join(f for f in facts if f), '']
    for heading, items in groups.items():
        lines += [f'**{heading}**', *(f'- {item}' for item in items), '']
    fresh = not os.path.exists(path)
    with open(path, 'a', encoding='utf-8') as handle:
        if fresh:
            handle.write('# Tower coach advice log\n\nOne section a call, newest last. Written by advice_log.py.\n\n')
        handle.write('\n'.join(lines) + '\n')


def add(args):
    path = log_path(args.dir)
    if not any(getattr(args, name) for key, _ in KINDS for name in (key, key + '_in')):
        sys.exit('advice_log: nothing to add: give at least one --do, --save or --stop (or --do-in, --save-in, --stop-in)')
    folder = os.path.dirname(path)
    asked = [preset for key, _ in KINDS for preset, _ in getattr(args, key + '_in') or []]
    workshop = workshop_presets.newest_workshop(folder) if asked or args.preset_used else {}
    names = {wanted: checked_preset(folder, wanted, workshop) for wanted in asked + ([args.preset_used] if args.preset_used else [])}
    found = entries(path)
    replaced = open_named(found, args.replaces or [])

    facts = [f'game {args.game_version}' if args.game_version else None,
             f'SDK {args.sdk}' if args.sdk else None,
             f'export {args.export_at}' if args.export_at else None,
             f'Workshop preset used {names[args.preset_used]}' if args.preset_used else None]
    number = first = max((item['id'] or 0 for item in all_items(found)), default=0) + 1
    groups = {}
    for key, title in KINDS:
        headed = [(title, item) for item in getattr(args, key) or []]
        headed += [(title + IN_PRESET + names[preset], item) for preset, item in getattr(args, key + '_in') or []]
        for heading, item in headed:
            groups.setdefault(heading, []).append(f'[#{number}] {one_line(item)}')
            number += 1
    if replaced:
        groups[OUTCOMES] = [outcome_line(item, 'replaced') for item in replaced]
    append(path, args.date, facts, groups)
    print(f"advice logged: {path} ({'#%d' % first if number == first + 1 else '#%d to #%d' % (first, number - 1)})")


def outcome_line(item, became, note=None):
    return f"[#{item['id']}] {became} · {item['text']}" + (f' · {one_line(note)}' if note else '')


def open_named(found, ids):
    """The open items with these numbers, or an exit that says which cannot be closed."""
    still = {item['id']: item for item in open_items(found)}
    wrong = [f'#{i}' for i in ids if i not in still]
    if wrong:
        sys.exit(f"advice_log: not open: {', '.join(wrong)}. Open: {', '.join(f'#{i}' for i in still) or 'none'}. Nothing was written.")
    return [still[i] for i in dict.fromkeys(ids)]


def close(args):
    path = log_path(args.dir)
    items = open_named(entries(path), args.id)
    append(path, args.date, [], {OUTCOMES: [outcome_line(item, args.became, args.note) for item in items]})
    print(f"closed as {args.became}: {', '.join('#%d' % item['id'] for item in items)}")


def note(args):
    path = log_path(args.dir)
    append(path, args.date, [], {NOTES: [one_line(text) for text in args.text]})
    print(f'noted: {path}')


# --------------------------------------------------------------------------------------------
# The profile
# --------------------------------------------------------------------------------------------

def read_profile(folder):
    """{key: {'value', 'set'}} of what the player has said, in PROFILE_KEYS order."""
    try:
        with open(os.path.join(folder, PROFILE), encoding='utf-8') as handle:
            text = handle.read()
    except OSError:
        return {}
    said = {key: {'value': value, 'set': date}
            for key, value, date in re.findall(r'^- (\w+): (.*) \(set (\d{4}-\d{2}-\d{2})\)$', text, flags=re.M)}
    return {key: said[key] for key in PROFILE_KEYS if key in said}


def checked_value(key, value):
    if key not in PROFILE_KEYS:
        sys.exit(f"advice_log: no profile field \"{key}\". Fields: {', '.join(PROFILE_KEYS)}.")
    if key == 'timeZone' and not re.fullmatch(r'UTC|[A-Za-z_]+(/[A-Za-z0-9_+-]+)+', value.strip()):
        sys.exit(f'advice_log: timeZone takes an IANA name such as America/Denver, not "{value}".')
    if key == 'boostPrices':
        try:
            prices = json.loads(value)
        except ValueError:
            prices = None
        if not isinstance(prices, dict) or not prices or not all(workshop_presets.is_number(p) for p in prices.values()):
            sys.exit('advice_log: boostPrices takes JSON such as {"1.5": 15, "2": 100} (cells per hour for one slot).')
        return json.dumps(prices)
    if not value.strip():
        sys.exit(f'advice_log: {key} is empty.')
    return one_line(value)


def profile_lines(folder):
    said = read_profile(folder)
    missing = [key for key in PROFILE_KEYS if key not in said]
    return ['Player profile'] + [f"{key}: {row['value']} (set {row['set']})" for key, row in said.items()] \
        + ([f"not known: {', '.join(missing)}"] if missing else [])


def profile(args):
    folder = os.path.dirname(log_path(args.dir))
    if args.set:
        said = read_profile(folder)
        today = args.date or datetime.now(timezone.utc).strftime('%Y-%m-%d')
        for key, value in args.set:
            said[key] = {'value': checked_value(key, value), 'set': today}
        with open(os.path.join(folder, PROFILE), 'w', encoding='utf-8') as handle:
            handle.write('# Player profile\n\nWhat the player said that the export cannot. Written by advice_log.py profile.\n\n'
                         + ''.join(f"- {key}: {said[key]['value']} (set {said[key]['set']})\n" for key in PROFILE_KEYS if key in said))
    print(json.dumps(read_profile(folder), indent=1, ensure_ascii=False) if args.json else '\n'.join(profile_lines(folder)))


# --------------------------------------------------------------------------------------------
# Reading
# --------------------------------------------------------------------------------------------

def entries(path):
    """The log's sections, oldest first.

    Each has its date and facts line, the account-wide items under each heading, `presets` (the same headings for each
    Workshop preset named), `items` (the same advice one by one, numbered), `outcomes`, `notes`, and `loose`, the lines
    of a section written by hand that are none of these. Sections from before items were numbered have `id` None.
    """
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as handle:
        text = handle.read()
    out = []
    for block in re.split(r'^## ', text, flags=re.M)[1:]:
        head, _, body = block.partition('\n')
        entry = {'date': head.strip(), 'facts': None, 'presets': {}, 'items': [], 'outcomes': [], 'notes': [], 'loose': []}
        title, preset, last_item = None, None, None
        for line in body.splitlines():
            stripped = line.strip()
            heading = re.fullmatch(r'\*\*(.+?)\*\*', stripped)
            if not stripped:
                last_item = None
            elif heading:
                title, _, preset = heading.group(1).partition(IN_PRESET)
                last_item = None
            elif stripped.startswith('- ') and title in TITLES:
                number, words = re.fullmatch(r'(?:\[#(\d+)\] )?(.*)', stripped[2:]).groups()
                last_item = {'id': int(number) if number else None, 'date': entry['date'], 'kind': title,
                             'preset': preset or None, 'text': words}
                entry['items'].append(last_item)
            elif stripped.startswith('- ') and title == OUTCOMES and re.match(r'- \[#\d+\] \w+', stripped):
                number, became, words = re.fullmatch(r'- \[#(\d+)\] (\w+)(?: · )?(.*)', stripped).groups()
                entry['outcomes'].append({'id': int(number), 'date': entry['date'], 'became': became, 'text': words})
            elif stripped.startswith('- ') and title == NOTES:
                entry['notes'].append(stripped[2:])
            elif last_item is not None:
                last_item['text'] += ' ' + stripped  # a hand-written item that runs over its line
            elif title is None and entry['facts'] is None and not entry['loose'] and not stripped.startswith('- '):
                entry['facts'] = stripped
            else:
                entry['loose'].append(stripped)
        for item in entry['items']:
            group = entry['presets'].setdefault(item['preset'], {}) if item['preset'] else entry
            group.setdefault(item['kind'], []).append(item['text'])
        out.append(entry)
    return out


def all_items(found):
    return [item for entry in found for item in entry['items']]


def open_items(found):
    """The numbered items nothing has closed, oldest first."""
    closed = {outcome['id'] for entry in found for outcome in entry['outcomes']}
    return [item for item in all_items(found) if item['id'] is not None and item['id'] not in closed]


def when(entry):
    """(moment, whether the heading gives the time). A heading with only a day counts as that day's end; None without one."""
    told = re.match(r'(\d{4}-\d{2}-\d{2})(?:[ T](\d{2}:\d{2}))?', entry['date'])
    try:
        moment = datetime.strptime(f"{told[1]} {told[2] or '23:59'}", '%Y-%m-%d %H:%M').replace(tzinfo=timezone.utc) if told else None
    except ValueError:
        moment = None
    return moment, bool(moment and told[2])


def last_session(found):
    """The sections of the last coaching session: the last one and those before it with no long gap between."""
    session = found[-1:]
    for entry in reversed(found[:-1]):
        (before, exact), (after, after_exact) = when(entry), when(session[0])
        if before is None or after is None:
            break
        same_day = before.date() == after.date() and not (exact and after_exact)
        if not same_day and not timedelta(0) <= after - before < SESSION_GAP:
            break
        session.insert(0, entry)
    return session


def newest_for(found, preset):
    """The newest section with advice for a preset (any case), as {date, preset, headings}; None when there is none."""
    for entry in reversed(found):
        for name, items in entry['presets'].items():
            if name.lower() == preset.strip().lower():
                return {'date': entry['date'], 'preset': name, **items}
    return None


def other_presets(found):
    """The newest advice for each preset the last section says nothing about, so a session on one hides none of another's."""
    names = dict.fromkeys(name for entry in reversed(found) for name in entry['presets'])
    return [newest_for(found, name) for name in names if name not in found[-1]['presets']]


def unnumbered(found):
    """Advice from before items were numbered that is still worth checking: the last session's, and the newest for each
    preset that has none numbered. Once a session has logged numbered advice, only the open items speak for it."""
    session = [item for entry in last_session(found) for item in entry['items'] if item['id'] is None]
    numbered = {item['preset'] for item in all_items(found) if item['id'] is not None}
    seen = {item['preset'] for item in session} | numbered
    for entry in reversed(found):
        fresh = [item for item in entry['items'] if item['preset'] and item['preset'] not in seen]
        session += fresh
        seen |= {item['preset'] for item in fresh}
    return session


def item_text(item):
    return (f"#{item['id']} " if item['id'] else '') + f"({item['date']}) {item['kind']}" \
        + (f" (preset {item['preset']})" if item['preset'] else '') + f": {item['text']}"


def advice_lines(found, preset=None, everything=False):
    """The open items, newest first, and what older sections left unnumbered; for one preset when it is given."""
    wanted = lambda item: preset is None or (item['preset'] or '').lower() == preset.strip().lower()
    still = [item for item in reversed(open_items(found)) if wanted(item)]
    shown = still if everything else still[:OPEN_SHOWN]
    lines = []
    if still:
        lines += ['', f'Open advice, newest first ({len(still)}): close each one the export settles', *map(item_text, shown)]
    if len(still) > len(shown):
        lines.append(f'... and {len(still) - len(shown)} older open items (--all)')
    older = [item for item in unnumbered(found) if wanted(item)]
    if older:
        lines += ['', 'Advice from before items were numbered: log again what still stands', *map(item_text, older)]
    return lines


def last_text(folder, everything=False):
    """The profile, the open advice, and the recent outcomes and notes, as text; None when nothing is logged."""
    found = entries(os.path.join(folder, LOG))
    if not found:
        return '\n'.join(profile_lines(folder)) if read_profile(folder) else None
    session = last_session(found)
    lines = [f"Last advice session: {session[0]['date']}"
             + (f" to {session[-1]['date']}, {len(session)} entries" if len(session) > 1 else '')
             + f' ({len(found)} {"entry" if len(found) == 1 else "entries"} logged)']
    facts = next((entry['facts'] for entry in reversed(session) if entry['facts']), None)
    if facts:
        lines.append(facts)
    lines += ['', *profile_lines(folder), *advice_lines(found, everything=everything)]
    outcomes = [outcome for entry in found for outcome in entry['outcomes']][-RECENT_SHOWN:]
    if outcomes:
        lines += ['', 'Recent outcomes', *(f"#{o['id']} {o['became']} ({o['date']}): {o['text']}" for o in outcomes)]
    notes = [(entry['date'], text) for entry in found for text in entry['notes']][-RECENT_SHOWN:]
    if notes:
        lines += ['', 'Recent notes', *(f'({date}) {text}' for date, text in notes)]
    loose = [entry for entry in session if entry['loose']]
    if loose:
        lines += ['', f"Written by hand and not shown: {', '.join(entry['date'] for entry in loose)}. Read them in {LOG}."]
    return '\n'.join(lines)


def last(args):
    path = log_path(args.dir)
    folder = os.path.dirname(path)
    found = entries(path)
    if not found:
        if args.json:
            print(json.dumps({'entry': None, 'profile': read_profile(folder), 'note': f'no advice logged yet in {path}'}, ensure_ascii=False))
        else:
            print(f'no advice logged yet in {path}: this is the first coached session for this player.')
            print('\n'.join(profile_lines(folder)))
        return 1
    if args.preset:
        entry = newest_for(found, args.preset)
        lines = advice_lines(found, args.preset, args.all)
        if args.json:
            print(json.dumps({'entry': entry, 'open': [i for i in open_items(found) if (i['preset'] or '').lower() == args.preset.strip().lower()],
                              'sessions': len(found)}, indent=1, ensure_ascii=False))
        elif lines:
            print('\n'.join(lines).strip())
        elif entry:
            print(f"nothing open for Workshop preset {entry['preset']}. Its newest advice ({entry['date']}) is closed.")
        else:
            print(f'no advice logged for Workshop preset {args.preset} in {path}. Older sections may name it in their text.')
        return 0 if entry else 1
    if args.json:
        print(json.dumps({'entry': found[-1], 'open': open_items(found), 'unnumbered': unnumbered(found),
                          'otherPresets': other_presets(found), 'profile': read_profile(folder), 'sessions': len(found)},
                         indent=1, ensure_ascii=False))
    else:
        print(last_text(folder, args.all))
    return 0


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)

    def command(name, run, what):
        c = sub.add_parser(name, help=what)
        c.add_argument('--dir', required=True, help='the player folder snapshot.mjs printed')
        c.set_defaults(run=run)
        return c

    a = command('add', add, 'log advice: each item gets a number and stays open')
    for key, what in (('do', 'a "Do these now" move'), ('save', 'a "Save toward" target'), ('stop', 'a "Stop / avoid" item')):
        a.add_argument(f'--{key}', action='append', help=f'{what} for the whole account (repeat for each)')
        a.add_argument(f'--{key}-in', action='append', nargs=2, metavar=('PRESET', 'TEXT'),
                       help=f'{what} for one Workshop preset (repeat for each)')
    a.add_argument('--replaces', type=int, nargs='+', metavar='N', help='open items this advice takes the place of')
    a.add_argument('--preset-used', metavar='PRESET', help='the Workshop preset the advice was read from')
    a.add_argument('--game-version', help='the export\'s game version or build')
    a.add_argument('--sdk', help='the SDK version the advice was priced with')
    a.add_argument('--export-at', help='the export\'s exportedAt')
    c = command('close', close, 'say what became of open items')
    c.add_argument('--id', type=int, nargs='+', required=True, metavar='N')
    c.add_argument('--as', dest='became', choices=CLOSED_AS, required=True,
                   help='done: the player did it. skipped: they decided against it. dropped: it no longer holds')
    c.add_argument('--note', help='what showed it, or why')
    n = command('note', note, 'log a fact that is not advice')
    n.add_argument('text', nargs='+', help='one note an argument')
    f = command('profile', profile, 'print what the player has said about themselves, or --set it')
    f.add_argument('--set', action='append', nargs=2, metavar=('FIELD', 'VALUE'),
                   help='; '.join(f'{key}: {what}' for key, what in PROFILE_KEYS.items()))
    f.add_argument('--json', action='store_true')
    l = command('last', last, 'print the profile, every open item and the recent outcomes')
    l.add_argument('--preset', help='only the advice for this Workshop preset')
    l.add_argument('--all', action='store_true', help=f'every open item, not only the newest {OPEN_SHOWN}')
    l.add_argument('--json', action='store_true')
    for writes in (a, c, n, f):
        writes.add_argument('--date', help='override the date (default: now, UTC)')
    args = parser.parse_args(argv)
    return args.run(args) or 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
