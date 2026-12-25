"""The archive adapter writes five sentences in the words of the reviewed El Reno dossier.

The archive builds its own view of El Reno, Joplin and Blackwell, called the
projection of each event, and each of the three curated records names the
projection it sits on. The first class holds the step in which the adapter
took the reviewed words. The five sentences are the ones the fifth El Reno
recast edge names. Each projection moved by those sentences and by the digest
of the configuration file, and by nothing else. Each record names the
projection of today. The adapter and the reviewed El Reno dossier say each
sentence in the same words.

A test of the sixth edge held the newest El Reno dossier to the bytes of
every input it listed, and the configuration file was one of them. So El Reno
took a version of its own that names the new digest. The second class holds
that version to a seventh exact recast edge, the first that changes no
sentence of a dossier. The three sentences of the configuration file enter it
with a count of 0, because the dossier had held the new words since the fifth
edge. The Joplin and Blackwell dossiers took no version in this step. While
one of them named the digest the configuration file had when it was reviewed,
it held the two notes in the older words at every place the adapter writes
them. Each has since taken the new words and the new digest in a version of
its own.
"""
import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from adapter_wording_support import (ADAPTER_WORDING, CONFIG, listing_the_whole_file, projection_before, put_back,
                                     record_at_step, review_time)
from atlas.archive import digest, dossiers
from recast_continuation_support import (RECAST_PROMOTIONS, ROOT, _recast_edge, canonical, explain_recast,
                                         recast_chain, seed_files_chain, seed_files_follow, seed_path, seed_text,
                                         text_digest)
from test_dossier_registered_recast_edge import LEFT_IN_SEEDS, SEED_HITS, SEEDS, keys, said, strings

EVENT = 'el-reno-2013'
SEEDED = ('el-reno-2013', 'joplin-2011', 'blackwell-1955')
RECASTS = ADAPTER_WORDING['recasts']
# How often each projection holds each of the five sentences, in the order of ADAPTER_WORDING['recasts'].
PROJECTED = {'el-reno-2013': (1, 11, 2, 7, 1), 'joplin-2011': (0, 7, 7, 0, 0), 'blackwell-1955': (0, 2, 2, 0, 0)}
# How often the El Reno dossier of the seventh edge holds them. Four more of its rows carry the place note.
REVIEWED = (1, 15, 2, 7, 1)
# How often a dossier reviewed before the step holds the place note and the review note in the older words.
OLDER_NOTES = {'joplin-2011': (13, 7), 'blackwell-1955': (5, 2)}
# How often the configuration file holds a new sentence: the locator once, each of the two notes three times.
CONFIG_HITS = {CONFIG: 7}


def at(doc, path):
    for part in path:
        doc = doc[part]
    return doc


def same_place(doc, other, path):
    """The string other holds at the place of path in doc. A row is found by its identity, not by its position."""
    kind, index, rest = path[0], path[1], path[2:]
    row = next(item for item in other[kind] if item['id'] == doc[kind][index]['id'])
    return at(row, rest)


def record(event):
    return json.loads((ROOT / 'research/archive-curated' / (event + '.json')).read_bytes())


class AdapterWordingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reviewed = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.built = {doc['id']: doc for doc in dossiers(ROOT, include_curated=False)}

    def at_step(self):
        """The seeded events whose curated record still names the projection the step left."""
        return tuple(event for event in SEEDED if record_at_step(self, event))

    def test_the_five_sentences_are_the_ones_the_fifth_edge_reviewed(self):
        fifth = {old: new for old, new, _ in RECAST_PROMOTIONS[EVENT][4]['recasts']}
        self.assertEqual(len(RECASTS), 5)
        for old, new in RECASTS:
            with self.subTest(phrase=old):
                self.assertEqual(fifth.get(old), new)
                self.assertNotIn(';', new)
        # The seventh edge names the three that stand in the configuration file, with the digests of this step.
        seventh = RECAST_PROMOTIONS[EVENT][6]
        self.assertEqual(seventh['seed_files'], (ADAPTER_WORDING['config'],))
        self.assertEqual(tuple((old, new) for old, new, _ in seventh['recasts']), RECASTS[:3])
        # The step carries the time at which the version of that edge was reviewed.
        history = json.loads((ROOT / 'web' / seventh['history_file']).read_bytes())
        version = next(row for row in history['versions'] if row['dossier_sha256'] == seventh['current'])
        self.assertEqual(version['review']['reviewed_at'], ADAPTER_WORDING['reviewed_at'])
        # The retained configuration file has the bytes of the step. It holds the first three and not the last two.
        text = seed_text(CONFIG)
        self.assertEqual(text_digest(text), ADAPTER_WORDING['config'][2])
        self.assertEqual([text.count(new) for _, new in RECASTS], [1, 3, 3, 0, 0])
        self.assertFalse(any(old in text for old, _ in RECASTS))

    def test_each_projection_moved_by_the_five_sentences_and_one_digest(self):
        _, old_config, new_config = ADAPTER_WORDING['config']
        for event in self.at_step():
            with self.subTest(event=event):
                today, older = projection_before(self, event)
                before = dict(strings(older))
                counts, moved = [0] * len(RECASTS), 0
                for path, text in strings(today):
                    if before[path] == text:
                        continue
                    moved += 1
                    if path == ('provenance', 'inputs', CONFIG):
                        self.assertEqual((before[path], text), (old_config, new_config))
                        continue
                    hits = [index for index, (old, _) in enumerate(RECASTS) if old in before[path]]
                    self.assertEqual(len(hits), 1, path)
                    old, new = RECASTS[hits[0]]
                    self.assertEqual(text, before[path].replace(old, new))
                    counts[hits[0]] += 1
                self.assertEqual(tuple(counts), PROJECTED[event])
                self.assertEqual(moved, sum(PROJECTED[event]) + 1)

    def test_a_projection_is_held_to_every_one_of_the_sentences(self):
        at_step = self.at_step()
        # Without one of the sentences the older projection is not reached. El Reno holds all five.
        if EVENT in at_step:
            for index, (old, _) in enumerate(RECASTS):
                wording = {**ADAPTER_WORDING, 'recasts': RECASTS[:index] + RECASTS[index + 1:]}
                with self.subTest(left_out=old), self.assertRaisesRegex(AssertionError, 'changed only the sentences'):
                    projection_before(self, EVENT, wording=wording)
        # The digests of one event do not stand for another.
        events = ADAPTER_WORDING['events']
        for event in at_step:
            other = next(name for name in SEEDED if name != event)
            swapped = {**ADAPTER_WORDING, 'events': {**events, event: events[other]}}
            with self.subTest(event=event), self.assertRaisesRegex(AssertionError, 'is the one the adapter step left'):
                projection_before(self, event, wording=swapped)
        # The digest of the configuration file is part of the step.
        _, old_config, new_config = ADAPTER_WORDING['config']
        if 'blackwell-1955' in at_step:
            for label, config in (('the old digest twice', (CONFIG, old_config, old_config)),
                                  ('another old digest', (CONFIG, '0' * 64, new_config))):
                with self.subTest(config=label), self.assertRaisesRegex(AssertionError, 'changed only the sentences'):
                    projection_before(self, 'blackwell-1955', wording={**ADAPTER_WORDING, 'config': config})

    def test_each_of_the_three_curated_records_names_the_projection_the_adapter_builds(self):
        for event in SEEDED:
            with self.subTest(event=event):
                before, _ = ADAPTER_WORDING['events'][event]
                pinned = record(event)['adapter_sha256']
                self.assertEqual(pinned, digest(self.built[event]))
                self.assertNotEqual(pinned, before)
                # A record that names another projection than the step left fails here, unless a review
                # later than the step accounts for the move.
                record_at_step(self, event)

    def test_a_record_that_left_the_step_needs_a_review_after_it(self):
        # A copy of a record that names another projection is refused unless its review is later than the step.
        stamps = (('a review before the step', '2026-12-01T00:00:00+00:00', True),
                  ('the review of the step', ADAPTER_WORDING['reviewed_at'], True),
                  ('a review after the step', '2027-01-01T00:00:00+00:00', False))
        for event in SEEDED:
            copied = record(event)
            with tempfile.TemporaryDirectory() as folder:
                target = Path(folder) / 'research/archive-curated' / (event + '.json')
                target.parent.mkdir(parents=True)
                for label, stamp, refused in stamps:
                    copied['adapter_sha256'], copied['review']['reviewed_at'] = '0' * 64, stamp
                    target.write_text(json.dumps(copied), encoding='utf-8')
                    with self.subTest(event=event, review=label):
                        if refused:
                            with self.assertRaisesRegex(AssertionError, 'was reviewed after it'):
                                record_at_step(self, event, Path(folder))
                        else:
                            self.assertFalse(record_at_step(self, event, Path(folder)))
                    # With the projection of the step it is at the step, whatever its review says.
                    copied['adapter_sha256'] = ADAPTER_WORDING['events'][event][1]
                    target.write_text(json.dumps(copied), encoding='utf-8')
                    with self.subTest(event=event, at_step=label):
                        self.assertTrue(record_at_step(self, event, Path(folder)))

    def test_the_adapter_and_the_reviewed_el_reno_dossier_say_each_sentence_in_the_same_words(self):
        today, reviewed = self.built[EVENT], self.reviewed[EVENT]
        counts = [0] * len(RECASTS)
        for path, text in strings(today):
            for index, (old, new) in enumerate(RECASTS):
                self.assertNotIn(old, text, 'The adapter writes none of the older words')
                if new in text:
                    counts[index] += 1
                    with self.subTest(place=path):
                        self.assertEqual(same_place(today, reviewed, path), text)
        texts = [text for _, text in strings(reviewed)]
        for old, _ in RECASTS:
            with self.subTest(reviewed=old):
                self.assertFalse(any(old in text for text in texts))
        if EVENT in self.at_step():
            self.assertEqual(tuple(counts), PROJECTED[EVENT])

    def test_a_dossier_says_the_two_notes_in_the_words_of_the_file_it_names(self):
        _, old_config, _ = ADAPTER_WORDING['config']
        notes = RECASTS[1:3]
        step = review_time(ADAPTER_WORDING['reviewed_at'])
        for event in ('joplin-2011', 'blackwell-1955'):
            today, reviewed = self.built[event], self.reviewed[event]
            for path, text in strings(today):
                self.assertFalse(any(old in text for old, _ in RECASTS), 'The adapter writes none of the older words')
            if reviewed['provenance']['inputs'].get(CONFIG) == old_config:
                # A dossier that names the older digest holds each note in the older words wherever the adapter
                # writes it. Rows a later version adds do not change that.
                for path, text in strings(today):
                    if any(new in text for _, new in notes):
                        with self.subTest(event=event, place=path):
                            self.assertEqual(same_place(today, reviewed, path), put_back(text, notes))
            else:
                # A dossier that names another digest, or an entry of the file, was reviewed after the step. It
                # holds each note in the words the adapter writes, wherever the adapter writes it.
                places = [(path, text) for path, text in strings(today) if any(new in text for _, new in notes)]
                self.assertTrue(places)
                for path, text in places:
                    with self.subTest(event=event, place=path):
                        self.assertEqual(same_place(today, reviewed, path), text)
            if review_time(record(event)['review']['reviewed_at']) < step:
                # The record took the step with no promotion, so its dossier is the one reviewed before the step.
                texts = [text for _, text in strings(reviewed)]
                with self.subTest(event=event):
                    self.assertEqual(reviewed['provenance']['inputs'][CONFIG], old_config)
                    self.assertEqual(tuple(sum(text.count(old) for text in texts) for old, _ in notes),
                                     OLDER_NOTES[event])
                    self.assertFalse(any(new in text for text in texts for _, new in RECASTS))


class ConfigurationDigestEdgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.specs = RECAST_PROMOTIONS[EVENT]
        cls.spec = cls.specs[6]

    def setUp(self):
        # Counted from the end of the chain, this edge's version comes eighth last whatever newer edges come later.
        chain = recast_chain(self, self.docs[EVENT])
        self.current, entry = chain[-8]
        if entry is None:
            index = json.loads((ROOT / 'web/archive/index.json').read_bytes())
            entry = next(item for item in index['events'] if item['id'] == EVENT)
        self.current_entry = entry
        self.previous, self.entry = chain[-7]
        # Live pages follow the newest version. The checks of the sixth edge stand on them until a later edge
        # rewords one of the sentences the sixth left.
        self.pages_stand = not any(new in old or old in new for spec in self.specs[7:]
                                   for old, _, _ in spec['recasts'] for _, new, _ in self.specs[5]['recasts'])
        # The inputs keep the bytes this version names until a later edge names one of them. An entry of the
        # configuration file is not one, since this version lists the whole file, which is read from the copy
        # retained for it.
        self.seeds_stand = not any(file in self.current['provenance']['inputs'] for spec in self.specs[7:]
                                   for file, _, _ in spec.get('seed_files', ()))

    def test_this_edge_extends_the_registered_recast(self):
        sixth = self.specs[5]
        self.assertEqual(canonical(self.current), self.spec['current'])
        self.assertEqual((canonical(self.previous), canonical(self.entry)),
                         (self.spec['previous'], self.spec['previous_index_sha256']))
        for name in ('', '_file', '_wire', '_index_sha256'):
            with self.subTest(pin='previous' + name):
                self.assertEqual(self.spec['previous' + name], sixth['current' + name])
        self.assertEqual((self.spec['previous_history_file'], self.spec['previous_history_wire']),
                         (sixth['history_file'], sixth['history_wire']))
        self.assertEqual(canonical(self.current_entry), self.spec['current_index_sha256'])
        # It names one seed file and no place of the dossier.
        self.assertEqual([file for file, _, _ in self.spec['seed_files']], [CONFIG])
        self.assertEqual(self.spec['strings'], 0)
        for key in ('held_notes', 'prose_paths'):
            self.assertNotIn(key, self.spec)

    def test_no_sentence_of_the_dossier_changes(self):
        _, old_config, new_config = self.spec['seed_files'][0]
        before, after = self.previous['provenance']['inputs'], self.current['provenance']['inputs']
        self.assertEqual(list(before), list(after))
        self.assertEqual({file for file in after if after[file] != before[file]}, {CONFIG})
        self.assertEqual((before[CONFIG], after[CONFIG]), (old_config, new_config))
        # With the older digest and the older review put back, this version is its predecessor.
        view = copy.deepcopy(self.current)
        view['provenance']['inputs'][CONFIG] = old_config
        view['provenance']['publication_review'] = copy.deepcopy(self.previous['provenance']['publication_review'])
        self.assertEqual(view, self.previous)
        paths, review = explain_recast(self, self.spec, self.previous, copy.deepcopy(self.current))
        self.assertEqual(paths, [])
        self.assertNotIn(';', review['basis'])
        self.assertIn('No sentence of this dossier changed in this version.', review['basis'])
        # The history records the version with no changed row.
        history = json.loads((ROOT / 'web' / self.spec['history_file']).read_bytes())
        version = next(row for row in history['versions'] if row['dossier_sha256'] == self.spec['current'])
        self.assertEqual((version['changes'], version['review']), ([], review))
        # The edge counts none of its three sentences in the dossier. The dossier held each of the five
        # sentences of the adapter step in the new words before this version and holds it now.
        self.assertEqual([count for _, _, count in self.spec['recasts']], [0, 0, 0])
        for doc in (self.previous, self.current):
            texts = [text for _, text in strings(doc)]
            for (old, new), held in zip(RECASTS, REVIEWED):
                with self.subTest(phrase=new):
                    self.assertFalse(any(old in text for text in texts))
                    self.assertEqual(sum(text.count(new) for text in texts), held)

    def test_the_dossier_names_every_input_as_it_stands(self):
        if not self.seeds_stand:
            return
        after = self.current['provenance']['inputs']
        for file, pinned in after.items():
            with self.subTest(input=file):
                self.assertEqual(text_digest(seed_text(file)), pinned)
        self.assertEqual(seed_files_follow(self, self.spec), CONFIG_HITS)
        # The archive builds its own view of the event from the same inputs, and the curated record pins it.
        # A later version lists the entry of the event in place of the whole file and changes nothing else.
        adapter = next(doc for doc in dossiers(ROOT, include_curated=False) if doc['id'] == EVENT)
        self.assertEqual(listing_the_whole_file(adapter)['provenance']['inputs'], after)
        curated = json.loads((ROOT / 'research/archive-curated/el-reno-2013.json').read_bytes())
        self.assertEqual(curated['adapter_sha256'], digest(adapter))
        self.assertEqual(digest(curated['dossier']), self.specs[-1]['current'])

    def test_the_configuration_file_is_held_to_the_three_sentences(self):
        # This holds whatever later edges do to the file, since each of them is put back first.
        counts = seed_files_chain(self, self.specs)
        self.assertEqual(counts[6], CONFIG_HITS)

        def seventh(recasts):
            return self.specs[:6] + ({**self.spec, 'recasts': tuple(recasts)},) + self.specs[7:]
        recasts = self.spec['recasts']
        for index, (old, _, _) in enumerate(recasts):
            with self.subTest(left_out=old), self.assertRaisesRegex(
                    AssertionError, 'its predecessor with the named phrases replaced'):
                seed_files_chain(self, seventh(recasts[:index] + recasts[index + 1:]))
        with self.assertRaisesRegex(AssertionError, 'stands in a seed file of its edge'):
            seed_files_chain(self, seventh(recasts + (('A sentence nothing holds.', 'Another one nothing holds.', 0),)))
        # One more word changed in a copy of the file is refused by the pinned bytes.
        named = {file for spec in self.specs for file, _, _ in spec.get('seed_files', ())}
        with tempfile.TemporaryDirectory() as folder:
            for file in named:
                target = Path(folder) / seed_path(file)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / seed_path(file), target)
            seed_files_chain(self, self.specs, Path(folder))
            target = Path(folder) / seed_path(CONFIG)
            text = target.read_text(encoding='utf-8')
            self.assertIn('with no registered point', text)
            target.write_bytes(text.replace('with no registered point', 'with no point', 1).encode('utf-8'))
            with self.assertRaisesRegex(AssertionError, 'has the bytes its edge pins'):
                seed_files_chain(self, self.specs, Path(folder))

    def test_the_named_edge_must_explain_the_successor_exactly(self):
        recasts = self.spec['recasts']
        file, old_config, new_config = self.spec['seed_files'][0]
        counted = recasts[:1] + ((recasts[1][0], recasts[1][1], 1),) + recasts[2:]
        for label, change, message in (
                ('one string more', {'strings': 1}, 'exactly its reviewed strings'),
                ('a phrase counted once', {'recasts': counted}, 'exactly as often as the edge counts'),
                ('the seed file left out', {'seed_files': ()}, 'changes only the phrases it names'),
                ('a seed file with another digest', {'seed_files': ((file, old_config, '0' * 64),)},
                 'names the seed that changed with it'),
                ('a seed file that did not change', {'seed_files': ((file, new_config, new_config),)},
                 'A named seed file changes'),
                ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                _recast_edge(self, self.current, {**self.spec, **change}, ROOT, self.current_entry)
        # A version that changed one sentence as well is not this edge.
        changed = copy.deepcopy(self.current)
        changed['summary'] += ' One more sentence.'
        with self.assertRaisesRegex(AssertionError, 'Only the exact reviewed continuation'):
            _recast_edge(self, changed, self.spec, ROOT, self.current_entry)
        with self.assertRaisesRegex(AssertionError, 'changes only the phrases it names'):
            explain_recast(self, self.spec, self.previous, changed)

    def test_the_exhibit_seed_files_keep_what_the_edge_before_this_one_held(self):
        if not self.seeds_stand:
            return
        # The sixth edge held its three seed files while it was the newest to name any. This edge names
        # another file and leaves those three as they were, so it carries the checks of the sixth.
        sixth = self.specs[5]
        self.assertEqual(seed_files_follow(self, sixth), SEED_HITS)
        left = []
        for file in SEEDS:
            seed = json.loads((ROOT / file).read_bytes())
            left += [word for _, text in strings(seed) for word in text.split() if 'regist' in word.lower()]
            left += [key for key in keys(seed) if 'regist' in key.lower()]
        self.assertEqual(sorted(word.rsplit('/', 1)[-1] for word in left), LEFT_IN_SEEDS)
        seeds = {file: (ROOT / file).read_text(encoding='utf-8') for file in SEEDS}
        seed_only = [row for row in sixth['recasts'] if not row[2]]
        self.assertEqual(len(seed_only), 7)
        for old, new, _ in seed_only:
            with self.subTest(seed_only=new):
                self.assertEqual(sorted(text.count(new) for text in seeds.values()), [0, 0, 1])
                self.assertFalse(any(old in text for text in seeds.values()))
        adapter = next(doc for doc in dossiers(ROOT, include_curated=False) if doc['id'] == EVENT)
        built = [text for _, text in strings(adapter)]
        for old, _, _ in sixth['recasts']:
            with self.subTest(adapter=old):
                self.assertFalse(any(old in line for line in built))
        # Without the seven phrases of the seed files alone, the sixth edge no longer explains its files.
        with self.assertRaisesRegex(AssertionError, 'its predecessor with the named phrases replaced'):
            seed_files_follow(self, {**sixth, 'recasts': tuple(row for row in sixth['recasts'] if row[2])})

    def test_the_live_pages_keep_what_the_edges_before_this_one_compared(self):
        if not self.pages_stand:
            return
        # The sixth edge compared the live pages while it was the newest, and this edge carries its checks.
        # No page of the museum and no seed file holds an old
        # phrase of the sixth edge, and the El Reno page and its data hold every one of its ten new phrases.
        sixth = self.specs[5]
        pages = ('web/index.html', 'web/data.json', 'web/coverage.html', 'web/archive/index.json',
                 'research/archive-curated/el-reno-2013.json') + SEEDS
        for page in pages:
            text = said(page)
            for old, _, _ in sixth['recasts']:
                with self.subTest(page=page, phrase=old):
                    self.assertNotIn(old, text)
        shown = said('web/index.html') + said('web/data.json')
        for _, new, _ in sixth['recasts']:
            with self.subTest(shown=new):
                self.assertIn(new, shown)
        # The sixth edge carried two checks of the fifth. A page that holds every event keeps a sentence the
        # fifth edge rewrote only where the dossier of another event still has it, and a page of this event
        # alone keeps none.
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


if __name__ == '__main__':
    unittest.main()
