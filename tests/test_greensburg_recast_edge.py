"""The first reviewed version of the Greensburg dossier, which recasts its hyphenated words and semicolons.

The Greensburg dossier is authored in its exhibit folder and was published as
written, with no review of its own. Two creator bases, the notes of eight
sources and the text of five observations held hyphenated compounds and
semicolons in the museum's own words, and the article page repeats the locator
and the revision note of every source. These tests hold the reviewed version
to one exact recast edge, which is also the first publication review of the
dossier, and check that the page and the dossier still say the same thing.

Names, the zone label of the source, the appendix name and every processing
statement keep their form. The two record association bases stay as they are
in this version, because the catalogue export copies them into its detail files.
A later edge rewords them, and tests/test_association_bases.py holds it. The
place notes stay in this version, because a phrase of an edge never reaches a
reported place. Two later edges change them, one by moving a note and one by
correcting five places, and tests of their own hold those.
"""
import copy
import hashlib
import html
import json
import re
import unittest

from atlas.archive import dossiers
from recast_continuation_support import (BASIS, PROSE_KEYS, RECAST_PROMOTIONS, REVIEW_SHAPE, ROOT, _recast_edge,
                                         canonical, explain_recast, keeps_its_values, recast_boundary, recast_chain,
                                         recast_history_changes)

EVENT = 'greensburg-2007'
AUTHORED = 'exhibits/greensburg-2007/dossier.json'
CURATED = 'research/archive-curated/greensburg-2007.json'
COMPOUND = re.compile(r'\b[A-Za-z0-9]+-[A-Za-z0-9]+\b')
NOTE = re.compile(r'<dt id="source-([a-z0-9-]+)">.*?</dt><dd><p>(.*?)</p></dd>', re.S)
# What the version changes, by row: the kind, the row and its fields.
CHANGED = (
    ('creators', 'noaa-ncei', ('basis',)),
    ('creators', 'city-greensburg', ('basis',)),
    ('sources', 'ncei-2007-retained', ('access', 'locator')),
    ('sources', 'nws-ddc-2008', ('revision',)),
    ('sources', 'nws-ddc-2017', ('revision',)),
    ('sources', 'nws-ddc-recovery-gallery', ('revision',)),
    ('sources', 'nws-ddc-2012', ('access',)),
    ('sources', 'epa-greensburg-response', ('revision',)),
    ('sources', 'city-greensburg-2007', ('revision',)),
    ('sources', 'nws-use-policy', ('rights',)),
    ('observations', 'two-county-records', ('locator',)),
    ('observations', 'comanche-beginning', ('limits',)),
    ('observations', 'ending-loop', ('account',)),
    ('observations', 'reported-dimensions', ('title',)),
    ('observations', 'epa-response', ('limits', 'title')),
)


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


class GreensburgRecastEdgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.specs = RECAST_PROMOTIONS[EVENT]
        cls.spec = cls.specs[0]

    def setUp(self):
        # Counted from the end of the chain, this edge's version comes second last whatever newer edges come later.
        chain = recast_chain(self, self.docs[EVENT])
        self.current, entry = chain[-2]
        if entry is None:
            index = json.loads((ROOT / 'web/archive/index.json').read_bytes())
            entry = next(item for item in index['events'] if item['id'] == EVENT)
        self.current_entry = entry
        self.previous, self.entry = chain[-1]

    def place(self, kind, identity, *keys):
        return (kind, [row['id'] for row in self.current[kind]].index(identity)) + keys

    def test_the_first_review_follows_the_authored_dossier(self):
        self.assertEqual(canonical(self.current), self.spec['current'])
        self.assertEqual((canonical(self.previous), canonical(self.entry)),
                         (self.spec['previous'], self.spec['previous_index_sha256']))
        self.assertEqual(canonical(self.current_entry), self.spec['current_index_sha256'])
        # The edge starts from the dossier as it is authored, which the reviewed record is pinned to.
        self.assertEqual(json.loads((ROOT / AUTHORED).read_bytes()), self.previous)
        self.assertEqual(json.loads((ROOT / CURATED).read_bytes())['adapter_sha256'], self.spec['previous'])
        self.assertNotIn('publication_review', self.previous['provenance'])
        review = self.current['provenance']['publication_review']
        self.assertEqual(set(review), REVIEW_SHAPE)
        self.assertEqual(review['reviewer_kind'], 'agent')
        self.assertEqual(review['previous_dossier_sha256'], self.spec['previous'])
        self.assertTrue(review['basis'].startswith(BASIS))
        # The review is all the provenance gained.
        kept = {key: value for key, value in self.current['provenance'].items() if key != 'publication_review'}
        self.assertEqual(kept, self.previous['provenance'])
        # The history it extends held the one unreviewed version.
        history = json.loads((ROOT / 'web' / self.spec['previous_history_file']).read_bytes())
        self.assertEqual([(row['dossier_sha256'], row['review'], row['predecessor_available'], row['changes'])
                          for row in history['versions']], [(self.spec['previous'], None, False, None)])
        # No other edge is a first review.
        first = [(event, index) for event, specs in RECAST_PROMOTIONS.items()
                 for index, spec in enumerate(specs) if spec.get('first_review')]
        self.assertEqual(first, [(EVENT, 0)])

    def test_the_old_words_are_gone_and_the_new_ones_are_counted(self):
        texts = [text for _, text in strings(self.current)]
        for old, new, count in self.spec['recasts']:
            with self.subTest(phrase=old):
                self.assertFalse(any(old in text for text in texts))
                self.assertEqual(sum(text.count(new) for text in texts), count)
                self.assertNotIn(';', new)
                self.assertIsNone(re.search('[–—]', new))
                self.assertEqual(COMPOUND.findall(new), [])
        # The pages a visitor reads and the reviewed record follow the version. The authored dossier and the
        # retained snapshot keep the old wording, since the reviewed record and its review name their digest.
        for page in ('web/greensburg.html', 'web/coverage.html', 'web/archive/index.json', CURATED):
            text = (ROOT / page).read_text(encoding='utf-8')
            for old, _, _ in self.spec['recasts']:
                with self.subTest(page=page, phrase=old):
                    self.assertNotIn(old, text)

    def test_the_article_page_repeats_the_source_notes_of_the_newest_version(self):
        page = (ROOT / 'web/greensburg.html').read_text(encoding='utf-8')
        notes = {identity: html.unescape(re.sub(r'<[^>]+>', '', note)) for identity, note in NOTE.findall(page)}
        sources = {row['id']: row for row in self.docs[EVENT]['sources']}
        self.assertEqual(set(notes), set(sources))
        for identity, row in sources.items():
            with self.subTest(source=identity):
                self.assertEqual(notes[identity], row['locator'] + ' ' + row['revision'])
        self.assertNotIn(';', ''.join(notes.values()))
        self.assertEqual(COMPOUND.findall(''.join(notes.values()).replace('Appendix A-7', '')), [])

    def test_the_version_changes_exactly_its_reviewed_rows(self):
        paths, _ = explain_recast(self, self.spec, self.previous, copy.deepcopy(self.current))
        self.assertEqual(len(paths), self.spec['strings'])
        found = sorted((path[0], self.previous[path[0]][path[1]]['id'], path[2]) for path in paths)
        self.assertEqual(found, sorted((kind, identity, field)
                                       for kind, identity, fields in CHANGED for field in fields))
        self.assertEqual(recast_history_changes(self.previous, paths),
                         [dict(kind=kind, id=identity, change='updated', fields=list(fields))
                          for order in ('sources', 'observations', 'creators')
                          for kind, identity, fields in sorted(CHANGED, key=lambda row: row[1]) if kind == order])
        # Besides the reader prose keys it reaches exactly the extra places it names.
        reached = {tuple('*' if isinstance(part, int) else part for part in path) for path in paths}
        self.assertEqual({path for path in reached if path[-1] not in PROSE_KEYS}, set(self.spec['prose_paths']))
        with self.assertRaisesRegex(AssertionError, 'may only change reader prose'):
            explain_recast(self, {**self.spec, 'prose_paths': ()}, self.previous, copy.deepcopy(self.current))

    def test_names_labels_statements_and_held_notes_keep_their_form(self):
        previous, current = self.previous, self.current
        for key in ('schema_version', 'id', 'title', 'coverage', 'summary', 'records', 'routes', 'media',
                    'reconstruction'):
            with self.subTest(field=key):
                self.assertEqual(current[key], previous[key])
        for kind in ('sources', 'observations'):
            for row, before in zip(current[kind], previous[kind]):
                with self.subTest(row=row['id']):
                    changed = {field for k, identity, fields in CHANGED if (k, identity) == (kind, row['id'])
                               for field in fields}
                    self.assertEqual({key: row[key] for key in row if key not in changed},
                                     {key: before[key] for key in before if key not in changed})
                    self.assertTrue(all(row[field] != before[field] for field in changed))
        for row in current['sources']:
            self.assertIn('assessed on 2026-11-02 UTC', row['agent_processing'])
        observations = {row['id']: row for row in current['observations']}
        self.assertIn('CST-6', observations['county-clocks']['account'])
        self.assertIn('Appendix A-7', observations['tornado-emergency-example']['locator'])
        for row in current['observations']:
            self.assertEqual(row['place']['reported'],
                             'Comanche and Kiowa Counties, Kansas; places retained as described by the source.')
        # The edge leaves both association bases as they are, which the field loop above holds. The catalogue
        # details repeat the bases of the newest version.
        index = json.loads((ROOT / 'web/archive/index.json').read_bytes())
        for record in self.docs[EVENT]['records']:
            with self.subTest(record=record['id']):
                shard = index['record_shards'][hashlib.sha256(record['id'].encode()).hexdigest()[:2]]
                detail = json.loads((ROOT / 'web/catalogue' / shard).read_bytes())[record['id']]
                self.assertEqual(detail['curation']['basis'], record['basis'])

    def test_the_explanation_refuses_every_change_it_does_not_name(self):
        def edit(path, old, new):
            def change(doc):
                text = at(doc, path[:-1])[path[-1]]
                self.assertIn(old, text)
                at(doc, path[:-1])[path[-1]] = text.replace(old, new)
            return change
        locator = self.place('sources', 'ncei-2007-retained', 'locator')
        revision = self.place('sources', 'epa-greensburg-response', 'revision')
        title = self.place('observations', 'reported-dimensions', 'title')
        other_title = self.place('observations', 'county-clocks', 'title')
        reported = self.place('observations', 'epa-response', 'place', 'reported')
        statement = self.place('sources', 'nws-ddc-2008', 'agent_processing')
        named, only = 'with the named phrases replaced', 'changes only the phrases it names'
        changes = {
            'an old semicolon put back': (edit(locator, '53100. Event', '53100; event'), named),
            'another record number': (edit(locator, '53100. Event', '53101. Event'), named),
            'another wording at an extra place': (edit(revision, 'of the maintained page', 'of this page'), named),
            'another wording of a recast title': (edit(title, 'for the whole event', 'of the event'), named),
            'a reworded title the edge does not name': (edit(other_title, 'different times', 'two times'), only),
            'a reworded place note the edge does not name': (edit(reported, 'Kansas; places', 'Kansas. Places'),
                                                             only),
            'a reworded processing statement': (edit(statement, 'assessed on', 'read on'), only),
            'a reworded association basis the edge does not name': (lambda doc: doc['records'][0].__setitem__(
                'basis', doc['records'][0]['basis'].replace('; local', '. Local')), only),
            'a changed status': (lambda doc: doc['observations'][0]['status'].__setitem__('rights', 'unknown'), only),
            'a changed review scope': (lambda doc: doc['provenance'].__setitem__('review_scope', 'Reviewed again.'),
                                       only),
            'an added provenance note': (lambda doc: doc['provenance'].__setitem__('note', 'x'), 'keeps every key'),
            'an added source': (lambda doc: doc['sources'].append(copy.deepcopy(doc['sources'][0])),
                                'keeps every list length'),
            'a review with one more field': (lambda doc: doc['provenance']['publication_review'].__setitem__(
                'note', 'x'), 'has the usual shape'),
            'another reviewer kind': (lambda doc: doc['provenance']['publication_review'].__setitem__(
                'reviewer_kind', 'curator'), 'keeps the reviewer kind'),
            'no review': (lambda doc: doc['provenance'].pop('publication_review'),
                          'carries its publication review'),
            'another basis': (lambda doc: doc['provenance']['publication_review'].__setitem__('basis', 'Recast.'),
                              'names the wording recast'),
            'another candidate': (lambda doc: doc['provenance']['publication_review'].__setitem__(
                'candidate_sha256', '0' * 64), 'exact reviewed candidate'),
            'another predecessor': (lambda doc: doc['provenance']['publication_review'].__setitem__(
                'previous_dossier_sha256', '0' * 64), 'exact predecessor'),
        }
        for label, (change, message) in changes.items():
            with self.subTest(change=label):
                successor = copy.deepcopy(self.current)
                change(successor)
                with self.assertRaisesRegex(AssertionError, message):
                    explain_recast(self, self.spec, self.previous, successor)
        # A place stays held even when an edge names its phrase.
        before, after = 'Kansas; places retained', 'Kansas. Places retained'
        successor = copy.deepcopy(self.current)
        for row in successor['observations']:
            self.assertIn(before, row['place']['reported'])
            row['place']['reported'] = row['place']['reported'].replace(before, after)
        count = len(successor['observations'])
        named_place = {**self.spec, 'recasts': self.spec['recasts'] + ((before, after, count),)}
        with self.assertRaisesRegex(AssertionError, 'cannot change a time, a place, a status or a role'):
            explain_recast(self, named_place, self.previous, successor)

    def test_a_first_review_is_admitted_only_where_the_edge_says_so(self):
        # Read as a later review, this edge finds no older review to follow.
        for unmarked in ({**self.spec, 'first_review': False}, {**self.spec, 'first_review': 'yes'},
                         {key: value for key, value in self.spec.items() if key != 'first_review'}):
            with self.assertRaisesRegex(AssertionError, 'A later review follows a reviewed dossier'):
                explain_recast(self, unmarked, self.previous, copy.deepcopy(self.current))
        # A reviewed dossier cannot be given a first review again.
        reviewed = copy.deepcopy(self.previous)
        reviewed['provenance']['publication_review'] = copy.deepcopy(self.current['provenance']['publication_review'])
        with self.assertRaisesRegex(AssertionError, 'A first review follows a dossier that has none'):
            explain_recast(self, self.spec, reviewed, copy.deepcopy(self.current))
        # The El Reno edges follow reviewed versions, and none passes as a first review.
        chain = recast_chain(self, self.docs['el-reno-2013'])
        specs = RECAST_PROMOTIONS['el-reno-2013']
        self.assertEqual(len(chain), len(specs) + 1)
        for index, spec in enumerate(specs):
            successor, previous = chain[len(specs) - 1 - index][0], chain[len(specs) - index][0]
            with self.subTest(edge=index):
                explain_recast(self, spec, previous, copy.deepcopy(successor))
                with self.assertRaisesRegex(AssertionError, 'A first review follows a dossier that has none'):
                    explain_recast(self, {**spec, 'first_review': True}, previous, copy.deepcopy(successor))

    def test_the_named_phrases_must_explain_the_successor_exactly(self):
        recasts = self.spec['recasts']

        def with_pair(index, new=None, count=None):
            old, wording, times = recasts[index]
            changed = (old, wording if new is None else new, times if count is None else count)
            return {'recasts': recasts[:index] + (changed,) + recasts[index + 1:]}
        record = next(index for index, (old, _, _) in enumerate(recasts) if '53100;' in old)
        for label, change, message in (
                ('a phrase left out', {'recasts': recasts[:1] + recasts[2:]}, 'changes only the phrases it names'),
                ('one string more', {'strings': self.spec['strings'] + 1}, 'exactly its reviewed strings'),
                ('a phrase counted once more', with_pair(record, count=2), 'exactly as often as the edge counts'),
                ('a recast that changes a record number', with_pair(record, new=recasts[record][1].replace(
                    '35937', '35938')), 'keeps every number'),
                ('a recast that drops a name of the event', with_pair(record, new=recasts[record][1].replace(
                    'Kiowa County', 'the next county')), 'keeps every name'),
                ('a recast that changes nothing', with_pair(0, new=recasts[0][0]), 'must change its phrase'),
                ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                _recast_edge(self, self.current, {**self.spec, **change}, ROOT, self.current_entry)
        # The names an edge adds for its event are held like the shared ones, and only where the edge adds them.
        keeps_its_values(self, 'Kiowa-County record', 'Record of the county')
        with self.assertRaisesRegex(AssertionError, 'keeps every name'):
            keeps_its_values(self, 'Kiowa-County record', 'Record of the county', self.spec['names'])

    def test_a_mutated_current_dossier_is_refused_by_its_pinned_bytes(self):
        changes = {
            'a changed rights line': lambda doc: doc['sources'][0].__setitem__('rights', 'Unreviewed replacement'),
            'a different basis': lambda doc: doc['provenance']['publication_review'].__setitem__('basis', 'Recast.'),
            'no review': lambda doc: doc['provenance'].pop('publication_review'),
        }
        for label, change in changes.items():
            with self.subTest(change=label):
                current = copy.deepcopy(self.docs[EVENT])
                change(current)
                with self.assertRaisesRegex(AssertionError, 'Only the exact reviewed continuation'):
                    recast_boundary(self, current)


if __name__ == '__main__':
    unittest.main()
