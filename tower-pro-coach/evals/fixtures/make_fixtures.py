#!/usr/bin/env python3
"""Writes the eval fixtures: a made-up Tier 7 account's tool_export.json and a TowerCollect out/ folder.

Nothing here comes from a real account. The repository is public, so the evals run on this
synthetic player instead of anyone's own export or recorded battles. Run it again after changing it:

    python3 tower-pro-coach/evals/fixtures/make_fixtures.py

It writes, beside itself:
  account/tool_export.json           exported 2026-11-28 08:00 UTC, game build 1301
  account/tool_export-stale.json     the same account exported 2026-11-10 (for the stale-export case)
  towercollect/out/<run>/            seven recorded battles (see BATTLES)
  push/towercollect/out/<run>/       the same seven as a newer TowerCollect writes them, and three Tier 8 pushes (see PUSHES)
Standard library only; the output is deterministic.
"""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTED_AT = '2026-11-28T08:00:00.000Z'


def levels(length, values):
    return [values.get(i, 0) for i in range(length)]


def run_record(date, tier, wave, real, coins, cells, killed_by, tournament=False):
    return {
        'Tier': tier, 'Wave': wave, 'BattleDate': date, 'RealTimeThisRound': real,
        'GameplayTimeThisRound': round(real * (3.5 if tournament else 3.95)), 'CoinsEarnedThisRound': coins,
        'CellsEarnedThisRound': cells, 'KilledBy': killed_by, 'IsTournament': tournament, 'DissonanceType': 0,
        'CoinsEarnedWaveSkip': round(coins * 0.2), 'CoinsFromGoldenTower': round(coins * 0.5),
        # What the survival fit reads: damage taken and blocked, healing, spawns and skips.
        'DamageTaken': round(wave ** 2.6 * 40), 'DefensePercentBlocked': round(wave ** 2.6 * 55),
        'DefenseAbsoluteBlocked': round(wave ** 2.2 * 30), 'TowerHealthRegen': round(wave ** 2.4 * 20),
        'RecoveryPackagesRegen': round(wave ** 2.3 * 15), 'RecoveryPackages': wave // 9,
        'Lifesteal': round(wave ** 2.2 * 5), 'DeathDefy': wave // 400,
        'TotalEnemies': wave * 150, 'TotalBasic': wave * 120, 'TotalFast': wave * 12, 'TotalTank': wave * 9,
        'TotalRanged': wave * 9, 'TotalBoss': wave // 10,
        'WavesSkipped': 0 if tournament else round(wave * 0.202),
        'TaggedByDeathwave': 0 if tournament else wave * 31,
    }


def battle_history():
    rng = random.Random(7)
    runs = []
    # 26 Tier 7 farm runs, about one every five hours before the export, killed by an enemy.
    for i in range(26):
        hour = 5 * (26 - i)
        day, rest = divmod(28 * 24 + 8 - hour, 24)
        date = f'2026-11-{day:02d}T{rest:02d}:00:00.000Z'
        wave = rng.randint(2650, 3450)
        real = wave * 5.4
        coins = round(wave * rng.uniform(780_000, 880_000))
        runs.append(run_record(date, 7, wave, real, coins, round(wave * 0.62), rng.choice([2, 3, 4, 7, 9])))
    # Two the player ended early (KilledBy 99: no killer), and two Gold tournaments.
    runs[5] = run_record(runs[5]['BattleDate'], 7, 1388, 1388 * 5.4, 1_050_000_000, 860, 99)
    runs[11] = run_record(runs[11]['BattleDate'], 7, 1203, 1203 * 5.4, 900_000_000, 745, 99)
    # (the game files a Gold tournament under Tier 5, whatever tier the account farms).
    runs[8] = run_record(runs[8]['BattleDate'], 5, 742, 742 * 6.1, 160_000_000, 0, 6, tournament=True)
    runs[17] = run_record(runs[17]['BattleDate'], 5, 768, 768 * 6.1, 170_000_000, 0, 6, tournament=True)
    # The two most recent farm runs are ones TowerCollect also recorded (same tier and end wave).
    runs[24] = run_record(runs[24]['BattleDate'], 7, 3210, 3210 * 5.4, 2_760_000_000, 1990, 9)
    runs[25] = run_record(runs[25]['BattleDate'], 7, 3071, 3071 * 5.4, 2_610_000_000, 1904, 4)
    return runs[-30:]


