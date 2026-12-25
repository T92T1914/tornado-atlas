"""The first wording recast of the Joplin dossier.

No earlier version of this dossier was a recast, so its own sentences still
held hyphenated compounds and semicolons in the creators, the sources, the
observations and the media. This edge replaces them phrase by phrase, notes
under a place, a time and a transformation record included.

Four of the phrases stand in the chronology seed of the exhibit as well, and
the archive builds its own view of the event from that seed. So the seed, the
view and the dossier change together, and the dossier names the new digest of
the seed. It names the new digest of the dossier configuration file too, which
the adapter step changed before.

The tests hold the edge to those phrases and to those two files. They check
that a sentence which says who inspected a record keeps its form, with every
value a source reports and every processing statement. The Joplin page repeats
some of these sentences, and it has to use the words of the dossier.
"""
import copy
import html
import json
import re
import unittest

from atlas.archive import digest, dossiers
from adapter_wording_support import ADAPTER_WORDING
from recast_continuation_support import (BASIS, HELD_KEYS, PROSE_KEYS, RECAST_PROMOTIONS, ROOT, _recast_edge, canonical,
                                         explain_recast, held_fields, held_notes_put_back, recast_chain,
                                         seed_files_chain, seed_text, text_digest)
from spacing_continuation_support import SPACING_PROMOTIONS

EVENT = 'joplin-2011'
CONFIG = 'research/archive-dossiers.json'
CHRONOLOGY = 'exhibits/joplin-2011/chronology.json'
RECORD = 'research/archive-curated/joplin-2011.json'
COMPOUND = re.compile(r'\b[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+\b')
# Figure numbers, a page range, a time stamp, a clock name, a license tag, a digest name and identifiers of the
# source material, which a new phrase carries over as they stand.
KEPT = {'2-7', '3-9', '3-10', '3-11', '3-123', '3-124', '172-174', '2026-09-30T09', 'CST-6', 'PD-US-NOAA-NWS',
        'SHA-256', 'nws-assessment', 'wuU-nFuIZN4', 'n-rqrZkA', 'r-i9Qn1h', 'n-LgSNwt', 'r-p5Yzjt'}
# How many notes under a held key the edge changes, by their place.
HELD_COUNTS = {
    ('observations', '*', 'place', 'basis'): 11,
    ('observations', '*', 'time', 'event', 'basis'): 3,
    ('observations', '*', 'time', 'publication'): 2,
    ('media', '*', 'place', 'basis'): 5,
    ('media', '*', 'time', 'publication'): 1,
    ('media', '*', 'transformation', 'alt'): 5,
}
# Source rows that carry a processing statement.
STATEMENTS = 19
# Phrases of the edge that no other dossier holds, which the coverage page is held to. The number can only grow
# as other dossiers are recast.
CHECKED_ON_COVERAGE = 151
# How often each file holds a new phrase of the edge.
SEED_HITS = {CONFIG: 7, CHRONOLOGY: 6}
# Strings of the archive's own view that hold a new phrase.
SHARED_WITH_THE_VIEW = 18
# What the edge leaves alone: sentences that say who read or inspected a record, and values a source reports.
KEPT_SENTENCES = {
    ('sources', 'nws-assessment', 'access'):
        'Additional agent visual reading on 2026-10-01 UTC covered PDF pages 17, 18 and 19, including Section 3 '
        'methods and the first-siren passage.',
    ('observations', 'intake-nist-east-middle-refuge-2014', 'review'):
        'Agent review of the specified final-report subsection and associated figure pixels on 2026-09-30.',
    ('observations', 'intake-nws-local-siren-warning-distinction-2011', 'review'):
        'Agent reading of PDF pages 17, 18 and 19, including Section 3 methods and the complete named first-siren '
        'passage, on 2026-10-01 UTC.',
    ('observations', 'usace-joplin-debris-quality-assurance', 'review'):
        'Separate reviewing-agent complete-pixel inspection covers only the returned 1000 by 716 provider preview.',
    ('observations', 'nist-sjrmc-temporary-care', 'place', 'reported'):
        'SJRMC hospital-complex parking lot, according to NIST',
    ('observations', 'mercy-joplin-temporary-care-phases', 'time', 'event', 'reported'):
        'May 28, 2011; August 2011 with month precision; 2012 with year precision.',
    ('observations', 'nist-joplin-school-shelter-code-changes', 'place', 'reported'):
        'School-campus cases in the source-described 250 mph tornado-prone zone',
    ('media', 'nasa-joplin-aster-may30', 'place', 'reported'):
        'Source-associated with Joplin, Missouri. Satellite raster is unregistered in Atlas; no coordinates or '
        'camera viewpoint assigned.',
}
# The images whose alt text the edge rewords and the Joplin page repeats.
PAGE_ALTS = ('nist-west-tower', 'nist-joplin-radar-sequence', 'usace-joplin-debris-coordination',
             'nasa-joplin-aster-may30')
