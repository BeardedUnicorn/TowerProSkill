#!/usr/bin/env python3
"""workshop_presets.py: what each Workshop preset holds, what switching to it costs, and which preset a run used.

    python3 workshop_presets.py --dir ~/.tower-coach/snapshots/<playerKey>          # the presets, and the switch prices
    python3 workshop_presets.py --dir ... --runs                                    # also the preset of each recent run
    python3 workshop_presets.py --dir ... --json

A Workshop preset is its own set of levels, enhancements and unlocks, with its own total of coins spent. The coins are
one pot: a switch gives back what the preset in use has cost and takes what the other one has, so its price is

    coins spent on the preset switched to - coins spent on the preset in use      (negative: coins come back)

The game makes a switch only between rounds (the Workshop is locked while a round is in progress or paused) and only
with the whole price in hand ("NOT ENOUGH COINS: You need ... more coins to switch presets"), so the report says when
the export has a round in progress and when the coins fall short.

An export records that total only for the preset in use, as the coins really paid (discounts included), so the
other presets' totals come from the newest snapshot that had them in use. Standard library only.
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta

SNAPSHOT_NAME = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{4}\.json$')
WORKSHOP = 'readWorkshopFromSaveRoot'
SUFFIXES = [(1e15, 'q'), (1e12, 'T'), (1e9, 'B'), (1e6, 'M'), (1e3, 'K')]


# --------------------------------------------------------------------------------------------
# One snapshot's Workshop
# --------------------------------------------------------------------------------------------

def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def workshop_of(snapshot):
    """The snapshot's Workshop reading, or {} when it has none."""
    value = (snapshot.get('readers') or {}).get(WORKSHOP)
    return value if isinstance(value, dict) and isinstance(value.get('active'), dict) else {}


def current_index(workshop):
    index = (workshop.get('meta') or {}).get('currentPreset')
    return index if isinstance(index, int) and not isinstance(index, bool) and index >= 0 else 0


def preset_names(workshop):
    """Each slot's name. [] on an account whose export names no presets. A name used twice gets its slot number."""
    names = [str(name) for name in (workshop.get('meta') or {}).get('presetNames') or []]
    return [f'{name} (slot {i + 1})' if names.count(name) > 1 else name for i, name in enumerate(names)]


def preset_label(workshop, index):
    names = preset_names(workshop)
    return names[index] if index < len(names) else f'slot {index + 1}'


def find_preset(workshop, wanted):
    """The slot index of a preset given by name (any case) or as "slot 2"; None when there is none."""
    wanted = str(wanted).strip().lower()
    for index, name in enumerate(preset_names(workshop)):
        if wanted in (name.lower(), f'slot {index + 1}'):
            return index
    return None


def preset_levels(workshop):
    """{slot index: {'levels', 'enhancementLevels'}} as each preset really stands.

    The game writes a preset's stored row when it is switched away from, so the row of the preset in use can be
    days behind: `active` is the truth for that one, the stored row for every other.
    """
    if not workshop:
        return {}
    out = {i: {'levels': row.get('levels') or {}, 'enhancementLevels': row.get('enhancementLevels') or {}}
           for i, row in enumerate(workshop.get('presets') or []) if isinstance(row, dict)}
    active = workshop['active']
    out[current_index(workshop)] = {'levels': active.get('levels') or {},
                                    'enhancementLevels': active.get('enhancementLevels') or {}}
    return dict(sorted(out.items()))


def is_empty(levels):
    return not any(level for group in levels.values() for level in group.values())


def coins_spent(workshop):
    """Coins spent on the preset in use, upgrades and enhancements together; None when the export does not say."""
    meta = workshop.get('meta') or {}
    upgrades = meta.get('totalCoinsSpentWorkshop')
    if not is_number(upgrades):
        return None
    enhancements = meta.get('totalCoinsSpentEnhancements')
    return upgrades + (enhancements if is_number(enhancements) else 0)


def level_changes(before, after):
    """{stat: [from, to]} over upgrades and enhancements."""
    out = {}
    for group in ('levels', 'enhancementLevels'):
        for stat, level in after[group].items():
            if (before[group].get(stat) or 0) != (level or 0):
                out[stat] = [before[group].get(stat) or 0, level or 0]
    return out


# --------------------------------------------------------------------------------------------
# The snapshot folder
# --------------------------------------------------------------------------------------------

def snapshot_files(folder):
    """Snapshot paths in a player folder, oldest first."""
    try:
        return sorted(os.path.join(folder, name) for name in os.listdir(folder) if SNAPSHOT_NAME.match(name))
    except OSError:
        return []


def read_snapshot(path):
    try:
        with open(path, encoding='utf-8') as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and isinstance(data.get('readers'), dict) else None


def newest_workshop(folder):
    """The Workshop reading of the newest readable snapshot in a player folder, or {}."""
    for path in reversed(snapshot_files(folder)):
        snapshot = read_snapshot(path)
        if snapshot:
            return workshop_of(snapshot)
    return {}


