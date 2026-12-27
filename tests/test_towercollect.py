"""Unit tests for the TowerCollect run summary, on the evals' made-up recordings.

    python3 -m unittest discover tests
"""
import contextlib
import io
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(os.path.dirname(HERE), 'tower-pro-coach')
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
import towercollect_runs as tc  # noqa: E402

FIXTURES = os.path.join(SKILL, 'evals', 'fixtures')
OUT = os.path.join(FIXTURES, 'towercollect', 'out')
PUSH = os.path.join(FIXTURES, 'push', 'towercollect', 'out')  # the same battles as a newer TowerCollect writes them, and three pushes
PLAYER = os.path.join(FIXTURES, 'snapshots', '999539af09cf')


def run(*args, out_folder=OUT):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = tc.main([out_folder, '--json', *args])
    return code, json.loads(out.getvalue())


class Summary(unittest.TestCase):
    def setUp(self):
        code, self.report = run('--summary', '--snapshot', PLAYER)
        self.assertEqual(code, 0)
        self.groups = {g['kind']: g for g in self.report['groups']}

    def test_farm_dissonant_and_tournament_are_kept_apart(self):
        self.assertEqual({kind: g['battles'] for kind, g in self.groups.items()}, {'farm': 5, 'dissonant': 1, 'tournament': 1})
        self.assertEqual(self.groups['dissonant']['dissonant'], 'Utility')

    def test_income_leaves_out_the_battle_the_player_ended(self):
        farm = self.groups['farm']
        self.assertEqual((farm['coinsPerHour']['n'], farm['incomeLeavesOut']), (3, 1))
        self.assertAlmostEqual(farm['coinsPerHour']['median'] / 1e6, 573.21, places=1)
        self.assertNotIn('incomeLeavesOut', self.groups['dissonant'])

    def test_only_an_enemy_kill_gives_a_death_wave(self):
        farm = self.groups['farm']
        self.assertEqual((farm['killedByEnemy'], farm['endedByPlayer'], farm['endNotSeen']), (3, 1, 1))
        self.assertEqual((farm['deathWave']['min'], farm['deathWave']['median'], farm['deathWave']['max']), (2988, 3210, 3344))

    def test_a_tournament_has_its_own_real_speed(self):
        self.assertAlmostEqual(self.groups['tournament']['realGameSpeed']['median'], 3.52, places=2)
        self.assertAlmostEqual(self.groups['farm']['realGameSpeed']['median'], 3.95, places=2)

    def test_battles_the_export_also_holds_are_marked(self):
        self.assertEqual(self.groups['farm']['alsoInExport'], 2)
        self.assertEqual(self.groups['dissonant']['alsoInExport'], 0)

    def test_farm_leaves_the_others_out(self):
        self.assertEqual(len(run('--farm')[1]['battles']), 5)


class BuyLists(unittest.TestCase):
    """Runs that say which buy list they were bought for with: a push is no farm run."""

    def setUp(self):
        code, self.report = run('--summary', out_folder=PUSH)
        self.assertEqual(code, 0)
        self.groups = {(g['tier'], g['kind']): g for g in self.report['groups']}

    def test_a_push_has_a_line_of_its_own_and_the_farm_line_is_as_before(self):
        self.assertEqual({key: g['battles'] for key, g in self.groups.items()},
                         {(5, 'tournament'): 1, (7, 'farm'): 5, (7, 'dissonant'): 1, (8, 'other'): 3})
        self.assertEqual(self.groups[8, 'other']['buyList'], 'Push')
        self.assertIsNone(self.groups[7, 'farm']['buyList'])
        self.assertAlmostEqual(self.groups[7, 'farm']['coinsPerHour']['median'] / 1e6, 573.21, places=1)
        self.assertIn('battles on Push have lines of their own', ' '.join(self.report['notes']))

    def test_the_farm_list_is_the_one_most_usual_battles_use_whatever_filter_is_on(self):
        battles = run('--latest', '4', out_folder=PUSH)[1]['battles']
        self.assertEqual([b['upgradePreset']['name'] for b in battles], ['Push', 'Farm', 'Push', 'Farm'])
        self.assertEqual([b['run'] for b in run('--latest', '4', '--farm', out_folder=PUSH)[1]['battles']][-1], '2026-11-28T06-30-00')
        self.assertEqual({b['tier'] for b in run('--farm', out_folder=PUSH)[1]['battles']}, {7})

    def test_the_newest_tournaments_heat_and_life_saves_are_said(self):
        self.assertIn('(Gold) heat, for tournament_wave_plan conditions: More Enemies 40, Enemy Attack Speed 30',
                      ' '.join(self.report['notes']))
        tournament = next(b for b in run(out_folder=PUSH)[1]['battles'] if b['tournament'])
        self.assertEqual(tournament['lifeSaves']['secondWind'], [733])
        self.assertEqual((tournament['pausedSeconds'], tournament['cardPreset'], tournament['league']), (95.0, 'Tournament', 'Gold'))

    def test_older_runs_say_none_of_it_and_stay_farm(self):
        battles = run()[1]['battles']
        self.assertTrue(all(b['upgradePreset'] is None and b['heat'] is None and b['lifeSaves'] is None for b in battles))


class Amounts(unittest.TestCase):
    def test_the_games_notation(self):
        for text, value in (('1.23B', 1.23e9), ('$4.5M', 4.5e6), ('28779 [17.8%]', 28779), ('x5,47', 5.47),
                            ('1,234,567', 1234567), ('2.19฿', 2.19e9), ('1q', 1e15), ('1Q', 1e18), ('?', None), (None, None)):
            with self.subTest(text=text):
                self.assertEqual(tc.amount(text), value)

    def test_durations(self):
        self.assertEqual(tc.seconds('1d 2h 3m 4s'), 93784)
        self.assertIsNone(tc.seconds(''))


if __name__ == '__main__':
    unittest.main()
