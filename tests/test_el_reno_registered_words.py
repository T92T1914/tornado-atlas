"""The El Reno dossier version whose reader notes no longer use the word registered.

The sixth recast edge took the word out of the sentences the El Reno page
shows. Reader notes of the dossier went on using it, or a form of it, for
tying an image to a known time and camera position. These tests hold the
version that rewrites those notes to a ninth exact recast edge.

What still holds the word is listed here place by place: the status value of
a time or a place that no evidence fixes, the notes under a place or a time,
the processing statements of sources, the word georegistered, and one
sentence about a camera clock that three dossiers say in the same words.

One of the notes also stands in the entry of this event in the shared
configuration file. This is the first edge that names such an entry as a seed
file, so the Joplin and Blackwell projections did not move with it.
"""
import copy
import html
import json
import re
import unittest
from collections import Counter

from adapter_wording_support import ADAPTER_WORDING, put_back, record_at_step
from atlas.archive import CONFIGURATION, configuration_part, digest, dossiers
from recast_continuation_support import (BASIS, HELD_KEYS, PROSE_KEYS, RECAST_PROMOTIONS, ROOT, _bound, _recast_edge,
                                         canonical, entry_text, explain_recast, recast_chain, seed_files_chain,
                                         seed_files_follow, seed_text, text_digest)
from test_dossier_registered_recast_edge import star, strings

EVENT = 'el-reno-2013'
PART = configuration_part(EVENT)
POSITION = 8
WORD = re.compile('regist', re.I)
# The status values, the held notes and the processing statements that keep the word.
STATUS_VALUES, HELD_NOTES, STATEMENTS = 44, 23, 5
# The two reader notes that keep it: a term of the field, and a sentence other dossiers hold in the same words.
KEPT_NOTES = {('media', 'nwrt-151', 'account'): 'georegistered',
              ('media', 'nws-el-reno-roof-loss-04', 'review'): 'registration'}
CLOCK_SENTENCE = 'No human review, camera clock verification or spatial registration is claimed.'
# Two of the old phrases that other dossiers also hold.
HELD_BY_OTHERS = ('No interval of historically registered visual appearance is published.',
                  'physical width and complete circulation are unregistered.')
# The projection of this event as the eighth edge left it.
LEFT_BY_THE_ENTRY_EDGE = 'b82d1a0256b3daf92cf5c6bb5c498cca5c43e850c1fe3d3b46d3bd5bb7d1879c'
# How many strings of each place the edge changes.
CHANGED = {('sources', '*', 'locator'): 1, ('observations', '*', 'limits'): 3, ('observations', '*', 'review'): 4,
           ('media', '*', 'limits'): 8, ('media', '*', 'review'): 2, ('media', '*', 'review', 'unreviewed'): 2,
           ('reconstruction', 'limits'): 1}


def named(doc, path):
    """path with the position of a row replaced by its identity."""
    return tuple(doc[path[0]][part]['id'] if index == 1 and isinstance(part, int) else part
                 for index, part in enumerate(path))


class RegisteredWordsEdgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.specs = RECAST_PROMOTIONS[EVENT]
        cls.spec = cls.specs[POSITION]

    def setUp(self):
        # Counted from the end of the chain, so the position holds whatever newer edges come later.
        chain = recast_chain(self, self.docs[EVENT])
        self.current, self.entry = chain[-2 - POSITION]
        if self.entry is None:
            index = json.loads((ROOT / 'web/archive/index.json').read_bytes())
            self.entry = next(item for item in index['events'] if item['id'] == EVENT)
        self.previous, self.retained = chain[-1 - POSITION]

    def test_this_edge_extends_the_entry_edge(self):
        eighth = self.specs[POSITION - 1]
        self.assertEqual(canonical(self.current), self.spec['current'])
        self.assertEqual((canonical(self.previous), canonical(self.retained)),
                         (self.spec['previous'], self.spec['previous_index_sha256']))
        self.assertEqual(canonical(self.entry), self.spec['current_index_sha256'])
        for name in ('', '_file', '_wire', '_index_sha256'):
            with self.subTest(pin='previous' + name):
                self.assertEqual(self.spec['previous' + name], eighth['current' + name])
        self.assertEqual((self.spec['previous_history_file'], self.spec['previous_history_wire']),
                         (eighth['history_file'], eighth['history_wire']))
        basis = self.current['provenance']['publication_review']['basis']
        self.assertTrue(basis.startswith(BASIS))
        self.assertNotIn(';', basis)

    def test_the_old_words_are_gone_and_the_new_ones_are_counted(self):
        texts = [text for _, text in strings(self.current)]
        before = [text for _, text in strings(self.previous)]
        for old, new, count in self.spec['recasts']:
            with self.subTest(phrase=old):
                self.assertTrue(WORD.search(old))
                self.assertFalse(any(old in text for text in texts))
                self.assertEqual(sum(text.count(new) for text in texts), count)
                self.assertEqual(sum(text.count(old) for text in before), count)
                self.assertIsNone(re.search('[;–—]', new))
                self.assertEqual(bool(WORD.search(new)), new == CLOCK_SENTENCE)

    def test_the_version_keeps_the_word_only_where_it_is_listed(self):
        found = {'status': 0, 'held': 0, 'statement': 0}
        notes = {}
        for path, text in strings(self.current):
            words = [word for word in re.findall(r'[\w-]+', text) if WORD.search(word)]
            if path[0] == 'provenance' or not words:
                continue
            if 'status' in path or path == ('reconstruction', 'appearance'):
                self.assertEqual(text, 'unregistered')
                found['status'] += 1
            elif path[-1] == 'agent_processing':
                found['statement'] += 1
            elif HELD_KEYS & set(path):
                found['held'] += 1
            else:
                notes[named(self.current, path)] = words
        self.assertEqual(found, {'status': STATUS_VALUES, 'held': HELD_NOTES, 'statement': STATEMENTS})
        self.assertEqual(notes, {place: [word] for place, word in KEPT_NOTES.items()})
        # The status values, the held notes and the statements are the ones the version before held.
        for (path, text), (older_path, older) in zip(strings(self.current), strings(self.previous)):
            if path[0] != 'provenance' and (path[-1] == 'agent_processing' or HELD_KEYS & set(path)
                                            or path == ('reconstruction', 'appearance')):
                self.assertEqual((path, text), (older_path, older))

    def test_the_camera_clock_sentence_reads_one_way(self):
        # The Joplin and Blackwell versions are the ones that stood when this one was made.
        beside = {event: RECAST_PROMOTIONS[event][position]
                  for event, position in (('joplin-2011', 1), ('blackwell-1955', 2))}
        docs = {event: _bound(self, ROOT, spec['current_file'], spec['current_wire'], spec['current'])
                for event, spec in beside.items()}
        for event, count in ((EVENT, 1), ('joplin-2011', 1), ('blackwell-1955', 2)):
            with self.subTest(event=event):
                texts = [text for _, text in strings(docs.get(event, self.current))]
                self.assertEqual(sum(text.count(CLOCK_SENTENCE) for text in texts), count)
                self.assertFalse(any('verification of the camera clock' in text for text in texts))

    def test_the_edge_reaches_exactly_the_places_it_names(self):
        paths, _ = explain_recast(self, self.spec, self.previous, copy.deepcopy(self.current))
        self.assertEqual(len(paths), self.spec['strings'])
        self.assertEqual(Counter(star(path) for path in paths), CHANGED)
        self.assertEqual({place for place in CHANGED if place[-1] not in PROSE_KEYS}, set(self.spec['prose_paths']))
        self.assertNotIn('held_notes', self.spec)
        for label, change, message in (
                ('no extra prose place', {'prose_paths': ()}, 'may only change reader prose'),
                ('the entry left out', {'seed_files': ()}, 'changes only the phrases it names'),
                ('the entry with another digest', {'seed_files': ((PART, self.spec['seed_files'][0][1], '0' * 64),)},
                 'names the seed that changed with it')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                explain_recast(self, {**self.spec, **change}, self.previous, copy.deepcopy(self.current))

    def test_the_entry_moved_with_the_dossier_and_alone(self):
        (part, old, new), = self.spec['seed_files']
        self.assertEqual(part, PART)
        before, after = self.previous['provenance']['inputs'], self.current['provenance']['inputs']
        self.assertEqual({file: (before.get(file), after[file]) for file in after if after[file] != before.get(file)},
                         {PART: (old, new)})
        self.assertEqual(list(before), list(after))
        # The retained copy of the whole file holds the note as it stood before this edge.
        entry = entry_text(seed_text(CONFIGURATION), EVENT)
        note = [index for index, row in enumerate(self.spec['recasts']) if row[0] in entry]
        self.assertEqual(len(note), 1)
        # The chain puts every later edge of the entry back first, so its count holds whatever comes later.
        self.assertEqual(seed_files_chain(self, self.specs)[POSITION], {PART: 1})
        without = self.spec['recasts'][:note[0]] + self.spec['recasts'][note[0] + 1:]
        with self.assertRaisesRegex(AssertionError, 'A named seed file holds a phrase of its edge'):
            seed_files_chain(self, self.specs[:POSITION] + ({**self.spec, 'recasts': without},)
                             + self.specs[POSITION + 1:])
        if any(spec.get('seed_files') for spec in self.specs[POSITION + 1:]):
            return
        self.assertEqual(seed_files_follow(self, self.spec), {PART: 1})
        for file, pinned in after.items():
            with self.subTest(input=file):
                self.assertEqual(text_digest(seed_text(file)), pinned)
        # With the note and the digest of the entry put back, the projection is the one the eighth edge left.
        adapter = next(doc for doc in dossiers(ROOT, include_curated=False) if doc['id'] == EVENT)
        record = json.loads((ROOT / f'research/archive-curated/{EVENT}.json').read_bytes())
        self.assertEqual(record['adapter_sha256'], digest(adapter))
        old_note, new_note, _ = self.spec['recasts'][note[0]]
        undone = ((old_note, new_note), (old, new))
        self.assertEqual(digest(put_back(adapter, undone)), LEFT_BY_THE_ENTRY_EDGE)
        # The tests of the adapter step put the same two back, so they still hold El Reno to that step.
        self.assertEqual(ADAPTER_WORDING['reworded'][EVENT], (digest(adapter), undone))
        self.assertEqual(ADAPTER_WORDING['relisted'][EVENT], LEFT_BY_THE_ENTRY_EDGE)
        self.assertTrue(record_at_step(self, EVENT))

    def test_the_pages_hold_none_of_the_old_words(self):
        # A page that lists every event is held to the phrases no other dossier still has.
        others = [text for event, doc in self.docs.items() if event != EVENT for _, text in strings(doc)]
        shared = [old for old, _, _ in self.spec['recasts'] if any(old in text for text in others)]
        self.assertLessEqual(set(shared), set(HELD_BY_OTHERS))
        for page in ('web/index.html', 'web/data.json', 'web/events/el-reno-2013.json', 'web/coverage.html',
                     'web/archive/index.json', CONFIGURATION, f'research/archive-curated/{EVENT}.json'):
            text = html.unescape((ROOT / page).read_text(encoding='utf-8'))
            for old, _, _ in self.spec['recasts']:
                if not (page == 'web/coverage.html' and old in shared):
                    with self.subTest(page=page, phrase=old):
                        self.assertNotIn(old, text)

    def test_the_named_phrases_must_explain_the_successor_exactly(self):
        recasts = self.spec['recasts']

        def with_pair(index, new=None, count=None):
            old, wording, times = recasts[index]
            changed = (old, wording if new is None else new, times if count is None else count)
            return {'recasts': recasts[:index] + (changed,) + recasts[index + 1:]}
        capture = next(index for index, row in enumerate(recasts) if row[0].startswith('Exact camera coordinates'))
        for label, change, message in (
                ('a phrase left out', {'recasts': recasts[1:]}, 'changes only the phrases it names'),
                ('one string more', {'strings': self.spec['strings'] + 1}, 'exactly its reviewed strings'),
                ('a phrase counted once more', with_pair(capture, count=2), 'exactly as often as the edge counts'),
                ('a recast that says the opposite', with_pair(capture, new=recasts[capture][1].replace(' not', '')),
                 'changes only the phrases it names|with the named phrases replaced'),
                ('a recast that adds a number', with_pair(capture, new=recasts[capture][1] + ' 2013.'),
                 'keeps every number'),
                ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                _recast_edge(self, self.current, {**self.spec, **change}, ROOT, self.entry)


if __name__ == '__main__':
    unittest.main()