def parse_time(text):
    if not isinstance(text, str):
        return None
    try:
        moment = datetime.fromisoformat(re.sub(r'(\.\d{6})\d+', r'\1', text.replace('Z', '+00:00')))
    except ValueError:
        return None
    return moment if moment.tzinfo else None


def exported_at(snapshot):
    return parse_time((snapshot.get('meta') or {}).get('exportedAt'))


# --------------------------------------------------------------------------------------------
# Presets and switch prices
# --------------------------------------------------------------------------------------------

def round_in_progress(snapshot):
    """The round the export was written in, as {'tier', 'wave'}: the game switches no preset until it is over.

    False when the export says there is none, None when it does not say.
    """
    battle = (snapshot.get('readers') or {}).get('readCurrentRunFromSaveRoot') or {}
    if battle.get('roundActive') is True:
        return {'tier': battle.get('currentTier'), 'wave': battle.get('currentWave')}
    return False if battle.get('roundActive') is False else None


def presets_report(snapshots):
    """The newest snapshot's presets, each with its last known spend and what a switch to it costs."""
    newest = snapshots[-1]
    workshop = workshop_of(newest)
    in_use = current_index(workshop)
    here = coins_spent(workshop)
    coins = (((newest['readers'].get('readCurrenciesFromSaveRoot') or {}).get('balances')) or {}).get('coins')
    rows, empty = [], []
    for index, levels in preset_levels(workshop).items():
        name = preset_label(workshop, index)
        if index != in_use and is_empty(levels):
            empty.append(name)
            continue
        row = {'slot': index + 1, 'name': name, 'inUse': index == in_use, **levels,
               'coinsSpent': None, 'coinsSpentAt': None, 'changedSince': {}, 'switchCost': None}
        for snapshot in reversed(snapshots):
            then = workshop_of(snapshot)
            if then and current_index(then) == index and coins_spent(then) is not None:
                row['coinsSpent'] = coins_spent(then)
                row['coinsSpentAt'] = (snapshot.get('meta') or {}).get('exportedAt')
                row['changedSince'] = level_changes(preset_levels(then)[index], levels)
                break
        if index != in_use and here is not None and row['coinsSpent'] is not None:
            row['switchCost'] = row['coinsSpent'] - here
        rows.append(row)
    return {'exportedAt': (newest.get('meta') or {}).get('exportedAt'), 'hasPresets': bool(preset_names(workshop)),
            'inUse': preset_label(workshop, in_use) if preset_names(workshop) else None,
            'coins': coins if is_number(coins) else None, 'roundInProgress': round_in_progress(newest),
            'presets': rows, 'emptySlots': empty}


# --------------------------------------------------------------------------------------------
# Which preset a run used
# --------------------------------------------------------------------------------------------

def has_global_presets(snapshot):
    """Whether the Global Presets lab is done: a tournament can then be entered with another preset than the one in use."""
    labs = (snapshot['readers'].get('readLabsFromSaveRoot') or {}).get('researches') or []
    return any(isinstance(lab, dict) and lab.get('slug') == 'global_presets' and (lab.get('level') or 0) > 0 for lab in labs)


def run_presets(snapshots):
    """The newest snapshot's runs, newest first, each with the Workshop preset it was played on and how that is known.

    A run record does not name its preset. `seen`: a snapshot was taken during the run. `likely`: the snapshots
    before and after the run have the same preset in use and no stored row changed between them (a row is
    written by a switch, so a change means the player switched away and back). Otherwise `unknown`. A Dissonant run
    is only ever `seen`: it is the run a player switches for, and switches back from.
    """
    dated = sorted(((exported_at(s), s) for s in snapshots if exported_at(s) and workshop_of(s)), key=lambda item: item[0])
    newest = snapshots[-1]
    global_presets = has_global_presets(newest)
    out = []
    for run in newest.get('runs') or []:
        end = parse_time(run.get('battleDate')) if isinstance(run, dict) else None
        if not end:
            continue
        seconds = run.get('realTime')
        start = end - timedelta(seconds=seconds) if is_number(seconds) else None
        row = {'ended': run['battleDate'], 'tier': run.get('tier'), 'wave': run.get('wave'),
               'tournament': run.get('isTournament') is True, 'dissonant': bool(run.get('dissonanceType')),
               'preset': None, 'known': 'unknown'}
        out.append(row)
        if start is None or (row['tournament'] and global_presets):
            continue
        for moment, snapshot in dated:
            battle = snapshot['readers'].get('readCurrentRunFromSaveRoot') or {}
            if start <= moment <= end and battle.get('roundActive') is True and battle.get('currentTier') == run.get('tier') \
                    and not row['tournament']:
                row['preset'], row['known'] = _label(snapshot), 'seen'
        if row['known'] == 'seen' or row['dissonant']:
            continue
        before = [s for moment, s in dated if moment <= start][-1:]
        within = [s for moment, s in dated if start < moment < end]
        after = [s for moment, s in dated if moment >= end][:1]
        around = [workshop_of(s) for s in before + within + after]
        if before and after and all(current_index(w) == current_index(around[0]) and w.get('presets') == around[0].get('presets')
                                    for w in around):
            row['preset'], row['known'] = _label(after[0]), 'likely'
    return sorted(out, key=lambda row: row['ended'], reverse=True)


