"""Reported places that did not match their own source, and the edge that corrects each one.

A dossier row gives the place its source reports in a field named reported. In
five Greensburg rows the value gave the two counties of the event, and the
source of the row names one of them or neither. One edge corrects the five. It
names each row with the value before, the value now and the sentence its basis
note gains. That sentence gives the value before as the setting of the tornado,
which the museum supplies. The same edge rewrites the last sentences of the
dossier that held a form of the word registered.

research/corrected-places-2026-12-26.md quotes the source of every value now.
These tests hold the record to the version and the words of every value to the
quotation above it. No test here reads a source. They also show that a change
the edge does not name is refused.
"""
import copy
import re
import unittest

from atlas.archive import dossiers
from recast_continuation_support import (BASIS, RECAST_PROMOTIONS, ROOT, SETTING, canonical, explain_recast,
                                         held_fields, held_notes_put_back, recast_chain, recast_history_changes)

EVENT = 'greensburg-2007'
POSITION = 3
RECORD = ROOT / 'research/corrected-places-2026-12-26.md'
COUNTIES = 'Comanche and Kiowa Counties, Kansas'
LABELS = ('The source gives', 'The value now', 'The sentences the basis note gains')
# The source of each row, and which of the two counties of the event it names.
NAMED = {
    'warning-sequence': ('nws-ddc-2017', {'Kiowa'}),
    'tornado-emergency-example': ('nws-warning-example-2010', {'Kiowa'}),
    'city-count-scope': ('city-greensburg-2007', set()),
    'epa-response': ('epa-greensburg-response', {'Kiowa'}),
    'recovery-views': ('nws-ddc-recovery-gallery', set()),
}
JOINING = {'and'}


def words(text):
    return re.findall(r'[a-z0-9]+', text.lower())


def strings(value, path=()):
    if isinstance(value, dict):
        for key, child in value.items():
            yield from strings(child, path + (key,))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from strings(child, path + (index,))
    elif isinstance(value, str):
        yield path, value


def entries(text):
    """Each row the record corrects: its id, the source it names and the quotations under each label."""
    section = text.split('\n## The five rows\n')[1].split('\n## ')[0]
    for block in section.split('\n### ')[1:]:
        quoted = {}
        for label in LABELS:
            found = re.search(r'^' + re.escape(label) + r'\n\n((?:> .*\n(?:\n(?=> ))?)+)', block, re.M)
            quoted[label] = re.findall(r'^> (.*)$', found[1], re.M)
        yield re.match(r'`([\w-]+)`', block)[1], re.search(r'^Source `([\w-]+)`, <(\S+)>', block, re.M).groups(), quoted


class CorrectedPlaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.newest = next(doc for doc in dossiers(ROOT) if doc['id'] == EVENT)
        chain = recast_chain(unittest.TestCase(), cls.newest)
        cls.spec = RECAST_PROMOTIONS[EVENT][POSITION]
        # Counted from the start of the chain, so the positions hold whatever newer edges come later.
        cls.current, cls.previous = chain[-1 - POSITION - 1][0], chain[-1 - POSITION][0]
        cls.record = RECORD.read_text(encoding='utf-8')

    def row(self, doc, identity):
        return next(row for row in doc['observations'] if row['id'] == identity)

    def test_the_edge_corrects_five_places_and_rewrites_17_strings(self):
        self.assertEqual((canonical(self.previous), canonical(self.current)),
                         (self.spec['previous'], self.spec['current']))
        paths, _ = explain_recast(self, self.spec, self.previous, copy.deepcopy(self.current))
        places = [path for path in paths if path[-1] == 'reported']
        self.assertEqual((len(places), len(paths) - len(places)), (5, 17))
        self.assertEqual({self.previous['observations'][path[1]]['id'] for path in places}, set(NAMED))
        changes = recast_history_changes(self.previous, paths)
        self.assertEqual({row['id'] for row in changes if 'place' in row['fields']}, set(NAMED))
        self.assertEqual({field for row in changes for field in row['fields']}, {'place', 'review', 'limits'})
        basis = self.current['provenance']['publication_review']['basis']
        self.assertTrue(basis.startswith(BASIS))
        self.assertIn('It also corrects the reported place of five observations.', basis)
        # One other edge corrects a place. tests/test_tuscaloosa_corrected_places.py holds it.
        self.assertEqual([(event, index) for event, specs in RECAST_PROMOTIONS.items()
                          for index, spec in enumerate(specs) if spec.get('corrected_places')],
                         [(EVENT, POSITION), ('tuscaloosa-birmingham-2011', 1)])

    def test_every_other_reported_place_keeps_its_bytes(self):
        kept = 0
        for kind in ('observations', 'media'):
            for before, after in zip(self.previous[kind], self.current[kind]):
                with self.subTest(row=before['id']):
                    if before['id'] in NAMED:
                        self.assertEqual(before['place']['reported'], COUNTIES)
                        self.assertNotEqual(after['place']['reported'], COUNTIES)
                        self.assertEqual({key: after['place'][key] for key in ('role', 'coordinates')},
                                         {key: before['place'][key] for key in ('role', 'coordinates')})
                        self.assertIsNone(after['place']['coordinates'])
                    else:
                        self.assertEqual(after['place'], before['place'])
                        kept += 1
        self.assertEqual(kept, 11)

    def test_the_record_quotes_the_source_of_every_value_now(self):
        found = {identity: (source, quoted) for identity, source, quoted in entries(self.record)}
        self.assertEqual(set(found), set(NAMED))
        self.assertIn('\n> ' + COUNTIES + '\n', self.record)
        sources = {row['id']: row for row in self.current['sources']}
        for identity, ((source, address), quoted) in found.items():
            with self.subTest(row=identity):
                row = self.row(self.current, identity)
                self.assertEqual((row['source_id'], source), (NAMED[identity][0],) * 2)
                self.assertEqual(sources[source]['url'], address)
                self.assertEqual(quoted['The value now'], [row['place']['reported']])
                self.assertEqual(row['place']['basis'], self.row(self.previous, identity)['place']['basis'] + ' '
                                 + quoted['The sentences the basis note gains'][0])
                self.assertIn('\n> ' + self.row(self.previous, identity)['place']['basis'] + '\n', self.record)
                # Every word of the value stands in a quotation, and so does every place it lists, whole.
                text = [' '.join(words(quotation)) for quotation in quoted['The source gives']]
                for part in re.split(r', | and ', row['place']['reported']):
                    self.assertTrue(any(' '.join(words(part)) in quotation for quotation in text), part)
                self.assertLessEqual(set(words(row['place']['reported'])) - set(' '.join(text).split()), JOINING)

    def test_the_basis_note_says_what_the_museum_supplies(self):
        for identity, (_, counties) in NAMED.items():
            with self.subTest(row=identity):
                basis = self.row(self.current, identity)['place']['basis']
                supplied = basis.split(SETTING)[1]
                self.assertTrue(supplied.startswith(COUNTIES + '. '))
                last = supplied[len(COUNTIES) + 2:]
                quotations = ' '.join(next(quoted for name, _, quoted in entries(self.record)
                                           if name == identity)['The source gives'])
                self.assertEqual({county for county in ('Comanche', 'Kiowa')
                                  if county.upper() in quotations.upper()}, counties)
                if counties:
                    self.assertRegex(last, r'\AThe \w+ names only Kiowa County\.\Z')
                else:
                    self.assertRegex(last, r'\AThe \w+ names neither (?:county|of those two counties)\.\Z')

    def test_no_sentence_of_the_museum_holds_the_project_term(self):
        # What is left is the status value, a word of the schema and no sentence.
        # The review of this version names the term it takes out.
        left = [(path, text) for path, text in strings(self.newest) if re.search('regist', text, re.IGNORECASE)
                and path != ('provenance', 'publication_review', 'basis')]
        self.assertTrue(left)
        for path, text in left:
            with self.subTest(path='/'.join(map(str, path))):
                self.assertEqual(text, 'unregistered')
                self.assertTrue('status' in path or path == ('reconstruction', 'appearance'))
        for text in (text for _, text in strings(self.current)):
            for old, _, _ in self.spec['recasts']:
                self.assertNotIn(old, text)

    def test_putting_the_corrections_back_gives_the_version_before(self):
        restored = held_notes_put_back(self.current, (self.spec,))
        for kind in ('sources', 'observations', 'media'):
            for back, before in zip(restored[kind], self.previous[kind]):
                with self.subTest(row=before['id']):
                    self.assertEqual(held_fields(back), held_fields(before))
        # A row that holds another place is left as it is.
        other = copy.deepcopy(self.current)
        self.row(other, 'epa-response')['place']['reported'] = 'Greensburg'
        restored = held_notes_put_back(other, (self.spec,))
        self.assertEqual(self.row(restored, 'epa-response')['place']['reported'], 'Greensburg')

    def test_a_correction_the_edge_does_not_name_is_refused(self):
        def place(identity, **values):
            return lambda doc: self.row(doc, identity)['place'].update(values)

        basis = self.row(self.current, 'epa-response')['place']['basis']
        only, now = 'changes only the phrases it names', 'is the value the edge names'
        note = 'says what the museum supplies'
        changes = {
            'another value': (place('epa-response', reported='Greensburg'), now),
            'the value before put back': (place('epa-response', reported=COUNTIES), now),
            'a basis note without the sentence': (place('epa-response', basis=basis.split(' ' + SETTING)[0]), note),
            'a basis note with another county': (
                place('epa-response', basis=basis.replace('only Kiowa', 'only Comanche')), note),
            'a basis note that loses its older words': (
                place('epa-response', basis=SETTING + basis.split(SETTING)[1]), note),
            'a row the edge does not name': (place('kiowa-town-impact', reported='Greensburg'), only),
            'the basis note of such a row': (place('kiowa-town-impact', basis='Another note.'), only),
            'coordinates beside a corrected value': (
                place('epa-response', coordinates=[-99.3, 37.6]), 'keeps every JSON type'),
            'another role beside a corrected value': (place('epa-response', role='surveyed_point'), only),
            'a new field beside a corrected value': (place('epa-response', note='x'), 'keeps every key'),
            'a review that keeps the correction to itself': (
                lambda doc: doc['provenance']['publication_review'].update(
                    basis=BASIS + 'No reported value of this dossier changed.'),
                'says that a reported place is corrected'),
            'a corrected row without its place': (lambda doc: self.row(doc, 'epa-response').update(place=None),
                                                  'keeps the object that holds the place'),
        }
        for label, (change, message) in changes.items():
            with self.subTest(change=label):
                successor = copy.deepcopy(self.current)
                change(successor)
                with self.assertRaisesRegex(AssertionError, message):
                    explain_recast(self, self.spec, self.previous, successor)

    def test_a_correction_has_to_be_named_exactly(self):
        rows = self.spec['corrected_places']
        kind, identity, value, now, basis, sentence = rows[3]
        self.assertEqual(identity, 'epa-response')

        def named(**values):
            row = {'kind': kind, 'identity': identity, 'value': value, 'now': now, 'basis': basis, 'sentence': sentence}
            return {**self.spec, 'corrected_places': rows[:3] + (tuple({**row, **values}.values()),) + rows[4:]}

        specs = {
            'a row of another kind': (named(kind='sources'), 'belongs to a row that has one'),
            'a row the dossier does not have': (named(identity='epa-reply'), 'names one row of the dossier'),
            'a value that does not change': (named(now=value), 'changes the reported place'),
            'an empty value': (named(now=''), 'holds a value'),
            'a value with a space at its end': (named(now=now + ' '), 'holds a value'),
            'a value with a semicolon': (named(now='Greensburg; Kiowa County'), 'no semicolon'),
            'a sentence with a semicolon': (named(sentence=sentence.replace('. The', '; the')), 'no semicolon'),
            'a value with a dash': (named(now='Greensburg - Kiowa County'), 'no dash'),
            'a sentence that is cut off': (named(sentence=sentence[:-1]), 'explains itself in prose'),
            'a sentence that drops the value before': (
                named(sentence=SETTING + 'Kiowa County, Kansas. The profile names only Kiowa County.'),
                'a setting the museum supplies'),
            'a sentence that does not call it a setting': (
                named(sentence='The profile names only Kiowa County.'), 'a setting the museum supplies'),
            'another value before': (named(value='Kiowa County, Kansas', sentence=sentence.replace(
                COUNTIES, 'Kiowa County, Kansas')), 'names the place and the basis note it found'),
            'another basis note before': (named(basis=basis + ' More.'), 'names the place and the basis note it found'),
            'a row named twice': ({**self.spec, 'corrected_places': rows + rows[:1]}, 'the place of a row once'),
            'a row left out': ({**self.spec, 'corrected_places': rows[1:]}, 'changes only the phrases it names'),
            'no correction at all': ({key: item for key, item in self.spec.items() if key != 'corrected_places'},
                                     'changes only the phrases it names'),
        }
        for label, (spec, message) in specs.items():
            with self.subTest(spec=label):
                with self.assertRaisesRegex(AssertionError, message):
                    explain_recast(self, spec, self.previous, copy.deepcopy(self.current))


if __name__ == '__main__':
    unittest.main()
