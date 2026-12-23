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
PLAYER = os.path.join(FIXTURES, 'snapshots', '999539af09cf')


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = tc.main([OUT, '--json', *args])
    return code, json.loads(out.getvalue())


class Summary(unittest.TestCase):
    def setUp(self):
        code, self.report = run('--summary', '--snapshot', PLAYER)
        self.assertEqual(code, 0)
        self.groups = {g['kind']: g for g in self.report['groups']}

    def test_farm_dissonant_and_tournament_are_kept_apart(self):
        self.assertEqual({kind: g['battles'] for kind, g in self.groups.items()}, {'farm': 5, 'dissonant': 1, 'tournament': 1})
        self.assertEqual(self.groups['dissonant']['dissonant'], 'Utility')
        self.assertAlmostEqual(self.groups['farm']['coinsPerHour']['median'] / 1e6, 555.46, places=1)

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