# The compounds the page repeated from the dossier, and the words both use in their place.
PAGE_COMPOUNDS = ('three-minute', 'damage-based', 'building-safety', 'funnel-cloud', 'warning-response', '60-bed',
                  'high-visibility', 'quality-assurance', 'FEMA-assigned', 'early-2015', 'North-facing', 'hook-echo',
                  'False-color')
PAGE_WORDS = ('inference from damage and a wind model fitted to observed tree falls',
              'to building safety considerations for selecting',
              'primarily to funnel cloud reports west of Joplin.',
              'sounding in one burst of three minutes and then stopping.',
              'a temporary field hospital of 60 beds within a week.',
              'quality assurance staff sharing notes on debris removal assigned by FEMA')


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


class JoplinRecastEdgeTests(unittest.TestCase):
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
        if self.entry is None:
            self.entry = next(item for item in self.index['events'] if item['id'] == EVENT)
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
        # The Joplin page, the reviewed record and the archive index hold none of the old phrases. The coverage
        # page lists every event, so it is held to the phrases no other dossier still has.
        pages = {page: (ROOT / page).read_text(encoding='utf-8')
                 for page in ('web/joplin.html', 'web/archive/index.json', RECORD, CHRONOLOGY)}
        coverage = (ROOT / 'web/coverage.html').read_text(encoding='utf-8')
        others = [text for event, doc in self.docs.items() if event != EVENT for _, text in strings(doc)]
        entries = [json.dumps(item, ensure_ascii=False) for item in self.index['events'] if item['id'] == EVENT]
        checked = 0
        for old, _, count in self.spec['recasts']:
            for page, text in pages.items():
                text = entries[0] if page == 'web/archive/index.json' else text
                with self.subTest(page=page, phrase=old):
                    self.assertNotIn(old, html.unescape(text))
            if count and not any(old in text for text in others):
                checked += 1
                with self.subTest(page='web/coverage.html', phrase=old):
                    self.assertNotIn(old, html.unescape(coverage))
        self.assertGreaterEqual(checked, CHECKED_ON_COVERAGE)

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
        # The edge rewrites no title or summary of the dossier, no record and no route.
        for key in ('title', 'coverage', 'summary', 'records', 'routes', 'reconstruction'):
            with self.subTest(field=key):
                self.assertEqual(self.current[key], self.previous[key])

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
        cut = []
        for (kind, identity, *rest), statement in KEPT_SENTENCES.items():
            with self.subTest(row=identity, place=rest):
                for doc in (self.current, self.previous):
                    self.assertEqual(at(row(doc, kind, identity), rest).count(statement), 1)
                newest = at(row(self.docs[EVENT], kind, identity), rest)
                if newest.count(statement) != 1:
                    self.assertTrue(statement.startswith(newest + ' '), newest)
                    cut.append((identity, *rest))
        # A later edge moved the note after one reported place into the basis note beside it. The newest
        # version holds that value alone, with the bytes it had, and every other sentence whole.
        self.assertEqual(cut, [('nasa-joplin-aster-may30', 'place', 'reported')])
        # The catalogue detail of the record repeats its association basis, so the edge leaves it as it is.
        for record, before in zip(self.current['records'], self.previous['records']):
            with self.subTest(record=record['id']):
                self.assertEqual(record['basis'], before['basis'])

    def test_the_dossier_names_the_new_digests_of_both_files(self):
        spec = self.spec
        before, after = self.previous['provenance']['inputs'], self.current['provenance']['inputs']
        self.assertEqual(list(before), list(after))
        self.assertEqual({file for file in after if after[file] != before[file]}, {CONFIG, CHRONOLOGY})
        self.assertEqual({file: (old, new) for file, old, new in spec['seed_files']},
                         {file: (before[file], after[file]) for file in (CONFIG, CHRONOLOGY)})
        self.assertIn(ADAPTER_WORDING['config'], spec['seed_files'])
        # The configuration file is read from the retained copy. While every other file has the bytes the newest
        # Joplin edge names for it, the chain puts every later edge back first, reaches the bytes each file had
        # before, and finds a phrase with a count of 0 in one of them.
        pins = {}
        for edge in RECAST_PROMOTIONS[EVENT]:
            pins.update({file: new for file, _, new in edge.get('seed_files', ())})
        self.assertLessEqual({CONFIG, CHRONOLOGY}, set(pins))
        if all(text_digest(seed_text(file)) == new for file, new in pins.items()):
            self.assertEqual(seed_files_chain(self, RECAST_PROMOTIONS[EVENT])[0], SEED_HITS)
        # An edge that leaves out one file no longer explains the version, and neither does an older digest.
        for file in (CONFIG, CHRONOLOGY):
            fewer = tuple(row for row in spec['seed_files'] if row[0] != file)
            with self.subTest(left_out=file), \
                    self.assertRaisesRegex(AssertionError, 'changes only the phrases it names'):
                explain_recast(self, {**spec, 'seed_files': fewer}, self.previous, copy.deepcopy(self.current))
            stale = copy.deepcopy(self.current)
            stale['provenance']['inputs'][file] = before[file]
            with self.subTest(stale=file), \
                    self.assertRaisesRegex(AssertionError, 'names the seed that changed with it'):
                explain_recast(self, spec, self.previous, stale)

    def test_the_seed_and_the_dossier_say_the_shared_sentences_in_the_same_words(self):
        # The archive writes the entries of the chronology into the dossier as observations, so while the record
        # names the projection of today every such string both hold in one of the new phrases is the same string.
        built = next(doc for doc in dossiers(ROOT, include_curated=False) if doc['id'] == EVENT)
        self.assertEqual(json.loads((ROOT / RECORD).read_bytes())['adapter_sha256'], digest(built))
        seed = [text for _, text in strings(json.loads((ROOT / CHRONOLOGY).read_bytes()))]
        self.assertFalse(any(';' in text for text in seed))
        held = {text for _, text in strings(self.docs[EVENT])}
        shared = 0
        for path, text in strings(built):
            if path[0] != 'observations' or not any(new in text for _, new, _ in self.spec['recasts']):
                continue
            shared += 1
            with self.subTest(place=path):
                self.assertIn(text, held)
        self.assertGreaterEqual(shared, SHARED_WITH_THE_VIEW)

    def test_the_page_says_the_repeated_sentences_in_the_words_of_the_dossier(self):
        page = (ROOT / 'web/joplin.html').read_text(encoding='utf-8')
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

    def test_the_explanation_refuses_every_change_it_does_not_name(self):
        def edit(path, old, new):
            def change(doc):
                text = at(doc, path[:-1])[path[-1]]
                self.assertIn(old, text)
                at(doc, path[:-1])[path[-1]] = text.replace(old, new)
            return change
        named, only = 'with the named phrases replaced', 'changes only the phrases it names'
        satellite = self.place('media', 'nasa-joplin-aster-may30', 'place', 'reported')
        clock = self.place('observations', 'mercy-joplin-temporary-care-phases', 'time', 'event', 'reported')
        role = self.place('media', 'nasa-joplin-aster-may30', 'place', 'role')
        read = self.place('observations', 'intake-nws-local-siren-warning-distinction-2011', 'review')
        preview = self.place('observations', 'usace-joplin-debris-quality-assurance', 'review')
        care = self.place('media', 'nist-joplin-survivor-interview', 'account')
        record = self.place('records', 'ncei:296617', 'basis')
        changes = {
            'a recast reported place': (edit(satellite, 'Source-associated with', 'Associated by the source with'),
                                        only),
            'another reported date': (edit(clock, 'May 28, 2011', 'May 29, 2011'), only),
            'another place role': (lambda doc: at(doc, role[:-1]).__setitem__('role', 'registered_point'), only),
            'a reworded reading sentence': (edit(read, 'Agent reading of', 'A reading of'), None),
            'a reworded inspection sentence': (edit(preview, 'Separate reviewing-agent complete-pixel inspection',
                                                    'A separate inspection'), None),
            'another account': (lambda doc: at(doc, care[:-1]).__setitem__('account', 'Another account.'), None),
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
        pair = ('Source-associated with Joplin', 'Associated by the source with Joplin', 1)
        successor = copy.deepcopy(self.current)
        edit(satellite, pair[0], pair[1])(successor)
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
        dated = next(index for index, (old, _, count) in enumerate(recasts) if '2011' in old and count)
        for label, change, message in (
                ('a phrase left out', {'recasts': recasts[1:]}, 'changes only the phrases it names'),
                ('one string more', {'strings': spec['strings'] + 1}, 'exactly its reviewed strings'),
                ('a phrase counted once more', with_pair(dated, count=recasts[dated][2] + 1),
                 'exactly as often as the edge counts'),
                ('a recast that changes a date', with_pair(dated, new=recasts[dated][1].replace('2011', '2012')),
                 'keeps every number'),
                ('a recast that adds a name of the event', with_pair(dated, new=recasts[dated][1] + ' Joplin.'),
                 'keeps every name'),
                ('a recast that changes nothing', with_pair(0, new=recasts[0][0]), 'must change its phrase'),
                ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                _recast_edge(self, self.current, {**spec, **change}, ROOT, self.entry)


if __name__ == '__main__':
    unittest.main()
