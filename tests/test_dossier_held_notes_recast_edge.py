"""The El Reno dossier version that recasts the notes under a time, a place and a transformation record.

The fourth recast left those notes as they were, because no edge could reach
them, and it left the sentences the exhibit seed files share with the dossier.
These tests hold the version that rewrites both to a fifth exact recast edge,
the first to name held notes and seed files. The same version rewrites the
semicolons and compounds still left in source locators, source revisions and
review notes. Processing statements, transformation recipes, clock values,
labels copied from a source, statuses and roles keep their bytes. A scan of the
version lists only the words and the semicolons that were kept on purpose.
"""
import copy
import hashlib
import html
import json
import re
import unittest
from collections import Counter

from atlas.archive import digest, dossiers
from recast_continuation_support import (HELD_KEYS, PROSE_KEYS, RECAST_PROMOTIONS, ROOT, _recast_edge, canonical,
                                         explain_recast, recast_chain, recast_history_changes, sealed,
                                         seed_files_follow)

EVENT = 'el-reno-2013'
EN = chr(0x2013)
DASH = re.compile('[' + EN + chr(0x2014) + ']')
WORD = re.compile(r'\b[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+\b')
LINK = re.compile(r'https?://\S+')
STAMP = re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}')
KEPT = {
    # Terms of the field, which the fourth edge kept as well.
    'dual-Doppler', 'tornado-relative', 'rear-flank', 'rear-flanking', 'cloud-to-ground', 'phased-array',
    # An author, a road, a camera model, a license, a digest name and a word of a paper title.
    'Flores-Rivera', 'I-40', 'HDR-PJ710V', 'BY-SA', 'SHA-256', 'Ground-Based',
    # A label quoted from a source title, a DOI and the identifier of a YouTube publication.
    'EF-5', 'MWR-D-15-0367', 's-W92EOU138',
    # The sentence that names the agents who read a paper is a statement about assistance and stays whole.
    'field-passage',
}
SEEDS = ('exhibits/el-reno-2013/appearance-timeline.json', 'exhibits/el-reno-2013/observations.json',
         'exhibits/el-reno-2013/timeline-media.json')
# The dossier lists the last two of them among its inputs. The appearance timeline feeds the exhibit pages only.
INPUT_SEEDS = set(SEEDS[1:])
REPORTED = ('observations', 'wakimoto-2016-dust-feature-radar-comparison', 'time', 'capture', 'reported')
SPACED_TITLES = ('Escaping the largest EF5 tornado in history - El Reno, OK - full dashcam sequence',
                 '5/31/13 - Genesis and Intensification of the El Reno tornado')


def strings(value, path=()):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from strings(item, path + (key,))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from strings(item, path + (index,))
    elif isinstance(value, str):
        yield path, value


def star(path):
    return tuple('*' if isinstance(part, int) else part for part in path)


def at(doc, path):
    for part in path:
        doc = doc[part]
    return doc


def said(page):
    """What a page says: the strings of a JSON file, or a page with its character references resolved."""
    raw = (ROOT / page).read_text(encoding='utf-8')
    if page.endswith('.json'):
        return '\n'.join(text for _, text in strings(json.loads(raw)))
    return html.unescape(raw)


def compounds(text, identities=()):
    """The hyphenated words of a sentence, without links, clock stamps, plain digits and record identifiers."""
    return [word for word in WORD.findall(LINK.sub('', text))
            if not (word.replace('-', '').isdigit() or STAMP.fullmatch(word) or word in identities)]


class DossierHeldNotesRecastEdgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.specs = RECAST_PROMOTIONS[EVENT]
        cls.spec = cls.specs[4]

    def setUp(self):
        # Counted from the end of the chain, this edge's version comes sixth last whatever newer edges come later.
        chain = recast_chain(self, self.docs[EVENT])
        self.current, entry = chain[-6]
        if entry is None:
            index = json.loads((ROOT / 'web/archive/index.json').read_bytes())
            entry = next(item for item in index['events'] if item['id'] == EVENT)
        self.current_entry = entry
        self.previous, self.entry = chain[-5]
        # Live pages follow the newest version. Once a newer edge exists, its own tests compare them.
        self.newest = len(self.specs) == 5
        # The seed files keep the bytes this edge pins until a later edge names seed files of its own.
        self.seeds_stand = not any(spec.get('seed_files') for spec in self.specs[5:])

    def place(self, kind, identity, *keys):
        return (kind, [row['id'] for row in self.current[kind]].index(identity)) + keys

    def pair(self, fragment):
        return next(index for index, (old, _, _) in enumerate(self.spec['recasts']) if fragment in old)

    def test_this_edge_extends_the_prose_recast(self):
        fourth = self.specs[3]
        self.assertEqual(canonical(self.current), self.spec['current'])
        self.assertEqual((canonical(self.previous), canonical(self.entry)),
                         (self.spec['previous'], self.spec['previous_index_sha256']))
        for name in ('', '_file', '_wire', '_index_sha256'):
            with self.subTest(pin='previous' + name):
                self.assertEqual(self.spec['previous' + name], fourth['current' + name])
        self.assertEqual((self.spec['previous_history_file'], self.spec['previous_history_wire']),
                         (fourth['history_file'], fourth['history_wire']))
        self.assertEqual(canonical(self.current_entry), self.spec['current_index_sha256'])
        # It is the first edge of this dossier to name held notes and seed files.
        for key in ('held_notes', 'seed_files'):
            with self.subTest(key=key):
                self.assertEqual([bool(spec.get(key)) for spec in self.specs[:5]], [False] * 4 + [True])

    def test_the_old_words_are_gone_and_the_new_ones_are_counted(self):
        texts = [text for _, text in strings(self.current)]
        for old, new, count in self.spec['recasts']:
            with self.subTest(phrase=old):
                self.assertFalse(any(old in text for text in texts))
                self.assertEqual(sum(text.count(new) for text in texts), count)
                self.assertNotIn(';', new)
                self.assertIsNone(DASH.search(new))
                self.assertLessEqual(set(compounds(new)), KEPT)
        if not self.newest:
            return
        # A page that holds every event keeps a sentence only where the dossier of another event still has it.
        # A page of this event alone keeps none.
        others = [text for event, doc in self.docs.items() if event != EVENT for _, text in strings(doc)]
        shared = {'web/data.json', 'web/coverage.html', 'web/archive/index.json'}
        pages = ('web/index.html', 'web/reconstruction.html', 'web/events/el-reno-2013.json',
                 'research/archive-curated/el-reno-2013.json') + tuple(sorted(shared))
        for page in pages:
            text = said(page)
            for old, _, _ in self.spec['recasts']:
                if old in text:
                    with self.subTest(page=page, phrase=old):
                        self.assertTrue(page in shared and any(old in other for other in others))
        # The reconstruction page repeats the alt text of the roof loss photograph in the dossier's words.
        media = next(row for row in self.current['media'] if row['id'] == 'nws-el-reno-roof-loss-04')
        self.assertIn(media['transformation']['alt'], said('web/reconstruction.html'))

    def test_a_scan_of_this_version_lists_only_kept_words_and_kept_semicolons(self):
        identities = {row['id'] for kind in ('creators', 'sources', 'observations', 'media')
                      for row in self.current[kind]} | {EVENT}
        semicolons, dashes, words = Counter(), [], set()
        for path, text in strings(self.current):
            if ';' in text:
                semicolons[path[-1]] += 1
            if DASH.search(text):
                dashes.append((path, text))
            # A processing statement and a recipe record what was done and stay as written. A string without a
            # space is an identifier, a link, a digest or a clock value and no sentence.
            if path[-1] in ('agent_processing', 'recipe') or not re.search(r'\s', text):
                continue
            words.update(compounds(text, identities))
        self.assertEqual(semicolons, {'recipe': 5, 'agent_processing': 3})
        self.assertEqual(dashes, [(self.place(*REPORTED), f'23:24:52{EN}23:24:55 UTC')])
        self.assertEqual(words, KEPT)
        # A spaced hyphen stands in for a dash only inside two titles quoted from their sources.
        spaced = sorted({text for _, text in strings(self.current) if ' - ' in text})
        self.assertEqual(spaced, sorted(SPACED_TITLES))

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
        self.assertEqual(seed_files_follow(self, self.spec), dict(zip(SEEDS, (5, 5, 2))))
        for file, pinned in after.items():
            with self.subTest(input=file):
                self.assertEqual(hashlib.sha256((ROOT / file).read_bytes()).hexdigest(), pinned)
        # The archive builds its own view of the event from the seed files, and the curated record pins it.
        # That view and this version hold each sentence of the two input seeds in the same words.
        adapter = next(doc for doc in dossiers(ROOT, include_curated=False) if doc['id'] == EVENT)
        curated = json.loads((ROOT / 'research/archive-curated/el-reno-2013.json').read_bytes())
        self.assertEqual(curated['adapter_sha256'], digest(adapter))
        built = [text for _, text in strings(adapter)]
        shared = 0
        for file in sorted(INPUT_SEEDS):
            text = (ROOT / file).read_text(encoding='utf-8')
            for old, new, _ in self.spec['recasts']:
                if new in text:
                    shared += 1
                    with self.subTest(seed=file, phrase=new):
                        self.assertNotIn(old, text)
                        self.assertFalse(any(old in line for line in built))
                        self.assertTrue(any(new in line for line in built))
        self.assertEqual(shared, 6)

    def test_processing_statements_recipes_and_sealed_places_keep_their_bytes(self):
        before = dict(strings(self.previous))
        kept = Counter()
        for path, text in strings(self.current):
            under = HELD_KEYS & {part for part in path if isinstance(part, str)}
            kind = (path[-1] if path[-1] in ('agent_processing', 'recipe') else
                    'sealed' if under and sealed(path) else None)
            if kind:
                kept[kind] += 1
                with self.subTest(path=path):
                    self.assertEqual(text, before[path])
        self.assertEqual((kept['agent_processing'], kept['recipe']), (17, 8))
        self.assertGreater(kept['sealed'], 300)
        rows = {kind: {row['id']: row for row in self.current[kind]} for kind in ('sources', 'observations', 'media')}
        self.assertIn('agents read the reported field-passage', rows['sources']['wakimoto-aerial-2016']['access'])
        self.assertEqual(at(self.current, self.place(*REPORTED)), f'23:24:52{EN}23:24:55 UTC')
        self.assertEqual(at(self.previous, self.place(*REPORTED)), f'23:24:52{EN}23:24:55 UTC')
        self.assertIn('cloud-to-ground flash', rows['observations']['ntrs-2014-reported-lightning-event']['account'])
        self.assertIn('phased-array', rows['media']['nwrt-151']['account'])

    def test_the_edge_reaches_exactly_the_places_it_names(self):
        paths, _ = explain_recast(self, self.spec, self.previous, copy.deepcopy(self.current))
        self.assertEqual(len(paths), self.spec['strings'])
        reached = {star(path) for path in paths}
        held = {path for path in reached if HELD_KEYS & set(path)}
        self.assertEqual(held, set(self.spec['held_notes']))
        self.assertEqual({path for path in reached - held if path[-1] not in PROSE_KEYS}, set(self.spec['prose_paths']))
        changes = recast_history_changes(self.previous, paths)
        self.assertEqual({row['kind'] for row in changes}, {'sources', 'observations', 'media'})
        self.assertEqual(Counter(row['kind'] for row in changes), {'sources': 11, 'observations': 7, 'media': 22})
        note = ('media', '*', 'time', 'alignment', 'basis')
        unused = ('media', '*', 'time', 'capture', 'basis')
        self.assertIn(note, self.spec['held_notes'])
        self.assertNotIn(unused, self.spec['held_notes'])
        for label, change, message in (
                ('no extra prose place', {'prose_paths': ()}, 'may only change reader prose'),
                ('no held note', {'held_notes': ()}, 'cannot change a time, a place'),
                ('a held note left out', {'held_notes': tuple(p for p in self.spec['held_notes'] if p != note)},
                 'cannot change a time, a place'),
                ('a held note that nothing changes', {'held_notes': self.spec['held_notes'] + (unused,)},
                 'names exactly the held notes it changes'),
                ('a recipe named as a held note',
                 {'held_notes': self.spec['held_notes'] + (('media', '*', 'transformation', 'recipe'),)},
                 'under a held key that is not sealed'),
                ('a seed file left out', {'seed_files': self.spec['seed_files'][:1]},
                 'changes only the phrases it names'),
                ('a seed file with another digest',
                 {'seed_files': tuple((file, old, '0' * 64) for file, old, _ in self.spec['seed_files'])},
                 'names the seed that changed with it'),
                ('a seed file that did not change',
                 {'seed_files': tuple((file, new, new) for file, _, new in self.spec['seed_files'])},
                 'A named seed file changes')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                explain_recast(self, {**self.spec, **change}, self.previous, copy.deepcopy(self.current))

    def test_no_phrase_reaches_a_reported_label_or_a_recipe(self):
        label = self.place(*REPORTED)
        recipe = next(path for path, text in strings(self.current) if path[-1] == 'recipe' and '; ' in text)
        cases = (('the reported capture label', label, f'23:24:52{EN}23:24:55 UTC', '23:24:52 to 23:24:55 UTC'),
                 ('a transformation recipe', recipe, at(self.current, recipe),
                  at(self.current, recipe).replace('; ', ', ')))
        for name, path, old, new in cases:
            successor = copy.deepcopy(self.current)
            at(successor, path[:-1])[path[-1]] = new
            spec = {**self.spec, 'recasts': self.spec['recasts'] + ((old, new, 1),),
                    'strings': self.spec['strings'] + 1}
            with self.subTest(place=name, named=False), \
                    self.assertRaisesRegex(AssertionError, 'cannot change a time, a place'):
                explain_recast(self, spec, self.previous, successor)
            named = {**spec, 'held_notes': self.spec['held_notes'] + (star(path),)}
            with self.subTest(place=name, named=True), \
                    self.assertRaisesRegex(AssertionError, 'under a held key that is not sealed'):
                explain_recast(self, named, self.previous, successor)

    def test_the_explanation_refuses_every_change_it_does_not_name(self):
        def edit(path, old, new):
            def change(doc):
                text = at(doc, path[:-1])[path[-1]]
                self.assertIn(old, text)
                at(doc, path[:-1])[path[-1]] = text.replace(old, new)
            return change

        basis = self.place('media', 'robinson-04', 'place', 'basis')
        locator = self.place('media', 'robinson-04', 'locator')
        alt = self.place('media', 'nws-el-reno-roof-loss-04', 'transformation', 'alt')
        processing = self.place('sources', 'wakimoto-aerial-2016', 'agent_processing')
        footage = ('provenance', 'inputs', 'exhibits/el-reno-2013/footage.json')
        named, only = 'with the named phrases replaced', 'changes only the phrases it names'
        changes = {
            'an old semicolon put back in a place basis': (edit(basis, 'only, with no', 'only; no'), named),
            'another number in a locator': (edit(locator, 'seconds, a paused', 'seconds 2, a paused'), named),
            'another wording in an alt text': (edit(alt, 'remain standing', 'still stand'), named),
            'a reworded processing statement': (lambda doc: at(doc, processing[:-1]).__setitem__(
                'agent_processing', 'Reviewed again.'), only),
            'another input digest': (lambda doc: at(doc, footage[:-1]).__setitem__(footage[-1], '0' * 64), only),
        }
        for label, (change, message) in changes.items():
            with self.subTest(change=label):
                successor = copy.deepcopy(self.current)
                change(successor)
                with self.assertRaisesRegex(AssertionError, message):
                    explain_recast(self, self.spec, self.previous, successor)

    def test_the_named_phrases_must_explain_the_successor_exactly(self):
        recasts = self.spec['recasts']

        def with_pair(index, new=None, count=None):
            old, wording, times = recasts[index]
            changed = (old, wording if new is None else new, times if count is None else count)
            return {'recasts': recasts[:index] + (changed,) + recasts[index + 1:]}
        pages, policy = self.pair('2658 to 2659'), self.pair('NWS public-domain information policy')
        for label, change, message in (
                ('a phrase left out', {'recasts': recasts[:1] + recasts[2:]}, 'changes only the phrases it names'),
                ('one string more', {'strings': self.spec['strings'] + 1}, 'exactly its reviewed strings'),
                ('a phrase counted once more', with_pair(0, count=recasts[0][2] + 1),
                 'exactly as often as the edge counts'),
                ('a recast that changes a page number', with_pair(pages, new=recasts[pages][1].replace('2658', '2657')),
                 'keeps every number'),
                ('a recast that changes nothing', with_pair(0, new=recasts[0][0]), 'must change its phrase'),
                ('a recast that drops a name', with_pair(policy, new=recasts[policy][1].replace('NWS', 'Service')),
                 'keeps every name'),
                ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                _recast_edge(self, self.current, {**self.spec, **change}, ROOT, self.current_entry)


if __name__ == '__main__':
    unittest.main()