def export(exported_at=EXPORTED_AT):
    return {
        'PlayerId': 'EVALFIXTURE0001', 'UserName': 'Eval Fixture',
        'ExportVersion': 1, 'ExportedAt': exported_at, 'VersionNumber': 1301, 'DataVersion': 35,
        'CurrentTier': 7,
        'Coins': 41_000_000_000, 'Gems': 2_350, 'Stones': 1_240, 'Cells': 61_000, 'Medals': 3_100,
        'Keys': 14, 'Bits': 900, 'ModuleRerollCurrency': 5_200,
        'ModuleArmorShards': 1_100, 'ModuleCannonShards': 950, 'ModuleCoreShards': 700, 'ModuleGeneratorShards': 820,
        # Workshop: Damage, Attack Speed, Crit ...; Health, Health Regen, Defense % ...; Cash, Coins ...
        'UpgradeWorkshopLevel': levels(20, {0: 1505, 1: 99, 2: 79, 3: 150, 4: 80, 5: 60, 6: 3000, 7: 900, 8: 40}),
        'UpgradeWorkshopDefenseLevel': levels(20, {0: 1700, 1: 1500, 2: 79, 3: 1200, 4: 39, 5: 300, 6: 300, 7: 40}),
        'UpgradeWorkshopUtilityLevel': levels(20, {0: 149, 1: 149, 2: 60, 3: 89, 4: 99, 5: 40, 6: 40}),
        'EnhancementLevel': levels(20, {}), 'EnhancementDefenseLevel': levels(20, {}), 'EnhancementUtilityLevel': levels(20, {}),
        'ResearchLevel': levels(260, {0: 60, 1: 40, 2: 30, 5: 80, 6: 50, 10: 20, 20: 13, 60: 13, 70: 5}),
        'ResearchPercentComplete': levels(260, {}),
        'ResearchCompleteDate': ['2026-11-29T02:00:00.000Z' if i == 60 else '2026-11-30T20:00:00.000Z' if i == 5
                                 else '0001-01-01T00:00:00.000Z' for i in range(260)],
        'LabsUnlocked': 3, 'LabLevel': [1, 1, 1, 1, 1],
        'LabResearchInt': [60, 5, -1, -1, -1], 'LabActiveBool': [True, True, False, False, False],
        'LabSpeedUpSpeed': [1, 1, 1, 1, 1], 'LabSpeedUpRemainingSeconds': [0, 0, 0, 0, 0],
        'ResearchesComplete': 610, 'TotalCoinsSpentOnResearch': 900_000_000_000,
        # Ultimate weapons, by slot: Chain Lightning, Smart Missiles, Death Wave, Chrono Field,
        # Inner Land Mines, Golden Tower, Poison Swamp, Black Hole, Spotlight. Three stats each.
        'UltimateWeaponsSystemUnlocked': True,
        'UltimateWeaponUnlocked': [True, False, True, False, False, True, False, True, False],
        'UltimateWeaponUnlockedIndex': [5, 7, 2, 0],
        'UltimateWeaponLevel': [12, 10, 8, 0, 0, 0, 14, 9, 6, 0, 0, 0, 0, 0, 0, 18, 12, 9, 0, 0, 0, 16, 12, 10, 0, 0, 0],
        'UltimateWeaponPlusUnlocked': [False] * 9, 'UltimateWeaponPlusLevel': [0] * 9,
        'CardLevel': levels(31, {0: 7, 1: 6, 2: 7, 3: 5, 4: 6, 5: 5, 6: 4, 9: 6, 12: 5, 14: 4}),
        'CardUnlocked': [i < 24 for i in range(31)], 'CardCount': levels(31, {0: 40, 1: 25}),
        'CardMasteryUnlocked': [False] * 31, 'SlotsUnlocked': 14,
        'BotsUnlocked': [True, True, True, False, False], 'BotsLevel': [[10, 8, 6, 5], [8, 6, 5, 4], [6, 5, 4, 3], [0, 0, 0, 0], [0, 0, 0, 0]],
        'HighestLeague': 3, 'LeagueID': 3, 'TournamentJoined': True,
        'BattleHistory': battle_history(),
    }


