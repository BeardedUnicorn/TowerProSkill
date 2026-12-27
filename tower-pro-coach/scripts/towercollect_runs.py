#!/usr/bin/env python3
"""Summarise TowerCollect runs battle by battle, as measured, for the coach.

TowerCollect (github.com/BeardedUnicorn/TowerCollect) records a battle of The Tower from
screenshots and writes one folder per run under its out/: readings.jsonl (a row per wave),
events.jsonl (battle end, ROUND STATS, upgrade cards, coin bonuses, info pop-ups, perks, the
game's export clocks) and stats-sections.jsonl (the whole STATS list, every wave). This script
reads those files and prints, per battle, the figures the game itself showed: no model.

    python3 towercollect_runs.py                      # find out/ and summarise every battle
    python3 towercollect_runs.py ~/code/TowerCollect/out
    python3 towercollect_runs.py out/2026-12-05T12-13-20 --latest 3
    python3 towercollect_runs.py --tier 7 --json      # machine-readable
    python3 towercollect_runs.py --summary            # medians per tier; farm, Dissonant and tournament apart
    python3 towercollect_runs.py --summary --snapshot ~/.tower-coach/snapshots/<playerKey>
                                                      # and mark battles the export's run list holds
    python3 towercollect_runs.py --export-dirs        # the export-copy folders, for snapshotsDir

Battles are kept apart by game build (1301 is v29.2.3, 1320 is v30.0.0, 1330 is v30.0.2) and by kind: a Dissonant
run goes without one Workshop tab, so its income and death wave say nothing about a farm run. A Workshop survey
(out/workshop-<time>/workshop.json) and the file of recorded tournaments (out/tournament-recordings.json), when
there are any, are named with the summary. Each battle names the Workshop preset it was played on when an export copy
kept during it says (a run record never does), and a summary line counts them.

A usual battle is a farm run only when it was bought for with the buy list most usual battles use (TowerCollect's
upgrade preset, "Farm" on most accounts). One played on another list (a milestone push, a rush) has a line of its own,
because its income and death wave say nothing about farming. Income leaves out battles the player ended when the line
has others. Newer runs also say the tournament's heat, the life saves used, the seconds paused for buying and whether
the preset's perks were set: under --json for each battle, and the newest tournament's heat in a note.

A run TowerCollect's `--mend` has corrected is read from its *.mended.jsonl files.

Values that were not read are null and say why under "warnings", never guessed. Every number
is parsed from the game's text (K, M, B, T, q, Q, s, S, O, N, D) and the text is kept beside it.
Python 3 standard library only.
"""

import argparse
import json
import os
import re
import statistics
import sys
from collections import Counter

SUFFIXES = {'K': 1e3, 'M': 1e6, 'B': 1e9, 'T': 1e12, 'q': 1e15, 'Q': 1e18, 's': 1e21, 'S': 1e24,
            'O': 1e27, 'N': 1e30, 'D': 1e33}
CANDIDATE_ROOTS = ['out', '~/code/TowerCollect/out', '~/TowerCollect/out', '~/Developer/TowerCollect/out']
# What the end box says when no enemy killed the tower: the player ended the battle. The SDK reads
# the same as Apathy (killedBy -1, 99 or 255 in the export).
PLAYER_ENDED_KILLERS = {'', 'apathy', 'none', 'unknown', 'player', 'quit', 'ended'}
LOOKALIKES = str.maketrans({'฿': 'B', 'Ⲙ': 'M', 'К': 'K', 'В': 'B', 'М': 'M', 'Т': 'T'})
# The export's DissonanceSelected (and a run record's dissonanceType): the Workshop tab a Dissonant run goes without.
DISSONANT_TABS = {1: 'Attack', 2: 'Defense', 3: 'Utility', 4: 'Ultimate Weapons'}
SNAPSHOT_NAME = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{4}\.json$')


def amount(text):
    """'1.23B' -> 1.23e9, '$4.5M' -> 4.5e6, '28779 [17.8%]' -> 28779, 'x5.47' -> 5.47; None if unreadable."""
    if text is None:
        return None
    if isinstance(text, (int, float)):
        return float(text)
    figure = str(text).split('[')[0].strip()
    # "x5,47" is the recogniser's x5.47; "1,234,567" is a thousands separator.
    figure = figure.replace(',', '.') if re.fullmatch(r'\D*\d+,\d{1,2}\D*', figure) else figure.replace(',', '')
    figure = figure.lstrip('$x×').strip()
    # The recogniser's lookalikes for a suffix letter: "2.19฿" is 2.19B.
    figure = figure.translate(LOOKALIKES)
    match = re.fullmatch(r'(-?\d+(?:\.\d+)?)\s*([KMBTqQsSOND]?)%?', figure)
    if not match:
        return None
    return float(match.group(1)) * SUFFIXES.get(match.group(2), 1)


def seconds(text):
    """'4h 24m 53s' / '1d 2h 3m 4s' / '20m 46s' -> seconds; None if unreadable."""
    if not text:
        return None
    parts = re.findall(r'(\d+)\s*([dhms])', str(text))
    if not parts:
        return None
    unit = {'d': 86400, 'h': 3600, 'm': 60, 's': 1}
    return sum(int(n) * unit[u] for n, u in parts)


def read_jsonl(path):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, encoding='utf-8') as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except ValueError:
                continue  # a line cut by a crash
    return rows


def title_wave(title):
    match = re.search(r'Wave(\d+)', str(title or ''))
    return int(match.group(1)) if match else None


def event_wave(event):
    wave = event.get('wave')
    return wave if isinstance(wave, int) else title_wave(event.get('title'))


