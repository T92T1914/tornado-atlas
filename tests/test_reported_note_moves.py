"""The notes that stood after a reported value, and the basis note they stand in now.

A dossier row gives the time and the place its source reports, each in a field
named reported, and no wording recast may change such a value. In 22 strings of
five dossiers a note of the museum's own followed the value. One edge for each
dossier moves the note into the basis note beside the value. The value keeps
its bytes up to the note, and a clock that held no basis note begins one.

research/reported-value-notes-2026-12-25.md sorts each string against its
source. These tests hold the record to the versions, hold each value to its
older bytes, read every basis note of the new versions for a semicolon and
show that a move the edge does not name is refused.
"""
import copy
import html
import json
import re
import unittest

from atlas.archive import dossiers
from recast_continuation_support import (BASIS, RECAST_PROMOTIONS, ROOT, canonical, explain_recast, held_fields,
                                         held_notes_put_back, moved_note_basis, recast_chain,
                                         recast_history_changes)

RECORD = ROOT / 'research/reported-value-notes-2026-12-25.md'
# The place of each edge in the chain of its event, the notes it moves and the other strings it rewrites.
EDGES = {
    'joplin-2011': (3, 5, 0),
    'blackwell-1955': (4, 1, 0),
    'greensburg-2007': (2, 14, 2),
    'moore-2013': (2, 1, 0),
    'udall-1955': (3, 1, 0),
}
# The record also holds the values of this dossier, which its first wording recast sorted in a version of its own.
FIRST_RECAST = 'tuscaloosa-birmingham-2011'
# Each of these semicolons separates two things the source reports, so the value keeps it.
SEMICOLONS_KEPT = {
    ('joplin-2011', 'nist-rain-obscured-visual-confirmation', 'time/publication'):
        'May 21, 2021, article publication; December 9, 2021 update',
    ('joplin-2011', 'barbe-joplin-temporary-care-phases', 'time/event'):
        'May 29, 2011 setup bound; mid-August and early October with contextual year 2011; April 15 with inferred '
        'year 2012.',
    ('joplin-2011', 'mercy-joplin-temporary-care-phases', 'time/event'):
        'May 28, 2011; August 2011 with month precision; 2012 with year precision.',
    ('blackwell-1955', 'blackwell-tonkawa-barograph', 'place'):
        'Barograph at Tonkawa; a funnel was reported about one mile east of town.',
    ('moore-2013', 'moore-response-weather-support', 'time/event'):
        'After the May 20, 2013 tornado; on-site support from the following Tuesday through Saturday.',
}
KINDS = {'observation': 'observations', 'observations': 'observations', 'media item': 'media', 'media items': 'media'}
PLACE = re.compile(r'^Dossier `([\w-]+)`, (observations?|media items?) ((?:`[\w-]+`(?:, )?)+), field `([\w/]+)`\.$',
                   re.M)
LABELS = ('The string before', 'The value now', 'The basis note now', 'The basis note before',
          'The value, kept whole')


def strings(value, path=()):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from strings(child, path + (key,))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from strings(child, path + (index,))
    elif isinstance(value, str):
        yield path, value


def holder(doc, kind, identity, field):
    """The place or the clock of one row."""
    value = next(row for row in doc[kind] if row['id'] == identity)
    for key in field.split('/'):
        value = value[key]
    return value


def entries(text):
    """Each entry of the record: the places it names and the quotation under each of its labels."""
    for block in re.split(r'^### ', text, flags=re.M)[1:]:
        block = re.split(r'^## ', block, flags=re.M)[0]
        places = [(event, KINDS[kind], identity, field) for event, kind, names, field in PLACE.findall(block)
                  for identity in re.findall(r'`([\w-]+)`', names)]
        quoted = {}
        for label in LABELS:
            found = re.findall(r'^' + re.escape(label) + r'\n\n> (.*)$', block, flags=re.M)
            assert len(found) <= 1, (label, block[:60])
            if found:
                quoted[label] = found[0]
        yield block.splitlines()[0], places, quoted


class ReportedNoteMoveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.record = RECORD.read_text(encoding='utf-8')
        # Counted from the start of each chain, so the positions hold whatever newer edges come later.
        case, cls.edges = unittest.TestCase(), {}
        for event, (position, _, _) in EDGES.items():
            chain = recast_chain(case, cls.docs[event])
            cls.edges[event] = (RECAST_PROMOTIONS[event][position], chain[-1 - position][0], chain[-2 - position][0])
        chain = recast_chain(case, cls.docs[FIRST_RECAST])
        cls.first = (chain[-1][0], chain[-2][0])

    def test_each_edge_moves_its_notes_and_changes_nothing_else(self):
        for event, (_, moves, others) in EDGES.items():
            spec, previous, current = self.edges[event]
            with self.subTest(event=event):
                self.assertEqual((canonical(previous), canonical(current)), (spec['previous'], spec['current']))
                paths, _ = explain_recast(self, spec, previous, copy.deepcopy(current))
                moved = [path for path in paths if path[-1] == 'reported']
                self.assertEqual((len(moved), len(paths) - len(moved)), (moves, others))
                self.assertEqual(sum(count for *_, count in spec['moved_notes']), moves)
                self.assertEqual(spec['strings'], others)
                self.assertLessEqual({path[0] for path in paths}, {'observations', 'media'})
                self.assertLessEqual({field for row in recast_history_changes(previous, paths)
                                      for field in row['fields']}, {'time', 'place'})
                for key in ('prose_paths', 'seed_files', 'input_parts', 'first_review'):
                    self.assertNotIn(key, spec)
                basis = current['provenance']['publication_review']['basis']
                self.assertTrue(basis.startswith(BASIS))
                self.assertIsNone(re.search('[;–—]', basis))

    def test_a_reported_value_keeps_its_bytes_up_to_the_note(self):
        for event, (_, moves, _) in EDGES.items():
            spec, previous, current = self.edges[event]
            notes = {value + note: value for _, value, note, _, _, _ in spec['moved_notes']}
            before = {path: text for path, text in strings(previous) if 'reported' in path}
            after = {path: text for path, text in strings(current) if 'reported' in path}
            with self.subTest(event=event):
                self.assertEqual(list(before), list(after))
                changed = [path for path in before if before[path] != after[path]]
                self.assertEqual(len(changed), moves)
                for path in changed:
                    # The newer value is the older one cut where the note began. No byte before the cut differs.
                    self.assertEqual(path[-1], 'reported')
                    self.assertEqual(after[path], notes[before[path]])
                    self.assertTrue(before[path].startswith(after[path]) and len(after[path]) < len(before[path]))

    def test_no_basis_note_of_the_new_versions_holds_a_semicolon(self):
        for event in EDGES:
            _, previous, current = self.edges[event]
            notes = [text for path, text in strings(current) if path[-1] == 'basis']
            under = [text for path, text in strings(current)
                     if path[-1] == 'basis' and {'time', 'place'} & set(path)]
            with self.subTest(event=event):
                self.assertTrue(under)
                for text in notes:
                    self.assertIsNone(re.search('[;–—]', text), text)
                # The notes are prose, each closed by a full stop.
                for text in under:
                    self.assertRegex(text, r'\S\.\Z')

    def test_the_semicolons_that_stay_separate_what_the_source_reports(self):
        found = {}
        for event in EDGES:
            current = self.edges[event][2]
            for kind in ('observations', 'media'):
                for row in current[kind]:
                    for path, text in strings({'time': row['time'], 'place': row['place']}):
                        if path[-1] == 'reported' and ';' in text:
                            found[event, row['id'], '/'.join(path[:-1])] = text
        self.assertEqual(found, SEMICOLONS_KEPT)
        self.assertEqual(sum(text.count(';') for text in found.values()), 7)

    def test_the_sort_record_quotes_each_version(self):
        counted, later = {'moved': 0, 'whole': 0, 'basis': 0}, {'moved': 0, 'whole': 0, 'basis': 0}
        for title, places, quoted in entries(self.record):
            self.assertTrue(places, title)
            for event, kind, identity, field in places:
                # The Tuscaloosa entries belong to the first recast of that dossier. That edge also rewords basis
                # notes, so a value that stays whole is held to its own words and not to the note beside it.
                first = event == FIRST_RECAST
                previous, current = self.first if first else self.edges[event][1:]
                tally = later if first else counted
                old, new = holder(previous, kind, identity, field), holder(current, kind, identity, field)
                with self.subTest(entry=title, row=identity):
                    if 'The value, kept whole' in quoted:
                        self.assertEqual(set(quoted), {'The value, kept whole'})
                        self.assertEqual(old['reported'], quoted['The value, kept whole'])
                        self.assertEqual(new['reported'] if first else new, old['reported'] if first else old)
                        tally['whole'] += 1
                    elif 'The string before' in quoted:
                        self.assertEqual(set(quoted), {'The string before', 'The value now', 'The basis note now'})
                        self.assertEqual(old['reported'], quoted['The string before'])
                        self.assertEqual(new['reported'], quoted['The value now'])
                        self.assertEqual(new['basis'], quoted['The basis note now'])
                        tally['moved'] += 1
                    else:
                        self.assertEqual(set(quoted), {'The basis note before', 'The basis note now'})
                        self.assertEqual((old['basis'], new['basis']),
                                         (quoted['The basis note before'], quoted['The basis note now']))
                        self.assertEqual(new['reported'], old['reported'])
                        tally['basis'] += 1
        self.assertEqual(counted, {'moved': 22, 'whole': 2, 'basis': 2})
        self.assertEqual(later, {'moved': 5, 'whole': 1, 'basis': 0})
        self.assertEqual(counted['moved'], sum(moves for _, moves, _ in EDGES.values()))

    def test_putting_the_notes_back_gives_the_version_before(self):
        for event in EDGES:
            spec, previous, current = self.edges[event]
            restored = held_notes_put_back(current, (spec,))
            for kind in ('sources', 'observations', 'media'):
                for back, before in zip(restored[kind], previous[kind]):
                    with self.subTest(event=event, row=before['id']):
                        self.assertEqual(held_fields(back), held_fields(before))
            # The newest dossier goes back the same way through every edge that came later.
            newest = held_notes_put_back(self.docs[event])
            for kind in ('observations', 'media'):
                for row in newest[kind]:
                    for path, text in strings({'time': row['time'], 'place': row['place']}):
                        if path[-1] == 'reported':
                            self.assertEqual(text, holder(previous, kind, row['id'], '/'.join(path[:-1]))['reported'])

    def test_the_joplin_page_says_the_satellite_note_in_the_words_of_the_dossier(self):
        place = holder(self.docs['joplin-2011'], 'media', 'nasa-joplin-aster-may30', 'place')
        page = html.unescape((ROOT / 'web/joplin.html').read_text(encoding='utf-8'))
        shown = re.findall(r'data-photo-location="([^"]*)"', page)
        note = place['basis'].split('. ')[-1]
        self.assertEqual(sum(text.endswith(place['reported'] + ' ' + note) for text in shown), 1)

    def test_a_move_the_edge_does_not_name_is_refused(self):
        spec, previous, current = self.edges['udall-1955']
        at, value, note, basis, sentence, count = spec['moved_notes'][0]
        position = next(index for index, row in enumerate(current['observations'])
                        if (row['place']['reported'], row['place']['basis']) == (value, basis + ' ' + sentence))
        other = next(index for index, row in enumerate(current['observations']) if index != position)

        def place(doc, index=position):
            return doc['observations'][index]['place']

        def reported(text):
            return lambda doc: place(doc).update(reported=text)

        def noted(text):
            return lambda doc: place(doc).update(basis=text)

        def elsewhere(doc):
            # Another row loses the end of its reported place into its basis note, which no edge names.
            target = place(doc, other)
            words = target['reported']
            target.update(reported=words[:len(words) // 2], basis=target['basis'] + ' ' + words[len(words) // 2:])

        loses = 'loses only the named note'
        gains = 'gains the moved sentence'
        changes = {
            'the value takes another word': (reported('Udall, Cowley County, Kansas'), loses),
            'the value keeps its note': (reported(value + note), loses),
            'the value loses a word as well': (reported('Udall'), loses),
            'the basis note loses its older words': (noted(sentence), gains),
            'the basis note says the moved sentence in other words': (
                noted(basis + ' Individual objects are not located in Atlas.'), gains),
            'the basis note takes a second sentence': (noted(basis + ' ' + sentence + ' Nothing else.'), gains),
            'another row moves a note': (elsewhere, 'changes only the phrases it names'),
        }
        for label, (change, message) in changes.items():
            with self.subTest(change=label):
                successor = copy.deepcopy(current)
                change(successor)
                with self.assertRaisesRegex(AssertionError, message):
                    explain_recast(self, spec, previous, successor)

    def test_a_move_has_to_be_named_exactly(self):
        spec, previous, current = self.edges['udall-1955']
        at, value, note, basis, sentence, count = spec['moved_notes'][0]

        def named(*move):
            return {**spec, 'moved_notes': (move,)}

        specs = {
            'a move out of a record note': (
                named(('records', '*'), value, note, basis, sentence, count), 'of a place or a clock'),
            'a move out of an alignment': (
                named(('observations', '*', 'time', 'alignment'), value, note, basis, sentence, count),
                'of a place or a clock'),
            'a sentence with a semicolon': (
                named(at, value, note, basis, sentence.replace(' remain', '; they remain'), count),
                'no semicolon'),
            'a sentence without the name the note held': (
                named(at, value, note, basis, 'Individual objects remain unlocated.', count), 'keeps every name'),
            'a sentence with a number the note did not hold': (
                named(at, value, note, basis, 'All 3 individual objects remain unlocated in Atlas.', count),
                'keeps every number'),
            'a sentence that is a single word': (named(at, value, note, basis, 'Unlocated.', count), 'of prose'),
            'a sentence that drops the denial': (
                named(at, value, note, basis, 'Individual objects are located in Atlas.', count),
                'keeps every denial'),
            'a sentence with a dash': (
                named(at, value, note, basis, 'Individual objects \u2014 all of them \u2014 remain unlocated in Atlas.',
                      count), 'no dash'),
            'a sentence with a hyphen for a dash': (
                named(at, value, note, basis, 'Individual objects - all of them - remain unlocated in Atlas.', count),
                'no dash'),
            'a value cut inside its clause': (
                named(at, 'Udall,', ' Kansas' + note, basis, sentence, count), 'where its sentence ends'),
            'a note that begins inside a word': (
                named(at, value[:-1], value[-1:] + note, basis, sentence, count), 'after a semicolon'),
            'a count of two': (named(at, value, note, basis, sentence, count + 1), 'exactly as often'),
            'another basis note before': (
                named(at, value, note, basis + ' More.', sentence, count), 'the one the edge names'),
            'no move at all': ({**spec, 'moved_notes': ()}, 'keeps every key|changes only the phrases'),
        }
        for label, (changed, message) in specs.items():
            with self.subTest(spec=label):
                with self.assertRaisesRegex(AssertionError, message):
                    explain_recast(self, changed, previous, copy.deepcopy(current))
        # A clock that held no basis note begins one, and without the move the new key is refused.
        spec, previous, current = self.edges['joplin-2011']
        self.assertEqual(sum(basis is None for _, _, _, basis, _, _ in spec['moved_notes']), 4)
        self.assertEqual(moved_note_basis(None, 'One sentence here.'), 'One sentence here.')
        with self.assertRaisesRegex(AssertionError, 'keeps every key'):
            explain_recast(self, {**spec, 'moved_notes': spec['moved_notes'][1:]}, previous, copy.deepcopy(current))
        # A clock the edge does not name cannot gain one either.
        successor = copy.deepcopy(current)
        clock = next(row['time']['event'] for row in successor['observations']
                     if isinstance(row['time']['event'], dict) and 'basis' not in row['time']['event'])
        clock['basis'] = 'A note no edge names.'
        with self.assertRaisesRegex(AssertionError, 'keeps every key'):
            explain_recast(self, spec, previous, successor)

    def test_the_seal_on_a_reported_value_still_holds(self):
        # A phrase replacement cannot reach a reported value. The value tried here stands in one place of the
        # dossier and is not one the edge moves, so the move rule has nothing to say and the seal alone
        # refuses it.
        spec, previous, current = self.edges['udall-1955']
        whole = json.dumps(previous, ensure_ascii=False)
        successor = copy.deepcopy(current)
        place = next(row['place'] for row in successor['observations'] if ' ' in row['place']['reported']
                     and whole.count(json.dumps(row['place']['reported'], ensure_ascii=False)[1:-1]) == 1)
        old = place['reported']
        self.assertNotIn(old, [value + note for _, value, note, *_ in spec['moved_notes']])
        place['reported'] = old + ' area'
        recast = {**spec, 'recasts': ((old, old + ' area', 1),), 'strings': 1}
        with self.assertRaisesRegex(AssertionError, 'cannot change a time, a place, a status or a role'):
            explain_recast(self, recast, previous, copy.deepcopy(successor))
        # Naming the place as a held note does not open it.
        named = {**recast, 'held_notes': (('observations', '*', 'place', 'reported'),)}
        with self.assertRaisesRegex(AssertionError, 'under a held key that is not sealed'):
            explain_recast(self, named, previous, copy.deepcopy(successor))

if __name__ == '__main__':
    unittest.main()
