"""The Blackwell dossier version that recasts the rest of its wording, with a small Udall version.

The first Blackwell recast took only the nine phrases the dossier shares with
Udall. This version takes the hyphenated compounds and semicolons left in the
museum's own words. They stand in reader prose, in locators, revisions, review
notes, titles and one route label, and in fifteen notes under a place, a time
or a transformation record, which a visitor reads as prose. The edge names
each of those places.

Both dossiers hold the media row of the second 1955 forecast document word for
word. The place note and the alt text of that row change in a Udall version of
the same step, which also takes the two other notes Udall had left. The pages
repeat the alt texts of the two 1955 bulletins and six Blackwell sentences,
and they change with the dossiers.

The archive builds its own view of Blackwell from a configuration file. Since
the adapter step, that file holds the place note and the review note in the
words of this edge. The edge names the file, and from this version the dossier
names its new digest.

Every processing statement stays as it is. So do the sentences that say who
inspected an image, the reported place of the Tonkawa barograph, the record
association bases, which the catalogue export copies, and the word
micro-barograph, which the reproduced 1955 report prints. A later edge rewords
the bases, and tests/test_association_bases.py holds it.
"""
import copy
import hashlib
import json
import re
import unittest

from atlas.archive import dossiers
from adapter_wording_support import ADAPTER_WORDING
from recast_continuation_support import (BASIS, HELD_KEYS, PROSE_KEYS, RECAST_PROMOTIONS, ROOT, _recast_edge, canonical,
                                         explain_recast, held_fields, held_notes_put_back, recast_chain,
                                         seed_files_chain)

UDALL, BLACKWELL = 'udall-1955', 'blackwell-1955'
SHARED = 'nws-blackwell-warning2'
FIRST_BULLETIN = 'nws-blackwell-warning1'
CONFIG = 'research/archive-dossiers.json'
COMPOUND = re.compile(r'\b[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+\b')
# A newspaper, a license tag, a digest name and a date a new phrase may hold.
KEPT = {'Journal-Tribune', 'PD-USGov', 'SHA-256', '2026-09-21'}
# How many notes under a held key each edge changes, by the last two keys of their place.
HELD_COUNTS = {
    BLACKWELL: {('place', 'basis'): 10, ('capture', 'precision'): 1, ('transformation', 'alt'): 4},
    UDALL: {('place', 'basis'): 3, ('transformation', 'alt'): 1},
}
# The sentences that say who inspected an image. An edge may recast the sentences beside them only.
INSPECTED = {
    (BLACKWELL, 'sources', 'ou-flora62-railroad-yard', 'access'):
        'On October 10, 2026, an agent inspected the entire returned small online JPEG, followed by independent '
        'preview review.',
    (BLACKWELL, 'sources', 'ou-flora67-fire-response', 'access'):
        'On October 10, 2026, an agent inspected the entire returned small online JPEG, followed by independent '
        'preview review.',
    (BLACKWELL, 'observations', 'ou-flora62-online-preview', 'review'):
        'Agent inspection of the complete retained 193 by 150 pixel online version on October 10, 2026, followed '
        'by an independent whole-version preview review.',
    (BLACKWELL, 'observations', 'ou-flora67-online-preview', 'review'):
        'Agent inspection of the complete retained 192 by 150 pixel online version on October 10, 2026, followed '
        'by an independent whole-version preview review.',
    (BLACKWELL, 'media', 'nws-blackwell-smoothed-map', 'review'):
        'Agent inspection of the selected original image and its named source caption on October 3, 2026 UTC.',
    (BLACKWELL, 'media', 'nws-blackwell-memorial-2005', 'review'):
        'Agent inspection of the selected original image and its named source caption on October 3, 2026 UTC.',
    (BLACKWELL, 'media', 'nara-blackwell-aerial-aftermath', 'review'):
        'Root displayed the complete original frame on October 12, 2026; the tool downsampled it for display.',
    (BLACKWELL, 'sources', 'nara-blackwell-283884', 'access'):
        'Root displayed the complete 3000 by 2371 original frame, downsampled by the image-view tool.',
    (UDALL, 'observations', 'eastward-aftermath-scene', 'review'):
        'Complete NWS-served JPEG inspected by an agent at its original 506 by 348 pixels on October 21, 2026.',
}
TONKAWA = ('Barograph at Tonkawa; a funnel was reported about one mile east of town. The instrument site is not '
           'placed at that funnel location.')