def run_file(run, name):
    """A run's record file as TowerCollect's `--mend` left it: <name>.mended.jsonl when it wrote one
    (the same lines, misread figures put right), else the file as captured."""
    mended = os.path.join(run, name[:-len('.jsonl')] + '.mended.jsonl')
    return mended if os.path.exists(mended) else os.path.join(run, name)


def export_dirs(runs, surveys=()):
    """Each run's exports/ folder: the copies of tool_export.json TowerCollect kept, every few
    minutes, which the SDK's survival fit reads as readings of the account (snapshotsDir). A
    Workshop survey keeps a copy from before and after it too: the account outside a battle."""
    folders = sorted(list(runs) + list(surveys), key=lambda f: os.path.basename(f.rstrip('/')).replace('workshop-', ''))
    return [os.path.abspath(os.path.join(f, 'exports')) for f in folders if os.path.isdir(os.path.join(f, 'exports'))]


def find_surveys(paths):
    """Workshop survey folders (out/workshop-<time>/ holding workshop.json), oldest first by name.

    `./capture --workshop-survey` reads every Workshop card and Ultimate Weapon box outside a
    battle. A survey is not a run: it has no readings.jsonl, so find_runs never lists it."""
    surveys = []
    for path in paths:
        path = os.path.expanduser(path)
        if os.path.exists(os.path.join(path, 'workshop.json')):
            surveys.append(path)
            continue
        if not os.path.isdir(path):
            continue
        for name in sorted(os.listdir(path)):
            folder = os.path.join(path, name)
            if os.path.exists(os.path.join(folder, 'workshop.json')):
                surveys.append(folder)
    return surveys


def survey_note(folder):
    """One line on a Workshop survey: when, the game build, and whether its SDK check was run."""
    try:
        with open(os.path.join(folder, 'workshop.json')) as handle:
            survey = json.load(handle)
    except (OSError, ValueError):
        return {'folder': os.path.abspath(folder), 'error': 'workshop.json could not be read'}
    export = survey.get('export') or {}
    tabs = survey.get('tabs') or []
    return {
        'folder': os.path.abspath(folder),
        'at': survey.get('at'),
        'gameBuild': export.get('gameVersion'),
        'upgradesRead': sum(len(t.get('upgrades') or []) for t in tabs),
        'weaponsRead': sum(len(t.get('weapons') or []) for t in tabs),
        'aborted': survey.get('aborted'),
        'sdkCheck': os.path.exists(os.path.join(folder, 'workshop-check.jsonl')),
    }


def recordings_note(paths):
    """The newest tournament-recordings.json under the paths, for tournament_wave_plan's recordingsPath.

    The player writes it with TowerCollect's `pnpm tournament-recordings`; it does not follow new runs
    by itself, so its last tournament says how current it is."""
    files = [os.path.join(os.path.expanduser(p), 'tournament-recordings.json') for p in paths]
    files = [f for f in files if os.path.isfile(f)]
    if not files:
        return None
    path = max(files, key=os.path.getmtime)
    try:
        with open(path, encoding='utf-8') as handle:
            recordings = json.load(handle).get('recordings') or []
    except (OSError, ValueError, AttributeError):
        return {'file': os.path.abspath(path), 'error': 'could not be read'}
    return {'file': os.path.abspath(path), 'recordings': len(recordings),
            'lastEnded': max((str(r.get('endedAt') or '') for r in recordings), default=None)}


def exports_during(run, events):
    """The export copies kept while the battle ran, read one at a time, oldest first. The copy taken as a battle
    starts is left out: it can be of the battle before."""
    for event in events:
        if event.get('kind') != 'exportSaved' or event.get('why') == 'start':
            continue
        try:
            with open(os.path.join(run, str(event.get('file'))), encoding='utf-8') as handle:
                export = json.load(handle)
        except (OSError, ValueError):
            continue
        if isinstance(export, dict) and export.get('RoundActiveBool'):
            yield export


def workshop_preset(run, events):
    """The Workshop preset the battle was played on, by name, from an export written during it. None when no copy says.

    A preset cannot be changed during a battle, so one copy is enough.
    """
    for export in exports_during(run, events):
        index, names = export.get('CurrentWorkshopPreset'), export.get('WorkshopPresetName')
        if isinstance(index, int) and isinstance(names, list) and 0 <= index < len(names) and str(names[index]).strip():
            return str(names[index]).strip()
    return None


def dissonant_tab(run, events):
    """The Workshop tab a Dissonant run goes without ('Utility'), False for a usual battle, None if nothing says.

    An export written during the battle has the last word; one copied as the battle starts can be of the battle
    before, so it is asked last. Runs before TowerCollect 164ad82 (2026-12-13) do not say it in their events:
    their export copies do.
    """
    saved = [e for e in events if e.get('kind') == 'exportSaved']
    during = [e for e in saved if e.get('why') != 'start']
    said = [e['dissonant'] for e in during if 'dissonant' in e]
    if said:
        return said[-1]
    started = [e for e in events if e.get('kind') == 'battleStarted']
    for event in started:
        if event.get('by') == 'Dissonant Run':
            return re.sub(r'\s*disabled$', '', str(event.get('disabled') or '')) or 'tab not said'
    for export in exports_during(run, events):
        if 'DissonanceActive' in export:
            return DISSONANT_TABS.get(export.get('DissonanceSelected'), 'tab not said') if export['DissonanceActive'] else False
    said = [e['dissonant'] for e in saved if 'dissonant' in e]
    if said:
        return said[-1]
    return False if any(e.get('by') for e in started) else None


