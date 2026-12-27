"""The first wording recast of the Tuscaloosa dossier.

No earlier version of this dossier was a recast, so its own sentences still
held hyphenated compounds, semicolons and two en dashes. This edge replaces them
phrase by phrase, with the place bases, one publication note and the alt texts
it names. It follows the last spacing edge of the dossier.

The same version does two more things. It puts plain words where reader prose
said registered, unregistered or registration, and it moves the note of the
museum out of five reported places into the basis note beside each. One reported
place keeps its semicolon, because Table 2 of its source gives both halves.

No file the dossier lists changed with it. The tests hold the edge to its
phrases, its moves and the places it names. They check that every event
time, every other value a source reports, every processing statement and
every transformation recipe keeps its form, with the sentences that say who
inspected a record. The Tuscaloosa page repeats some of these sentences, and
it has to use the words of the dossier.
"""
import copy
import html
import json
import re
import unittest

from atlas.archive import dossiers
from recast_continuation_support import (BASIS, HELD_KEYS, PROSE_KEYS, RECAST_PROMOTIONS, ROOT, _recast_edge, canonical,
                                         explain_recast, held_fields, held_notes_put_back, moved_note_basis, recast,
                                         recast_chain)
from spacing_continuation_support import SPACING_PROMOTIONS

EVENT = 'tuscaloosa-birmingham-2011'
PAGE = 'web/tuscaloosa.html'
RECORD = 'research/archive-curated/tuscaloosa-birmingham-2011.json'
SORT = 'research/reported-value-notes-2026-12-25.md'
COMPOUND = re.compile(r'\b[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+\b')
# The one compound a new phrase carries: the name of the satellite.
KEPT = {'EO-1'}
# The project term in each of its forms.
TERM = re.compile(r'\b(?:un)?regist(?:er|ers|ered|ration)\b', re.IGNORECASE)
# How many notes under a held key the edge recasts, by their place.
HELD_COUNTS = {
    ('observations', '*', 'place', 'basis'): 11,
    ('media', '*', 'place', 'basis'): 4,
    ('media', '*', 'time', 'publication'): 1,
    ('media', '*', 'transformation', 'alt'): 6,
}
# How many reported places lose their note.
MOVED_COUNTS = {
    ('observations', '*', 'place', 'reported'): 4,
    ('media', '*', 'place', 'reported'): 1,
}
# Rows that carry a processing statement.
STATEMENTS = 25
# Phrases of the edge that no other dossier holds, which the coverage page is held to. The number can only grow
# as other dossiers are recast.
CHECKED_ON_COVERAGE = 188
# What the edge leaves alone: sentences that say who read or inspected a record, values a source reports, clock
# strings and the recipe of a retained image.
KEPT_SENTENCES = {
    ('media', 'kbmx-reflectivity-county-crossing', 'review'):
        'Complete original single-frame GIF pixels and corresponding source caption inspected by an agent on '
        'October 5, 2026 UTC.',
    ('observations', 'rosolowski-2022-reported-viewpoint', 'review', 'scope'):
        'Root and independent agent inspected original publication pixels and captions; four published samples '
        'only, not newly acquired source frames.',
    ('sources', 'oliveira-2019-tuscaloosa-figure6', 'access'):
        'Root and independent peer viewed the complete extracted figure and checked source association, filmmaker '
        'credits, estimated time labels and figure-specific reuse basis.',
    ('observations', 'rosolowski-2022-reported-viewpoint', 'place', 'reported'):
        '33.19472°N, 87.52420°W; approximately 150–200 m from damage-path centerline',
    ('media', 'train-cars-aftermath', 'place', 'reported'): 'Unnamed rolling-stock scene in the official survey.',
    ('observations', 'field-study-boundary-and-clocks', 'place', 'reported'):
        'Six-mile Tuscaloosa study segment, not the whole tornado track',
    ('observations', 'anniversary-observance-clock', 'time', 'event'):
        'Bell observance labeled 5:13 p.m.; time zone not explicitly stated.',
    ('observations', 'pre-event-outlook-progression', 'time', 'event'):
        'Forecast context for the April 27, 2011 central Alabama outbreak; issue labels remain in the locator.',
    ('media', 'usgs-tuscaloosa-landsat-scar', 'transformation', 'recipe'):
        'Exact original-link PNG bytes preserved without cropping, recoloring, resizing, enhancement or '
        'recompression.',
}
# The reported places that lost a note: the row, the string before, the value now and the basis note now.
MOVED = {
    ('media', 'usgs-tuscaloosa-landsat-scar'): (
        'Source-associated with the Tuscaloosa-Birmingham damage corridor. Raster is unregistered in Atlas; no '
        'coordinate or camera viewpoint assigned.',
        'Source-associated with the Tuscaloosa-Birmingham damage corridor.',
        'Primary source association only. No registration or measurement from visual resemblance. The raster is '
        'unregistered in Atlas, and no coordinate or camera viewpoint is assigned.'),
    **{('observations', 'rosolowski-2022-panel-' + letter): (
        'Source-associated roadside/parking-lot view; reported camera context is retained separately.',
        'Source-associated roadside/parking-lot view',
        'Partial published appearance, with no calibrated frame viewpoint. The reported camera context is retained '
        'separately.') for letter in 'abcd'},
}
# The images whose alt text the edge rewords and the Tuscaloosa page repeats, with how often the page shows each.
PAGE_ALTS = {'apartment-complex-aftermath': 2, 'train-cars-aftermath': 2, 'eo1-tuscaloosa-track': 1,
             'usgs-tuscaloosa-landsat-scar': 1}