PRESET_NAMES = ['Farm', 'Dissonant', 'Preset 3', 'Preset 4', 'Preset 5']
PRESET_TABS = ('UpgradeWorkshopLevel', 'UpgradeWorkshopDefenseLevel', 'UpgradeWorkshopUtilityLevel',
               'EnhancementLevel', 'EnhancementDefenseLevel', 'EnhancementUtilityLevel')


def preset_export(exported_at, in_use, coins):
    """A second player with two Workshop presets. Farm is the account above's Workshop and has cost 96.4B coins; Dissonant
    has more Damage and Health, no Utility, and has cost 71.2B. So going back to Farm costs 25.2B."""
    out = export(exported_at)
    farm = [out[key] for key in PRESET_TABS]
    dissonant = [levels(20, {0: 1900, 1: 99, 2: 79, 3: 150, 4: 80, 5: 60}),
                 levels(20, {0: 2600, 1: 1500, 2: 79, 3: 1200, 4: 39, 5: 300, 6: 300, 7: 40})] + [levels(20, {})] * 4
    out.update({key: (farm, dissonant)[in_use][i] for i, key in enumerate(PRESET_TABS)})
    # The game keeps the presets of a tab end to end in one flat list.
    out.update({'Preset' + key: farm[i] + dissonant[i] + levels(60, {}) for i, key in enumerate(PRESET_TABS)})
    out.update({'PlayerId': 'EVALFIXTURE0002', 'Coins': coins, 'WorkshopPresetName': PRESET_NAMES, 'CurrentWorkshopPreset': in_use,
                'TotalCoinsSpentWorkshop': (96_400_000_000, 71_200_000_000)[in_use], 'TotalCoinsSpentEnhancements': 0})
    out['ResearchLevel'][40] = 2  # the Presets lab: level 2 opens the Workshop presets
    return out


# TowerCollect battles: run folder (start time), tier, tournament, end wave, killer ('' = none seen),
# Battle Report text, game speed (game s per real s), Damage card, whether the end box was seen, and the
# Workshop tab a Dissonant run goes without. The Dissonant run's coins are near nothing: in a farm median
# it would pull the income down, which is what the summary must not do.
BATTLES = [
    ('2026-11-20T08-00-00', 7, False, 2988, 'Boss', '2.41B', '1.66K', 3.94, '3.62M', True),
    ('2026-11-21T09-30-00', 7, False, 3344, 'Ray', '2.95B', '1.98K', 3.96, '3.80M', True),
    ('2026-11-22T11-00-00', 7, False, 1388, 'Apathy', '1.05B', '860', 3.95, '3.80M', True),
    ('2026-11-24T07-15-00', 5, True, 742, 'Vampire', '160.00M', '0', 3.52, '4.03M', True),
    ('2026-11-25T19-00-00', 7, False, 1980, 'Boss', '1.30M', '310', 3.95, '4.03M', True, 'Utility'),
    ('2026-11-27T06-00-00', 7, False, 3210, 'Ray', '2.76B', '1.99K', 3.95, '4.03M', True),
    ('2026-11-28T06-30-00', 7, False, 640, '', None, None, 3.93, '4.03M', False),
]


