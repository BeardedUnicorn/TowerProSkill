"""What has to hold before a release: one version, one pin, pointers that lead somewhere, and a skill within its limits."""

import glob
import json
import os
import re
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'tower-pro-coach')
REFERENCES = os.path.join(SKILL, 'references')


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding='utf-8') as handle:
        return handle.read()


VERSION = read('tower-pro-coach', 'references', 'version.md')
GAME, BUILD = re.search(r'^Verified against game version: \*\*(v[\d.]+)\*\* \(build (\d+)', VERSION, re.M).groups()
SDK = re.search(r'^Verified against SDK: .*?\*\*([\d.]+)\*\*', VERSION, re.M).group(1)

# Everything Claude may read as part of the skill, and the README.
TEXTS = {os.path.relpath(path, ROOT): read(os.path.relpath(path, ROOT))
         for path in [os.path.join(ROOT, 'README.md'), os.path.join(SKILL, 'SKILL.md'), *glob.glob(os.path.join(REFERENCES, '*.md'))]}


def newer(a, b):
    return tuple(map(int, a.split('.'))) > tuple(map(int, b.split('.')))


def sections(text):
    """The numbers a file's own headings carry: 2 for '## 2. Labs' and '## § 2 Labs', 2.1 for '### 2.1 Slots'."""
    return set(re.findall(r'^#{2,4} (?:§ ?)?(\d+(?:\.\d+)?)[.)]?\s', text, re.M))


def broken_pointers(texts):
    """Every pointer to a reference file, or to a numbered section of one, that leads nowhere."""
    found = []
    for name, text in texts.items():
        for match in re.finditer(r'`(?:tower-pro-coach/)?(references/)?([\w-]+\.md)`(?: ?§ ?(\d+(?:\.\d+)?))?', text):
            _, target, number = match.groups()
            if target in ('SKILL.md', 'advice-log.md', 'player-profile.md', 'README.md'):
                continue
            path = next((other for other in texts if os.path.basename(other) == target), None)
            line = text.count('\n', 0, match.start()) + 1
            if path is None:
                found.append(f'{name}:{line} names {target}, which is not in references/')
            elif number and number not in sections(texts[path]):
                found.append(f'{name}:{line} points to {target} § {number}, which has no such section')
    return found


class Versions(unittest.TestCase):
    def test_the_manifest_carries_the_newest_skill_version(self):
        noted = re.findall(r'skill (\d+\.\d+\.\d+)', VERSION)
        newest = max(noted, key=lambda v: tuple(map(int, v.split('.'))))
        plugin, = json.loads(read('.claude-plugin', 'marketplace.json'))['plugins']
        self.assertEqual(plugin['version'], newest, 'marketplace.json and the "Reference files written" line of version.md')

    def test_the_game_pin_is_the_same_everywhere(self):
        skill = TEXTS['tower-pro-coach/SKILL.md']
        self.assertIn(f'`references/version.md` ({GAME}, build {BUILD})', skill)
        self.assertIn(f'**{GAME}** (build {BUILD};', VERSION[VERSION.index('## 3. Freshness'):])
        for name, text in TEXTS.items():
            for version in re.findall(r'(?:as of|pinned to|checked against|after) \**v(\d+\.\d+\.\d+)', text):
                self.assertFalse(newer(version, GAME[1:]), f'{name} names v{version}, newer than the pin {GAME}')

    def test_the_sdk_pin_is_the_same_everywhere(self):
        skill = TEXTS['tower-pro-coach/SKILL.md']
        self.assertIn(f'{SDK} recommended (checked against 4.0.0 to {SDK};', skill)
        self.assertIn(f'`SDK {SDK}`', skill)
        self.assertIn(f'Use {SDK} or later', TEXTS['README.md'])
        self.assertIn(f'checked against 4.0.0 to {SDK}', TEXTS['README.md'])
        for name, text in TEXTS.items():
            for version in re.findall(r'SDK (\d+\.\d+\.\d+)', text):
                self.assertFalse(newer(version, SDK), f'{name} names SDK {version}, newer than the pin {SDK}')

    def test_only_version_md_says_what_it_was_verified_against(self):
        for name, text in TEXTS.items():
            if name.endswith(('version.md', 'README.md')):
                continue
            self.assertNotRegex(text, r'(?m)^Verified against game version', f'{name}: point to version.md instead')


