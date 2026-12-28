"""The Joplin, Blackwell, Udall and Moore versions that lose the word registered and the notes in reported values.

The museum used the word registered for a view tied to a known time and camera
position. The El Reno dossier lost it from its reader notes first. One version
of each of these four dossiers does the same. The sentence the archive adapter
writes on published intervals for El Reno, Joplin and Blackwell now reads the
same way in the adapter and in those three.

The same versions move a second sentence, or a phrase the rule lists, out of 27
reported values into the basis note beside each. Udall holds one of them, in the
row of the second 1955 forecast that Blackwell holds in the same words, and
Moore three.
research/reported-value-notes-2026-12-26.md sorts each value against its
source, and these tests compare the record with the versions.

Two reader notes keep the word, a button label one source page shows and one
sentence about a camera clock that three dossiers hold in the same words. The
tests count them. The status values, the notes under a place or a time and the
processing statements also keep it and are not counted here.
"""
import copy
import html
import json
import re
import unittest
from collections import Counter

from adapter_wording_support import ADAPTER_WORDING, LIMITS_WORDING, put_back, record_at_step, review_time
from atlas.archive import digest, dossiers
from recast_continuation_support import (HELD_KEYS, QUALIFIERS, RECAST_PROMOTIONS, ROOT, canonical, explain_recast,
                                         held_notes_put_back, moved_note_basis, recast, recast_chain, seed_files_chain,
                                         seed_text)
from test_el_reno_registered_words import CLOCK_SENTENCE, WORD
from test_reported_note_moves import entries, holder, strings

RECORD = ROOT / 'research/reported-value-notes-2026-12-26.md'
CHRONOLOGY = 'exhibits/joplin-2011/chronology.json'
# The place of each edge in the chain of its event and how many notes it moves.
EDGES = {'joplin-2011': (5, 18), 'blackwell-1955': (5, 5), 'udall-1955': (4, 1), 'moore-2013': (3, 3)}
QUALIFIER = ', associated by the source caption'
# The reader notes outside a held key that keep the word: the shared sentence, and a label of the DVIDS page.
KEPT_NOTES = {'joplin-2011': Counter({CLOCK_SENTENCE: 1, 'Register/Login': 1}),
              'blackwell-1955': Counter({CLOCK_SENTENCE: 2}), 'udall-1955': Counter(),
              'moore-2013': Counter()}
PAGES = {'joplin-2011': 'web/joplin.html', 'blackwell-1955': 'web/blackwell.html', 'udall-1955': 'web/udall.html',
         'moore-2013': 'web/moore.html'}


def reader_notes(doc):
    """Every string of the dossier outside a held key, a processing statement and the provenance."""
    for path, text in strings(doc):
        if path[0] != 'provenance' and path[-1] != 'agent_processing' and not HELD_KEYS & set(path):
            yield path, text


class JoplinBlackwellWordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.record = RECORD.read_text(encoding='utf-8')
        # Counted from the start of each chain, so the positions hold whatever newer edges come later.
        case, cls.edges = unittest.TestCase(), {}
        for event, (position, _) in EDGES.items():
            chain = recast_chain(case, cls.docs[event])
            cls.edges[event] = (RECAST_PROMOTIONS[event][position], chain[-1 - position][0], chain[-2 - position][0])

    def test_each_version_is_its_predecessor_with_the_named_changes(self):
        for event, (_, moves) in EDGES.items():
            spec, previous, current = self.edges[event]
            with self.subTest(event=event):
                self.assertEqual((canonical(previous), canonical(current)), (spec['previous'], spec['current']))
                paths, _ = explain_recast(self, spec, previous, copy.deepcopy(current))
                self.assertEqual(sum(path[-1] == 'reported' for path in paths), moves)
                self.assertEqual(sum(count for *_, count in spec['moved_notes']), moves)

    def test_what_still_holds_the_word_is_listed(self):
        for event in EDGES:
            for doc in (self.edges[event][2], self.docs[event]):
                kept = Counter()
                for path, text in reader_notes(doc):
                    if WORD.search(text) and text != 'unregistered':
                        found = [phrase for phrase in KEPT_NOTES[event] if phrase in text]
                        with self.subTest(event=event, path=path):
                            self.assertEqual(len(found), 1, text)
                            self.assertIsNone(WORD.search(text.replace(found[0], '')), text)
                        kept.update(found)
                self.assertEqual(kept, KEPT_NOTES[event])

    def test_the_pages_and_the_layer_files_lost_the_word_too(self):
        # Two sentences keep it. They stand in the account on the Joplin page of what an agent read, and when.
        kept = {'joplin-2011': ['No other new report pages, subject identities or camera registration were reviewed in '
                                'that addition', 'That selected radar review does not register a camera or cover the '
                                'complete report']}
        for event, page in PAGES.items():
            text = html.unescape((ROOT / page).read_text(encoding='utf-8'))
            found = [part.strip() for part in re.split(r'[.<>"]', text) if WORD.search(part)]
            with self.subTest(page=page):
                self.assertEqual(found, kept.get(event, []))
        files = sorted((ROOT / 'exhibits').glob('*/layers.json'))
        self.assertGreater(len(files), 5)
        for path in files:
            with self.subTest(path=path.parent.name):
                self.assertIsNone(WORD.search(path.read_text(encoding='utf-8')))
        # The viewer of the Joplin photographs writes a label of its own for the figures of the NIST report.
        self.assertIsNone(WORD.search((ROOT / 'web/joplin-photo-view.mjs').read_text(encoding='utf-8')))

    def test_the_adapter_and_every_seeded_dossier_say_one_sentence(self):
        old, new = LIMITS_WORDING['recast']
        built = {doc['id']: doc for doc in dossiers(ROOT, include_curated=False)}
        for event in LIMITS_WORDING['events']:
            for doc in (built[event], self.docs[event]):
                with self.subTest(event=event):
                    self.assertEqual(doc['reconstruction']['limits'], new)
        self.assertNotIn(old, (ROOT / 'atlas/archive.py').read_text(encoding='utf-8'))

    def test_each_projection_moved_by_the_sentence_and_the_named_input(self):
        built = {doc['id']: doc for doc in dossiers(ROOT, include_curated=False)}
        for event, (before, after, others) in LIMITS_WORDING['events'].items():
            record = json.loads((ROOT / f'research/archive-curated/{event}.json').read_bytes())
            with self.subTest(event=event):
                self.assertEqual(record['adapter_sha256'], digest(built[event]))
                # The move can be shown while a record names the projection the step left. A record that names
                # another one needs a review after the step.
                if record['adapter_sha256'] != after:
                    self.assertGreater(review_time(record['review']['reviewed_at']),
                                       review_time(LIMITS_WORDING['reviewed_at']))
                else:
                    self.assertEqual(digest(put_back(built[event], (LIMITS_WORDING['recast'],) + others)), before)
                    # The tests of the older adapter step put this one back as well, so they still hold Blackwell.
                    if event == 'blackwell-1955':
                        self.assertEqual(ADAPTER_WORDING['reworded'][event], (after, (LIMITS_WORDING['recast'],)))
                        self.assertTrue(record_at_step(self, event))
                    for left_out in (LIMITS_WORDING['recast'],) + others:
                        pairs = [pair for pair in (LIMITS_WORDING['recast'],) + others if pair != left_out]
                        self.assertNotEqual(digest(put_back(built[event], pairs)), before)

    def test_the_record_quotes_every_moved_value(self):
        quoted = {}
        for title, places, texts in entries(self.record):
            self.assertTrue(places, title)
            for place in places:
                self.assertNotIn(place, quoted)
                quoted[place] = texts
        moved = {event: 0 for event in EDGES}
        for (event, kind, identity, field), texts in quoted.items():
            spec, previous, current = self.edges[event]
            old, new = holder(previous, kind, identity, field), holder(current, kind, identity, field)
            with self.subTest(event=event, row=identity, field=field):
                self.assertEqual((texts['The string before'], texts['The value now'], texts['The basis note now'],
                                  texts.get('The basis note before')),
                                 (old['reported'], new['reported'], new['basis'], old.get('basis')))
                move, = [row for row in spec['moved_notes'] if row[1] + row[2] == old['reported']
                         and row[0] == (kind, '*', *field.split('/'))]
                kept = None if old.get('basis') is None else recast(old['basis'], spec['recasts'])
                self.assertEqual(new['basis'], moved_note_basis(kept, move[4]))
                moved[event] += 1
        self.assertEqual(moved, {event: moves for event, (_, moves) in EDGES.items()})

    def test_no_new_basis_note_holds_a_semicolon_or_the_word(self):
        for event in EDGES:
            spec, _, _ = self.edges[event]
            for at, value, note, basis, sentence, _ in spec['moved_notes']:
                with self.subTest(value=value):
                    self.assertIsNone(re.search('[;\u2013\u2014]', sentence))
                    self.assertIsNone(WORD.search(sentence))
                    if note not in QUALIFIERS:
                        self.assertRegex(note, r'\A [A-Z]')
                        self.assertEqual(value[-1], '.')

    def test_a_qualifier_moves_only_whole_and_in_its_own_words(self):
        spec, previous, current = self.edges['joplin-2011']
        index = next(i for i, row in enumerate(spec['moved_notes']) if row[2] == QUALIFIER)
        at, value, note, basis, sentence, count = spec['moved_notes'][index]

        def edge(value, note, sentence):
            row = (at, value, note, basis, sentence, count)
            return {**spec, 'moved_notes': spec['moved_notes'][:index] + (row,) + spec['moved_notes'][index + 1:]}
        for label, changed, message in (
                ('a word of it dropped', edge(value, note, sentence.replace('source caption', 'caption')),
                 'keeps its words in order'),
                ('its words in another order',
                 edge(value, note, 'The source caption says it, and the photograph is associated by it.'),
                 'keeps its words in order'),
                ('a cut before a number', edge('May 22', ', 2011 tornado' + note, sentence), 'begins after a semicolon'),
                ('a cut inside a sentence', edge('May 22, 2011', ' tornado' + note, sentence),
                 'ends at a semicolon or where its sentence ends')):
            with self.subTest(label), self.assertRaisesRegex(AssertionError, message):
                explain_recast(self, changed, previous, copy.deepcopy(current))

    def test_no_other_end_of_a_sentence_can_be_cut(self):
        self.assertEqual(QUALIFIERS, (QUALIFIER, ' as described by NWS'))
        # The first two phrases after a comma end places of the Joplin dossier.
        for event, listed, notes, message in (
                ('joplin-2011', QUALIFIER, (', north side', ', view from the northwest', ', two miles east of town',
                                            ', Missouri', ', 2011', ', associated by the caption'),
                 'begins after a semicolon'),
                ('moore-2013', ' as described by NWS', (' as described by the report', ' as described'),
                 'ends at a semicolon or where its sentence ends')):
            spec, previous, current = self.edges[event]
            index = next(i for i, row in enumerate(spec['moved_notes']) if row[2] == listed)
            at, value, _, basis, _, count = spec['moved_notes'][index]
            for note in notes:
                row = (at, value, note, basis, 'It is ' + note.lstrip(', ') + '.', count)
                changed = {**spec,
                           'moved_notes': spec['moved_notes'][:index] + (row,) + spec['moved_notes'][index + 1:]}
                with self.subTest(note=note), self.assertRaisesRegex(AssertionError, message):
                    explain_recast(self, changed, previous, copy.deepcopy(current))

    def test_the_chronology_takes_the_phrases_of_the_dossier(self):
        spec, _, _ = self.edges['joplin-2011']
        position = EDGES['joplin-2011'][0]
        self.assertEqual([file for file, _, _ in spec['seed_files']], [CHRONOLOGY])
        # Later edges are put back first, so the count holds whatever comes after.
        self.assertEqual(seed_files_chain(self, RECAST_PROMOTIONS['joplin-2011'])[position], {CHRONOLOGY: 3})
        self.assertIsNone(WORD.search(seed_text(CHRONOLOGY)))

    def test_the_pages_hold_none_of_the_old_words(self):
        for event, page in PAGES.items():
            texts = [html.unescape((ROOT / name).read_text(encoding='utf-8')) for name in (page, 'web/coverage.html')]
            others = [text for name, doc in self.docs.items() if name != event for _, text in strings(doc)]
            for old, _, _ in self.edges[event][0]['recasts']:
                with self.subTest(page=page, phrase=old):
                    self.assertNotIn(old, texts[0])
                    if not any(old in text for text in others):
                        self.assertNotIn(old, texts[1])

    def test_the_joplin_page_says_the_satellite_note_in_the_words_of_the_dossier(self):
        place = holder(self.docs['joplin-2011'], 'media', 'nasa-joplin-aster-may30', 'place')
        note = place['basis'].split('. ', 2)[2]
        page = html.unescape((ROOT / PAGES['joplin-2011']).read_text(encoding='utf-8'))
        self.assertIn(place['reported'] + ' ' + note, page)

    def test_the_blackwell_page_places_the_trees_as_the_report_does(self):
        account = next(row for row in self.docs['blackwell-1955']['observations']
                       if row['id'] == 'blackwell-debris-directions')['account']
        page = html.unescape((ROOT / PAGES['blackwell-1955']).read_text(encoding='utf-8'))
        self.assertIn('west of the center of the Blackwell path blown eastward', account)
        self.assertIn('west of the center of the path blown eastward', page)

    def test_the_moore_page_limits_the_briarwood_photograph_as_the_dossier_does(self):
        limits = next(row for row in self.docs['moore-2013']['observations']
                      if row['id'] == 'briarwood-400-refuge-envelope')['limits']
        page = html.unescape((ROOT / PAGES['moore-2013']).read_text(encoding='utf-8'))
        for text in (limits, page):
            self.assertIn('has not been matched to Building 400 or ', text)

    def test_putting_the_notes_back_gives_the_version_before(self):
        for event in EDGES:
            spec, previous, current = self.edges[event]
            back = held_notes_put_back(current, (spec,))
            with self.subTest(event=event):
                for kind in ('observations', 'media'):
                    self.assertEqual([(row['time'], row['place']) for row in back[kind]],
                                     [(row['time'], row['place']) for row in previous[kind]])


if __name__ == '__main__':
    unittest.main()
