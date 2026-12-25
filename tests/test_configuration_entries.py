"""Each seeded dossier lists its own entry of the configuration file the archive builds it from.

The archive builds its own view of El Reno, Joplin and Blackwell, called the
projection of each event, from research/archive-dossiers.json, and that file
holds one entry for each of the three. Every projection used to list the
digest of the whole file. One reworded note in the entry of one event then
moved all three projections, and the reviewed dossier of an event the change
did not touch no longer matched its inputs.

A projection now lists the entry of its own event, under the name of the file,
a number sign and the event, with the digest of that entry. These tests change
one entry at a time and show that no other projection moves. They hold the
three reviewed versions that took the step to recast edges that name no
phrase, and they hold the retained copy of the whole file to the digest the
dossiers listed before it.
"""
import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from adapter_wording_support import ADAPTER_WORDING, listing_the_whole_file, record_at_step, review_time
from atlas.archive import CONFIGURATION, configuration_part, digest, dossiers
from recast_continuation_support import (BASIS, RECAST_PROMOTIONS, ROOT, WHOLE_CONFIGURATION, _recast_edge, entry_text,
                                         explain_recast, recast_chain, seed_files_chain, seed_path, seed_text,
                                         seed_values_put_back, text_digest)

SEEDED = ('el-reno-2013', 'joplin-2011', 'blackwell-1955')
# The digest of each projection while it listed the whole file, as the curated record named it.
LISTED_WHOLE = {
    'el-reno-2013': ('5bb90b51750846418bf61d6cb0facfe4bfd581f2a0b1f32c108467130586652f',
                     'b82d1a0256b3daf92cf5c6bb5c498cca5c43e850c1fe3d3b46d3bd5bb7d1879c'),
    'joplin-2011': ('683f114119cfb665b20e58d96cdeeb048cab62738dab9222942a02212a7223b7',
                    'eaff90b52c90d0e472fd5f50350045287fd5d2e79451d275743569c59ebe4cf0'),
    'blackwell-1955': ('8dbba0c9834bb4c2f0def395e680a93c1b8dabacf30eed1e99e8a2f9686e0b5f',
                       'f09a3314d9f9773bba222193e43806825aee5632864668e281d85a57becb6f8a'),
}
# A note of the Joplin entry that the dossier holds in other words since its first recast.
NOTE = ('Retained selected report sections; not a new complete report review.',
        'Retained selected report sections, not a new complete report review.')


def record(event, root=ROOT):
    return json.loads((root / 'research/archive-curated' / (event + '.json')).read_bytes())


def step(event):
    """The position and the edge of the version in which a dossier began to list its own entry."""
    (position, spec), = [(position, spec) for position, spec in enumerate(RECAST_PROMOTIONS[event])
                         if spec.get('input_parts')]
    return position, spec


class ConfigurationEntryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reviewed = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.built = {doc['id']: doc for doc in dossiers(ROOT, include_curated=False)}
        cls.entries = json.loads((ROOT / CONFIGURATION).read_bytes())

    def copy_inputs(self, folder):
        """A copy of every file the archive reads for the three events, with their curated records."""
        files = {seed_path(name) for event in SEEDED for name in self.built[event]['provenance']['inputs']}
        files |= {WHOLE_CONFIGURATION} | {f'research/archive-curated/{event}.json' for event in SEEDED}
        files |= {file for event in SEEDED for spec in RECAST_PROMOTIONS[event]
                  for file in (seed_path(name) for name, _, _ in spec.get('seed_files', ()))}
        for file in files:
            target = Path(folder) / file
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / file, target)
        return Path(folder)

    def versions(self, event):
        """The dossier and index entry before and after the version that took the step."""
        position, spec = step(event)
        chain, count = recast_chain(self, self.reviewed[event]), len(RECAST_PROMOTIONS[event])
        current, entry = chain[count - 1 - position]
        if entry is None:
            index = json.loads((ROOT / 'web/archive/index.json').read_bytes())
            entry = next(item for item in index['events'] if item['id'] == event)
        return spec, chain[count - position][0], current, entry

    def test_each_dossier_lists_its_own_entry_and_every_input_as_it_stands(self):
        self.assertEqual(tuple(entry['id'] for entry in self.entries), SEEDED)
        for entry in self.entries:
            event = entry['id']
            for label, doc in (('projection', self.built[event]), ('reviewed', self.reviewed[event])):
                inputs = doc['provenance']['inputs']
                with self.subTest(event=event, version=label):
                    self.assertEqual([name for name in inputs if name.startswith(CONFIGURATION)],
                                     [configuration_part(event)])
                    self.assertEqual(inputs[configuration_part(event)], digest(entry))
                    self.assertIn('research/record-aliases.json', inputs)
            for name, pinned in self.built[event]['provenance']['inputs'].items():
                with self.subTest(event=event, input=name):
                    self.assertEqual(text_digest(seed_text(name)), pinned)
                    self.assertEqual(self.reviewed[event]['provenance']['inputs'][name], pinned)
            self.assertEqual(record(event)['adapter_sha256'], digest(self.built[event]))
        # No other dossier is built from the file, so none lists it.
        for event, doc in self.reviewed.items():
            if event not in SEEDED:
                with self.subTest(event=event):
                    self.assertFalse(any(name.startswith(CONFIGURATION)
                                         for name in doc['provenance'].get('inputs', {})))

    def test_a_change_to_one_entry_moves_that_projection_alone(self):
        def summary(entry):
            entry['summary'] += ' One more sentence.'

        def source_note(entry):
            entry['sources'][0]['access'] += ' One more note.'

        def route(entry):
            entry['routes'][0]['label'] += ' again'
        base = {event: digest(self.built[event]) for event in SEEDED}
        for position, event in enumerate(SEEDED):
            for change in (summary, source_note, route):
                with self.subTest(event=event, change=change.__name__), tempfile.TemporaryDirectory() as folder:
                    root = self.copy_inputs(folder)
                    entries = copy.deepcopy(self.entries)
                    change(entries[position])
                    (root / CONFIGURATION).write_text(json.dumps(entries), encoding='utf-8')
                    built = {doc['id']: doc for doc in dossiers(root, include_curated=False)}
                    self.assertEqual([name for name in SEEDED if digest(built[name]) != base[name]], [event])
                    # The changed event needs a review. With its record set aside, the reviewed dossiers of the
                    # other two load as they are.
                    with self.assertRaisesRegex(ValueError, 'Retained source projection changed'):
                        dossiers(root)
                    (root / f'research/archive-curated/{event}.json').unlink()
                    loaded = {doc['id']: doc for doc in dossiers(root)}
                    for other in SEEDED:
                        self.assertEqual(loaded[other] == self.reviewed[other], other != event)

    def test_the_layout_of_the_file_moves_no_projection(self):
        with tempfile.TemporaryDirectory() as folder:
            root = self.copy_inputs(folder)
            backwards = [dict(reversed(entry.items())) for entry in reversed(self.entries)]
            (root / CONFIGURATION).write_text(json.dumps(backwards, indent=4), encoding='utf-8')
            self.assertNotEqual((root / CONFIGURATION).read_bytes(), (ROOT / CONFIGURATION).read_bytes())
            built = {doc['id']: digest(doc) for doc in dossiers(root, include_curated=False)}
            self.assertEqual(built, {event: digest(self.built[event]) for event in SEEDED})

    def test_the_retained_copy_is_the_file_the_dossiers_listed(self):
        retained = (ROOT / WHOLE_CONFIGURATION).read_bytes().decode('utf-8')
        self.assertEqual(text_digest(retained), ADAPTER_WORDING['config'][2])
        for event in SEEDED:
            spec, previous, current, _ = self.versions(event)
            (whole, whole_digest, part, part_digest), = spec['input_parts']
            with self.subTest(event=event):
                self.assertEqual((whole, part), (CONFIGURATION, configuration_part(event)))
                self.assertEqual(previous['provenance']['inputs'][whole], text_digest(retained))
                self.assertEqual(whole_digest, text_digest(retained))
                self.assertEqual(current['provenance']['inputs'][part], text_digest(entry_text(retained, event)))
                self.assertEqual(part_digest, text_digest(entry_text(retained, event)))

    def test_each_version_lists_the_entry_and_changes_no_sentence(self):
        for event in SEEDED:
            spec, previous, current, _ = self.versions(event)
            (whole, whole_digest, part, part_digest), = spec['input_parts']
            with self.subTest(event=event):
                self.assertEqual((spec['strings'], spec['recasts']), (0, ()))
                for key in ('seed_files', 'held_notes', 'prose_paths', 'names'):
                    self.assertNotIn(key, spec)
                before, after = previous['provenance']['inputs'], current['provenance']['inputs']
                self.assertEqual([(part, part_digest) if name == whole else (name, value)
                                  for name, value in before.items()], list(after.items()))
                # With the whole file listed again and the older review put back, this version is its predecessor.
                view = copy.deepcopy(current)
                view['provenance']['inputs'] = dict(before)
                view['provenance']['publication_review'] = previous['provenance']['publication_review']
                self.assertEqual(view, previous)
                paths, review = explain_recast(self, spec, previous, copy.deepcopy(current))
                self.assertEqual(paths, [])
                self.assertTrue(review['basis'].startswith(
                    BASIS + 'No sentence of this dossier changed in this version.'))
                self.assertIn(part, review['basis'])
                self.assertNotIn(';', review['basis'])
                history = json.loads((ROOT / 'web' / spec['history_file']).read_bytes())
                version = next(row for row in history['versions'] if row['dossier_sha256'] == spec['current'])
                self.assertEqual((version['changes'], version['review']), ([], review))

    def test_each_projection_moved_by_that_one_input(self):
        # Two of the projections had not moved since the adapter step, so the tests of that step took over the
        # digests this step gave them. The ninth El Reno edge has moved its projection once more since then.
        still = {event: pins for event, pins in LISTED_WHOLE.items() if event != 'joplin-2011'}
        self.assertEqual(ADAPTER_WORDING['relisted'], {event: after for event, (_, after) in still.items()})
        self.assertEqual({event: ADAPTER_WORDING['events'][event][1] for event in still},
                         {event: before for event, (before, _) in still.items()})
        for event in SEEDED:
            _, spec = step(event)
            before, after = LISTED_WHOLE[event]
            with self.subTest(event=event):
                if record(event)['adapter_sha256'] == after:
                    self.assertEqual(digest(self.built[event]), after)
                    self.assertEqual(digest(listing_the_whole_file(self.built[event])), before)
                    # The tests of the adapter step go on reading the events that had not left it.
                    self.assertEqual(record_at_step(self, event), event in still)
                else:
                    # A record that names a later projection was reviewed after this step.
                    history = json.loads((ROOT / 'web' / spec['history_file']).read_bytes())
                    version = next(row for row in history['versions'] if row['dossier_sha256'] == spec['current'])
                    self.assertGreater(review_time(record(event)['review']['reviewed_at']),
                                       review_time(version['review']['reviewed_at']))

    def test_the_edge_refuses_every_other_step(self):
        for event in SEEDED:
            spec, previous, current, entry = self.versions(event)
            (whole, whole_digest, part, part_digest), = spec['input_parts']
            other = configuration_part(next(name for name in SEEDED if name != event))
            for label, change, message in (
                    ('no entry named', {'input_parts': ()}, 'keeps every key'),
                    ('the entry of another event', {'input_parts': ((whole, whole_digest, other, part_digest),)},
                     'the entry of its own event'),
                    ('another digest of the file', {'input_parts': ((whole, '0' * 64, part, part_digest),)},
                     'The predecessor listed the whole file'),
                    ('another digest of the entry', {'input_parts': ((whole, whole_digest, part, '0' * 64),)},
                     'names the digest of its own entry'),
                    ('one string more', {'strings': 1}, 'exactly its reviewed strings'),
                    ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
                with self.subTest(event=event, change=label), self.assertRaisesRegex(AssertionError, message):
                    _recast_edge(self, current, {**spec, **change}, ROOT, entry)
            both = copy.deepcopy(current)
            both['provenance']['inputs'][whole] = whole_digest
            with self.subTest(event=event, change='both listed'), \
                    self.assertRaisesRegex(AssertionError, 'lists the whole file no more'):
                explain_recast(self, spec, previous, both)
            changed = copy.deepcopy(current)
            changed['summary'] += ' One more sentence.'
            with self.subTest(event=event, change='one more sentence'), \
                    self.assertRaisesRegex(AssertionError, 'changes only the phrases it names'):
                explain_recast(self, spec, previous, changed)

    def test_a_later_edge_may_name_an_entry_and_disturbs_no_other_event(self):
        event = 'joplin-2011'
        part, edges = configuration_part(event), RECAST_PROMOTIONS[event]
        with tempfile.TemporaryDirectory() as folder:
            root = self.copy_inputs(folder)
            shutil.copyfile(root / WHOLE_CONFIGURATION, root / CONFIGURATION)
            # The retained copy stands in for the live file here, so each chain ends with the edge that took its
            # entry. Edges that come later pin another digest of the entry and are not read.
            to_step = {name: RECAST_PROMOTIONS[name][:step(name)[0] + 1] for name in SEEDED}
            # A later edge may change a seed file again, as the Joplin edge that moved the version its chronology
            # names does. The chains here end before such an edge, so the copy takes back what each later edge
            # names for a file outside the configuration, newest first.
            for name in SEEDED:
                for spec in reversed(RECAST_PROMOTIONS[name][step(name)[0] + 1:]):
                    for file, *_ in spec.get('seed_files', ()):
                        if file.partition('#')[0] == CONFIGURATION:
                            continue
                        text = (root / seed_path(file)).read_bytes().decode('utf-8')
                        for old, new, _ in spec['recasts']:
                            text = text.replace(new, old)
                        text, _ = seed_values_put_back(self, spec, file, text)
                        (root / seed_path(file)).write_bytes(text.encode('utf-8'))
            held = {name: seed_files_chain(self, to_step[name], root) for name in SEEDED}
            raw = (root / CONFIGURATION).read_bytes().decode('utf-8')
            self.assertEqual(raw.count(NOTE[0]), 1)
            before = text_digest(seed_text(part, root))
            (root / CONFIGURATION).write_bytes(raw.replace(*NOTE).encode('utf-8'))
            after = text_digest(seed_text(part, root))
            self.assertNotEqual(before, after)
            # A made up later edge of Joplin that names the note and the entry holds.
            first = step(event)[0] + 1

            def later(**change):
                edge = {'recasts': (NOTE + (0,),), 'seed_files': ((part, before, after),), **change}
                return edges[:first] + (edge,)
            counts = seed_files_chain(self, later(), root)
            self.assertEqual(counts.pop(first), {part: 1})
            self.assertEqual(counts, {position: hits for position, hits in held[event].items() if position < first})
            # The chains of the other two events read what they read before.
            for name in SEEDED:
                if name != event:
                    with self.subTest(event=name):
                        self.assertEqual(seed_files_chain(self, to_step[name], root), held[name])
            # An edge with another phrase, another digest or another starting entry is refused.
            for label, change, message in (
                    ('another phrase', {'recasts': ((NOTE[1][:-1] + ' at all.', NOTE[1], 0),)},
                     'its predecessor with the named phrases replaced'),
                    ('another digest', {'seed_files': ((part, before, '0' * 64),)}, 'has the bytes its edge pins')):
                with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                    seed_files_chain(self, later(**change), root)
            # The edge that began to list the entry is held to the retained copy of the whole file.
            position, spec = step(event)
            (whole, whole_digest, _, part_digest), = spec['input_parts']
            for label, row, message in (
                    ('another entry', (whole, whole_digest, part, '0' * 64), 'stands in the retained file'),
                    ('another file', (whole, '0' * 64, part, part_digest), 'has the bytes its edge pins')):
                # The chain ends with this edge, as the chains above do.
                changed = edges[:position] + ({**spec, 'input_parts': (row,)},)
                with self.subTest(retained=label), self.assertRaisesRegex(AssertionError, message):
                    seed_files_chain(self, changed, root)
            twice = raw.replace(*NOTE).replace('"coverage": "', '"coverage": "A made up ')
            (root / CONFIGURATION).write_bytes(twice.encode('utf-8'))
            moved = text_digest(seed_text(part, root))
            older = json.loads(twice)
            older[SEEDED.index(event)] = json.loads(entry_text(twice, event).replace(NOTE[1], NOTE[0]))
            start = text_digest(entry_text(json.dumps(older), event))
            with self.assertRaisesRegex(AssertionError, 'begins from the entry an earlier one names'):
                seed_files_chain(self, later(seed_files=((part, start, moved),)), root)
        # Only the configuration file is listed by its entries.
        with self.assertRaisesRegex(AssertionError, 'Only the configuration file is listed by its entries'):
            seed_text('research/record-aliases.json#joplin-2011')


if __name__ == '__main__':
    unittest.main()