class Pointers(unittest.TestCase):
    def test_every_pointer_leads_somewhere(self):
        self.assertEqual(broken_pointers(TEXTS), [])

    def test_a_broken_pointer_is_noticed(self):
        texts = {'a.md': '## 1. One\nsee `b.md` § 2, `c.md`', 'b.md': '## 1. One\n'}
        self.assertEqual(len(broken_pointers(texts)), 2)

    def test_every_reference_is_reachable_from_the_skill(self):
        seen, todo = set(), ['SKILL.md']
        while todo:
            name = todo.pop()
            seen.add(name)
            text = next(text for path, text in TEXTS.items() if os.path.basename(path) == name)
            todo += [other for other in map(os.path.basename, TEXTS) if other not in seen and f'{other}`' in text]
        self.assertEqual(sorted(set(map(os.path.basename, TEXTS)) - seen - {'README.md'}), [])

    def test_every_script_named_exists(self):
        for name, text in TEXTS.items():
            for script in re.findall(r'scripts/([\w-]+\.(?:py|mjs))', text):
                self.assertTrue(os.path.exists(os.path.join(SKILL, 'scripts', script)), f'{name} names scripts/{script}')


class Limits(unittest.TestCase):
    def test_the_front_matter_fits(self):
        head = TEXTS['tower-pro-coach/SKILL.md'].split('---\n')[1]
        field = dict(re.findall(r'^(\w+): (.*)$', head, re.M))
        self.assertLessEqual(len(field['description']), 1024)
        self.assertLessEqual(len(field['compatibility']), 500)

    def test_the_skill_stays_short(self):
        self.assertLessEqual(TEXTS['tower-pro-coach/SKILL.md'].count('\n'), 400)

    def test_a_quick_question_stays_cheap(self):
        """SKILL.md and the largest meta reference: at most 25K tokens, at four characters a token."""
        metas = [len(text) for name, text in TEXTS.items() if os.path.basename(name).startswith('meta-')]
        self.assertLess((len(TEXTS['tower-pro-coach/SKILL.md']) + max(metas)) / 4, 25_000)


class Evals(unittest.TestCase):
    @unittest.skipUnless(shutil.which('node'), 'node is not installed')
    def test_every_grader_pattern_is_valid_javascript(self):
        """The eval runner compiles them as JavaScript, which has no (?i)."""
        found = {}
        for path in glob.glob(os.path.join(SKILL, 'evals', '*', 'graders', '*.md')):
            with open(path, encoding='utf-8') as handle:
                match = re.search(r"^pattern: '(.*)'$", handle.read(), re.M)
            if match:
                found[os.path.relpath(path, SKILL)] = match.group(1).replace("''", "'")
        self.assertTrue(found)
        code = ('const bad = []; for (const [f, p] of Object.entries(JSON.parse(require("fs").readFileSync(0)))) '
                '{ try { new RegExp(p) } catch (e) { bad.push(f + ": " + e.message) } } console.log(bad.join("\\n"))')
        done = subprocess.run(['node', '-e', code], input=json.dumps(found), capture_output=True, text=True)
        self.assertEqual((done.returncode, done.stdout.strip()), (0, ''), done.stderr)

    def test_every_case_is_complete(self):
        for case in glob.glob(os.path.join(SKILL, 'evals', '*', 'case.yaml')):
            folder = os.path.dirname(case)
            with open(case, encoding='utf-8') as handle:
                text = handle.read()
            self.assertIn(f'name: {os.path.basename(folder)}\n', text)
            self.assertTrue(os.path.exists(os.path.join(folder, 'prompt.md')), folder)
            self.assertTrue(glob.glob(os.path.join(folder, 'graders', '*.md')), folder)
            if 'scaffold_script' in text:
                self.assertTrue(os.access(os.path.join(folder, 'scaffold.sh'), os.X_OK), folder)


if __name__ == '__main__':
    unittest.main()