# The compounds the page repeated from the dossier, and the words both use in their place.
PAGE_COMPOUNDS = ('long-tracked', 'private-sector', 'tornado-related', 'light-colored', 'debris-covered',
                  'one-kilometer', 'damage-path')
PAGE_WORDS = ('strong tornadoes with long tracks', 'private sector ideas', 'injuries related to the tornado',
              '150 to 200 m from the centerline of the damage path')
# The page keeps one old phrase, in its sentence that says who inspected the two radar images.
PAGE_KEEPS = {'storm-relative velocity': 1}
# Where the project term may still stand in a string of the dossier: under a time, a place or a status, in a
# processing statement, as the value of the appearance and in the review that speaks of a register of names.
TERM_ELSEWHERE = {('reconstruction', 'appearance'): 1, ('sources', '*', 'agent_processing'): 2,
                  ('observations', '*', 'review'): 1}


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


class TuscaloosaRecastEdgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.index = json.loads((ROOT / 'web/archive/index.json').read_bytes())
        cls.spec = RECAST_PROMOTIONS[EVENT][0]

    def setUp(self):
        # Counted from the end of the chain, this edge's version comes second last whatever newer recast
        # edges come later.
        chain = recast_chain(self, self.docs[EVENT])
        self.current, self.entry = chain[-2]
        self.newest = next(item for item in self.index['events'] if item['id'] == EVENT)
        if self.entry is None:
            self.entry = self.newest
        self.previous, self.retained = chain[-1]

    def place(self, kind, identity, *keys):
        return (kind, [item['id'] for item in self.current[kind]].index(identity)) + keys

    def test_the_edge_extends_the_spacing_edge_of_its_dossier(self):
        spaced = SPACING_PROMOTIONS[EVENT][-1]
        self.assertEqual(canonical(self.current), self.spec['current'])
        self.assertEqual((canonical(self.previous), canonical(self.retained)),
                         (self.spec['previous'], self.spec['previous_index_sha256']))
        self.assertEqual(canonical(self.entry), self.spec['current_index_sha256'])
        for name in ('', '_file', '_wire', '_index_sha256'):
            self.assertEqual(self.spec['previous' + name], spaced['current' + name])
        self.assertEqual((self.spec['previous_history_file'], self.spec['previous_history_wire']),
                         (spaced['history_file'], spaced['history_wire']))
        basis = self.current['provenance']['publication_review']['basis']
        self.assertTrue(basis.startswith(BASIS))
        self.assertNotIn(';', basis)
        self.assertFalse(self.spec.get('first_review'))

    def test_the_old_words_are_gone_and_the_new_ones_are_counted(self):
        texts = [text for _, text in strings(self.current)]
        for old, new, count in self.spec['recasts']:
            with self.subTest(phrase=old):
                self.assertFalse(any(old in text for text in texts))
                self.assertEqual(sum(text.count(new) for text in texts), count)
                self.assertNotIn(';', new)
                self.assertIsNone(re.search('[–—]', new))
                self.assertEqual([word for word in COMPOUND.findall(new) if word not in KEPT], [])
        # The Tuscaloosa page, the reviewed record and the archive index hold none of the old phrases, apart from
        # the one sentence of the page that says who inspected. The coverage page lists every event, so it is held
        # to the phrases no other dossier still has.
        pages = {PAGE: (ROOT / PAGE).read_text(encoding='utf-8'),
                 RECORD: (ROOT / RECORD).read_text(encoding='utf-8'),
                 'web/archive/index.json': json.dumps(self.newest, ensure_ascii=False)}
        coverage = (ROOT / 'web/coverage.html').read_text(encoding='utf-8')
        others = [text for event, doc in self.docs.items() if event != EVENT for _, text in strings(doc)]
        checked = 0
        for old, _, _ in self.spec['recasts']:
            for page, text in pages.items():
                with self.subTest(page=page, phrase=old):
                    self.assertEqual(html.unescape(text).count(old), PAGE_KEEPS.get(old, 0) if page == PAGE else 0)
            if not any(old in text for text in others):
                checked += 1
                with self.subTest(page='web/coverage.html', phrase=old):
                    self.assertNotIn(old, html.unescape(coverage))
        self.assertGreaterEqual(checked, CHECKED_ON_COVERAGE)

    def test_the_edge_reaches_exactly_the_places_it_names(self):
        spec = self.spec
        paths, _ = explain_recast(self, spec, self.previous, copy.deepcopy(self.current))
        moved = [path for path in paths if path[-1] == 'reported']
        self.assertEqual(len(paths) - len(moved), spec['strings'])
        counts = {}
        for path in moved:
            counts[star(path)] = counts.get(star(path), 0) + 1
        self.assertEqual(counts, MOVED_COUNTS)
        self.assertEqual(sum(count for *_, count in spec['moved_notes']), len(moved))
        reached = {star(path) for path in paths if path[-1] != 'reported'}
        held = {path for path in reached if HELD_KEYS & set(path)}
        self.assertEqual(held, set(spec['held_notes']))
        self.assertEqual({path for path in reached - held if path[-1] not in PROSE_KEYS}, set(spec['prose_paths']))
        counts = {}
        for path in paths:
            if HELD_KEYS & set(path) and path[-1] != 'reported':
                counts[star(path)] = counts.get(star(path), 0) + 1
        self.assertEqual(counts, HELD_COUNTS)
        # An edge that leaves out one of its held notes, or all of them, no longer explains the version.
        for left_out in (*spec['held_notes'], None):
            fewer = tuple(note for note in spec['held_notes'] if left_out and note != left_out)
            with self.subTest(left_out=left_out), \
                    self.assertRaisesRegex(AssertionError, 'cannot change a time, a place'):
                explain_recast(self, {**spec, 'held_notes': fewer}, self.previous, copy.deepcopy(self.current))
        with self.assertRaisesRegex(AssertionError, 'may only change reader prose'):
            explain_recast(self, {**spec, 'prose_paths': ()}, self.previous, copy.deepcopy(self.current))
        # The edge rewrites no title of the dossier and no record. Of a route it changes the label alone and of
        # the reconstruction the limits alone, and the dossier lists the same files with the same digests.
        for key in ('title', 'coverage', 'records'):
            with self.subTest(field=key):
                self.assertEqual(self.current[key], self.previous[key])
        self.assertEqual([{**route, 'label': ''} for route in self.current['routes']],
                         [{**route, 'label': ''} for route in self.previous['routes']])
        self.assertEqual({**self.current['reconstruction'], 'limits': ''},
                         {**self.previous['reconstruction'], 'limits': ''})
        self.assertNotIn('seed_files', spec)
        self.assertEqual(self.current['provenance']['inputs'], self.previous['provenance']['inputs'])

    def test_statements_clocks_and_reported_values_keep_their_form(self):
        # The version of this edge is not the newest for ever, so only this edge is undone.
        restored = held_notes_put_back(self.current, (self.spec,))
        statements = 0
        for kind in ('sources', 'observations', 'media'):
            for item, back, before in zip(self.current[kind], restored[kind], self.previous[kind]):
                with self.subTest(row=item['id']):
                    self.assertEqual(item.get('agent_processing'), before.get('agent_processing'))
                    statements += 'agent_processing' in item
                    # With each named note put back, nothing under a time, a place, a status, a role or a
                    # transformation record differs from the version before.
                    self.assertEqual(held_fields(back), held_fields(before))
                    # No event time changes at all, and a recipe keeps its words.
                    if isinstance(item.get('time'), dict):
                        self.assertEqual(item['time'].get('event'), before['time'].get('event'))
                    if isinstance(item.get('transformation'), dict):
                        self.assertEqual(item['transformation'].get('recipe'), before['transformation'].get('recipe'))
        self.assertEqual(statements, STATEMENTS)
        for (kind, identity, *rest), statement in KEPT_SENTENCES.items():
            with self.subTest(row=identity, place=rest):
                for doc in (self.docs[EVENT], self.current, self.previous):
                    self.assertEqual(at(row(doc, kind, identity), rest).count(statement), 1)
        # The catalogue detail of each record repeats its association basis, so the edge leaves both as they are.
        self.assertEqual([record['basis'] for record in self.current['records']],
                         [record['basis'] for record in self.previous['records']])

    def test_five_reported_places_lose_the_note_of_the_museum(self):
        sort = (ROOT / SORT).read_text(encoding='utf-8')
        for (kind, identity), (before, value, basis) in MOVED.items():
            with self.subTest(row=identity):
                old, new = row(self.previous, kind, identity)['place'], row(self.current, kind, identity)['place']
                self.assertEqual(old['reported'], before)
                self.assertEqual((new['reported'], new['basis']), (value, basis))
                # The value is the old string up to the note, and the basis note is the older one, recast by
                # this edge where it names a phrase of it, with the moved sentence after it.
                self.assertTrue(before.startswith(value))
                sentence = basis[len(recast(old['basis'], self.spec['recasts'])) + 1:]
                self.assertEqual(basis, moved_note_basis(recast(old['basis'], self.spec['recasts']), sentence))
                self.assertIn(sentence, [row[4] for row in self.spec['moved_notes']])
                self.assertEqual({key: item for key, item in new.items() if key not in ('reported', 'basis')},
                                 {key: item for key, item in old.items() if key not in ('reported', 'basis')})
                # The record of the sort quotes the three strings as the dossier holds them.
                for quoted in (before, value, basis):
                    self.assertIn('\n> ' + quoted + '\n', sort)
                # The note that gained the sentence holds none of the marks the recast removes and ends as a
                # sentence does.
                self.assertFalse(re.search('[;\u2013\u2014]', new['basis']))
                self.assertTrue(new['basis'].endswith('.'))
        self.assertEqual(sum(count for *_, count in self.spec['moved_notes']), len(MOVED))
        # The sixth reported place with a semicolon stays whole, and the record says why.
        whole = KEPT_SENTENCES[('observations', 'rosolowski-2022-reported-viewpoint', 'place', 'reported')]
        self.assertIn('\n> ' + whole + '\n', sort)
        holders = [path for path, text in strings(self.current)
                   if path[-1] == 'reported' and path[0] != 'provenance' and ';' in text]
        self.assertEqual(holders, [self.place('observations', 'rosolowski-2022-reported-viewpoint', 'place', 'reported')])

    def test_reader_prose_no_longer_says_registered(self):
        found = {}
        for path, text in strings(self.current):
            if path[0] == 'provenance' or not TERM.search(text):
                continue
            if HELD_KEYS & set(path):
                continue
            found[star(path)] = found.get(star(path), 0) + 1
        self.assertEqual(found, TERM_ELSEWHERE)
        self.assertEqual(self.current['reconstruction']['appearance'], 'unregistered')
        review = row(self.current, 'observations', 'fatality-definitions')['review']
        self.assertEqual(TERM.findall(review), ['register'])
        self.assertIn('no casualty identity register or reconciled census inspected.', review)
        # The version before held the term in reader prose, so the scan would have caught it there.
        before = {}
        for path, text in strings(self.previous):
            if path[0] != 'provenance' and TERM.search(text) and not HELD_KEYS & set(path):
                before[star(path)] = before.get(star(path), 0) + 1
        self.assertGreater(sum(before.values()), sum(found.values()) + 20)
        # Every status value keeps its word.
        self.assertEqual([item['status'] for kind in ('observations', 'media') for item in self.current[kind]],
                         [item['status'] for kind in ('observations', 'media') for item in self.previous[kind]])

    def test_the_page_says_the_repeated_sentences_in_the_words_of_the_dossier(self):
        page = (ROOT / PAGE).read_text(encoding='utf-8')
        for identity, count in PAGE_ALTS.items():
            with self.subTest(media=identity):
                alt = row(self.docs[EVENT], 'media', identity)['transformation']['alt']
                self.assertEqual(html.unescape(page).count('alt="' + alt + '"'), count)
        # Identifiers in links keep their hyphens, so the scan reads the text between the tags and the alt texts.
        said = html.unescape(re.sub(r'<[^>]*>', ' ', page)) + ' '.join(re.findall(r'alt="([^"]*)"', page))
        for word in PAGE_COMPOUNDS:
            with self.subTest(compound=word):
                self.assertNotIn(word, said)
        texts = [text for _, text in strings(self.docs[EVENT])]
        for words in PAGE_WORDS:
            with self.subTest(words=words):
                self.assertIn(words, said)
                self.assertTrue(any(words in text for text in texts))
        # The location text of the Landsat image repeats its reported place and the note that moved out of it, in
        # the words the later edges gave that note.
        place = row(self.docs[EVENT], 'media', 'usgs-tuscaloosa-landsat-scar')['place']
        basis = row(self.current, 'media', 'usgs-tuscaloosa-landsat-scar')['place']['basis']
        self.assertIn(basis.split('. ')[-1], [moved[4] for moved in self.spec['moved_notes']])
        for later in RECAST_PROMOTIONS[EVENT][1:]:
            basis = recast(basis, later['recasts'])
        self.assertEqual(place['basis'], basis)
        note = place['basis'].split('. ')[-1]
        shown = re.findall(r'data-photo-location="([^"]*)"', html.unescape(page))
        self.assertEqual(sum(text.startswith(place['reported'] + ' ' + note + ' ') for text in shown), 1)

    def test_the_explanation_refuses_every_change_it_does_not_name(self):
        def edit(path, old, new):
            def change(doc):
                text = at(doc, path[:-1])[path[-1]]
                self.assertIn(old, text)
                at(doc, path[:-1])[path[-1]] = text.replace(old, new)
            return change
        named, only = 'with the named phrases replaced', 'changes only the phrases it names'
        scene = self.place('media', 'train-cars-aftermath', 'place', 'reported')
        bell = self.place('observations', 'anniversary-observance-clock', 'time', 'event')
        panel = self.place('observations', 'rosolowski-2022-panel-a', 'account')
        recipe = self.place('media', 'usgs-tuscaloosa-landsat-scar', 'transformation', 'recipe')
        landsat = self.place('media', 'usgs-tuscaloosa-landsat-scar', 'account')
        record = ('records', 0, 'basis')
        moved = self.place('observations', 'rosolowski-2022-panel-b', 'place', 'reported')
        gained = self.place('observations', 'rosolowski-2022-panel-b', 'place', 'basis')
        changes = {
            'a recast reported place': (edit(scene, 'rolling-stock', 'rolling stock'), only),
            'another reported clock': (edit(bell, '5:13', '5:14'), only),
            'another clock in the account': (edit(panel, '04:22', '04:23'), None),
            'a recast recipe': (edit(recipe, 'original-link', 'original link'), only),
            'another account': (lambda doc: at(doc, landsat[:-1]).__setitem__('account', 'Another account.'), None),
            'a recast association basis': (edit(record, 'continuing', 'ongoing'), only),
            'a moved value that also changes': (edit(moved, 'roadside', 'road side'),
                                                'keeps its words and loses only the named note'),
            'a moved sentence in other words': (edit(gained, 'retained separately', 'kept apart'),
                                                'keeps its words and gains the moved sentence'),
            'another basis': (lambda doc: doc['provenance']['publication_review'].__setitem__('basis', 'Recast.'),
                              'names the wording recast'),
            'another candidate': (lambda doc: doc['provenance']['publication_review'].__setitem__(
                'candidate_sha256', '0' * 64), 'exact reviewed candidate'),
        }
        for label, (change, message) in changes.items():
            with self.subTest(change=label):
                successor = copy.deepcopy(self.current)
                change(successor)
                with self.assertRaisesRegex(AssertionError, message or named + '|' + only):
                    explain_recast(self, self.spec, self.previous, successor)
        # A reported place stays sealed even when an edge names its phrase and its place.
        pair = ('Unnamed rolling-stock scene', 'Unnamed rolling stock scene', 1)
        successor = copy.deepcopy(self.current)
        edit(scene, pair[0], pair[1])(successor)
        widened = {**self.spec, 'recasts': self.spec['recasts'] + (pair,), 'strings': self.spec['strings'] + 1,
                   'held_notes': self.spec['held_notes'] + (('media', '*', 'place', 'reported'),)}
        with self.assertRaisesRegex(AssertionError, 'not sealed'):
            explain_recast(self, widened, self.previous, successor)

    def test_the_named_phrases_must_explain_the_successor_exactly(self):
        spec, recasts = self.spec, self.spec['recasts']

        def with_pair(index, new=None, count=None):
            old, wording, times = recasts[index]
            changed = (old, wording if new is None else new, times if count is None else count)
            return {'recasts': recasts[:index] + (changed,) + recasts[index + 1:]}
        dated = next(index for index, (old, _, _) in enumerate(recasts) if '2026' in old)
        for label, change, message in (
                ('a phrase left out', {'recasts': recasts[1:]}, 'changes only the phrases it names'),
                ('one string more', {'strings': spec['strings'] + 1}, 'exactly its reviewed strings'),
                ('a phrase counted once more', with_pair(dated, count=recasts[dated][2] + 1),
                 'exactly as often as the edge counts'),
                ('a recast that changes a date', with_pair(dated, new=recasts[dated][1].replace('2026', '2027')),
                 'keeps every number'),
                ('a recast that adds a name of the event', with_pair(dated, new=recasts[dated][1] + ' Tuscaloosa.'),
                 'keeps every name'),
                ('a recast that changes nothing', with_pair(0, new=recasts[0][0]), 'must change its phrase'),
                ('a move left out', {'moved_notes': spec['moved_notes'][1:]}, 'changes only the phrases it names'),
                ('a move counted once more',
                 {'moved_notes': (spec['moved_notes'][0][:5] + (2,),) + spec['moved_notes'][1:]},
                 'moves exactly as often as the edge counts'),
                ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                _recast_edge(self, self.current, {**spec, **change}, ROOT, self.entry)


if __name__ == '__main__':
    unittest.main()