def run_json(run):
    try:
        with open(os.path.join(run, 'run.json'), encoding='utf-8') as handle:
            said = json.load(handle)
    except (OSError, ValueError):
        return {}
    return said if isinstance(said, dict) else {}


def upgrade_preset(events):
    """The buy list the battle was bought for with, as TowerCollect's last `upgradePreset` event names it:
    {name, cardPreset, why}; None on runs from before the event (2026-12-14) and when no list was in use."""
    named = [e for e in events if e.get('kind') == 'upgradePreset' and str(e.get('to') or '').strip()]
    if not named:
        return None
    last = named[-1]
    return {'name': str(last['to']).strip(), 'cardPreset': str(last.get('cardPreset') or '').strip() or None, 'why': last.get('why')}


def life_saves(events):
    """The waves Second Wind, Demon Mode and Nuke were used at, as the tool saw them; None when it saw none."""
    waves = lambda kind, **want: sorted({event_wave(e) for e in events if e.get('kind') == kind and event_wave(e) is not None
                                         and all(e.get(k) == v for k, v in want.items())})
    out = {'secondWind': waves('secondWind'), 'demonMode': waves('demonMode'), 'nuke': waves('nukeTap')}
    order = next((e.get('order') for e in reversed(events) if e.get('kind') == 'lifeSaves' and e.get('order')), None)
    if order:
        out['order'] = order
    return out if order or any(out.values()) else None


def run_build(run):
    """The game build a run was captured on (run.json's gameVersion: 1301 is v29.2.3, 1320 v30.0.0, 1330 v30.0.2)."""
    try:
        with open(os.path.join(run, 'run.json')) as handle:
            build = json.load(handle).get('gameVersion')
    except (OSError, ValueError):
        return None
    return build if isinstance(build, int) else None


def find_runs(paths):
    """Run folders (holding readings.jsonl) under each path, oldest first by name."""
    runs = []
    for path in paths:
        path = os.path.expanduser(path)
        if os.path.exists(os.path.join(path, 'readings.jsonl')):
            runs.append(path)
            continue
        if not os.path.isdir(path):
            continue
        for name in sorted(os.listdir(path)):
            run = os.path.join(path, name)
            if os.path.exists(os.path.join(run, 'readings.jsonl')):
                runs.append(run)
    return runs


def section_row(sections, section, row):
    return ((sections or {}).get(section) or {}).get(row)


