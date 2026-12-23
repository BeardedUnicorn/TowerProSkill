"""Unit tests for snapshot.mjs, against a small stand-in for the SDK. Needs Node; skipped without it.

    python3 -m unittest discover tests
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(os.path.dirname(HERE), 'tower-pro-coach', 'scripts', 'snapshot.mjs')
PLAYER_ID, USER_NAME = 'ABCDEF0123456789', 'Damage'

SAVE = '''
exports.NEWEST_CHECKED_EXPORT = { versionNumber: 1330, gameVersion: 'v30.0.2' }
exports.readExportInfoFromSaveRoot = root => ({ exportedAt: root.at, versionNumber: root.build, dataVersion: 37 })
exports.readProfileFromSaveRoot = root => ({ userName: root.userName, link: `player/${root.playerID}/x` })
exports.readCardsFromSaveRoot = () => ({ cards: [{ name: 'Damage Card', level: 7 }] })
exports.readEventsFromSaveRoot = () => null
exports.readBotsFromSaveRoot = root => { if (root.broken) throw new Error('shape changed'); return { bots: [] } }
exports.readLeakFromSaveRoot = root => (root.leak ? { [root.playerID]: 1 } : {})
exports.listImportableBattleRuns = () => [{ wave: 10, killedBy: 3 }]
exports.getKilledByFromSave = index => (index === 3 ? 'Boss' : 'Other')
'''
NODE = 'exports.decodePlayerInfoSaveBytesAsync = async bytes => ({ parsedRoot: JSON.parse(bytes.toString()) })\n'


@unittest.skipUnless(shutil.which('node'), 'node is not installed')
class Snapshot(unittest.TestCase):
    def setUp(self):
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.dir = held.name
        for name, text in (('save', SAVE), ('node', NODE)):
            os.makedirs(self.path('sdk', 'dist', name))
            with open(self.path('sdk', 'dist', name, 'index.js'), 'w', encoding='utf-8') as handle:
                handle.write(text)
        with open(self.path('sdk', 'package.json'), 'w', encoding='utf-8') as handle:
            json.dump({'name': '@beardedunicorn/thetowersdk', 'version': '9.9.9'}, handle)

    def path(self, *parts):
        return os.path.join(self.dir, *parts)

    def take(self, **more):
        root = {'playerID': PLAYER_ID, 'userName': USER_NAME, 'at': '2026-12-01T08:00:00Z', 'build': 1330, **more}
        with open(self.path('tool_export.json'), 'w', encoding='utf-8') as handle:
            json.dump(root, handle)
        return subprocess.run(['node', SCRIPT, '--export', self.path('tool_export.json'), '--sdk', self.path('sdk'),
                               '--out', self.path('out')], capture_output=True, text=True, cwd=self.dir, check=False)

    def saved(self):
        return [os.path.join(folder, name) for folder, _, names in os.walk(self.path('out')) for name in names]

    def test_a_snapshot_names_the_player_by_hash_only(self):
        done = self.take()
        self.assertEqual(done.returncode, 0, done.stderr)
        file, = self.saved()
        with open(file, encoding='utf-8') as handle:
            text = handle.read()
        snapshot = json.loads(text)
        self.assertNotIn(PLAYER_ID, text + file + done.stdout)
        self.assertEqual(snapshot['readers']['readProfileFromSaveRoot'], {'userName': '[redacted]', 'link': 'player/[redacted]/x'})
        self.assertEqual(snapshot['readers']['readCardsFromSaveRoot']['cards'][0]['name'], 'Damage Card')
        self.assertEqual(snapshot['meta']['gameVersion'], 'v30.0.2 (build 1330)')
        self.assertEqual(snapshot['meta']['readersAbsent'], ['readEventsFromSaveRoot'])
        self.assertEqual(snapshot['runs'][0]['killedByName'], 'Boss')
        self.assertIn('SDK 9.9.9', done.stdout)

    def test_a_leak_is_refused_and_nothing_is_saved(self):
        done = self.take(leak=True)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn('refusing to write', done.stderr)
        self.assertEqual(self.saved(), [])

    def test_a_reader_that_fails_is_reported_and_the_rest_is_kept(self):
        done = self.take(broken=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn('1 failed (readBotsFromSaveRoot)', done.stdout)
        with open(self.saved()[0], encoding='utf-8') as handle:
            self.assertEqual(json.load(handle)['readers']['readBotsFromSaveRoot'], {'error': 'shape changed'})

    def test_the_same_export_twice_is_said(self):
        self.take()
        file, = self.saved()
        os.rename(file, os.path.join(os.path.dirname(file), '2026-11-01T0800.json'))
        self.assertIn('same export as the previous snapshot', self.take().stdout)
        self.assertNotIn('same export', self.take(at='2026-12-02T08:00:00Z').stdout)

    def test_an_export_without_a_player_id_is_refused(self):
        self.assertIn('no player ID', self.take(playerID='').stderr)


if __name__ == '__main__':
    unittest.main()
