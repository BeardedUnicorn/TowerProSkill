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

SUFFIXES = {'K': 1e3, 'M': 1e6, 'B': 1e9, 'T': 1e12, 'q': 1e15, 'Q': 1e18, 's': 1e21, 'S': 1e24,
            'O': 1e27, 'N': 1e30, 'D': 1e33}
CANDIDATE_ROOTS = ['out', '~/code/TowerCollect/out', '~/TowerCollect/out', '~/Developer/TowerCollect/out']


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


def summarise_battle(run, battle, rows, events, sweeps):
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
    counts = {}
    for r in rows:
        total = amount((r.get('stats') or {}).get('Total Enemies'))
        if isinstance(r.get('panelWave'), int) and total is not None and r.get('statsAt') == 'end':
            counts[r['panelWave']] = total
    gains = [counts[w] - counts[w - 1] for w in counts if w - 1 in counts and counts[w] >= counts[w - 1]]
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
    rows = [r for r in read_jsonl(os.path.join(run, 'readings.jsonl')) if r.get('kind') != 'lateStats']
    events = read_jsonl(os.path.join(run, 'events.jsonl'))
    sweeps = [s for s in read_jsonl(os.path.join(run, 'stats-sections.jsonl')) if s.get('sections')]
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
                and part['tournament'] == before['tournament'] and part['first'] is not None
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
    out = summarise_battle(first['run'], first['battle'], rows, events, sweeps)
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
        ('Tournament ' if b['tournament'] else '') + f"T{b['tier']}",
        f"waves {b['firstWave']}-{end.get('wave') or b['lastWaveRead']}" + (f" over {len(b['runs'])} runs" if b.get('runs') else ''),
        f"killed by {end['killedBy']}" if end.get('killedBy') else 'end not seen',
        f"coins {report['text'].get('Coins Earned') or '?'} ({report['text'].get('Coins Per Hour') or '?'}/h, {report['source']})" if report else 'no report',
        f"real speed x{speed}" if speed else None,
        f"enemies/wave {epw:.0f}" if epw else None,
        f"DW health {dw[-1]['text']} at W{dw[-1]['wave']}" if dw else None,
    ]
    return ' | '.join(p for p in parts if p)


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('paths', nargs='*', help='TowerCollect out/ folders or run folders (default: look in the usual places)')
    parser.add_argument('--tier', type=int, help='only battles on this tier')
    parser.add_argument('--farm', action='store_true', help='leave tournaments out')
    parser.add_argument('--latest', type=int, help='only the N most recent battles')
    parser.add_argument('--json', action='store_true', help='print JSON (default: one line a battle)')
    args = parser.parse_args(argv)
    paths = args.paths
    if not paths and os.environ.get('TOWERCOLLECT_OUT'):
        paths = [os.environ['TOWERCOLLECT_OUT']]
    if not paths:
        paths = [p for p in CANDIDATE_ROOTS if os.path.isdir(os.path.expanduser(p))]
    runs = find_runs(paths)
    if not runs:
        print(json.dumps({'error': 'no TowerCollect runs found', 'looked in': paths or CANDIDATE_ROOTS}))
        return 1
    parts = [part for run in runs for part in run_parts(run)]
    battles = [summarise(group) for group in join_battles(parts)]
    if args.tier is not None:
        battles = [b for b in battles if b['tier'] == args.tier]
    if args.farm:
        battles = [b for b in battles if not b['tournament']]
    if args.latest:
        battles = battles[-args.latest:]
    if args.json:
        print(json.dumps({'runs': len(runs), 'battles': battles}, indent=1, ensure_ascii=False))
    else:
        for b in battles:
            print(text_line(b))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
