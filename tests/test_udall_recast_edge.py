"""The Udall dossier version that recasts its hyphenated words and semicolons.

The Udall dossier held hyphenated compounds and semicolons in the museum's own
words: in its summary, one rejected record alternative, one creator basis, the
notes of its sources, its observations and the regional forecast document. That
document is the second 1955 bulletin of the Blackwell dossier, and both dossiers
hold its source and media rows word for word. So the Udall version comes with a
small Blackwell version that rewrites the same sentences in those rows and in
the two places where the first bulletin repeats them. These tests hold each
version to one exact recast edge and check that the shared rows stay equal.

The record association bases stay as they are in these two versions, because
the catalogue export copies them into its detail files. A later edge of each
rewords them, and tests/test_association_bases.py holds it. Notes under a time, a place or a
transformation record stay in these two versions, and the alt text of the
forecast document is one of those. A later edge of each dossier names some of
them, and tests/test_blackwell_second_recast_edge.py holds those edges. The
sentences that say who inspected an image keep their exact words.
"""
import copy
import hashlib
import json
import re
import unittest

from atlas.archive import dossiers
from recast_continuation_support import (BASIS, PROSE_KEYS, RECAST_PROMOTIONS, ROOT, _recast_edge, canonical,
                                         explain_recast, recast_boundary, recast_chain, recast_history_changes)
from spacing_continuation_support import SPACING_PROMOTIONS

UDALL, BLACKWELL = 'udall-1955', 'blackwell-1955'
SHARED = 'nws-blackwell-warning2'
FIRST_BULLETIN = 'nws-blackwell-warning1'
COMPOUND = re.compile(r'\b[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+\b')
# Identifiers and file names a new phrase may hold.
KEPT = {'eastward-aftermath-scene'}
# The sentences that say who inspected an image, each at the start of its note. An edge may recast the
# sentences beside them only.
INSPECTED = {
    (UDALL, 'sources', 'nws-wichita-udall-east', 'access'):
        'Complete 506 by 348 pixel JPEG inspected at original served resolution on October 21, 2026, with a '
        'separate independent agent inspection of the same full object.',
    (BLACKWELL, 'media', FIRST_BULLETIN, 'review'):
        'Agent visual inspection of the complete available original JPEG and its archive context on October 4, '
        '2026 UTC.',
    (UDALL, 'observations', 'eastward-aftermath-scene', 'review'):
        'Complete NWS-served JPEG inspected by an agent at its original 506 by 348 pixels on October 21, 2026. '
        'A separate agent independently inspected the same full object and caption association.',
    (UDALL, 'media', SHARED, 'review'):
        'Agent visual inspection of the complete available original JPEG and its archive context on October 4, '
        '2026 UTC.',
    (BLACKWELL, 'media', SHARED, 'review'):
        'Agent visual inspection of the complete available original JPEG and its archive context on October 4, '
        '2026 UTC.',
}


def strings(value, path=()):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from strings(item, path + (key,))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from strings(item, path + (index,))
    elif isinstance(value, str):
        yield path, value


def at(doc, path):
    for part in path:
        doc = doc[part]
    return doc


def row(doc, kind, identity):
    return next(item for item in doc[kind] if item['id'] == identity)


class UdallRecastEdgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.index = json.loads((ROOT / 'web/archive/index.json').read_bytes())

    def setUp(self):
        # Counted from the end of each chain, this edge's version comes second last whatever newer recast edges
        # come later.
        self.edges = {}
        for event in (UDALL, BLACKWELL):
            chain = recast_chain(self, self.docs[event])
            current, entry = chain[-2]
            if entry is None:
                entry = next(item for item in self.index['events'] if item['id'] == event)
            previous, retained = chain[-1]
            self.edges[event] = (RECAST_PROMOTIONS[event][0], previous, retained, current, entry)

    def place(self, event, kind, identity, *keys):
        current = self.edges[event][3]
        return (kind, [item['id'] for item in current[kind]].index(identity)) + keys

    def test_each_edge_extends_the_last_spaced_version(self):
        for event, (spec, previous, retained, current, entry) in self.edges.items():
            with self.subTest(event=event):
                self.assertEqual(canonical(current), spec['current'])
                self.assertEqual((canonical(previous), canonical(retained)),
                                 (spec['previous'], spec['previous_index_sha256']))
                self.assertEqual(canonical(entry), spec['current_index_sha256'])
                spaced = SPACING_PROMOTIONS[event][-1]
                self.assertEqual((spec['previous'], spec['previous_index_sha256'], spec['previous_history_file']),
                                 (spaced['current'], spaced['current_index_sha256'], spaced['history_file']))
                self.assertTrue(current['provenance']['publication_review']['basis'].startswith(BASIS))
                self.assertFalse(spec.get('first_review'))
                self.assertEqual(recast_boundary(self, self.docs[event])[0], previous)

    def test_the_old_words_are_gone_and_the_new_ones_are_counted(self):
        pages = {page: (ROOT / page).read_text(encoding='utf-8')
                 for page in ('web/udall.html', 'web/blackwell.html', 'web/coverage.html', 'web/archive/index.json',
                              'research/archive-curated/udall-1955.json',
                              'research/archive-curated/blackwell-1955.json')}
        for event, (spec, previous, retained, current, entry) in self.edges.items():
            texts = [text for _, text in strings(current)]
            for old, new, count in spec['recasts']:
                with self.subTest(event=event, phrase=old):
                    self.assertFalse(any(old in text for text in texts))
                    self.assertEqual(sum(text.count(new) for text in texts), count)
                    self.assertNotIn(';', new)
                    self.assertIsNone(re.search('[–—]', new))
                    self.assertEqual([word for word in COMPOUND.findall(new) if word not in KEPT], [])
        # No page or reviewed record may still hold an old Udall phrase. Nine of them are shared with Blackwell,
        # whose record changed with this one. The authored Udall dossier and the retained snapshots keep the
        # old wording, since reviews name their digest.
        for old, _, _ in self.edges[UDALL][0]['recasts']:
            for page, text in pages.items():
                with self.subTest(page=page, phrase=old):
                    self.assertNotIn(old, text)

    def test_both_dossiers_still_hold_the_forecast_document_word_for_word(self):
        udall, blackwell = self.docs[UDALL], self.docs[BLACKWELL]
        for kind in ('sources', 'media'):
            with self.subTest(kind=kind):
                self.assertEqual(row(udall, kind, SHARED), row(blackwell, kind, SHARED))
        # The alt text sits in the transformation record, which this edge does not reach, so its version
        # keeps the alt text of the version before. A later edge names that note, and the pages repeat
        # the alt text of the newest dossier.
        self.assertEqual(row(self.edges[UDALL][3], 'media', SHARED)['transformation']['alt'],
                         row(self.edges[UDALL][1], 'media', SHARED)['transformation']['alt'])
        alt = row(udall, 'media', SHARED)['transformation']['alt']
        for page in ('web/udall.html', 'web/blackwell.html'):
            with self.subTest(page=page):
                self.assertIn('alt="' + alt + '"', (ROOT / page).read_text(encoding='utf-8'))
        # Every phrase of the Blackwell edge is one the Udall edge names with the same new wording.
        named = {old: new for old, new, _ in self.edges[UDALL][0]['recasts']}
        for old, new, _ in self.edges[BLACKWELL][0]['recasts']:
            with self.subTest(phrase=old):
                self.assertEqual(named.get(old), new)

    def test_the_blackwell_version_changes_the_two_bulletins_only(self):
        spec, previous, _, current, _ = self.edges[BLACKWELL]
        paths, _ = explain_recast(self, spec, previous, copy.deepcopy(current))
        self.assertEqual(len(paths), spec['strings'])
        found = sorted((path[0], previous[path[0]][path[1]]['id'], path[2]) for path in paths)
        self.assertEqual(found, sorted([
            ('sources', FIRST_BULLETIN, 'rights'), ('media', FIRST_BULLETIN, 'review'),
            ('sources', SHARED, 'title'), ('sources', SHARED, 'locator'), ('sources', SHARED, 'revision'),
            ('sources', SHARED, 'rights'), ('media', SHARED, 'title'), ('media', SHARED, 'locator'),
            ('media', SHARED, 'account'), ('media', SHARED, 'limits'), ('media', SHARED, 'review')]))
        for key in ('title', 'coverage', 'summary', 'records', 'routes', 'creators', 'observations', 'reconstruction'):
            with self.subTest(field=key):
                self.assertEqual(current[key], previous[key])

    def test_each_edge_uses_exactly_its_extra_prose_places(self):
        for event, (spec, previous, _, current, _) in self.edges.items():
            with self.subTest(event=event):
                paths, _ = explain_recast(self, spec, previous, copy.deepcopy(current))
                self.assertEqual(len(paths), spec['strings'])
                reached = {tuple('*' if isinstance(part, int) else part for part in path) for path in paths}
                self.assertEqual({path for path in reached if path[-1] not in PROSE_KEYS}, set(spec['prose_paths']))
                changes = recast_history_changes(previous, paths)
                self.assertEqual(sum(item['kind'] == 'dossier' for item in changes), int(('summary',) in reached))
                with self.assertRaisesRegex(AssertionError, 'may only change reader prose'):
                    explain_recast(self, {**spec, 'prose_paths': ()}, previous, copy.deepcopy(current))
        # Only Udall rewrites its summary and one rejected alternative of a record association.
        self.assertIn(('summary',), self.edges[UDALL][0]['prose_paths'])
        self.assertIn(('records', '*', 'alternatives', '*'), self.edges[UDALL][0]['prose_paths'])
        self.assertNotIn(('summary',), self.edges[BLACKWELL][0]['prose_paths'])

    def test_statements_held_notes_and_association_bases_keep_their_form(self):
        for event, (spec, previous, _, current, _) in self.edges.items():
            for kind in ('sources', 'observations', 'media'):
                for item, before in zip(current[kind], previous[kind]):
                    with self.subTest(event=event, row=item['id']):
                        for key in ('id', 'source_id', 'url', 'status', 'time', 'place', 'kind', 'roles', 'parent',
                                    'transformation', 'agent_processing'):
                            self.assertEqual(item.get(key), before.get(key))
            # The edge leaves every association basis as it is. The catalogue details repeat the bases of the
            # newest version.
            self.assertEqual([record['basis'] for record in current['records']],
                             [record['basis'] for record in previous['records']])
            for record in self.docs[event]['records']:
                with self.subTest(event=event, record=record['id']):
                    shard = self.index['record_shards'][hashlib.sha256(record['id'].encode()).hexdigest()[:2]]
                    detail = json.loads((ROOT / 'web/catalogue' / shard).read_bytes())[record['id']]
                    self.assertEqual(detail['curation']['basis'], record['basis'])
        for (event, kind, identity, field), statement in INSPECTED.items():
            with self.subTest(event=event, statement=identity, field=field):
                for doc in (self.docs[event], self.edges[event][3], self.edges[event][1]):
                    self.assertTrue(row(doc, kind, identity)[field].startswith(statement))

    def test_the_explanation_refuses_every_change_it_does_not_name(self):
        spec, previous, _, current, _ = self.edges[UDALL]

        def edit(path, old, new):
            def change(doc):
                text = at(doc, path[:-1])[path[-1]]
                self.assertIn(old, text)
                at(doc, path[:-1])[path[-1]] = text.replace(old, new)
            return change
        locator = self.place(UDALL, 'sources', 'ncei-1955-records', 'locator')
        review = self.place(UDALL, 'observations', 'eastward-aftermath-scene', 'review')
        alt = self.place(UDALL, 'media', SHARED, 'transformation', 'alt')
        basis = self.place(UDALL, 'records', 'ncei:10027630', 'basis')
        statement = self.place(UDALL, 'sources', 'ncei-1955-records', 'agent_processing')
        named, only = 'with the named phrases replaced', 'changes only the phrases it names'
        changes = {
            'an old semicolon put back': (edit(locator, '10027632, with CSV', '10027632; CSV'), named),
            'another record number': (edit(locator, '10096418,', '10096419,'), named),
            'a reworded inspection statement': (edit(review, 'inspected by an agent', 'inspected'), named),
            'a recast alt text': (edit(alt, 'severe-weather', 'severe weather'), only),
            'a recast association basis': (edit(basis, 'town-only', 'town'), only),
            'a reworded processing statement': (lambda doc: at(doc, statement[:-1]).__setitem__(
                statement[-1], 'Reviewed again.'), only),
            'a reworded summary': (lambda doc: doc.__setitem__('summary', doc['summary'] + ' Reviewed again.'), named),
            'another basis': (lambda doc: doc['provenance']['publication_review'].__setitem__('basis', 'Recast.'),
                              'names the wording recast'),
            'another candidate': (lambda doc: doc['provenance']['publication_review'].__setitem__(
                'candidate_sha256', '0' * 64), 'exact reviewed candidate'),
        }
        for label, (change, message) in changes.items():
            with self.subTest(change=label):
                successor = copy.deepcopy(current)
                change(successor)
                with self.assertRaisesRegex(AssertionError, message):
                    explain_recast(self, spec, previous, successor)
        # A transformation record stays held even when an edge names its phrase.
        before, after = 'Typewritten severe-weather forecast', 'Typewritten severe weather forecast'
        successor = copy.deepcopy(current)
        edit(alt, before, after)(successor)
        with self.assertRaisesRegex(AssertionError, 'cannot change a time, a place, a status or a role'):
            explain_recast(self, {**spec, 'recasts': spec['recasts'] + ((before, after, 1),)}, previous, successor)

    def test_the_named_phrases_must_explain_each_successor_exactly(self):
        for event, (spec, _, _, current, entry) in self.edges.items():
            recasts = spec['recasts']

            def with_pair(index, new=None, count=None):
                old, wording, times = recasts[index]
                changed = (old, wording if new is None else new, times if count is None else count)
                return {'recasts': recasts[:index] + (changed,) + recasts[index + 1:]}
            sized = next(index for index, (old, _, _) in enumerate(recasts) if '608 by 436' in old)
            for label, change, message in (
                    ('a phrase left out', {'recasts': recasts[:1] + recasts[2:]}, 'changes only the phrases it names'),
                    ('one string more', {'strings': spec['strings'] + 1}, 'exactly its reviewed strings'),
                    ('a phrase counted once less', with_pair(sized, count=1), 'exactly as often as the edge counts'),
                    ('a recast that changes a size', with_pair(sized, new=recasts[sized][1].replace('436', '437')),
                     'keeps every number'),
                    ('a recast that drops a name of the event', with_pair(sized, new=recasts[sized][1].replace(
                        'NWS Wichita archive', 'The archive')), 'keeps every name'),
                    ('a recast that changes nothing', with_pair(0, new=recasts[0][0]), 'must change its phrase'),
                    ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
                with self.subTest(event=event, change=label), self.assertRaisesRegex(AssertionError, message):
                    _recast_edge(self, current, {**spec, **change}, ROOT, entry)

    def test_a_mutated_current_dossier_is_refused_by_its_pinned_bytes(self):
        changes = {
            'a changed rights line': lambda doc: doc['sources'][0].__setitem__('rights', 'Unreviewed replacement'),
            'a different basis': lambda doc: doc['provenance']['publication_review'].__setitem__('basis', 'Recast.'),
        }
        for event in (UDALL, BLACKWELL):
            for label, change in changes.items():
                with self.subTest(event=event, change=label):
                    current = copy.deepcopy(self.docs[event])
                    change(current)
                    with self.assertRaisesRegex(AssertionError, 'Only the exact reviewed continuation'):
                        recast_boundary(self, current)


if __name__ == '__main__':
    unittest.main()