def summarise_battle(run, battle, rows, events, sweeps, dissonant=None):
    warnings = []
    waves = sorted({r['panelWave'] for r in rows if isinstance(r.get('panelWave'), int)})
    tiers = [r.get('tier') for r in rows if r.get('tier') is not None]
    tier = statistics.mode(tiers) if tiers else None
    tournament = any(r.get('tournament') for r in rows) or any(e.get('kind') == 'tournament' for e in events)
    out = {
        'run': os.path.basename(run.rstrip('/')),
        'battle': battle,
        'tier': tier,
        'tournament': tournament,
        'dissonant': False if tournament else dissonant,
        'firstWave': waves[0] if waves else None,
        'lastWaveRead': waves[-1] if waves else None,
        'wavesRead': len(waves),
    }
    speeds = [r.get('gameSpeed') for r in rows if r.get('gameSpeed') is not None]
    out['displayedGameSpeed'] = speeds[-1] if speeds else None

    # The battle's end, as the game's box said it.
    ended = [e for e in events if e.get('kind') == 'battleEnded']
    end = next((e for e in reversed(ended) if e.get('wave') is not None), ended[-1] if ended else None)
    if end:
        out['end'] = {k: end.get(k) for k in ('wave', 'tier', 'killedBy', 'by', 'league', 'rank', 'coinsEarned') if end.get(k) is not None}
        out['end']['playerEnded'] = str(end.get('killedBy') or '').strip().lower() in PLAYER_ENDED_KILLERS
        if out['end']['playerEnded']:
            warnings.append('the player ended this battle (no killer on the end box): its wave is not a death wave')
    else:
        out['end'] = None
        warnings.append('no battleEnded event: the battle was still running or the capture stopped first')

    # ROUND STATS: the game's own Battle Report and totals.
    report = next((e for e in reversed(events) if e.get('kind') == 'roundStats' and e.get('sections')), None)
    # The sweep of the highest wave: a sweep made as the next battle began reads zeros.
    sweep = max(sweeps, key=lambda x: x.get('sweepWave') or title_wave(x.get('title')) or 0) if sweeps else None
    last_sections = (report or {}).get('sections') or (sweep or {}).get('sections') or {}
    source = 'roundStats' if report else ('last STATS sweep' if sweep else None)
    if last_sections:
        br = last_sections.get('Battle Report') or {}
        game_s, real_s = seconds(br.get('Game Time')), seconds(br.get('Real Time'))
        out['report'] = {
            'source': source,
            'gameTime': br.get('Game Time'), 'realTime': br.get('Real Time'),
            'gameSeconds': game_s, 'realSeconds': real_s,
            'coinsEarned': amount(br.get('Coins Earned')), 'coinsPerHour': amount(br.get('Coins Per Hour')),
            'cellsEarned': amount(br.get('Cells Earned')), 'cellsPerHour': amount(br.get('Cells Per Hour')),
            'text': br,
        }
        if source != 'roundStats':
            warnings.append('no ROUND STATS read for this battle: report figures are from the last STATS sweep, not the end')
    else:
        out['report'] = None

    # Real game speed: the game's own clocks in its export, then the Battle Report's.
    clocks = [e for e in events if e.get('kind') == 'gameExport' and e.get('gameplayTime') and e.get('realTime')]
    if len(clocks) >= 2:
        a, b = clocks[0], clocks[-1]
        dg, dr = b['gameplayTime'] - a['gameplayTime'], b['realTime'] - a['realTime']
        out['realGameSpeed'] = {'value': round(dg / dr, 3) if dr > 0 else None, 'from': 'export clocks', 'exports': len(clocks)}
    elif out['report'] and out['report']['gameSeconds'] and out['report']['realSeconds']:
        out['realGameSpeed'] = {'value': round(out['report']['gameSeconds'] / out['report']['realSeconds'], 3),
                                'from': 'Battle Report (includes pauses)'}
    else:
        out['realGameSpeed'] = None

    # The game build, by the export the game wrote during the battle, else the run's own record.
    builds = [e['gameVersion'] for e in events if e.get('kind') == 'gameExport' and isinstance(e.get('gameVersion'), int)]
    out['gameBuild'] = builds[-1] if builds else run_build(run)

    # In-run cash: the game's own count of cash earned this battle (TowerCollect d0889d3 and later),
    # over the battle so far and over the stretch between the last two exports.
    paid = [e for e in events if e.get('kind') == 'gameExport' and isinstance(e.get('cashEarned'), (int, float))
            and isinstance(e.get('realTime'), (int, float)) and e['realTime'] > 0]
    if paid:
        last = paid[-1]
        cash = {'earned': last['cashEarned'], 'wave': last.get('wave'),
                'perMinute': round(last['cashEarned'] / (last['realTime'] / 60)), 'latestPerMinute': None}
        if len(paid) >= 2:
            gained, span = last['cashEarned'] - paid[-2]['cashEarned'], last['realTime'] - paid[-2]['realTime']
            if gained >= 0 and span > 0:
                cash['latestPerMinute'] = round(gained / (span / 60))
        out['cash'] = cash
    else:
        out['cash'] = None

    # Wave Skip as the game counted it: the export's WavesSkipped over its wave, at the last export read.
    counted = [e for e in events if e.get('kind') == 'gameExport'
               and isinstance(e.get('wavesSkipped'), (int, float)) and isinstance(e.get('wave'), (int, float)) and e['wave'] > 0]
    if counted:
        last = counted[-1]
        out['waveSkip'] = {'skipped': last['wavesSkipped'], 'wave': last['wave'],
                           'share': round(last['wavesSkipped'] / last['wave'], 4), 'from': 'game export'}
    else:
        out['waveSkip'] = None

    # Coin bonus as the battle screen showed it.
    bonuses = [e for e in events if e.get('kind') == 'coinBonuses']
    if bonuses:
        last = bonuses[-1]
        out['coinBonus'] = {'wave': event_wave(last), 'multiplier': last.get('multiplier'), 'total': last.get('total'), 'rows': last.get('rows')}
    else:
        out['coinBonus'] = None

    # Death Wave health bonus: the Health pop-up's "Bonus from Death Wave", with STATS tagged kills.
    tagged_by_wave = {}
    for s in sweeps:
        wave = s.get('sweepWave') or title_wave(s.get('title'))
        tagged = amount(section_row(s.get('sections'), 'Killed With Effect Active', 'Death Wave'))
        if wave and tagged is not None:
            tagged_by_wave[wave] = tagged
    dw = []
    for e in events:
        if e.get('kind') != 'upgradeInfo':
            continue
        for detail in e.get('details') or []:
            if str(detail.get('label', '')).lower().startswith('bonus from death wave'):
                wave = event_wave(e)
                near = [w for w in tagged_by_wave if wave is not None and abs(w - wave) <= 1]
                dw.append({'wave': wave, 'multiplier': amount(detail.get('value')), 'text': detail.get('value'),
                           'taggedKills': tagged_by_wave[min(near, key=lambda w: abs(w - wave))] if near else None})
    out['deathWaveHealth'] = dw or None
    if last_sections:
        out['deathWaveTaggedKills'] = amount(section_row(last_sections, 'Killed With Effect Active', 'Death Wave'))
        out['bonusHealthFromDeathWave'] = section_row(last_sections, 'Bonus Health Gained', 'From Death Wave')

    # Enemies per played wave from the STATS count each wave ended on.
    # A row that also stands for waves the tool let by (lean filming, x6) is not one wave's gain.
    counts, several = {}, set()
    for r in rows:
        if r.get('wavesPassedOver'):
            several.add(r.get('panelWave'))
        total = amount((r.get('stats') or {}).get('Total Enemies'))
        if isinstance(r.get('panelWave'), int) and total is not None and r.get('statsAt') == 'end':
            counts[r['panelWave']] = total
    gains = [counts[w] - counts[w - 1] for w in counts
             if w not in several and w - 1 in counts and counts[w] >= counts[w - 1]]
    out['enemiesPerWave'] = {'median': statistics.median(gains), 'waves': len(gains)} if gains else None

    # The upgrade cards as the game showed them: in-run values, every card, module and lab applied.
    stats = [e for e in events if e.get('kind') == 'towerStats' and e.get('stats')]
    if stats:
        merged = {}
        for e in stats:
            for name, stat in e['stats'].items():
                merged[name] = {'value': stat.get('value'), 'number': stat.get('number'), 'unit': stat.get('unit'),
                                'level': stat.get('level'), 'wave': stat.get('wave') or event_wave(e)}
        out['towerStats'] = merged
    else:
        out['towerStats'] = None

    # Perks the battle had at its last read of the list.
    perks = [e for e in events if e.get('kind') == 'perks' and e.get('active')]
    out['perks'] = [p.get('perk') or p.get('raw') for p in perks[-1]['active']] if perks else None

    # What the newer runs also say: the buy list and cards, a tournament's heat, the life saves, time paused for buying.
    out['upgradePreset'] = upgrade_preset(events)
    out['cardPreset'] = (out['upgradePreset'] or {}).get('cardPreset') \
        or (((run_json(run).get('export') or {}).get('cardPreset') or None) if battle == 1 else None)
    heats = [e for e in events if e.get('kind') == 'tournamentHeat' and e.get('heat')]
    out['heat'] = [{'name': h.get('name'), 'level': h.get('level'), 'text': h.get('text')} for h in heats[-1]['heat']] if heats else None
    entry = next((e for e in events if e.get('kind') == 'tournamentEntry' and e.get('league')), None)
    if entry and out['end'] is not None and not out['end'].get('league'):
        out['end']['league'] = entry['league']
    out['league'] = (out['end'] or {}).get('league') or (entry or {}).get('league')
    out['lifeSaves'] = life_saves(events)
    paused = [e['seconds'] for e in events if e.get('kind') == 'paused' and isinstance(e.get('seconds'), (int, float))]
    out['pausedSeconds'] = round(sum(paused), 1) if paused else None
    put = [e for e in events if e.get('kind') == 'perksSet']
    out['perksSet'] = {k: put[-1].get(k) for k in ('preset', 'done', 'missing', 'put', 'out', 'moved') if put[-1].get(k) not in (None, [])} if put else None

    # Survival totals at the last wave read (Damage Taken, Health Regenerated, Damage Blocked).
    survival = [r for r in rows if r.get('survival') and r.get('survivalComplete') is not False]
    out['survival'] = {'wave': survival[-1].get('panelWave'), 'rows': survival[-1]['survival']} if survival else None

    out['warnings'] = warnings
    return out