# Three milestone pushes on Tier 8, bought for with the buy list "Push" where the farm runs use "Farm". They earn about
# a fifth of a Tier 7 farm run an hour, which says nothing about what farming Tier 8 would earn.
PUSHES = [
    ('2026-11-23T20-00-00', 8, False, 612, 'Boss', '110.00M', '95', 3.95, '4.03M', True),
    ('2026-11-26T20-30-00', 8, False, 655, 'Boss', '124.00M', '104', 3.95, '4.03M', True),
    ('2026-11-27T21-00-00', 8, False, 641, 'Ray', '119.00M', '101', 3.95, '4.03M', True),
]
# What the Gold tournament's Heat panel named, as a newer TowerCollect reads it.
HEAT = [{'level': 40, 'name': 'More Enemies', 'text': '40.0% more enemies spawn'},
        {'level': 30, 'name': 'Enemy Attack Speed', 'text': 'Enemies attack 30.0% faster'}]


def hms(seconds):
    h, rest = divmod(int(seconds), 3600)
    m, s = divmod(rest, 60)
    return f'{h}h {m}m {s}s'


def write_battle(root, run, tier, tournament, wave, killer, coins, cells, speed, damage, ended, dissonant=None, buy_list=None):
    folder = os.path.join(root, run)
    os.makedirs(folder, exist_ok=True)
    real_per_wave = 6.1 if tournament else 5.4
    rows, events = [], [{'at': run + '-000', 'kind': 'battleStarted', 'battle': 1, 'tier': tier,
                         'by': 'Dissonant Run' if dissonant else 'Tournament' if tournament else 'BATTLE',
                         **({'disabled': f'{dissonant} disabled'} if dissonant else {})}]
    if tournament:
        events.append({'at': run + '-001', 'kind': 'tournament', 'battle': 1, 'tier': '5+', 'by': 'heat bar'})
    if buy_list:  # what TowerCollect has written since 2026-12-14: the buy list, and for a tournament its entry and heat
        events.append({'at': run + '-002', 'kind': 'upgradePreset', 'battle': 1, 'from': '', 'to': buy_list, 'cardPreset': buy_list,
                       'why': f'the card preset in use is {buy_list}'})
        events.append({'at': run + '-003', 'kind': 'paused', 'battle': 1, 'seconds': 95.0, 'bursts': 12, 'confirmed': True})
        if tournament:
            events.append({'at': run + '-004', 'kind': 'tournamentEntry', 'battle': 1, 'entered': True, 'league': 'Gold'})
            events.append({'at': run + '-005', 'kind': 'tournamentHeat', 'battle': 1, 'wave': 12, 'heat': HEAT})
            events.append({'at': run + '-006', 'kind': 'secondWind', 'battle': 1, 'count': 1, 'wave': wave - 9})
    total = 0
    step = max(1, wave // 40)
    for w in range(1, wave + 1, step):
        total += step * (150 if w > 300 else 60)
        rows.append({'kind': 'wave', 'battle': 1, 'tier': tier, 'panelWave': w, 'tournament': tournament or None,
                     'gameSpeed': 5, 'statsAt': 'end', 'stats': {'Total Enemies': str(total)},
                     'capturedAt': run + f'-w{w:05d}'})
        if w % (step * 10) == 1:
            events.append({'at': run + f'-w{w:05d}', 'kind': 'gameExport', 'battle': 1, 'wave': w, 'tier': tier,
                           'wavesSkipped': 0 if tournament else round(w * 0.202),
                           'realTime': round(w * real_per_wave, 1), 'gameplayTime': round(w * real_per_wave * speed, 1)})
    events.append({'at': run + '-w00002', 'kind': 'towerStats', 'battle': 1, 'why': 'set-up',
                   'stats': {'Damage': {'value': damage, 'number': float(damage[:-1]) * 1e6, 'unit': None, 'level': 1505, 'wave': 1},
                             'Health': {'value': '1.92M', 'number': 1.92e6, 'unit': None, 'level': 1700, 'wave': 1}}})
    if ended:
        events.append({'at': run + '-end', 'kind': 'battleEnded', 'battle': 1, 'wave': wave, 'tier': tier,
                       'killedBy': killer, 'by': 'TOURNAMENT STATS' if tournament else 'GAME STATS',
                       **({'league': 'Gold', 'rank': 9} if tournament else {})})
        real = wave * real_per_wave
        report = {'Game Time': hms(real * speed), 'Real Time': hms(real), 'Tier': str(tier), 'Wave': str(wave),
                  'Killed By': killer, 'Coins Earned': coins, 'Cells Earned': cells}
        num = float(coins[:-1]) * {'B': 1e9, 'M': 1e6}[coins[-1]]
        report['Coins Per Hour'] = f'{num / (real / 3600) / 1e9:.2f}B' if num / (real / 3600) >= 1e9 else f'{num / (real / 3600) / 1e6:.2f}M'
        cells_num = float(cells[:-1]) * 1e3 if cells.endswith('K') else float(cells)
        report['Cells Per Hour'] = f'{cells_num / (real / 3600):.0f}'
        if not tournament:
            events.append({'at': run + '-end2', 'kind': 'roundStats', 'battle': 1, 'wave': wave, 'tier': tier,
                           'sections': {'Battle Report': report}})
    with open(os.path.join(folder, 'readings.jsonl'), 'w') as f:
        f.writelines(json.dumps(r) + '\n' for r in rows)
    with open(os.path.join(folder, 'events.jsonl'), 'w') as f:
        f.writelines(json.dumps(e) + '\n' for e in events)
    with open(os.path.join(folder, 'run.json'), 'w') as f:
        json.dump({'started': run, 'note': 'synthetic eval fixture, not a real recording'}, f)


def main():
    account = os.path.join(HERE, 'account')
    os.makedirs(account, exist_ok=True)
    with open(os.path.join(account, 'tool_export.json'), 'w') as f:
        json.dump(export(), f, indent=1)
    with open(os.path.join(account, 'tool_export-stale.json'), 'w') as f:
        # The same account 18 days earlier: fewer coins and stones, Golden Tower Bonus a level lower,
        # and its runs 18 days earlier. Workshop and cards match, so survival_rank can fit its runs.
        stale = export('2026-11-10T08:00:00.000Z')
        stale.update({'Coins': 18_000_000_000, 'Stones': 610, 'Gems': 1_900, 'Cells': 44_000})
        stale['ResearchLevel'][60] = 12
        stale['ResearchCompleteDate'][60] = '2026-11-12T02:00:00.000Z'
        for record in stale['BattleHistory']:  # the same runs, 18 days earlier
            day = int(record['BattleDate'][8:10]) - 18
            record['BattleDate'] = record['BattleDate'][:8] + f'{day:02d}' + record['BattleDate'][10:]
        json.dump(stale, f, indent=1)
    presets = os.path.join(HERE, 'presets', 'account')
    os.makedirs(presets, exist_ok=True)
    for name, args in (('tool_export-farm.json', ('2026-11-26T08:00:00.000Z', 0, 9_000_000_000)),
                       ('tool_export.json', (EXPORTED_AT, 1, 41_000_000_000))):
        with open(os.path.join(presets, name), 'w') as f:
            json.dump(preset_export(*args), f, indent=1)
    out = os.path.join(HERE, 'towercollect', 'out')
    for battle in BATTLES:
        write_battle(out, *battle)
    push = os.path.join(HERE, 'push', 'towercollect', 'out')
    for battle in BATTLES:
        tournament, dissonant = battle[2], battle[10] if len(battle) > 10 else None
        write_battle(push, *battle[:10], dissonant, 'Tournament' if tournament else 'Dissonant ' + dissonant if dissonant else 'Farm')
    for battle in PUSHES:
        write_battle(push, *battle, None, 'Push')
    print('wrote', account, 'and', out)


if __name__ == '__main__':
    main()
