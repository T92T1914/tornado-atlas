"""The first wording recast of the Moore dossier.

No earlier version of this dossier was a recast, so its own sentences still
held hyphenated compounds, semicolons and one en dash. This edge
replaces them phrase by phrase, notes under a place, a time and a
transformation record included, and it follows the edge that added a citation.

No file the dossier lists changed with it, so the version names the same inputs
as the one before. The tests hold the edge to its phrases and to the places it
names. They check that every value a source reports, every processing statement
and every transformation recipe keeps its form. The Moore page repeats some of
these sentences, and it has to use the words of the dossier.
"""
import copy
import html
import json
import re
import unittest

from atlas.archive import dossiers
from citation_continuation_support import CITATION_PROMOTIONS, citation_boundary
from footage_continuation_support import footage_boundary, footage_index_entry
from recast_continuation_support import (BASIS, HELD_KEYS, PROSE_KEYS, RECAST_PROMOTIONS, ROOT, _recast_edge, canonical,
                                         explain_recast, held_fields, held_notes_put_back, recast_chain)

EVENT = 'moore-2013'
RECORD = 'research/archive-curated/moore-2013.json'
COMPOUND = re.compile(r'\b[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+\b')
# How many notes under a held key the edge changes, by their place.
HELD_COUNTS = {
    ('observations', '*', 'place', 'basis'): 1,
    ('observations', '*', 'time', 'capture', 'basis'): 1,
    ('media', '*', 'time', 'capture', 'basis'): 2,
    ('media', '*', 'transformation', 'alt'): 2,
}
# Source rows that carry a processing statement.
STATEMENTS = 13
# What the edge leaves alone: the times and places a source reports, and the recipe of a retained image.
KEPT_SENTENCES = {
    ('observations', 'warning-issue-1940', 'time', 'event'): 'May 20, 2013; issue 2:40 p.m.',
    ('observations', 'tornado-emergency-2001', 'time', 'event'): 'May 20, 2013; issue 3:01 p.m.',
    ('observations', 'reported-siren-clock', 'time', 'event'):
        'May 20, 2013; source-reported first activation label 2:42:34 p.m.',
    ('observations', 'moore-response-weather-support', 'time', 'event', 'reported'):
        'After the May 20, 2013 tornado; on-site support from the following Tuesday through Saturday.',
    ('observations', 'moore-response-weather-support', 'place', 'reported'):
        'Moore incident-command locations as described by NWS; no surveyed station or camera point.',
    ('media', 'moore-briarwood-survey', 'place', 'reported'):
        'Baked-in coordinates and bearing remain image annotations only.',
    ('media', 'moore-medical-center-survey', 'transformation', 'recipe'):
        'No crop, resampling or re-encoding; decoded source pixels equal the publication copy.',
}
# The images whose alt text the edge rewords and the Moore page repeats.
PAGE_ALTS = ('moore-briarwood-survey', 'moore-command-post')
# The compounds the page repeated from the dossier, and the words both use in their place.
PAGE_COMPOUNDS = ('siren-computer', 'roof-system', 'perimeter-wall', 'incident-command', 'on-site', 'upper-left',
                  'fire-station')
PAGE_WORDS = (' of 2:42:34 p.m. from the siren computer',
              'roof system loss and perimeter wall collapse in the southwest wing',
              'an incident command post first established in the Warren Theater parking lot',
              'The agency reports meteorologists working on site from 7 a.m. to 7 p.m.')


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


