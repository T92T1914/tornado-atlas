"""The El Reno dossier version that says in plain words what registered meant.

Three sentences the El Reno page shows used the word registered, or a form of
it, for placing a view in time or space or for recording how a video was cut.
They stand in the dossier and in two exhibit seed files. These tests hold the
version that rewrites them to a sixth exact recast edge. Seven more sentences
with the word stand in the seed files alone. They change in the same step, and
the edge names each of them with a count of 0, so the seed files are held to
all ten phrases and the dossier to three. The key shot_register, the name of
the shot register file and the status value unregistered keep their bytes.
"""
import copy
import hashlib
import html
import json
import shutil
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from atlas.archive import digest, dossiers
from recast_continuation_support import (HELD_KEYS, PROSE_KEYS, RECAST_PROMOTIONS, ROOT, _recast_edge, canonical,
                                         explain_recast, recast_chain, recast_history_changes, seed_files_chain,
                                         seed_files_follow, seed_path)

EVENT = 'el-reno-2013'
SEEDS = ('exhibits/el-reno-2013/appearance-timeline.json', 'exhibits/el-reno-2013/footage.json',
         'exhibits/el-reno-2013/observations.json')
# The dossier lists the last two of them among its inputs. The appearance timeline feeds the exhibit pages only.
INPUT_SEEDS = set(SEEDS[1:])
# How often each seed file holds a new phrase, and how many of the ten phrases stand in the dossier.
SEED_HITS = dict(zip(SEEDS, (3, 5, 4)))
IN_DOSSIER = 3
# The seed files the fifth edge named, and how often each held a new phrase of that edge.
FIFTH_SEED_HITS = {'exhibits/el-reno-2013/appearance-timeline.json': 5, 'exhibits/el-reno-2013/observations.json': 5,
                   'exhibits/el-reno-2013/timeline-media.json': 2}
# What the three seed files still hold of the word: one key and the name of one research file.
LEFT_IN_SEEDS = ['robinson-shot-register-2026-11-16.md', 'shot_register']
# The rows the three sentences stand in: the Robinson source, its seven clock samples and the two Nolte context frames.
CHANGED_ROWS = {'sources': 1, 'media': 9}


def strings(value, path=()):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from strings(item, path + (key,))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from strings(item, path + (index,))
    elif isinstance(value, str):
        yield path, value


def keys(value):
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from keys(item)
    elif isinstance(value, list):
        for item in value:
            yield from keys(item)


def star(path):
    return tuple('*' if isinstance(part, int) else part for part in path)


def said(page):
    """What a page says: the strings of a JSON file, or a page with its character references resolved."""
    raw = (ROOT / page).read_text(encoding='utf-8')
    if page.endswith('.json'):
        return '\n'.join(text for _, text in strings(json.loads(raw)))
    return html.unescape(raw)


class DossierRegisteredRecastEdgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.specs = RECAST_PROMOTIONS[EVENT]
        cls.spec = cls.specs[5]

    def setUp(self):
        # Counted from the end of the chain, this edge's version comes seventh last whatever newer edges come later.
        chain = recast_chain(self, self.docs[EVENT])
        self.current, entry = chain[-7]
        if entry is None:
            index = json.loads((ROOT / 'web/archive/index.json').read_bytes())
            entry = next(item for item in index['events'] if item['id'] == EVENT)
        self.current_entry = entry
        self.previous, self.entry = chain[-6]
        # Live pages follow the newest version. Once a newer edge exists, its own tests compare them.
        self.newest = len(self.specs) == 6
        # The seed files keep the bytes this edge pins until a later edge names seed files of its own.
        self.seeds_stand = not any(spec.get('seed_files') for spec in self.specs[6:])
        self.in_dossier = [row for row in self.spec['recasts'] if row[2]]
        self.seed_only = [row for row in self.spec['recasts'] if not row[2]]

    def test_this_edge_extends_the_held_notes_recast(self):
        fifth = self.specs[4]
        self.assertEqual(canonical(self.current), self.spec['current'])
        self.assertEqual((canonical(self.previous), canonical(self.entry)),
                         (self.spec['previous'], self.spec['previous_index_sha256']))
        for name in ('', '_file', '_wire', '_index_sha256'):
            with self.subTest(pin='previous' + name):
                self.assertEqual(self.spec['previous' + name], fifth['current' + name])
        self.assertEqual((self.spec['previous_history_file'], self.spec['previous_history_wire']),
                         (fifth['history_file'], fifth['history_wire']))
        self.assertEqual(canonical(self.current_entry), self.spec['current_index_sha256'])
        # It names seed files as the fifth edge did, and it reaches no note under a held key.
        self.assertTrue(self.spec['seed_files'])
        self.assertNotIn('held_notes', self.spec)

    def test_the_old_words_are_gone_and_the_new_ones_are_counted(self):
        texts = [text for _, text in strings(self.current)]
        self.assertEqual((len(self.in_dossier), len(self.seed_only)), (IN_DOSSIER, 7))
        for old, new, count in self.spec['recasts']:
            with self.subTest(phrase=old):
                self.assertFalse(any(old in text for text in texts))
                self.assertEqual(sum(text.count(new) for text in texts), count)
                self.assertNotIn(';', new)
                self.assertNotIn('regist', new.lower())
        # The predecessor held each of the three as often as this version holds its new wording, and none of the seven.
        before = [text for _, text in strings(self.previous)]
        for old, new, count in self.spec['recasts']:
            with self.subTest(phrase=old, version='previous'):
                self.assertEqual(sum(text.count(old) for text in before), count)
                self.assertFalse(any(new in text for text in before))
        if not self.newest:
            return
        # No page of the museum and no seed file still holds an old phrase.
        pages = ('web/index.html', 'web/data.json', 'web/coverage.html', 'web/archive/index.json',
                 'research/archive-curated/el-reno-2013.json') + SEEDS
        for page in pages:
            text = said(page)
            for old, _, _ in self.spec['recasts']:
                with self.subTest(page=page, phrase=old):
                    self.assertNotIn(old, text)
        # The El Reno page and its data hold every one of the ten new phrases.
        shown = said('web/index.html') + said('web/data.json')
        for _, new, _ in self.spec['recasts']:
            with self.subTest(shown=new):
                self.assertIn(new, shown)

    def test_the_seed_files_hold_the_word_only_as_a_key_and_a_file_name(self):
        if not self.seeds_stand:
            return
        left = []
        for file in SEEDS:
            seed = json.loads((ROOT / file).read_bytes())
            left += [word for _, text in strings(seed) for word in text.split() if 'regist' in word.lower()]
            left += [key for key in keys(seed) if 'regist' in key.lower()]
        self.assertEqual(sorted(word.rsplit('/', 1)[-1] for word in left), LEFT_IN_SEEDS)

    def test_the_seed_files_and_the_dossier_change_together(self):
        self.assertEqual(tuple(file for file, _, _ in self.spec['seed_files']), SEEDS)
        before, after = self.previous['provenance']['inputs'], self.current['provenance']['inputs']
        self.assertEqual(list(before), list(after))
        self.assertEqual({file for file in after if after[file] != before[file]}, INPUT_SEEDS)
        for file, old, new in self.spec['seed_files']:
            if file in INPUT_SEEDS:
                with self.subTest(seed=file):
                    self.assertEqual((before[file], after[file]), (old, new))
        self.assertNotIn(SEEDS[0], after)
        if not self.seeds_stand:
            return
        self.assertEqual(seed_files_follow(self, self.spec), SEED_HITS)
        for file, pinned in after.items():
            with self.subTest(input=file):
                self.assertEqual(hashlib.sha256((ROOT / file).read_bytes()).hexdigest(), pinned)
        # Each of the seven phrases the dossier does not hold stands once, in one seed file.
        seeds = {file: (ROOT / file).read_text(encoding='utf-8') for file in SEEDS}
        for old, new, _ in self.seed_only:
            with self.subTest(seed_only=new):
                self.assertEqual(sorted(text.count(new) for text in seeds.values()), [0, 0, 1])
                self.assertFalse(any(old in text for text in seeds.values()))
        # The archive builds its own view of the event from the seed files, and the curated record pins it.
        adapter = next(doc for doc in dossiers(ROOT, include_curated=False) if doc['id'] == EVENT)
        curated = json.loads((ROOT / 'research/archive-curated/el-reno-2013.json').read_bytes())
        self.assertEqual(curated['adapter_sha256'], digest(adapter))
        built = [text for _, text in strings(adapter)]
        for old, _, _ in self.spec['recasts']:
            with self.subTest(adapter=old):
                self.assertFalse(any(old in line for line in built))

    def test_a_seed_file_is_held_to_all_ten_phrases(self):
        if not self.seeds_stand:
            return
        # Without the seven phrases of the seed files alone, the edge no longer explains how the files changed.
        with self.assertRaisesRegex(AssertionError, 'its predecessor with the named phrases replaced'):
            seed_files_follow(self, {**self.spec, 'recasts': tuple(self.in_dossier)})
        # One more word changed in a copy of a seed file is refused by the pinned bytes.
        with tempfile.TemporaryDirectory() as folder:
            for file in SEEDS:
                target = Path(folder) / file
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / file, target)
            seed_files_follow(self, self.spec, Path(folder))
            target = Path(folder) / SEEDS[1]
            text = target.read_text(encoding='utf-8')
            self.assertIn('placed in time', text)
            target.write_bytes(text.replace('placed in time', 'placed in time and space', 1).encode('utf-8'))
            with self.assertRaisesRegex(AssertionError, 'has the bytes its edge pins'):
                seed_files_follow(self, self.spec, Path(folder))

    def test_the_seed_files_are_held_through_every_edge_that_names_them(self):
        # This holds whatever later edges do to the files, since each of them is put back first.
        counts = seed_files_chain(self, self.specs)
        self.assertEqual((counts[4], counts[5]), (FIFTH_SEED_HITS, SEED_HITS))
        # Two of the files were named by the fifth edge as well, and each chain of digests is unbroken.
        fifth = {file: new for file, _, new in self.specs[4]['seed_files']}
        both = [(file, old) for file, old, _ in self.spec['seed_files'] if file in fifth]
        self.assertEqual([file for file, _ in both], [SEEDS[0], SEEDS[2]])
        for file, old in both:
            with self.subTest(chain=file):
                self.assertEqual(old, fifth[file])

        def sixth(recasts):
            return self.specs[:5] + ({**self.spec, 'recasts': tuple(recasts)},) + self.specs[6:]
        recasts = self.spec['recasts']
        # A phrase with a count of 0 that no seed file holds explains nothing and is refused.
        with self.assertRaisesRegex(AssertionError, 'stands in a seed file of its edge'):
            seed_files_chain(self, sixth(recasts + (('A sentence nothing holds.', 'Another one nothing holds.', 0),)))
        with self.assertRaisesRegex(AssertionError, 'its predecessor with the named phrases replaced'):
            seed_files_chain(self, sixth(self.in_dossier))
        # The fifth edge stays held to its own phrases, although this edge changed two of its files after it.
        fifth_spec = self.specs[4]
        observations = (ROOT / SEEDS[2]).read_text(encoding='utf-8')
        one = next(index for index, row in enumerate(fifth_spec['recasts']) if row[1] in observations)
        short = {**fifth_spec, 'recasts': fifth_spec['recasts'][:one] + fifth_spec['recasts'][one + 1:]}
        with self.assertRaisesRegex(AssertionError, 'its predecessor with the named phrases replaced'):
            seed_files_chain(self, self.specs[:4] + (short,) + self.specs[5:])
        # A file only the fifth edge names is held to the bytes that edge pins.
        # The chain reads every seed file an edge of the event names, so the copy holds those of later edges too.
        named = {file for spec in self.specs for file, _, _ in spec.get('seed_files', ())}
        self.assertLessEqual(set(FIFTH_SEED_HITS) | set(SEEDS), named)
        with tempfile.TemporaryDirectory() as folder:
            for file in named:
                target = Path(folder) / seed_path(file)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / seed_path(file), target)
            seed_files_chain(self, self.specs, Path(folder))
            target = Path(folder) / 'exhibits/el-reno-2013/timeline-media.json'
            target.write_bytes(target.read_bytes().replace(b'georegistered', b'registered', 1))
            with self.assertRaisesRegex(AssertionError, 'has the bytes its edge pins'):
                seed_files_chain(self, self.specs, Path(folder))

    def test_the_live_pages_keep_what_the_edge_before_this_one_compared(self):
        if not self.newest:
            return
        # The fifth edge compared the live pages while it was the newest. This edge is the newest now and
        # carries those two checks. A page that holds every event keeps a sentence the fifth edge rewrote
        # only where the dossier of another event still has it, and a page of this event alone keeps none.
        others = [text for event, doc in self.docs.items() if event != EVENT for _, text in strings(doc)]
        shared = {'web/data.json', 'web/coverage.html', 'web/archive/index.json'}
        pages = ('web/index.html', 'web/reconstruction.html', 'web/events/el-reno-2013.json',
                 'research/archive-curated/el-reno-2013.json') + tuple(sorted(shared))
        for page in pages:
            text = said(page)
            for old, _, _ in self.specs[4]['recasts']:
                if old in text:
                    with self.subTest(page=page, phrase=old):
                        self.assertTrue(page in shared and any(old in other for other in others))
        # The replay page repeats the alt text of the roof loss photograph in the dossier's words.
        media = next(row for row in self.current['media'] if row['id'] == 'nws-el-reno-roof-loss-04')
        self.assertIn(media['transformation']['alt'], said('web/reconstruction.html'))

    def test_the_edge_reaches_exactly_the_places_it_names(self):
        paths, _ = explain_recast(self, self.spec, self.previous, copy.deepcopy(self.current))
        self.assertEqual(len(paths), self.spec['strings'])
        reached = {star(path) for path in paths}
        self.assertFalse({path for path in reached if HELD_KEYS & set(path)})
        self.assertEqual({path for path in reached if path[-1] not in PROSE_KEYS}, set(self.spec['prose_paths']))
        self.assertEqual(reached, {('sources', '*', 'access'), ('media', '*', 'review'), ('media', '*', 'account'),
                                   ('media', '*', 'limits'),
                                   ('media', '*', 'review', 'source_comparison', 'limits', '*')})
        changes = recast_history_changes(self.previous, paths)
        self.assertEqual(Counter(row['kind'] for row in changes), CHANGED_ROWS)
        input_seed = next(row for row in self.spec['seed_files'] if row[0] in INPUT_SEEDS)
        for label, change, message in (
                ('no extra prose place', {'prose_paths': ()}, 'may only change reader prose'),
                ('a held note that nothing changes', {'held_notes': (('media', '*', 'place', 'basis'),)},
                 'names exactly the held notes it changes'),
                ('the input seed files left out',
                 {'seed_files': tuple(row for row in self.spec['seed_files'] if row[0] not in INPUT_SEEDS)},
                 'changes only the phrases it names'),
                ('a seed file with another digest',
                 {'seed_files': tuple((file, old, '0' * 64) for file, old, _ in self.spec['seed_files'])},
                 'names the seed that changed with it'),
                ('a seed file that did not change',
                 {'seed_files': ((input_seed[0], input_seed[2], input_seed[2]),)},
                 'A named seed file changes')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                explain_recast(self, {**self.spec, **change}, self.previous, copy.deepcopy(self.current))

    def test_the_named_phrases_must_explain_the_successor_exactly(self):
        recasts = self.spec['recasts']

        def with_pair(index, new=None, count=None):
            old, wording, times = recasts[index]
            changed = (old, wording if new is None else new, times if count is None else count)
            return {'recasts': recasts[:index] + (changed,) + recasts[index + 1:]}
        figure = next(index for index, row in enumerate(recasts) if 'Figure 13(a)' in row[0])
        title = next(index for index, row in enumerate(recasts) if row[0].startswith('El Reno Survey Project'))
        self.assertEqual((recasts[figure][2], recasts[title][2]), (0, 0))
        for label, change, message in (
                ('a phrase left out', {'recasts': recasts[1:]}, 'changes only the phrases it names'),
                ('one string more', {'strings': self.spec['strings'] + 1}, 'exactly its reviewed strings'),
                ('a phrase counted once more', with_pair(0, count=recasts[0][2] + 1),
                 'exactly as often as the edge counts'),
                ('a phrase of the seed files counted in the dossier', with_pair(figure, count=1),
                 'exactly as often as the edge counts'),
                ('a recast that changes a figure number',
                 with_pair(figure, new=recasts[figure][1].replace('13(a)', '14(a)')), 'keeps every number'),
                ('a recast that changes nothing', with_pair(0, new=recasts[0][0]), 'must change its phrase'),
                ('a recast that drops a name', with_pair(title, new=recasts[title][1].replace('El Reno', 'The')),
                 'keeps every name'),
                ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                _recast_edge(self, self.current, {**self.spec, **change}, ROOT, self.current_entry)


if __name__ == '__main__':
    unittest.main()