# The compounds the Blackwell page repeated from its dossier, and the words both now use in their place.
PAGE_COMPOUNDS = ('electric-distribution', 'temporary-repair', 'repair-completion', 'north-side', 'strong-wind',
                  'original-print', 'severe-weather', 'immediate-broadcast')
PAGE_WORDS = ('electric distribution', 'the costs of temporary repair', 'repair completion date',
              'account from the north side', 'two episodes of strong wind', 'coverage of the original print')
TAG = re.compile(r'<[^>]*>')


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


def star(path):
    return tuple('*' if isinstance(part, int) else part for part in path)


class BlackwellSecondRecastEdgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.index = json.loads((ROOT / 'web/archive/index.json').read_bytes())

    def setUp(self):
        # Counted from the end of each chain, this edge's version comes third last whatever newer recast edges
        # come later.
        self.edges = {}
        for event in (UDALL, BLACKWELL):
            chain = recast_chain(self, self.docs[event])
            current, entry = chain[-3]
            if entry is None:
                entry = next(item for item in self.index['events'] if item['id'] == event)
            previous, retained = chain[-2]
            self.edges[event] = (RECAST_PROMOTIONS[event][1], previous, retained, current, entry)

    def place(self, event, kind, identity, *keys):
        current = self.edges[event][3]
        return (kind, [item['id'] for item in current[kind]].index(identity)) + keys

    def test_each_edge_extends_the_first_recast_of_its_dossier(self):
        for event, (spec, previous, retained, current, entry) in self.edges.items():
            with self.subTest(event=event):
                first = RECAST_PROMOTIONS[event][0]
                self.assertEqual(canonical(current), spec['current'])
                self.assertEqual((canonical(previous), canonical(retained)),
                                 (spec['previous'], spec['previous_index_sha256']))
                self.assertEqual(canonical(entry), spec['current_index_sha256'])
                for name in ('', '_file', '_wire', '_index_sha256'):
                    self.assertEqual(spec['previous' + name], first['current' + name])
                self.assertEqual((spec['previous_history_file'], spec['previous_history_wire']),
                                 (first['history_file'], first['history_wire']))
                basis = current['provenance']['publication_review']['basis']
                self.assertTrue(basis.startswith(BASIS))
                self.assertNotIn(';', basis)
                self.assertFalse(spec.get('first_review'))

    def test_the_old_words_are_gone_and_the_new_ones_are_counted(self):
        for event, (spec, _, _, current, _) in self.edges.items():
            texts = [text for _, text in strings(current)]
            for old, new, count in spec['recasts']:
                with self.subTest(event=event, phrase=old):
                    self.assertFalse(any(old in text for text in texts))
                    self.assertEqual(sum(text.count(new) for text in texts), count)
                    self.assertNotIn(';', new)
                    self.assertIsNone(re.search('[–—]', new))
                    self.assertEqual([word for word in COMPOUND.findall(new) if word not in KEPT], [])
        # No page of either event and no reviewed record may still hold an old phrase. The coverage page
        # lists every event, so it is held to the phrases no other dossier still has, which were 59 of the
        # 72 when these edges were reviewed and are more once another dossier is recast. The authored Udall
        # dossier and the retained snapshots keep the old wording, since reviews name their digest.
        pages = {page: (ROOT / page).read_text(encoding='utf-8')
                 for page in ('web/udall.html', 'web/blackwell.html', 'web/archive/index.json',
                              'research/archive-curated/udall-1955.json',
                              'research/archive-curated/blackwell-1955.json')}
        coverage = (ROOT / 'web/coverage.html').read_text(encoding='utf-8')
        others = [text for event, doc in self.docs.items() if event not in self.edges for _, text in strings(doc)]
        checked = 0
        for event, (spec, _, _, _, _) in self.edges.items():
            for old, _, count in spec['recasts']:
                if not count:
                    continue
                for page, text in pages.items():
                    with self.subTest(page=page, phrase=old):
                        self.assertNotIn(old, text)
                if not any(old in text for text in others):
                    checked += 1
                    with self.subTest(page='web/coverage.html', phrase=old):
                        self.assertNotIn(old, coverage)
        self.assertGreaterEqual(checked, 59)

    def test_both_dossiers_still_hold_the_forecast_document_word_for_word(self):
        versions = {event: edge[3] for event, edge in self.edges.items()}
        for doc in (versions, self.docs):
            for kind in ('sources', 'media'):
                with self.subTest(kind=kind, newest=doc is self.docs):
                    self.assertEqual(row(doc[UDALL], kind, SHARED), row(doc[BLACKWELL], kind, SHARED))
        # The two notes of that row are named by both edges, each with the same new wording.
        named = {old: new for old, new, _ in self.edges[BLACKWELL][0]['recasts']}
        before = row(self.edges[UDALL][1], 'media', SHARED)
        shared = [(old, new) for old, new, _ in self.edges[UDALL][0]['recasts']
                  if old in (before['place']['basis'], before['transformation']['alt'])]
        self.assertEqual(len(shared), 2)
        for old, new in shared:
            with self.subTest(phrase=old):
                self.assertEqual(named.get(old), new)
        after = row(versions[UDALL], 'media', SHARED)
        self.assertEqual((after['place']['basis'], after['transformation']['alt']), tuple(new for _, new in shared))
        # The pages repeat each alt text as the newest dossier has it.
        udall, blackwell = self.docs[UDALL], self.docs[BLACKWELL]
        for page, doc, identity in (('web/udall.html', udall, SHARED), ('web/blackwell.html', blackwell, SHARED),
                                    ('web/blackwell.html', blackwell, FIRST_BULLETIN)):
            with self.subTest(page=page, media=identity):
                alt = row(doc, 'media', identity)['transformation']['alt']
                self.assertEqual((ROOT / page).read_text(encoding='utf-8').count('alt="' + alt + '"'), 1)

    def test_the_pages_use_the_words_of_the_dossier_where_they_repeated_a_compound(self):
        texts = [text for _, text in strings(self.docs[BLACKWELL])]
        pages = {page: (ROOT / page).read_text(encoding='utf-8') for page in ('web/blackwell.html', 'web/udall.html')}
        for page, markup in pages.items():
            # Identifiers in links keep their hyphens, so the scan reads the text between the tags and
            # the alt texts.
            said = TAG.sub(' ', markup) + ' '.join(re.findall(r'alt="([^"]*)"', markup))
            for word in PAGE_COMPOUNDS:
                with self.subTest(page=page, compound=word):
                    self.assertNotIn(word, said)
        said = TAG.sub(' ', pages['web/blackwell.html'])
        for words in PAGE_WORDS:
            with self.subTest(words=words):
                self.assertIn(words, said)
                self.assertTrue(any(words in text for text in texts))

    def test_each_edge_reaches_exactly_the_places_it_names(self):
        for event, (spec, previous, _, current, _) in self.edges.items():
            with self.subTest(event=event):
                paths, _ = explain_recast(self, spec, previous, copy.deepcopy(current))
                self.assertEqual(len(paths), spec['strings'])
                reached = {star(path) for path in paths}
                held = {path for path in reached if HELD_KEYS & set(path)}
                self.assertEqual(held, set(spec['held_notes']))
                self.assertEqual({path for path in reached - held if path[-1] not in PROSE_KEYS},
                                 set(spec.get('prose_paths', ())))
                counts = {}
                for path in paths:
                    if HELD_KEYS & set(path):
                        counts[path[-2:]] = counts.get(path[-2:], 0) + 1
                self.assertEqual(counts, HELD_COUNTS[event])
                # An edge that leaves out one of its held notes, or all of them, no longer explains the version.
                for left_out in spec['held_notes']:
                    fewer = tuple(note for note in spec['held_notes'] if note != left_out)
                    with self.assertRaisesRegex(AssertionError, 'cannot change a time, a place'):
                        explain_recast(self, {**spec, 'held_notes': fewer}, previous, copy.deepcopy(current))
                with self.assertRaisesRegex(AssertionError, 'cannot change a time, a place'):
                    explain_recast(self, {**spec, 'held_notes': ()}, previous, copy.deepcopy(current))
        spec, previous, _, current, _ = self.edges[BLACKWELL]
        with self.assertRaisesRegex(AssertionError, 'may only change reader prose'):
            explain_recast(self, {**spec, 'prose_paths': ()}, previous, copy.deepcopy(current))
        # Udall changes held notes only. Blackwell rewrites no summary and no record.
        self.assertNotIn('prose_paths', self.edges[UDALL][0])
        self.assertEqual(self.edges[UDALL][0]['strings'], sum(HELD_COUNTS[UDALL].values()))
        for key in ('title', 'coverage', 'summary', 'records', 'reconstruction'):
            with self.subTest(field=key):
                self.assertEqual(current[key], previous[key])

    def test_statements_reported_values_and_association_bases_keep_their_form(self):
        for event, (spec, previous, _, current, _) in self.edges.items():
            # The version of this edge is not the newest for ever, so only this edge is undone.
            restored = held_notes_put_back(current, (spec,))
            for kind in ('sources', 'observations', 'media'):
                for item, back, before in zip(current[kind], restored[kind], previous[kind]):
                    with self.subTest(event=event, row=item['id']):
                        self.assertEqual(item.get('agent_processing'), before.get('agent_processing'))
                        # With each named note put back, nothing under a time, a place, a status, a role or
                        # a transformation record differs from the version before.
                        self.assertEqual(held_fields(back), held_fields(before))
            # The edge leaves every association basis as it is. The catalogue details repeat the bases of the
            # newest version.
            earlier = {record['id']: record for record in previous['records']}
            self.assertEqual([record['basis'] for record in self.edges[event][3]['records']],
                             [record['basis'] for record in previous['records']])
            held = [record for record in self.docs[event]['records'] if record['id'] in earlier]
            self.assertTrue(held)
            for record in held:
                with self.subTest(event=event, record=record['id']):
                    shard = self.index['record_shards'][hashlib.sha256(record['id'].encode()).hexdigest()[:2]]
                    detail = json.loads((ROOT / 'web/catalogue' / shard).read_bytes())[record['id']]
                    self.assertEqual(detail['curation']['basis'], record['basis'])
        for (event, kind, identity, field), statement in INSPECTED.items():
            with self.subTest(event=event, statement=identity, field=field):
                for doc in (self.docs[event], self.edges[event][3], self.edges[event][1]):
                    self.assertEqual(row(doc, kind, identity)[field].count(statement), 1)
        # A later edge moved the note after the reported place into the basis note beside it. The newest
        # version holds the report alone, with the bytes it had.
        report = TONKAWA[:TONKAWA.index(' The instrument site')]
        for doc in (self.docs[BLACKWELL], self.edges[BLACKWELL][3], self.edges[BLACKWELL][1]):
            barograph = row(doc, 'observations', 'blackwell-tonkawa-barograph')
            self.assertEqual(barograph['place']['reported'], report if doc is self.docs[BLACKWELL] else TONKAWA)
            self.assertEqual(barograph['time']['capture']['reported'], 'about 2055 CST')
            for field in ('locator', 'account'):
                self.assertEqual(barograph[field].count('micro-barograph'), 1)

    def test_the_put_back_reaches_only_the_notes_an_edge_names(self):
        old, new = 'Attributed wording only; no point.', 'Attributed wording only, with no point.'
        spec = {'recasts': ((old, new, 2),), 'held_notes': (('observations', '*', 'place', 'basis'),)}
        doc = {'id': 'no-such-event', 'observations': [{
            'id': 'witness', 'account': new, 'place': {'basis': new, 'reported': new},
            'time': {'capture': {'label': new, 'precision': new}}}]}
        back = held_notes_put_back(doc, (spec,))['observations'][0]
        # The named note comes back in its old words.
        self.assertEqual(back['place']['basis'], old)
        # The same words stay where the edge names no place, under a held key and outside one.
        self.assertEqual(back['place']['reported'], new)
        self.assertEqual(back['time'], doc['observations'][0]['time'])
        self.assertEqual(back['account'], new)
        # The dossier that came in is not changed, and an event with no edge comes back as it is.
        self.assertEqual(doc['observations'][0]['place']['basis'], new)
        self.assertEqual(held_notes_put_back(doc), doc)
        # Another value under a held key still differs from an older row after the put back.
        older = {'id': 'witness', 'place': {'basis': old, 'reported': 'One mile east of town.'}}
        self.assertNotEqual(held_fields(back)['place'], held_fields(older)['place'])
        older['place']['reported'] = new
        self.assertEqual(held_fields(back)['place'], held_fields(older)['place'])

    def test_the_blackwell_dossier_names_the_new_digest_of_the_configuration_file(self):
        spec, previous, _, current, _ = self.edges[BLACKWELL]
        self.assertEqual(spec['seed_files'], (ADAPTER_WORDING['config'],))
        _, old_config, new_config = spec['seed_files'][0]
        before, after = previous['provenance']['inputs'], current['provenance']['inputs']
        self.assertEqual(list(before), list(after))
        self.assertEqual({file for file in after if after[file] != before[file]}, {CONFIG})
        self.assertEqual((before[CONFIG], after[CONFIG]), (old_config, new_config))
        # The adapter step changed three sentences of that file. The edge names all three in the words of
        # that step. The dossier holds the place note and the review note, and the third is a locator of an
        # El Reno row, which no string of this dossier holds.
        step = set(ADAPTER_WORDING['recasts'])
        counts = {(old, new): count for old, new, count in spec['recasts'] if (old, new) in step}
        self.assertEqual(sorted(counts.values()), [0, 2, 5])
        self.assertEqual([count for _, _, count in spec['recasts']].count(0), 1)
        # Udall is not built from that file, and its edge names no seed file.
        self.assertNotIn('seed_files', self.edges[UDALL][0])
        self.assertNotIn(CONFIG, self.edges[UDALL][3]['provenance']['inputs'])
        # The chain reads the retained copy of the whole file, which no later version changes, and finds the
        # three sentences of this edge in seven places.
        self.assertEqual(seed_files_chain(self, RECAST_PROMOTIONS[BLACKWELL])[1], {CONFIG: 7})
        # An edge that leaves the file out no longer explains the version, and neither does another digest.
        without = {key: value for key, value in spec.items() if key != 'seed_files'}
        with self.assertRaisesRegex(AssertionError, 'changes only the phrases it names'):
            explain_recast(self, without, previous, copy.deepcopy(current))
        stale = copy.deepcopy(current)
        stale['provenance']['inputs'][CONFIG] = old_config
        with self.assertRaisesRegex(AssertionError, 'names the seed that changed with it'):
            explain_recast(self, spec, previous, stale)

    def test_the_explanation_refuses_every_change_it_does_not_name(self):
        spec, previous, _, current, _ = self.edges[BLACKWELL]

        def edit(path, old, new):
            def change(doc):
                text = at(doc, path[:-1])[path[-1]]
                self.assertIn(old, text)
                at(doc, path[:-1])[path[-1]] = text.replace(old, new)
            return change
        witness = 'blackwell-witness-weather-sequences'
        barograph = 'blackwell-tonkawa-barograph'
        locator = self.place(BLACKWELL, 'observations', witness, 'locator')
        review = self.place(BLACKWELL, 'media', 'nara-blackwell-aerial-aftermath', 'review')
        reported = self.place(BLACKWELL, 'observations', barograph, 'place', 'reported')
        clock = self.place(BLACKWELL, 'observations', barograph, 'time', 'capture', 'reported')
        role = self.place(BLACKWELL, 'observations', barograph, 'place', 'role')
        basis = self.place(BLACKWELL, 'records', 'ncei:10096417', 'basis')
        statement = self.place(BLACKWELL, 'sources', 'nara-blackwell-283884', 'agent_processing')
        revision = self.place(BLACKWELL, 'sources', 'nws-blackwell-warning1', 'revision')
        named, only = 'with the named phrases replaced', 'changes only the phrases it names'
        changes = {
            'an old semicolon put back': (edit(locator, 'paragraphs. EIGHT', 'paragraphs; EIGHT'), named),
            'another byte count': (edit(revision, '75625 bytes', '75626 bytes'), named),
            'a reworded inspection sentence': (edit(review, 'Root displayed', 'An agent displayed'), named),
            'a recast reported place': (edit(reported, 'Tonkawa; a funnel', 'Tonkawa. A funnel'), only),
            'another clock label': (edit(clock, '2055', '2056'), only),
            'another place role': (edit(role, 'reported', 'registered'), only),
            'a recast association basis': (edit(basis, 'whole-track', 'whole track'), only),
            'a reworded processing statement': (edit(statement, 'full-frame', 'full frame'), only),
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
        # A reported place stays sealed even when an edge names its phrase and its place.
        pair = ('Barograph at Tonkawa; a funnel was reported', 'Barograph at Tonkawa. A funnel was reported', 1)
        successor = copy.deepcopy(current)
        edit(reported, 'Tonkawa; a funnel', 'Tonkawa. A funnel')(successor)
        widened = {**spec, 'recasts': spec['recasts'] + (pair,), 'strings': spec['strings'] + 1,
                   'held_notes': spec['held_notes'] + (('observations', '*', 'place', 'reported'),)}
        with self.assertRaisesRegex(AssertionError, 'not sealed'):
            explain_recast(self, widened, previous, successor)

    def test_the_named_phrases_must_explain_each_successor_exactly(self):
        for event, (spec, _, _, current, entry) in self.edges.items():
            recasts = spec['recasts']

            def with_pair(index, new=None, count=None):
                old, wording, times = recasts[index]
                changed = (old, wording if new is None else new, times if count is None else count)
                return {'recasts': recasts[:index] + (changed,) + recasts[index + 1:]}
            dated = next(index for index, (old, _, _) in enumerate(recasts) if 'May 25, 1955' in old)
            for label, change, message in (
                    ('a phrase left out', {'recasts': recasts[:1] + recasts[2:]}, 'changes only the phrases it names'),
                    ('one string more', {'strings': spec['strings'] + 1}, 'exactly its reviewed strings'),
                    ('a phrase counted once more', with_pair(dated, count=recasts[dated][2] + 1),
                     'exactly as often as the edge counts'),
                    ('a recast that changes a date', with_pair(dated, new=recasts[dated][1].replace('1955', '1956')),
                     'keeps every number'),
                    ('a recast that adds a name of the event', with_pair(dated, new=recasts[dated][1] + ' Udall.'),
                     'keeps every name'),
                    ('a recast that changes nothing', with_pair(0, new=recasts[0][0]), 'must change its phrase'),
                    ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
                with self.subTest(event=event, change=label), self.assertRaisesRegex(AssertionError, message):
                    _recast_edge(self, current, {**spec, **change}, ROOT, entry)


if __name__ == '__main__':
    unittest.main()