class MooreRecastEdgeTests(unittest.TestCase):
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

    def test_the_edge_extends_the_citation_edge_of_its_dossier(self):
        cited = CITATION_PROMOTIONS[EVENT]
        self.assertEqual(canonical(self.current), self.spec['current'])
        self.assertEqual((canonical(self.previous), canonical(self.retained)),
                         (self.spec['previous'], self.spec['previous_index_sha256']))
        self.assertEqual(canonical(self.entry), self.spec['current_index_sha256'])
        for name in ('', '_file', '_wire', '_index_sha256'):
            self.assertEqual(self.spec['previous' + name], cited['current' + name])
        self.assertEqual((self.spec['previous_history_file'], self.spec['previous_history_wire']),
                         (cited['history_file'], cited['history_wire']))
        basis = self.current['provenance']['publication_review']['basis']
        self.assertTrue(basis.startswith(BASIS))
        self.assertNotIn(';', basis)
        self.assertFalse(self.spec.get('first_review'))
        # The older edges get the version before the citation, whether they ask for the dossier or for its
        # index entry.
        before, entry = citation_boundary(self, self.previous, ROOT, self.retained)
        self.assertEqual(canonical(before), cited['previous'])
        self.assertEqual(footage_boundary(self, self.docs[EVENT]), (before, entry))
        self.assertEqual(footage_index_entry(self, self.newest), entry)
        # The citation edge does not take the newest version by itself.
        with self.assertRaisesRegex(AssertionError, 'Only the exact reviewed continuation'):
            citation_boundary(self, self.docs[EVENT])

    def test_the_old_words_are_gone_and_the_new_ones_are_counted(self):
        texts = [text for _, text in strings(self.current)]
        for old, new, count in self.spec['recasts']:
            with self.subTest(phrase=old):
                self.assertFalse(any(old in text for text in texts))
                self.assertEqual(sum(text.count(new) for text in texts), count)
                self.assertNotIn(';', new)
                self.assertIsNone(re.search('[–—]', new))
                self.assertEqual(COMPOUND.findall(new), [])
        # The Moore page, the reviewed record and the archive index hold none of the old phrases. The coverage
        # page lists every event, and no other dossier holds any of the phrases, so it is held to all of them.
        pages = {'web/moore.html': (ROOT / 'web/moore.html').read_text(encoding='utf-8'),
                 RECORD: (ROOT / RECORD).read_text(encoding='utf-8'),
                 'web/archive/index.json': json.dumps(self.newest, ensure_ascii=False)}
        coverage = (ROOT / 'web/coverage.html').read_text(encoding='utf-8')
        others = [text for event, doc in self.docs.items() if event != EVENT for _, text in strings(doc)]
        checked = 0
        for old, _, _ in self.spec['recasts']:
            for page, text in pages.items():
                with self.subTest(page=page, phrase=old):
                    self.assertNotIn(old, html.unescape(text))
            if not any(old in text for text in others):
                checked += 1
                with self.subTest(page='web/coverage.html', phrase=old):
                    self.assertNotIn(old, html.unescape(coverage))
        self.assertEqual(checked, len(self.spec['recasts']))

    def test_the_edge_reaches_exactly_the_places_it_names(self):
        spec = self.spec
        paths, _ = explain_recast(self, spec, self.previous, copy.deepcopy(self.current))
        self.assertEqual(len(paths), spec['strings'])
        reached = {star(path) for path in paths}
        held = {path for path in reached if HELD_KEYS & set(path)}
        self.assertEqual(held, set(spec['held_notes']))
        self.assertEqual({path for path in reached - held if path[-1] not in PROSE_KEYS}, set(spec['prose_paths']))
        counts = {}
        for path in paths:
            if HELD_KEYS & set(path):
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
        # The edge rewrites no title of the dossier, no record and no route, and the dossier lists the same
        # files with the same digests.
        for key in ('title', 'coverage', 'records', 'routes', 'reconstruction'):
            with self.subTest(field=key):
                self.assertEqual(self.current[key], self.previous[key])
        self.assertNotIn('seed_files', spec)
        self.assertEqual(self.current['provenance']['inputs'], self.previous['provenance']['inputs'])

    def test_statements_and_reported_values_keep_their_form(self):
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
        self.assertEqual(statements, STATEMENTS)
        for (kind, identity, *rest), statement in KEPT_SENTENCES.items():
            with self.subTest(row=identity, place=rest):
                for doc in (self.current, self.previous):
                    self.assertEqual(at(row(doc, kind, identity), rest).count(statement), 1)
        # The catalogue detail of each record repeats its association basis, so the edge leaves both as they are.
        self.assertEqual([record['basis'] for record in self.current['records']],
                         [record['basis'] for record in self.previous['records']])

    def test_the_page_says_the_repeated_sentences_in_the_words_of_the_dossier(self):
        page = (ROOT / 'web/moore.html').read_text(encoding='utf-8')
        for identity in PAGE_ALTS:
            with self.subTest(media=identity):
                alt = row(self.docs[EVENT], 'media', identity)['transformation']['alt']
                self.assertEqual(html.unescape(page).count('alt="' + alt + '"'), 1)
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
        # The reworded sentence ends where the old one did, and the next one begins after it.
        self.assertIn('from the siren computer. The same passage explains', said)

    def test_the_explanation_refuses_every_change_it_does_not_name(self):
        def edit(path, old, new):
            def change(doc):
                text = at(doc, path[:-1])[path[-1]]
                self.assertIn(old, text)
                at(doc, path[:-1])[path[-1]] = text.replace(old, new)
            return change
        named, only = 'with the named phrases replaced', 'changes only the phrases it names'
        image = self.place('media', 'moore-briarwood-survey', 'place', 'reported')
        siren = self.place('observations', 'reported-siren-clock', 'time', 'event')
        reading = self.place('observations', 'reported-siren-clock', 'account')
        recipe = self.place('media', 'moore-medical-center-survey', 'transformation', 'recipe')
        post = self.place('media', 'moore-command-post', 'account')
        record = self.place('records', 'ncei:451537', 'basis')
        changes = {
            'a recast reported place': (edit(image, 'Baked-in coordinates', 'Embedded coordinates'), only),
            'another reported clock': (edit(siren, '2:42:34', '2:42:35'), only),
            'another clock in the account': (edit(reading, '2:42:34', '2:42:35'), None),
            'a recast recipe': (edit(recipe, 're-encoding', 'encoding again'), only),
            'another account': (lambda doc: at(doc, post[:-1]).__setitem__('account', 'Another account.'), None),
            'a recast association basis': (edit(record, 'explicitly', 'plainly'), only),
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
        pair = ('Baked-in coordinates and bearing', 'Coordinates and bearing baked in', 1)
        successor = copy.deepcopy(self.current)
        edit(image, pair[0], pair[1])(successor)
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
        dated = next(index for index, (old, _, _) in enumerate(recasts) if '2013' in old)
        for label, change, message in (
                ('a phrase left out', {'recasts': recasts[1:]}, 'changes only the phrases it names'),
                ('one string more', {'strings': spec['strings'] + 1}, 'exactly its reviewed strings'),
                ('a phrase counted once more', with_pair(dated, count=recasts[dated][2] + 1),
                 'exactly as often as the edge counts'),
                ('a recast that changes a date', with_pair(dated, new=recasts[dated][1].replace('2013', '2014')),
                 'keeps every number'),
                ('a recast that adds a name of the event', with_pair(dated, new=recasts[dated][1] + ' Moore.'),
                 'keeps every name'),
                ('a recast that changes nothing', with_pair(0, new=recasts[0][0]), 'must change its phrase'),
                ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                _recast_edge(self, self.current, {**spec, **change}, ROOT, self.entry)


if __name__ == '__main__':
    unittest.main()