def run_parts(run):
    """Each battle of one run, with its rows, events and sweeps.

    TowerCollect before 9c73688 wrote battle 1 on every event of a battle it did not start, so when
    the events do not name every battle the rows have, events and sweeps are put in battles by time:
    each battle from its first row.
    """
    rows = [r for r in read_jsonl(run_file(run, 'readings.jsonl')) if r.get('kind') != 'lateStats']
    events = read_jsonl(run_file(run, 'events.jsonl'))
    sweeps = [s for s in read_jsonl(run_file(run, 'stats-sections.jsonl')) if s.get('sections')]
    battles = sorted({r.get('battle', 1) for r in rows})
    warnings = []
    named = {e.get('battle', 1) for e in events}
    if len(battles) > 1 and not set(battles) <= named:
        starts = sorted((min(str(r.get('capturedAt', '')) for r in rows if r.get('battle', 1) == b), b) for b in battles)
        def by_time(item):
            at = str(item.get('at', ''))
            owner = starts[0][1]
            for start, battle in starts:
                if at >= start:
                    owner = battle
            return owner
        for item in events + sweeps:
            item['battle'] = by_time(item)
        warnings.append('events put in battles by time (a run made before TowerCollect 9c73688)')
    parts = []
    for i, battle in enumerate(battles):
        b_rows = [r for r in rows if r.get('battle', 1) == battle]
        b_events = [e for e in events if e.get('battle', 1) == battle]
        waves = [r['panelWave'] for r in b_rows if isinstance(r.get('panelWave'), int)]
        tiers = [r.get('tier') for r in b_rows if r.get('tier') is not None]
        started = any(e.get('kind') == 'battleStarted' for e in b_events)
        continues_file = os.path.join(run, 'continues')
        continues = open(continues_file).read().strip() if i == 0 and os.path.exists(continues_file) else None
        parts.append({
            'run': run, 'battle': battle, 'rows': b_rows, 'events': b_events,
            'sweeps': [x for x in sweeps if x.get('battle', 1) == battle],
            'tier': statistics.mode(tiers) if tiers else None,
            'tournament': any(r.get('tournament') for r in b_rows) or any(e.get('kind') == 'tournament' for e in b_events),
            'dissonant': dissonant_tab(run, b_events),
            'workshopPreset': workshop_preset(run, b_events),
            'first': min(waves) if waves else None, 'last': max(waves) if waves else None,
            'metPartWay': i == 0 and bool(continues or (waves and min(waves) > 1 and not started)),
            'ended': any(e.get('kind') == 'battleEnded' for e in b_events),
            'warnings': list(warnings),
        })
    return parts


def join_battles(parts):
    """Joins a run's first battle to the battle before when it carried it on.

    As TowerCollect's sdk-fixtures does: same tier and kind, met part way (a later wave than 1 with
    no start seen, or a `continues` file), and its first wave not below the last one read before.
    """
    battles = []
    for part in parts:
        before = battles[-1][-1] if battles else None
        if (before and part['metPartWay'] and not before['ended'] and part['tier'] == before['tier']
                and part['tournament'] == before['tournament']
                and (part['dissonant'] is None or before['dissonant'] is None or part['dissonant'] == before['dissonant'])
                and part['first'] is not None
                and before['last'] is not None and part['first'] >= before['last']):
            battles[-1].append(part)
        else:
            battles.append([part])
    return battles


def summarise(battle_parts):
    first = battle_parts[0]
    rows = [r for p in battle_parts for r in p['rows']]
    events = [e for p in battle_parts for e in p['events']]
    sweeps = [x for p in battle_parts for x in p['sweeps']]
    said = [p['dissonant'] for p in battle_parts if p['dissonant'] is not None]
    out = summarise_battle(first['run'], first['battle'], rows, events, sweeps, said[-1] if said else None)
    out['workshopPreset'] = next((p['workshopPreset'] for p in battle_parts if p['workshopPreset']), None)
    if len(battle_parts) > 1:
        out['runs'] = [f"{os.path.basename(p['run'].rstrip('/'))} #{p['battle']}" for p in battle_parts]
    if first['metPartWay']:
        out['warnings'].append(f"recording began at wave {first['first']}: earlier waves were not seen")
    for p in battle_parts:
        out['warnings'] = p['warnings'] + out['warnings']
    out['warnings'] = list(dict.fromkeys(out['warnings']))
    return out


