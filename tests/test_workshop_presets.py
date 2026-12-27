"""Unit tests for the Workshop preset, advice-log and diff scripts, on made-up snapshots.

    python3 -m unittest discover tests
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(os.path.dirname(HERE), 'tower-pro-coach')
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
import advice_log  # noqa: E402
import diff_snapshots  # noqa: E402
import towercollect_runs  # noqa: E402
import workshop_presets as wp  # noqa: E402

NAMES = ['Farm', 'Dissonant', 'Preset 3']


def row(health=0, coin_bonus=0):
    return {'levels': {'Damage': 100 if health else 0, 'Health': health}, 'enhancementLevels': {'WSP_COIN_BONUS': coin_bonus}}


def snapshot(at, in_use, active, stored, spent, enhancements=0, coins=50, names=NAMES, runs=(), battle=None, labs=()):
    return {
        'meta': {'exportedAt': at, 'playerKey': 'k'},
        'readers': {
            'readWorkshopFromSaveRoot': {
                'meta': {'currentPreset': in_use, 'presetNames': names, 'totalCoinsSpentWorkshop': spent,
                         'totalCoinsSpentEnhancements': enhancements, 'totalUpgradesBought': 7},
                'active': active, 'presets': stored},
            'readWorkshopUnlocksFromSaveRoot': {'upgradeTiersUnlocked': {'utility': 6 if in_use == 0 else 0},
                                                'upgradeTiersEverUnlocked': {'utility': 6}},
            'readCurrenciesFromSaveRoot': {'balances': {'coins': coins}},
            'readCurrentRunFromSaveRoot': battle or {'roundActive': False, 'currentTier': 7},
            'readLabsFromSaveRoot': {'researches': list(labs)},
        },
        'runs': list(runs),
    }


def run(ended, seconds=3600, **more):
    return {'battleDate': ended, 'realTime': seconds, 'tier': 7, 'wave': 3000, 'isTournament': False, 'dissonanceType': 0, **more}


class Folder(unittest.TestCase):
    def setUp(self):
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.dir = held.name

    def write(self, *snapshots):
        for i, snap in enumerate(snapshots):
            with open(os.path.join(self.dir, f'2026-12-{i + 1:02d}T0800.json'), 'w', encoding='utf-8') as handle:
                json.dump(snap, handle)

    def log(self, *args):
        """(exit code or message, what was printed)"""
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                code = advice_log.main([args[0], '--dir', self.dir, *args[1:]])
        except SystemExit as stop:
            code = stop.code
        return code, out.getvalue()


class Presets(unittest.TestCase):
    farm = snapshot('2026-12-01T08:00:00Z', 0, row(1700, 4), [row(1700, 4), row(2600), row()], 90, 10)
    dissonant = snapshot('2026-12-02T08:00:00Z', 1, row(2600), [row(1700, 4), row(2600), row()], 70)

    def by_name(self, *snapshots):
        return {p['name']: p for p in wp.presets_report(list(snapshots))['presets']}

    def test_switch_costs_the_difference_in_spend_both_ways_enhancements_included(self):
        self.assertEqual(self.by_name(self.farm, self.dissonant)['Farm']['switchCost'], 30)
        later = {**self.farm, 'meta': {'exportedAt': '2026-12-03T08:00:00Z'}}
        self.assertEqual(self.by_name(self.dissonant, later)['Dissonant']['switchCost'], -30)

    def test_shortfall_and_refund_are_said(self):
        poor = json.loads(json.dumps(self.dissonant))
        poor['readers']['readCurrenciesFromSaveRoot']['balances']['coins'] = 12
        self.assertIn('costs 30 coins (12 in hand, 18 short: the game refuses the switch until then)',
                      wp.render(wp.presets_report([self.farm, poor])))
        self.assertIn('gives back 30 coins', wp.render(wp.presets_report([self.dissonant, self.farm])))

    def test_a_round_in_progress_locks_every_switch(self):
        text = wp.render(wp.presets_report([self.farm, self.dissonant]))
        self.assertIn('No round in progress: a preset can be switched now', text)
        self.assertIs(wp.presets_report([self.farm, self.dissonant])['roundInProgress'], False)
        battle = {'roundActive': True, 'currentTier': 7, 'currentWave': 1234}
        mid_run = snapshot('2026-12-02T08:00:00Z', 1, row(2600), [row(1700, 4), row(2600), row()], 70, battle=battle)
        report = wp.presets_report([self.farm, mid_run])
        self.assertEqual(report['roundInProgress'], {'tier': 7, 'wave': 1234})
        text = wp.render(report)
        self.assertIn('A round is in progress (Tier 7, wave 1234): the Workshop is locked', text)
        self.assertIn('switching to it costs 30 coins', text)
        unread = snapshot('2026-12-02T08:00:00Z', 1, row(2600), [row(1700, 4), row(2600), row()], 70, battle={'roundActive': None})
        self.assertIsNone(wp.presets_report([self.farm, unread])['roundInProgress'])
        text = wp.render(wp.presets_report([self.farm, unread]))
        self.assertIn('does not say whether a round is in progress', text)
        self.assertNotIn('No round in progress', text)
        self.assertNotIn('is locked', text)

    def test_the_stored_row_of_the_preset_in_use_is_not_trusted(self):
        stale = snapshot('2026-12-01T08:00:00Z', 0, row(1800), [row(1700), row(2600)], 90)
        self.assertEqual(self.by_name(stale)['Farm']['levels']['Health'], 1800)
        self.assertEqual(self.by_name(stale)['Dissonant']['levels']['Health'], 2600)

    def test_never_seen_in_use_is_unknown_and_empty_slots_are_apart(self):
        report = wp.presets_report([self.farm])
        self.assertIsNone(report['presets'][1]['switchCost'])
        self.assertIn('switch price unknown', wp.render(report))
        self.assertEqual(report['emptySlots'], ['Preset 3'])

    def test_a_total_older_than_the_levels_is_marked(self):
        bought = json.loads(json.dumps(self.dissonant))
        bought['readers']['readWorkshopFromSaveRoot']['presets'][0] = row(1900, 4)
        self.assertEqual(self.by_name(self.farm, bought)['Farm']['changedSince'], {'Health': [1700, 1900]})
        self.assertIn('about 30 coins', wp.render(wp.presets_report([self.farm, bought])))

    def test_account_without_presets(self):
        one = snapshot('2026-12-01T08:00:00Z', 0, row(1700), [], None, names=[])
        report = wp.presets_report([one])
        self.assertFalse(report['hasPresets'])
        self.assertIn('names no Workshop presets', wp.render(report, []))

    def test_two_presets_of_one_name_stay_apart(self):
        twice = snapshot('2026-12-01T08:00:00Z', 1, row(1), [row(2), row(1)], 5, names=['Farm', 'Farm'])
        self.assertEqual(sorted(self.by_name(twice)), ['Farm (slot 1)', 'Farm (slot 2)'])


class RunPresets(unittest.TestCase):
    rows = [row(1700), row(2600)]

    def snap(self, at, in_use=0, stored=None, **more):
        stored = stored or self.rows
        return snapshot(at, in_use, stored[in_use], stored, 90, **more)

    def known(self, *snapshots):
        return [(r['preset'], r['known']) for r in wp.run_presets(list(snapshots))]

    def test_seen_during_the_run(self):
        during = self.snap('2026-12-01T09:30:00Z', 1, battle={'roundActive': True, 'currentTier': 7})
        after = self.snap('2026-12-01T11:00:00Z', 0, runs=[run('2026-12-01T10:00:00Z')])
        self.assertEqual(self.known(during, after), [('Dissonant', 'seen')])

    def test_likely_when_both_sides_agree(self):
        after = self.snap('2026-12-01T11:00:00Z', runs=[run('2026-12-01T10:00:00Z')])
        self.assertEqual(self.known(self.snap('2026-12-01T08:00:00Z'), after), [('Farm', 'likely')])

    def test_unknown_when_a_switch_there_and_back_left_its_mark(self):
        after = self.snap('2026-12-01T11:00:00Z', stored=[row(1700), row(2900)], runs=[run('2026-12-01T10:00:00Z')])
        self.assertEqual(self.known(self.snap('2026-12-01T08:00:00Z'), after), [(None, 'unknown')])

    def test_unknown_when_the_sides_differ_or_one_is_missing(self):
        after = self.snap('2026-12-01T11:00:00Z', 1, runs=[run('2026-12-01T10:00:00Z')])
        self.assertEqual(self.known(self.snap('2026-12-01T08:00:00Z'), after), [(None, 'unknown')])
        self.assertEqual(self.known(after), [(None, 'unknown')])

    def test_dissonant_runs_are_never_only_likely(self):
        after = self.snap('2026-12-01T11:00:00Z', runs=[run('2026-12-01T10:00:00Z', dissonanceType=2)])
        self.assertEqual(self.known(self.snap('2026-12-01T08:00:00Z'), after), [(None, 'unknown')])

    def test_tournaments_are_not_guessed_once_global_presets_are_owned(self):
        cup = [run('2026-12-01T10:00:00Z', isTournament=True)]
        before = self.snap('2026-12-01T08:00:00Z')
        self.assertEqual(self.known(before, self.snap('2026-12-01T11:00:00Z', runs=cup)), [('Farm', 'likely')])
        owned = self.snap('2026-12-01T11:00:00Z', runs=cup, labs=[{'slug': 'global_presets', 'level': 1}])
        self.assertEqual(self.known(before, owned), [(None, 'unknown')])


class Diff(unittest.TestCase):
    def paths(self, old, new):
        report = diff_snapshots.build(old, new)
        return report, [c['path'] for s in report['sections'] for c in s['changes'] if 'orkshop' in s['reader']]

    def test_a_switch_is_a_note_not_purchases(self):
        old = snapshot('2026-12-01T08:00:00Z', 0, row(1700, 4), [row(1500, 4), row(2600)], 90, 10)
        new = snapshot('2026-12-02T08:00:00Z', 1, row(2600), [row(1700, 4), row(2600)], 70)
        report, paths = self.paths(old, new)
        self.assertEqual(paths, [])
        self.assertEqual(report['presetSwitch'], {'from': 'Farm', 'to': 'Dissonant', 'coinsIntoWorkshop': -30})
        self.assertIn('gave back to the balance', diff_snapshots.switch_note(report['presetSwitch']))

    def test_purchases_are_named_by_preset_across_a_switch(self):
        old = snapshot('2026-12-01T08:00:00Z', 0, row(1700), [row(1700), row(2600)], 90)
        new = snapshot('2026-12-02T08:00:00Z', 1, row(2700), [row(1800), row(2600)], 75)
        self.assertEqual(self.paths(old, new)[1], ['Farm.levels.Health', 'Dissonant.levels.Health'])

    def test_no_switch_keeps_the_spend_and_reports_no_note(self):
        old = snapshot('2026-12-01T08:00:00Z', 0, row(1700), [row(1700), row(2600)], 90)
        new = snapshot('2026-12-02T08:00:00Z', 0, row(1800), [row(1700), row(2600)], 95)
        report, paths = self.paths(old, new)
        self.assertEqual(paths, ['Farm.levels.Health', 'meta.totalCoinsSpentWorkshop'])
        self.assertIsNone(report['presetSwitch'])

    def test_account_without_presets_reads_as_before(self):
        old = snapshot('2026-12-01T08:00:00Z', 0, row(1700), [], 90, names=[])
        new = snapshot('2026-12-02T08:00:00Z', 0, row(1800), [], 90, names=[])
        self.assertEqual(self.paths(old, new)[1], ['active.levels.Health'])


class AdviceLog(Folder):
    def two_presets(self):
        self.write(snapshot('2026-12-01T08:00:00Z', 0, row(1700), [row(1700), row(2600)], 90))

    def test_advice_is_stored_and_found_under_its_preset(self):
        self.two_presets()
        self.assertEqual(self.log('add', '--date', 'day 1', '--preset-used', 'farm', '--do', 'GT Bonus 14 lab (permanent)',
                                  '--do-in', 'FARM', 'Health 1,800', '--stop-in', 'Farm', 'Regen')[0], 0)
        self.log('add', '--date', 'day 2', '--do-in', 'Dissonant', 'Health 2,700')
        first, second = advice_log.entries(os.path.join(self.dir, advice_log.LOG))
        self.assertEqual(first['presets'], {'Farm': {'Do these now': ['Health 1,800'], 'Stop / avoid': ['Regen']}})
        self.assertEqual(first['Do these now'], ['GT Bonus 14 lab (permanent)'])
        self.assertEqual(first['facts'], 'Workshop preset used Farm')
        self.assertNotIn('Do these now', second)

    def test_last_keeps_the_other_presets_advice_in_view(self):
        self.two_presets()
        self.log('add', '--date', 'day 1', '--do-in', 'Farm', 'old')
        self.log('add', '--date', 'day 2', '--do-in', 'Farm', 'Health 1,800')
        self.log('add', '--date', 'day 3', '--do-in', 'Dissonant', 'Health 2,700')
        text = self.log('last')[1]
        self.assertIn('#3 (day 3) Do these now (preset Dissonant): Health 2,700', text)
        self.assertIn('#2 (day 2) Do these now (preset Farm): Health 1,800', text)
        self.assertIn('#1 (day 1) Do these now (preset Farm): old', text)
        only = self.log('last', '--preset', 'farm')[1]
        self.assertIn('Health 1,800', only)
        self.assertNotIn('2,700', only)
        self.assertEqual(json.loads(self.log('last', '--json')[1])['otherPresets'][0]['preset'], 'Farm')

    def test_unknown_preset_is_refused_and_nothing_is_written(self):
        self.two_presets()
        self.assertIn('This account has: Farm, Dissonant, Preset 3', self.log('add', '--do-in', 'Push', 'x')[0])
        self.assertFalse(os.path.exists(os.path.join(self.dir, advice_log.LOG)))

    def test_account_without_presets_is_told_to_use_do(self):
        self.write(snapshot('2026-12-01T08:00:00Z', 0, row(1700), [], None, names=[]))
        self.assertIn('Use --do', self.log('add', '--do-in', 'Farm', 'x')[0])
        self.assertEqual(self.log('add', '--do', 'x')[0], 0)

    def test_a_log_from_before_presets_still_reads(self):
        path = os.path.join(SKILL, 'evals', 'fixtures', 'snapshots', '999539af09cf')
        entry, = advice_log.entries(os.path.join(path, advice_log.LOG))
        self.assertEqual(len(entry['Do these now']), 2)
        self.assertEqual(entry['presets'], {})
        self.assertIn('Stop / avoid: Buying Health past 1,700', advice_log.last_text(path))


class Sessions(Folder):
    """The log across follow-ups and visits, and the diff that goes with it."""

    def folder_with(self, *exports):
        for at in exports:
            snap = snapshot(at, 0, row(1700), [], 90, names=[])
            with open(os.path.join(self.dir, at[:10] + 'T' + at[11:13] + at[14:16] + '.json'), 'w', encoding='utf-8') as handle:
                json.dump(snap, handle)

    def diff(self, *args):
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out), mock.patch.object(sys, 'argv', ['diff', '--dir', self.dir, *args]):
                diff_snapshots.main()
        except SystemExit as stop:
            return str(stop.code), out.getvalue()
        return None, out.getvalue()

    def test_a_follow_up_does_not_hide_the_review_before_it(self):
        self.log('add', '--date', '2026-12-20 18:00 UTC', '--do', 'Labs Speed 59 (permanent)', '--save', 'stones: Spotlight')
        self.log('add', '--date', '2026-12-20 18:20 UTC', '--do', 'Black Hole Duration 3')
        text = self.log('last')[1]
        self.assertIn('2026-12-20 18:00 UTC to 2026-12-20 18:20 UTC, 2 entries', text)
        for item in ('#1 (2026-12-20 18:00 UTC) Do these now: Labs Speed 59', '#2 (2026-12-20 18:00 UTC) Save toward: stones', '#3 '):
            self.assertIn(item, text)

    def test_unnumbered_advice_of_the_whole_last_session_is_shown(self):
        with open(os.path.join(self.dir, advice_log.LOG), 'w', encoding='utf-8') as handle:
            handle.write('# log\n\n## 2026-12-18 09:00 UTC\n\n**Do these now**\n- long gone\n\n'
                         '## 2026-12-20 18:00 UTC\n\ngame x\n\n**Do these now**\n- Labs Speed 59,\n  permanent\n\n'
                         '## 2026-12-20 18:20 UTC\n\n- free words\n\n**Do these now**\n- Farm T7\n')
        text = self.log('last')[1]
        self.assertIn('Do these now: Labs Speed 59, permanent', text)
        self.assertIn('Do these now: Farm T7', text)
        self.assertNotIn('long gone', text)
        self.assertIn('Written by hand and not shown: 2026-12-20 18:20 UTC', text)
        self.log('add', '--date', '2026-12-22 18:00 UTC', '--do', 'new')
        self.assertNotIn('Labs Speed 59', self.log('last')[1])

    def test_an_item_stays_open_until_it_is_closed(self):
        self.log('add', '--date', '2026-12-18 09:00 UTC', '--do', 'one', '--do', 'two\nlines', '--save', 'three')
        self.assertEqual(self.log('close', '--id', '1', '--as', 'done', '--note', 'the level is 14')[0], 0)
        self.log('add', '--date', '2026-12-20 09:00 UTC', '--do', 'four', '--replaces', '3')
        found = advice_log.entries(os.path.join(self.dir, advice_log.LOG))
        self.assertEqual([(i['id'], i['text']) for i in advice_log.open_items(found)], [(2, 'two lines'), (4, 'four')])
        text = self.log('last')[1]
        self.assertIn('#1 done', text)
        self.assertIn('one · the level is 14', text)
        self.assertIn('#3 replaced', text)

    def test_closing_what_is_not_open_writes_nothing(self):
        self.log('add', '--do', 'one')
        self.log('close', '--id', '1', '--as', 'skipped')
        with open(os.path.join(self.dir, advice_log.LOG), encoding='utf-8') as handle:
            before = handle.read()
        self.assertIn('not open: #1, #7', self.log('close', '--id', '1', '7', '--as', 'done')[0])
        self.assertIn('not open: #7', self.log('add', '--do', 'x', '--replaces', '7')[0])
        with open(os.path.join(self.dir, advice_log.LOG), encoding='utf-8') as handle:
            self.assertEqual(handle.read(), before)

    def test_notes_are_not_advice(self):
        self.log('note', 'Gold tournament ended at wave 1,008')
        text = self.log('last')[1]
        self.assertIn('Recent notes\n', text)
        self.assertNotIn('Open advice', text)

    def test_only_the_newest_open_items_are_listed(self):
        self.log('add', *(part for i in range(25) for part in ('--do', f'item {i}')))
        self.assertIn('... and 5 older open items (--all)', self.log('last')[1])
        self.assertIn('item 0', self.log('last', '--all')[1])

    def test_the_profile_is_kept_and_checked(self):
        self.assertIn('not known: goal', self.log('profile')[1])
        self.log('profile', '--set', 'goal', 'stay in Platinum (Gold is fine)', '--set', 'timeZone', 'America/Denver', '--date', '2026-12-20')
        self.log('profile', '--set', 'boostPrices', '{"1.5": 15}', '--date', '2026-12-21')
        text = self.log('profile')[1]
        self.assertIn('goal: stay in Platinum (Gold is fine) (set 2026-12-20)', text)
        self.assertIn('boostPrices: {"1.5": 15} (set 2026-12-21)', text)
        self.assertIn('not known: spending, playPattern', text)
        for wrong in (('userName', 'x'), ('timeZone', 'Mountain'), ('boostPrices', '15')):
            self.assertIsInstance(self.log('profile', '--set', *wrong)[0], str)
        self.assertEqual([n for n in os.listdir(self.dir) if n.endswith('.json')], [])  # the planners read every .json

    def test_a_measured_value_is_marked_and_a_goal_cannot_be_measured(self):
        self.log('profile', '--measured', 'timeZone', 'America/Boise', '--date', '2026-12-27')
        text = self.log('profile')[1]
        self.assertIn('timeZone: America/Boise (measured 2026-12-27)', text)
        self.assertIn('ask the player: goal, spending', text)
        self.assertIn('can be measured: boostPrices', text)
        self.assertNotIn('can be measured: timeZone', text)
        self.assertIsInstance(self.log('profile', '--measured', 'goal', 'more coins')[0], str)
        self.assertNotIn('goal:', self.log('profile')[1])
        self.log('profile', '--set', 'timeZone', 'America/Denver', '--date', '2026-12-28')  # the player's word replaces it
        self.assertIn('timeZone: America/Denver (set 2026-12-28)', self.log('profile')[1])

    def test_a_rule_stays_in_view_until_it_is_dropped(self):
        self.log('profile', '--rule', 'stones are for Black Hole', '--rule', 'no packs', '--date', '2026-12-25')
        self.log('add', '--do', 'start a run')
        for i in range(12):
            self.log('note', f'note {i}')
        text = self.log('last')[1]
        self.assertIn('rule 1: stones are for Black Hole (set 2026-12-25)', text)
        self.assertNotIn('note 0', text)  # a note scrolls away; a rule does not
        self.assertIsInstance(self.log('profile', '--drop-rule', '3')[0], str)
        self.log('profile', '--drop-rule', '1', '--set', 'goal', 'farm')
        text = self.log('profile')[1]
        self.assertIn('rule 1: no packs', text)
        self.assertNotIn('Black Hole', text)
        self.assertIn('goal: farm', text)

    def test_a_forecast_is_scored_and_the_model_gets_a_record(self):
        for predicted, measured in (('773', '706'), ('1144', '1,008'), ('721', '706')):
            self.log('forecast', '--model', 'tournament_wave_plan', '--what', 'tournament wave', '--predicted', predicted,
                     '--low', '700', '--high', '800')
        self.assertIn('too few', self.score_all((1, '706'), (2, '1,008')))
        text = self.score_all((3, '706'))
        self.assertIn('tournament_wave_plan: 3 scored, median +9% (+2% to +13%): has run high every time', text)
        self.assertNotIn('Waiting for a measurement', text)
        self.assertIsInstance(self.log('score', '--id', '3', '--measured', '700')[0], str)  # scored once
        self.assertIsInstance(self.log('forecast', '--model', 'm', '--what', 'w', '--predicted', 'about 700')[0], str)
        self.log('forecast', '--model', 'plan_spending', '--what', 'coins a day', '--predicted', '250B')
        text = self.log('last')[1]
        self.assertIn('Waiting for a measurement (1)', text)
        self.assertIn('F4 ', text)
        self.assertIn('scored F4: predicted 250B, measured 200B (+25%)', self.log('score', '--id', '4', '--measured', '200B')[1])

    def score_all(self, *pairs):
        for number, measured in pairs:
            self.log('score', '--id', str(number), '--measured', measured)
        return self.log('last')[1]

    def test_stops_stand_apart_and_are_not_cut_off(self):
        self.log('add', *(part for i in range(22) for part in ('--do', f'item {i}')), '--stop', 'Golden Bot Duration lab')
        text = self.log('last')[1]
        self.assertIn('Open advice, newest first (22)', text)
        self.assertIn('... and 2 older open items (--all)', text)
        self.assertIn('Standing stops (1)', text)
        self.assertIn('Stop / avoid: Golden Bot Duration lab', text)

    def test_a_report_for_another_project_can_be_listed_and_a_purchase_by_the_coach_is_said(self):
        self.log('note', 'the player ended that run')
        self.log('note', '--for', 'sdk', 'plan_spending overrates bot labs')
        self.assertEqual(self.log('notes', '--for', 'sdk')[1].count('\n'), 1)
        self.assertIn('[for sdk] plan_spending overrates bot labs', self.log('notes')[1])
        self.assertIn('the player ended that run', self.log('notes')[1])
        self.log('add', '--do', 'Golden Tower Duration 7: 59 stones (permanent)')
        self.log('close', '--id', '1', '--as', 'done', '--by-coach', '--note', 'screen shows 44 s')
        self.assertIn('done in the game by the coach, at the player\'s request · screen shows 44 s', self.log('last')[1])

    def test_since_advice_goes_back_past_todays_exports(self):
        self.folder_with('2026-12-18T08:00:00Z', '2026-12-20T17:55:00Z', '2026-12-22T09:00:00Z', '2026-12-22T11:00:00Z')
        self.log('add', '--date', '2026-12-20 18:20 UTC', '--do', 'one')
        self.log('add', '--date', '2026-12-22 09:10 UTC', '--do', 'two')
        text = self.diff('--since-advice')[1]
        self.assertIn('old: 2026-12-20T1755.json', text)
        self.assertIn('last coaching session (advice of 2026-12-20 18:20 UTC)', text)
        self.assertIn('old: 2026-12-22T0900.json', self.diff('--latest')[1])
        self.assertIn('old: 2026-12-18T0800.json', self.diff('--since', '2026-12-19')[1])
        self.assertIn('oldest snapshot: none is from before', self.diff('--since', '2026-12-01')[1])

    def test_since_advice_without_a_log_is_the_latest_pair(self):
        self.folder_with('2026-12-18T08:00:00Z', '2026-12-22T11:00:00Z')
        text = self.diff('--since-advice')[1]
        self.assertIn('old: 2026-12-18T0800.json', text)
        self.assertIn('No advice logged at least 6 hours before', text)

    def test_one_snapshot_still_shows_the_advice(self):
        self.folder_with('2026-12-22T11:00:00Z')
        self.log('add', '--date', '2026-12-20 18:20 UTC', '--do', 'one')
        stopped, text = self.diff('--since-advice')
        self.assertIn('only one snapshot', stopped)
        self.assertIn('Do these now: one', text)


class QuietDiff(unittest.TestCase):
    def cards(self, preset, equipped):
        cards = [{'name': n, 'slug': n, 'level': 5, 'active': n in equipped} for n in ('Coins', 'Range', 'Damage')]
        return {'currentPreset': preset, 'presetNames': ['Farm', 'Tournament'], 'cards': cards,
                'equippedCards': [c for c in cards if c['active']]}

    def test_a_card_swap_is_one_change_and_no_data_is_not_unchanged(self):
        old = snapshot('2026-12-01T08:00:00Z', 0, row(1700), [], 90, names=[])
        new = snapshot('2026-12-02T08:00:00Z', 0, row(1700), [], 90, names=[], battle={'roundActive': True, 'currentTier': 9})
        old['readers']['readCardsFromSaveRoot'] = self.cards(1, ['Range', 'Damage'])
        new['readers']['readCardsFromSaveRoot'] = self.cards(0, ['Coins', 'Damage'])
        for snap in (old, new):
            snap['readers']['readEventsFromSaveRoot'] = None
        report = diff_snapshots.build(old, new)
        section, = report['sections']
        self.assertEqual([c['new'] for c in section['changes']], ['preset Tournament -> Farm; in: Coins; out: Range'])
        self.assertEqual(report['noData'], ['readEventsFromSaveRoot'])
        self.assertNotIn('readEventsFromSaveRoot', report['unchanged'])

    def test_a_running_lab_and_a_run_the_player_ended_are_said_plainly(self):
        old = snapshot('2026-12-01T08:00:00Z', 0, row(1700), [], 90)
        new = snapshot('2026-12-02T08:00:00Z', 0, row(1700), [], 90,
                       runs=[run('2026-12-01T12:00:00Z', killedBy=7), run('2026-12-01T18:00:00Z', wave=1388, killedBy=99)])
        new['readers']['readLabsFromSaveRoot']['activeQueue'] = [
            {'slotIndex': 0, 'active': True, 'research': {'displayName': 'Golden Tower Bonus', 'level': 13}},
            {'slotIndex': 1, 'active': False, 'research': None}]
        text = diff_snapshots.render(diff_snapshots.build(old, new), 20, [], 'old.json', 'new.json')
        self.assertIn('Golden Tower Bonus: level 13 is finished, level 14 is being researched', text)
        self.assertRegex(text, r'ended by the player, not deaths .*: wave 1388\n')


class Battles(Folder):
    def preset(self, why, **export):
        with open(os.path.join(self.dir, 'e.json'), 'w', encoding='utf-8') as handle:
            json.dump({'RoundActiveBool': True, 'CurrentWorkshopPreset': 1, 'WorkshopPresetName': NAMES, **export}, handle)
        return towercollect_runs.workshop_preset(self.dir, [{'kind': 'exportSaved', 'why': why, 'file': 'e.json'}])

    def test_the_preset_comes_from_a_copy_written_during_the_battle(self):
        self.assertEqual(self.preset('rewrite'), 'Dissonant')
        self.assertIsNone(self.preset('start'))
        self.assertIsNone(self.preset('rewrite', RoundActiveBool=False))
        self.assertIsNone(self.preset('rewrite', WorkshopPresetName=None))


if __name__ == '__main__':
    unittest.main()