def _label(snapshot):
    workshop = workshop_of(snapshot)
    return preset_label(workshop, current_index(workshop))


# --------------------------------------------------------------------------------------------
# Text
# --------------------------------------------------------------------------------------------

def fmt_coins(value):
    if value is None:
        return 'unknown'
    size, suffix = next(((s, t) for s, t in SUFFIXES if abs(value) >= s), (1, ''))
    return ('%.2f' % (value / size)).rstrip('0').rstrip('.') + suffix


def switch_text(row, coins):
    cost = row['switchCost']
    if cost is None:
        return 'switch price unknown: no snapshot had this preset in use. Read the price the game asks'
    about = 'about ' if row['changedSince'] else ''
    if cost <= 0:
        return f'switching to it gives back {about}{fmt_coins(-cost)} coins; keep them, the way back costs the same'
    text = f'switching to it costs {about}{fmt_coins(cost)} coins'
    if coins is not None:
        text += f' ({fmt_coins(coins)} in hand' + (f', {fmt_coins(cost - coins)} short: the game refuses the switch until then)'
                                                   if coins < cost else ')')
    return text


def render(report, runs=None):
    lines = [f"# Workshop presets (export {report['exportedAt'] or '?'})", '']
    if not report['hasPresets']:
        lines.append('This export names no Workshop presets: the account has one Workshop, and its levels are `active`.')
    elif report.get('roundInProgress'):
        battle = report['roundInProgress']
        where = ', '.join(f'{word} {battle[key]}' for word, key in (('Tier', 'tier'), ('wave', 'wave')) if battle[key] is not None)
        lines += [f"A round is in progress{f' ({where})' if where else ''}: the Workshop is locked until it ends or is ended, "
                  'so no preset can be switched now. The prices below are for after it.', '']
    elif report.get('roundInProgress') is False:
        lines += ['No round in progress: a preset can be switched now, if its whole price is in hand.', '']
    else:
        lines += ['The export does not say whether a round is in progress: the game switches a preset only when none is.', '']
    for row in report['presets'] if report['hasPresets'] else []:
        lines.append(f"## {row['name']} (slot {row['slot']}){' — IN USE' if row['inUse'] else ''}")
        if row['coinsSpent'] is not None:
            lines.append(f"coins spent on it: {fmt_coins(row['coinsSpent'])}"
                         + ('' if row['inUse'] else f" (last seen in use {row['coinsSpentAt']})"))
        if row['changedSince']:
            lines.append('levels changed since that reading, so the total is out of date: '
                         + ', '.join(f'{stat} {a} -> {b}' for stat, (a, b) in row['changedSince'].items()))
        if not row['inUse']:
            lines.append(switch_text(row, report['coins']))
        for title, group in (('levels', 'levels'), ('enhancements', 'enhancementLevels')):
            bought = [f'{stat} {level}' for stat, level in row[group].items() if level]
            zero = [stat for stat, level in row[group].items() if not level]
            lines.append(f"{title}: {', '.join(bought) or 'none'}"
                         + (f". At 0: {', '.join(zero)}" if zero and title == 'levels' else ''))
        lines.append('')
    if report['emptySlots']:
        lines.append(f"Empty: {', '.join(report['emptySlots'])} (the export names five slots whether or not they are unlocked)")
    if runs is not None and report['hasPresets']:
        lines += ['', '## Runs, newest first (seen = a snapshot was taken during the run; likely = the same preset before and after)']
        for row in runs:
            kind = 'tournament' if row['tournament'] else 'dissonant' if row['dissonant'] else 'farm'
            lines.append(f"{row['ended'][:16]}  T{row['tier']} W{row['wave']} {kind}: "
                         + (f"{row['preset']} ({row['known']})" if row['preset'] else 'preset unknown'))
    return '\n'.join(lines).rstrip() + '\n'


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--dir', required=True, help='the player folder snapshot.mjs printed')
    parser.add_argument('--runs', action='store_true', help='also say which preset each run was played on')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    folder = os.path.expanduser(args.dir)
    snapshots = [s for s in map(read_snapshot, snapshot_files(folder)) if s]
    if not snapshots:
        sys.exit(f'workshop_presets: no snapshots in {folder}. Pass the player folder snapshot.mjs printed '
                 '(~/.tower-coach/snapshots/<playerKey>, or the one under your --out folder).')
    if not workshop_of(snapshots[-1]):
        sys.exit('workshop_presets: the newest snapshot holds no Workshop reading.')
    report = presets_report(snapshots)
    runs = run_presets(snapshots) if args.runs else None
    if args.json:
        print(json.dumps({**report, **({'runs': runs} if args.runs else {})}, indent=1, ensure_ascii=False))
    else:
        sys.stdout.write(render(report, runs))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