def text_line(b):
    end = b.get('end') or {}
    report = b.get('report') or {}
    speed = (b.get('realGameSpeed') or {}).get('value')
    epw = (b.get('enemiesPerWave') or {}).get('median')
    dw = sorted((d for d in b.get('deathWaveHealth') or [] if d.get('wave') is not None), key=lambda d: d['wave'])
    parts = [
        f"{b['run']} #{b['battle']}",
        ('Tournament ' if b['tournament'] else '') + f"T{b['tier']}" + (f" Dissonant ({b['dissonant']} off)" if b.get('dissonant') else ''),
        f"Workshop preset {b['workshopPreset']}" if b.get('workshopPreset') else None,
        f"buy list {b['upgradePreset']['name']}" if b.get('upgradePreset') else None,
        f"waves {b['firstWave']}-{end.get('wave') or b['lastWaveRead']}" + (f" over {len(b['runs'])} runs" if b.get('runs') else ''),
        ('ended by the player' if end.get('playerEnded') else f"killed by {end.get('killedBy')}") if end else 'end not seen',
        'in export' if b.get('inExport') else None,
        f"coins {report['text'].get('Coins Earned') or '?'} ({report['text'].get('Coins Per Hour') or '?'}/h, {report['source']})" if report else 'no report',
        f"real speed x{speed}" if speed else None,
        f"enemies/wave {epw:.0f}" if epw else None,
        f"DW health {dw[-1]['text']} at W{dw[-1]['wave']}" if dw else None,
        f"wave skip {b['waveSkip']['share']:.1%}" if b.get('waveSkip') else None,
        f"cash/min {fmt(b['cash']['latestPerMinute'] or b['cash']['perMinute'])} at W{b['cash']['wave']}" if b.get('cash') else None,
        f"build {b['gameBuild']}" if b.get('gameBuild') else None,
        f"paused {b['pausedSeconds'] / 60:.0f} min buying" if (b.get('pausedSeconds') or 0) >= 60 else None,
        saves_text(b.get('lifeSaves')),
    ]
    return ' | '.join(p for p in parts if p)


def saves_text(saves):
    used = [f"{name} W{', W'.join(map(str, saves[key]))}" for key, name in
            (('secondWind', 'Second Wind'), ('demonMode', 'Demon Mode'), ('nuke', 'Nuke')) if (saves or {}).get(key)]
    return 'life saves: ' + '; '.join(used) if used else None


def usual(battle):
    return not battle.get('tournament') and not battle.get('dissonant')


def farm_list(battles):
    """The buy list most usual battles were bought for with: the account's farm list, whatever it is called."""
    named = Counter(b['upgradePreset']['name'] for b in battles if usual(b) and b.get('upgradePreset'))
    return named.most_common(1)[0][0] if named else None


def other_list(battle, farm):
    """The buy list's name when a usual battle was played on another list than the farm one, else ''."""
    name = (battle.get('upgradePreset') or {}).get('name')
    return name if usual(battle) and name and farm and name != farm else ''


def heat_note(battles):
    """The newest recorded tournament's heat, by the game's names, for tournament_wave_plan's conditions."""
    told = [b for b in battles if b.get('tournament') and b.get('heat')]
    if not told:
        return None
    last = told[-1]
    return (f"newest recorded tournament {last['run']}" + (f" ({last['league']})" if last.get('league') else '')
            + ' heat, for tournament_wave_plan conditions: '
            + ', '.join(f"{h['name']} {h['level']}" if h.get('level') is not None else str(h['name']) for h in last['heat']))


def snapshot_runs(path):
    """The run list of the newest snapshot.mjs file at path (a snapshot file or a player folder)."""
    path = os.path.expanduser(path)
    if os.path.isdir(path):
        files = sorted(name for name in os.listdir(path) if SNAPSHOT_NAME.match(name))
        if not files:
            return None, f'no snapshot in {path}'
        path = os.path.join(path, files[-1])
    try:
        with open(path, encoding='utf-8') as handle:
            data = json.load(handle)
    except (OSError, ValueError) as error:
        return None, f'cannot read snapshot {path}: {error}'
    runs = data.get('runs') if isinstance(data, dict) else None
    if not isinstance(runs, list):
        return None, f'{path} has no run list'
    return runs, path


def mark_in_export(battles, runs):
    """Marks each ended battle that the export's run list also holds: same tier, kind (a Dissonant run's tab
    included, where the recording says it) and end wave.

    A battle and an export run that agree on all three are the same battle; the export keeps the
    last 30, so older battles are TowerCollect's alone. Counting both would count a battle twice.
    """
    keys = {}
    for run in runs:
        if not isinstance(run, dict) or not isinstance(run.get('wave'), (int, float)):
            continue
        key = (run.get('tier'), bool(run.get('isTournament')), int(run['wave']))
        keys.setdefault(key, set()).add(DISSONANT_TABS.get(run.get('dissonanceType'), False))
    for b in battles:
        end = b.get('end') or {}
        key = (b.get('tier'), bool(b.get('tournament')), end.get('wave'))
        kinds = keys.get(key) or set()
        b['inExport'] = bool(end.get('wave') is not None and kinds
                             and (b.get('dissonant') in (None, 'tab not said') or b['dissonant'] in kinds))


