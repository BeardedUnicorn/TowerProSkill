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
    python3 advice_log.py note --dir ... --for sdk "plan_spending ranks Golden Bot Duration first"   # sdk, towercollect
    python3 advice_log.py profile --dir ... --set goal "stay in Platinum" --rule "stones are for Black Hole"
    python3 advice_log.py profile --dir ... --measured timeZone America/Denver    # read from a file, not said
    python3 advice_log.py forecast --dir ... --model tournament_wave_plan --what "Platinum tournament wave" \\
        --predicted 773 --low 721 --high 800
    python3 advice_log.py score --dir ... --id 3 --measured 706     # how forecast F3 turned out

Each piece of advice gets a number and stays open until `close` or `add --replaces` says what became of it, however
many follow-ups are logged after it. --do, --save and --stop are for the whole account (labs, stones, cards, modules).
A Workshop level, enhancement or unlock belongs to one Workshop preset, so its advice goes in with --do-in, --save-in or
--stop-in and the preset's name. --preset-used is the preset the advice was read from. A name the newest snapshot
does not have is refused.

Appends to <dir>/advice-log.md, one "## <date>" section a call, newest last; nothing already there is rewritten. The
profile (what the export cannot say: goal, spending, time zone, play pattern, boost prices, and the standing rules the
player set) is <dir>/player-profile.md. A forecast is a number a model gave for something that will be measured; `score`
stores the measurement, and `last` shows how each model has done on this account. Markdown because the SDK's planners read every .json in that folder as a snapshot. --dir is the player's folder (the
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
OUTCOMES, NOTES, FORECASTS, SCORES = 'Outcomes', 'Notes', 'Forecasts', 'Scores'
NOTE_FOR = ['sdk', 'towercollect']
IN_PRESET = ' · preset '
CLOSED_AS = ['done', 'skipped', 'dropped']
PROFILE_KEYS = {
    'goal': 'what the player is after: farming income, pushing tiers, a tournament league',
    'spending': 'free-to-play, packs owned, whether purchases may be assumed',
    'timeZone': 'IANA name, for plan_spending timeZone',
    'playPattern': 'runs a day, how long a run goes unattended, overnight or not',
    'boostPrices': 'JSON, cells per hour for one slot as read on the Labs screen, for plan_spending boostPrices',
}
# What a file or two snapshots can show, so the coach may store it without the player saying it. A goal cannot be.
MEASURABLE = ['timeZone', 'playPattern', 'boostPrices']
# A model's forecasts say something about it once this many are scored.
RECORD_NEEDS = 3
SUFFIXES = {'K': 1e3, 'M': 1e6, 'B': 1e9, 'T': 1e12, 'q': 1e15, 'Q': 1e18, 's': 1e21, 'S': 1e24}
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
    told = ' · '.join(part for part in ('done in the game by the coach, at the player\'s request' if args.by_coach else None, args.note) if part)
    append(path, args.date, [], {OUTCOMES: [outcome_line(item, args.became, told or None) for item in items]})
    print(f"closed as {args.became}: {', '.join('#%d' % item['id'] for item in items)}")


def note(args):
    path = log_path(args.dir)
    tag = f'[for {args.to}] ' if args.to else ''
    append(path, args.date, [], {NOTES: [tag + one_line(text) for text in args.text]})
    print(f'noted: {path}')


def notes(args):
    """Every note, oldest first; with --for, the reports meant for the SDK or for TowerCollect."""
    found = entries(log_path(args.dir))
    tag = f'[for {args.to}] ' if args.to else ''
    kept = [(entry['date'], text) for entry in found for text in entry['notes'] if text.startswith(tag)]
    print('\n'.join(f'({date}) {text}' for date, text in kept) or f"no notes{' for ' + args.to if args.to else ''} yet")


def amount(text):
    """A figure as typed: 773, 1,008, 106.9B. None when it is not one."""
    told = re.fullmatch(r'(-?\d+(?:\.\d+)?)([KMBTqQsS]?)', str(text).replace(',', '').strip())
    return float(told[1]) * SUFFIXES.get(told[2], 1) if told else None


def checked_amount(name, text):
    if amount(text) is None:
        sys.exit(f'advice_log: --{name} takes a figure such as 773 or 106.9B, not "{text}".')
    return str(text).strip()


def forecast(args):
    path = log_path(args.dir)
    found = entries(path)
    number = max((f['id'] for entry in found for f in entry['forecasts']), default=0) + 1
    band = f" ({checked_amount('low', args.low)} to {checked_amount('high', args.high)})" if args.low and args.high else ''
    plain = lambda text: one_line(text).replace(' · ', ' - ')
    line = f"[F{number}] {plain(args.model)} · {plain(args.what)} · predicted {checked_amount('predicted', args.predicted)}{band}"
    append(path, args.date, [], {FORECASTS: [line + (f' · {one_line(args.note)}' if args.note else '')]})
    print(f'forecast logged: F{number}. Score it with: score --id {number} --measured <what happened>')


def score(args):
    path = log_path(args.dir)
    found = entries(path)
    waiting = {f['id']: f for f in open_forecasts(found)}
    if args.id not in waiting:
        sys.exit(f"advice_log: no open forecast F{args.id}. Open: {', '.join(f'F{i}' for i in waiting) or 'none'}. Nothing was written.")
    line = f"[F{args.id}] measured {checked_amount('measured', args.measured)}"
    append(path, args.date, [], {SCORES: [line + (f' · {one_line(args.note)}' if args.note else '')]})
    off = signed_error(waiting[args.id]['predicted'], args.measured)
    print(f"scored F{args.id}: predicted {waiting[args.id]['predicted']}, measured {args.measured}" + (f' ({off:+.0%})' if off is not None else ''))


# --------------------------------------------------------------------------------------------
# The profile
# --------------------------------------------------------------------------------------------

def profile_rows(folder):
    try:
        with open(os.path.join(folder, PROFILE), encoding='utf-8') as handle:
            text = handle.read()
    except OSError:
        return []
    return re.findall(r'^- (\w+): (.*) \((set|measured) (\d{4}-\d{2}-\d{2})\)$', text, flags=re.M)


def read_profile(folder):
    """{key: {'value', 'set'}} of what is known about the player, in PROFILE_KEYS order; `measured` is true on a value
    read from a file rather than said."""
    said = {key: {'value': value, 'set': date, **({'measured': True} if how == 'measured' else {})}
            for key, value, how, date in profile_rows(folder)}
    return {key: said[key] for key in PROFILE_KEYS if key in said}


def read_rules(folder):
    """The standing rules the player set, oldest first: [{'value', 'set'}]."""
    return [{'value': value, 'set': date} for key, value, _, date in profile_rows(folder) if key == 'rule']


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


def how_known(row):
    return f"({'measured' if row.get('measured') else 'set'} {row['set']})"


def profile_lines(folder):
    said = read_profile(folder)
    missing = [key for key in PROFILE_KEYS if key not in said]
    ask = [key for key in missing if key not in MEASURABLE]
    lines = ['Player profile'] + [f"{key}: {row['value']} {how_known(row)}" for key, row in said.items()]
    lines += [f"rule {i}: {row['value']} (set {row['set']}): the player's own, it holds until they change it"
              for i, row in enumerate(read_rules(folder), 1)]
    if missing:
        lines.append(f"not known: {', '.join(missing)}")
    if ask:
        lines.append(f"ask the player: {', '.join(ask)} (once, at the end of a full review)")
    how = {'timeZone': 'timeZone (a TowerCollect run.json, or the local times the player gives)',
           'boostPrices': 'boostPrices (cells spent on a renewal between two snapshots)'}
    if any(key in missing for key in how):
        lines.append(f"can be measured: {', '.join(text for key, text in how.items() if key in missing)}")
    return lines


def profile(args):
    folder = os.path.dirname(log_path(args.dir))
    if args.set or args.measured or args.rule or args.drop_rule:
        said, rules = read_profile(folder), read_rules(folder)
        today = args.date or datetime.now(timezone.utc).strftime('%Y-%m-%d')
        for key, value in args.set or []:
            said[key] = {'value': checked_value(key, value), 'set': today}
        for key, value in args.measured or []:
            if key in PROFILE_KEYS and key not in MEASURABLE:
                sys.exit(f"advice_log: {key} is the player's to say: store it with --set once they have, in their words. "
                         f"--measured takes {', '.join(MEASURABLE)}.")
            said[key] = {'value': checked_value(key, value), 'set': today, 'measured': True}
        gone = sorted(set(args.drop_rule or []))
        if any(not 1 <= n <= len(rules) for n in gone):
            sys.exit(f'advice_log: no such rule. There are {len(rules)}. Nothing was written.')
        rules = [row for i, row in enumerate(rules, 1) if i not in gone]
        for text in args.rule or []:
            if not text.strip():
                sys.exit('advice_log: a rule is empty.')
            rules.append({'value': one_line(text), 'set': today})
        with open(os.path.join(folder, PROFILE), 'w', encoding='utf-8') as handle:
            handle.write('# Player profile\n\nWhat the export cannot say: what the player said, and what was measured. '
                         'Written by advice_log.py profile.\n\n'
                         + ''.join(f"- {key}: {said[key]['value']} {how_known(said[key])}\n" for key in PROFILE_KEYS if key in said)
                         + ''.join(f"- rule: {row['value']} (set {row['set']})\n" for row in rules))
    if args.json:
        print(json.dumps({**read_profile(folder), 'rules': read_rules(folder)}, indent=1, ensure_ascii=False))
    else:
        print('\n'.join(profile_lines(folder)))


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
        entry = {'date': head.strip(), 'facts': None, 'presets': {}, 'items': [], 'outcomes': [], 'notes': [],
                 'forecasts': [], 'scores': [], 'loose': []}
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
            elif title == FORECASTS and re.fullmatch(r'- \[F(\d+)\] (.+?) · (.+?) · predicted (\S+)(?: \((\S+) to (\S+)\))?(?: · (.*))?', stripped):
                number, model, what, predicted, low, high, words = re.fullmatch(
                    r'- \[F(\d+)\] (.+?) · (.+?) · predicted (\S+)(?: \((\S+) to (\S+)\))?(?: · (.*))?', stripped).groups()
                entry['forecasts'].append({'id': int(number), 'date': entry['date'], 'model': model, 'what': what,
                                           'predicted': predicted, 'low': low, 'high': high, 'note': words})
            elif title == SCORES and re.fullmatch(r'- \[F(\d+)\] measured (\S+)(?: · (.*))?', stripped):
                number, measured, words = re.fullmatch(r'- \[F(\d+)\] measured (\S+)(?: · (.*))?', stripped).groups()
                entry['scores'].append({'id': int(number), 'date': entry['date'], 'measured': measured, 'note': words})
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


def signed_error(predicted, measured):
    """How far over (+) or under (-) the forecast was, as a share of what was measured; None when it cannot be said."""
    p, m = amount(predicted), amount(measured)
    return (p - m) / m if p is not None and m else None


def scored_forecasts(found):
    """Each forecast with its `measured` and `error` once scored, oldest first."""
    scores = {s['id']: s for entry in found for s in entry['scores']}
    return [{**f, 'measured': scores[f['id']]['measured'] if f['id'] in scores else None,
             'error': signed_error(f['predicted'], scores[f['id']]['measured']) if f['id'] in scores else None}
            for entry in found for f in entry['forecasts']]


def open_forecasts(found):
    return [f for f in scored_forecasts(found) if f['measured'] is None]


def forecast_text(f):
    return f"F{f['id']} ({f['date']}) {f['model']} · {f['what']} · predicted {f['predicted']}" \
        + (f" ({f['low']} to {f['high']})" if f['low'] else '')


def forecast_lines(found):
    """How each model has done on this account, and the forecasts still waiting for their measurement."""
    every = scored_forecasts(found)
    if not every:
        return []
    lines = ['', 'Forecasts on this account (+ is predicted over measured): quote a model with its record here']
    for model in dict.fromkeys(f['model'] for f in every):
        errors = [f['error'] for f in every if f['model'] == model and f['error'] is not None]
        if not errors:
            continue
        ordered = sorted(errors)
        middle = (ordered[(len(ordered) - 1) // 2] + ordered[len(ordered) // 2]) / 2
        if len(errors) < RECORD_NEEDS:
            verdict = f'too few to call (under {RECORD_NEEDS})'
        elif ordered[0] > 0:
            verdict = 'has run high every time'
        elif ordered[-1] < 0:
            verdict = 'has run low every time'
        else:
            verdict = 'over and under'
        lines.append(f"{model}: {len(errors)} scored, median {middle:+.0%} ({ordered[0]:+.0%} to {ordered[-1]:+.0%}): {verdict}")
    waiting = [f for f in every if f['measured'] is None]
    if waiting:
        lines += [f'Waiting for a measurement ({len(waiting)}): score each one the export or a recording settles',
                  *map(forecast_text, waiting)]
    return lines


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
    every = [item for item in reversed(open_items(found)) if wanted(item)]
    still, stops = [i for i in every if i['kind'] != TITLES[2]], [i for i in every if i['kind'] == TITLES[2]]
    shown = still if everything else still[:OPEN_SHOWN]
    lines = []
    if still:
        lines += ['', f'Open advice, newest first ({len(still)}): close each one the export settles', *map(item_text, shown)]
    if len(still) > len(shown):
        lines.append(f'... and {len(still) - len(shown)} older open items (--all)')
    if stops:
        lines += ['', f'Standing stops ({len(stops)}): each holds until it is closed, so do not log one again; '
                      'drop those that no longer hold', *map(item_text, stops)]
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
    lines += ['', *profile_lines(folder), *advice_lines(found, everything=everything), *forecast_lines(found)]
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
                          'otherPresets': other_presets(found), 'profile': read_profile(folder), 'rules': read_rules(folder),
                          'forecasts': scored_forecasts(found), 'sessions': len(found)},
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
    c.add_argument('--by-coach', action='store_true', help='the coach did it in the game, at the player\'s request')
    n = command('note', note, 'log a fact that is not advice')
    n.add_argument('text', nargs='+', help='one note an argument')
    n.add_argument('--for', dest='to', choices=NOTE_FOR, help='a report for the people who keep the SDK or TowerCollect')
    ns = command('notes', notes, 'list the notes')
    ns.add_argument('--for', dest='to', choices=NOTE_FOR, help='only the reports for the SDK or for TowerCollect')
    f = command('profile', profile, 'print what is known about the player, or store it')
    f.add_argument('--set', action='append', nargs=2, metavar=('FIELD', 'VALUE'),
                   help='what the player said. ' + '; '.join(f'{key}: {what}' for key, what in PROFILE_KEYS.items()))
    f.add_argument('--measured', action='append', nargs=2, metavar=('FIELD', 'VALUE'),
                   help=f"what a file showed, not the player: {', '.join(MEASURABLE)}")
    f.add_argument('--rule', action='append', metavar='TEXT', help='a standing rule the player set, in their words (repeat for each)')
    f.add_argument('--drop-rule', type=int, action='append', metavar='N', help='take rule N away: the player changed their mind')
    f.add_argument('--json', action='store_true')
    fc = command('forecast', forecast, 'log a figure a model gave for something that will be measured')
    fc.add_argument('--model', required=True, help='the tool that gave it: tournament_wave_plan, survival_rank, plan_spending')
    fc.add_argument('--what', required=True, help='what is forecast, with its unit: "Platinum tournament wave"')
    fc.add_argument('--predicted', required=True, help='the figure: 773, 106.9B')
    fc.add_argument('--low', help='the low end of the model\'s own band')
    fc.add_argument('--high', help='the high end')
    fc.add_argument('--note', help='what it rests on: runs used, the model\'s own error')
    sc = command('score', score, 'say how a forecast turned out')
    sc.add_argument('--id', type=int, required=True, metavar='N', help='the forecast\'s number, without the F')
    sc.add_argument('--measured', required=True, help='what happened: 706')
    sc.add_argument('--note', help='where it was read')
    l = command('last', last, 'print the profile, every open item and the recent outcomes')
    l.add_argument('--preset', help='only the advice for this Workshop preset')
    l.add_argument('--all', action='store_true', help=f'every open item, not only the newest {OPEN_SHOWN}')
    l.add_argument('--json', action='store_true')
    for writes in (a, c, n, f, fc, sc):
        writes.add_argument('--date', help='override the date (default: now, UTC)')
    args = parser.parse_args(argv)
    return args.run(args) or 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
