"""The four Tuscaloosa panels whose reported place was the museum's own view of the scene.

The caption of the figure gives another place, and the second edge of the
dossier corrects the four rows. The value before was a description of what
stands in front of the tornado, so the basis note gains a sentence that calls it
the setting of the view. That sentence keeps every word of the value but the two
the edge names. The same edge gives a capital letter to the sentences that began
in lower case and rewords a few other notes.

research/corrected-places-tuscaloosa-2026-12-26.md quotes the caption. No test
here reads the paper. tests/test_corrected_places.py holds the rule itself.
"""
import copy
import re
import unittest

from atlas.archive import dossiers
from recast_continuation_support import (BASIS, RECAST_PROMOTIONS, ROOT, SETTING, VIEW_SETTING, canonical,
                                         explain_recast, held_notes_put_back, keeps_the_setting, recast_chain,
                                         recast_history_changes)

EVENT = 'tuscaloosa-birmingham-2011'
POSITION = 1
RECORD = ROOT / 'research/corrected-places-tuscaloosa-2026-12-26.md'
PANELS = tuple('rosolowski-2022-panel-' + letter for letter in 'abcd')
VIEWPOINT = 'rosolowski-2022-reported-viewpoint'
# A word in lower case after a mark that ends a sentence, with the word before it.
LOWER = re.compile(r'(\S+[.?!]["\u201d\')]*) ([a-z][\w-]*)')
# The ones that begin no sentence: they follow a clock label, an initial or a quoted map label, or begin a link.
NO_SENTENCE = {('p.m.', word) for word in ('on', 'in', 'to', 'for', 'bell')} | {
    ('W.', 'van'), ('Surge?\u201d', 'remains')}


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


def row(doc, identity, kind='observations'):
    return next(item for item in doc[kind] if item['id'] == identity)


class TuscaloosaCorrectedPlaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        newest = next(doc for doc in dossiers(ROOT) if doc['id'] == EVENT)
        chain = recast_chain(unittest.TestCase(), newest)
        cls.spec = RECAST_PROMOTIONS[EVENT][POSITION]
        # Counted from the start of the chain, so the positions hold whatever newer edges come later.
        cls.current, cls.previous = chain[-1 - POSITION - 1][0], chain[-1 - POSITION][0]
        cls.record = RECORD.read_text(encoding='utf-8')

    def quoted(self, label):
        found = re.search(r'^' + re.escape(label) + r'\n\n> (.*)\n', self.record, re.M)
        self.assertIsNotNone(found, label)
        return found[1]

    def test_the_edge_corrects_four_places_and_rewrites_34_strings(self):
        self.assertEqual((canonical(self.previous), canonical(self.current)),
                         (self.spec['previous'], self.spec['current']))
        paths, _ = explain_recast(self, self.spec, self.previous, copy.deepcopy(self.current))
        places = [path for path in paths if path[-1] == 'reported']
        self.assertEqual((len(places), len(paths) - len(places)), (4, 34))
        self.assertEqual([self.previous['observations'][path[1]]['id'] for path in places], list(PANELS))
        changes = recast_history_changes(self.previous, paths)
        self.assertEqual({field for change in changes for field in change['fields']},
                         {'access', 'basis', 'limits', 'locator', 'place', 'review', 'revision', 'time'})
        basis = self.current['provenance']['publication_review']['basis']
        self.assertTrue(basis.startswith(BASIS + 'This version corrects the reported place of four observations'))
        self.assertIn(' rewords %d phrases in %d strings. ' % (
            sum(count for _, _, count in self.spec['recasts']), len(paths) - len(places)), basis)

    def test_every_other_place_keeps_its_value_role_and_coordinates(self):
        for kind in ('observations', 'media'):
            for before, after in zip(self.previous[kind], self.current[kind]):
                with self.subTest(row=before['id']):
                    held = ('role', 'coordinates') if before['id'] in PANELS else ('role', 'coordinates', 'reported')
                    self.assertEqual({key: after['place'][key] for key in held},
                                     {key: before['place'][key] for key in held})
        self.assertEqual(row(self.current, VIEWPOINT)['place'], row(self.previous, VIEWPOINT)['place'])

    def test_the_record_quotes_the_caption_and_both_values(self):
        source = re.search(r'^Source `([\w-]+)`, <(\S+)>', self.record, re.M).groups()
        self.assertEqual(re.findall(r'^Observations (.*)\.$', self.record, re.M),
                         [', '.join(f'`{name}`' for name in PANELS)])
        caption = words(self.quoted('The source gives'))
        for name in PANELS:
            with self.subTest(row=name):
                before, after = row(self.previous, name), row(self.current, name)
                self.assertEqual((after['source_id'], row(self.current, source[0], 'sources')['url']), source)
                self.assertEqual(before['place']['reported'], self.quoted('The value before'))
                self.assertEqual(after['place']['reported'], self.quoted('The value now'))
                self.assertEqual(before['place']['basis'], self.quoted('The basis note before'))
                self.assertEqual(after['place']['basis'], before['place']['basis'] + ' '
                                 + self.quoted('The sentences the basis note gains'))
                self.assertIsNone(after['place']['coordinates'])
                self.assertIn(' '.join(words(after['place']['reported'])), ' '.join(caption))
        for name in ('road', 'roadside', 'parking', 'lot'):
            self.assertNotIn(name, caption)

    def test_a_sentence_keeps_the_view_it_calls_a_setting(self):
        _, _, value, _, _, sentence = self.spec['corrected_places'][0]
        left = self.spec['setting_left']
        self.assertTrue(keeps_the_setting(sentence, value, left))
        self.assertTrue(keeps_the_setting(SETTING + 'Kiowa County. The page names none.', 'Kiowa County'))
        for label, (text, old, words_left) in {
            'a word of the view gone': (sentence.replace('roadside or ', ''), value, left),
            'a view that is denied': (sentence.replace('a roadside or', 'no roadside and no'), value, left),
            'a view with a place added': (
                sentence.replace('parking lot. The', 'parking lot in Birmingham. The'), value, left),
            'the words in another order': (
                sentence.replace('a roadside or parking lot. The', 'a parking lot or roadside. The'), value, left),
            'every word left out but the view': (
                VIEW_SETTING + 'a street. The caption names none.', value, left + ('roadside', 'parking', 'lot')),
            'a word that stands in the second sentence alone': (
                VIEW_SETTING + 'a roadside. The caption names no parking lot.', value, left),
            'another beginning': (sentence.replace('supplies', 'keeps'), value, left),
            'a sentence that calls it no setting': (sentence.removeprefix(VIEW_SETTING), value, left),
            'nothing left of the view': (
                VIEW_SETTING + 'a. The caption names none.', value, left + ('roadside', 'parking', 'lot')),
            'the setting of the tornado in its place': (
                sentence.replace('of the view', 'of the tornado, a view'), value, left),
            'no word named as left out': (sentence, value, ()),
            'one of the two not named': (sentence, value, left[:1]),
            'a word named that the value does not hold': (sentence, value, left + ('road',)),
            'a word named that the sentence still holds': (sentence, value, left + ('lot',)),
            'the setting of a tornado cut short': (SETTING + 'Kiowa. The page names none.', 'Kiowa County', ()),
        }.items():
            with self.subTest(sentence=label):
                self.assertFalse(keeps_the_setting(text, old, words_left))

    def test_a_correction_the_edge_does_not_name_is_refused(self):
        def place(identity, **values):
            return lambda doc: row(doc, identity)['place'].update(values)

        basis = row(self.current, PANELS[1])['place']['basis']
        changes = {
            'another value': (place(PANELS[1], reported='Just north of the observer'), 'is the value the edge names'),
            'the value before put back': (place(PANELS[1], reported=row(self.previous, PANELS[1])['place']['reported']),
                                          'is the value the edge names'),
            'a basis note without its last sentence': (
                place(PANELS[1], basis=basis.removesuffix(' The caption names no road and no parking lot.')),
                'says what the museum supplies'),
            'the camera position': (place(VIEWPOINT, reported='33.2°N, 87.5°W'), 'changes only the phrases it names'),
            'an event time beside its phrase': (
                lambda doc: row(doc, 'damage-reading-limits')['time'].update(
                    event=row(doc, 'damage-reading-limits')['time']['event'].replace('April 27', 'April 28')),
                'with the named phrases replaced'),
        }
        for label, (change, message) in changes.items():
            with self.subTest(change=label):
                successor = copy.deepcopy(self.current)
                change(successor)
                with self.assertRaisesRegex(AssertionError, message):
                    explain_recast(self, self.spec, self.previous, successor)

    def test_putting_the_corrections_back_gives_the_older_places(self):
        restored = held_notes_put_back(self.current, (self.spec,))
        for name in PANELS:
            with self.subTest(row=name):
                self.assertEqual(row(restored, name)['place'], row(self.previous, name)['place'])

    def test_no_sentence_begins_in_lower_case(self):
        # An edge cannot change the provenance, so its notes are left out.
        def found(doc):
            hits = [(path, match.groups()) for path, text in strings(doc) if path[0] != 'provenance'
                    for match in LOWER.finditer(text)]
            exempt = {pair for _, pair in hits if pair in NO_SENTENCE or pair[1] == 'https'}
            self.assertLessEqual(NO_SENTENCE, exempt)
            return [(path, pair) for path, pair in hits if pair not in exempt]

        before = found(self.previous)
        self.assertEqual((len(before), len({path for path, _ in before})), (24, 23))
        self.assertEqual(sum(path[-1] == 'event' for path, _ in before), 8)
        self.assertEqual(found(self.current), [])


if __name__ == '__main__':
    unittest.main()