def spread(values):
    """Median, 25th and 75th percentile, range and count of the numbers given; None if there are none."""
    values = sorted(v for v in values if isinstance(v, (int, float)))
    if not values:
        return None
    if len(values) >= 2:
        q = statistics.quantiles(values, n=4, method='inclusive')
        p25, p75 = q[0], q[2]
    else:
        p25 = p75 = values[0]
    return {'median': statistics.median(values), 'p25': p25, 'p75': p75,
            'min': values[0], 'max': values[-1], 'n': len(values)}


def summary(battles, farm=None):
    """Per tier, kind (farm, Dissonant by its tab, or tournament) and game build: what the recorded battles
    show, as medians.

    A battle whose kind nothing says is put with the farm runs and counted as `kindNotSaid`. A usual battle played
    on another buy list than the one most usual battles use is no farm run: kind `other`, named by its `buyList`.

    Battles on different game builds are kept apart: an update can change how runs end (v30 doubled
    Ray's attack), so a death wave from before it is not evidence about runs after it.

    Death waves count only battles an enemy ended; battles the player ended and battles whose end
    was not seen are counted apart and never used as a death wave. Income counts only battles with
    the game's ROUND STATS, because a STATS sweep is not the end; and where a line has battles that ran
    to their end, not the ones the player ended, which stop before the waves that pay most.
    """
    farm = farm or farm_list(battles)
    groups = {}
    for b in battles:
        groups.setdefault((b.get('tier'), bool(b.get('tournament')), b.get('dissonant') or '', other_list(b, farm), b.get('gameBuild')), []).append(b)
    out = []
    for (tier, tournament, tab, other, build), rows in sorted(groups.items(), key=lambda item: (item[0][0] is None, item[0][0] or 0, item[0][1], item[0][2], item[0][3], item[0][4] or 0)):
        died = [b for b in rows if b.get('end') and not b['end'].get('playerEnded') and b['end'].get('wave') is not None]
        ended = [b for b in rows if b.get('end') and b['end'].get('playerEnded')]
        reported = [b for b in rows if b.get('report') and b['report'].get('source') == 'roundStats']
        whole = [b for b in reported if not (b.get('end') or {}).get('playerEnded')]
        reports = [b['report'] for b in (whole or reported)]
        speeds = [(b.get('realGameSpeed') or {}).get('value') for b in rows
                  if (b.get('realGameSpeed') or {}).get('from') == 'export clocks']
        group = {
            'tier': tier,
            'kind': 'tournament' if tournament else 'dissonant' if tab else 'other' if other else 'farm',
            'dissonant': tab or None,
            'buyList': other or None,
            'gameBuild': build,
            'battles': len(rows),
            'killedByEnemy': len(died),
            'endedByPlayer': len(ended),
            'endNotSeen': len(rows) - len(died) - len(ended),
            'deathWave': spread([b['end']['wave'] for b in died]),
            'killers': dict(sorted(((k, sum(1 for b in died if b['end'].get('killedBy') == k))
                                    for k in {b['end'].get('killedBy') for b in died}), key=lambda kv: -kv[1])),
            'coinsPerHour': spread([r.get('coinsPerHour') for r in reports]),
            'cellsPerHour': spread([r.get('cellsPerHour') for r in reports]),
            'realHours': spread([r['realSeconds'] / 3600 for r in reports if r.get('realSeconds')]),
            'realGameSpeed': spread(speeds),
            'waveSkipShare': spread([(b.get('waveSkip') or {}).get('share') for b in rows]),
            'enemiesPerWave': spread([(b.get('enemiesPerWave') or {}).get('median') for b in rows]),
            'cashPerMinute': spread([(b.get('cash') or {}).get('perMinute') for b in rows]),
            'workshopPresets': dict(Counter(b['workshopPreset'] for b in rows if b.get('workshopPreset')).most_common()),
            'firstBattle': rows[0]['run'], 'lastBattle': rows[-1]['run'],
        }
        if whole and len(whole) < len(reported):
            group['incomeLeavesOut'] = len(reported) - len(whole)
        elif reported and not whole:
            group['incomeFromEndedOnly'] = True
        pauses = spread([b['pausedSeconds'] / 60 for b in rows if b.get('pausedSeconds')])
        if pauses:
            group['pausedMinutes'] = pauses
        unsaid = sum(1 for b in rows if b.get('dissonant') is None)
        if unsaid:
            group['kindNotSaid'] = unsaid
        if any('inExport' in b for b in rows):
            group['alsoInExport'] = sum(1 for b in rows if b.get('inExport'))
        out.append(group)
    return out


def fmt(value):
    if value is None:
        return '?'
    if abs(value) < 1e6 and float(value).is_integer():
        return f'{int(value):,}'
    for div, suffix in ((1e15, 'q'), (1e12, 'T'), (1e9, 'B'), (1e6, 'M'), (1e3, 'K')):
        if abs(value) >= div:
            return f'{value / div:.2f}{suffix}'
    return f'{value:.3g}' if isinstance(value, float) else str(value)


def summary_line(g):
    def band(key, pct=False):
        s = g.get(key)
        if not s:
            return None
        if pct:
            return f"{s['median']:.1%} ({s['p25']:.1%}-{s['p75']:.1%})"
        return f"{fmt(s['median'])} ({fmt(s['p25'])}-{fmt(s['p75'])}, n={s['n']})"
    parts = [
        f"T{g['tier']} " + (f"{g['buyList']} (buy list, not a farm run)" if g.get('buyList') else g['kind'])
        + (f" ({g['dissonant']} off)" if g.get('dissonant') else '') + (f" build {g['gameBuild']}" if g.get('gameBuild') else '') + f": {g['battles']} battles",
        f"{g['killedByEnemy']} killed, {g['endedByPlayer']} ended by player, {g['endNotSeen']} end not seen",
        f"death wave {band('deathWave')}" if g.get('deathWave') else 'no death wave seen',
        f"coins/h {band('coinsPerHour')}" if g.get('coinsPerHour') else None,
        f"cells/h {band('cellsPerHour')}" if g.get('cellsPerHour') else None,
        f"income leaves out {g['incomeLeavesOut']} the player ended" if g.get('incomeLeavesOut') else None,
        'income is of battles the player ended: low' if g.get('incomeFromEndedOnly') else None,
        f"real speed x{g['realGameSpeed']['median']:.2f}" if g.get('realGameSpeed') else None,
        f"wave skip {band('waveSkipShare', pct=True)}" if g.get('waveSkipShare') else None,
        f"cash/min {band('cashPerMinute')}" if g.get('cashPerMinute') else None,
        f"paused {g['pausedMinutes']['median']:.0f} min a battle for buying" if (g.get('pausedMinutes') or {}).get('median', 0) >= 1 else None,
        ('Workshop preset ' + ', '.join(f'{name} {count}' for name, count in g['workshopPresets'].items())
         + (': these medians mix presets' if len(g['workshopPresets']) > 1 else '')) if g.get('workshopPresets') else None,
        f"{g['kindNotSaid']} may be Dissonant (not recorded)" if g.get('kindNotSaid') else None,
        f"{g['alsoInExport']} also in the export" if 'alsoInExport' in g else None,
    ]
    return ' | '.join(p for p in parts if p)


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('paths', nargs='*', help='TowerCollect out/ folders or run folders (default: look in the usual places)')
    parser.add_argument('--tier', type=int, help='only battles on this tier')
    parser.add_argument('--farm', action='store_true', help='leave out tournaments, Dissonant runs and battles on another buy list than the farm one')
    parser.add_argument('--latest', type=int, help='only the N most recent battles')
    parser.add_argument('--json', action='store_true', help='print JSON (default: one line a battle)')
    parser.add_argument('--summary', action='store_true',
                        help='medians per tier and kind instead of one line a battle (death waves, income, real speed, wave skip)')
    parser.add_argument('--snapshot', help="a snapshot.mjs file or player folder: mark battles the export's run list also holds")
    parser.add_argument('--export-dirs', action='store_true',
                        help="print the runs' exports/ folders as a JSON list, for survival_rank and plan_spending's snapshotsDir")
    args = parser.parse_args(argv)
    paths = args.paths
    if not paths and os.environ.get('TOWERCOLLECT_OUT'):
        paths = [os.environ['TOWERCOLLECT_OUT']]
    if not paths:
        paths = [p for p in CANDIDATE_ROOTS if os.path.isdir(os.path.expanduser(p))]
    runs = find_runs(paths)
    surveys = find_surveys(paths)
    if not runs and not (surveys and args.export_dirs):
        print(json.dumps({'error': 'no TowerCollect runs found', 'looked in': paths or CANDIDATE_ROOTS}))
        return 1
    if args.export_dirs:
        print(json.dumps({'exportDirs': export_dirs(runs, surveys)}, indent=1))
        return 0
    parts = [part for run in runs for part in run_parts(run)]
    battles = [summarise(group) for group in join_battles(parts)]
    farm = farm_list(battles)  # from every battle, so a filter does not change which list is the farm one
    if args.tier is not None:
        battles = [b for b in battles if b['tier'] == args.tier]
    if args.farm:
        battles = [b for b in battles if usual(b) and not other_list(b, farm)]
    if args.latest:
        battles = battles[-args.latest:]
    notes = []
    survey = survey_note(surveys[-1]) if surveys else None
    recordings = recordings_note(paths)
    builds = sorted({b['gameBuild'] for b in battles if b.get('gameBuild')})
    if len(builds) > 1:
        notes.append(f"battles on game builds {', '.join(map(str, builds))}: kept apart, because an update can change how runs end")
    if survey:
        notes.append('Workshop survey ' + ', '.join(f'{k} {v}' for k, v in survey.items() if v not in (None, False)))
    if recordings:
        notes.append('recorded tournaments for tournament_wave_plan ' + ', '.join(f'{k} {v}' for k, v in recordings.items() if v is not None))
    heat = heat_note(battles)
    if heat:
        notes.append(heat)
    others = sorted({other_list(b, farm) for b in battles} - {''})
    if others:
        notes.append(f"farm lines hold the battles bought for with the buy list {farm}; battles on {', '.join(others)} have lines of their own")
    if args.snapshot:
        export_runs, said = snapshot_runs(args.snapshot)
        if export_runs is None:
            notes.append(said)
        else:
            mark_in_export(battles, export_runs)
            notes.append(f'matched against {len(export_runs)} export runs in {said}')
    if args.summary:
        groups = summary(battles, farm)
        if args.json:
            print(json.dumps({'runs': len(runs), 'battles': len(battles), 'notes': notes, 'workshopSurvey': survey,
                              'tournamentRecordings': recordings, 'groups': groups}, indent=1, ensure_ascii=False))
        else:
            for note in notes:
                print(f'# {note}')
            for g in groups:
                print(summary_line(g))
        return 0
    if args.json:
        print(json.dumps({'runs': len(runs), 'notes': notes, 'workshopSurvey': survey, 'tournamentRecordings': recordings, 'battles': battles}, indent=1, ensure_ascii=False))
    else:
        for note in notes:
            print(f'# {note}')
        for b in battles:
            print(text_line(b))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
