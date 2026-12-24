"""The notes that say why a source record belongs to an event, in their reviewed words.

Each dossier lists the catalogue records that describe its tornado and gives
the basis for each. The catalogue shows the same note on the record itself.
Eleven of these notes, in five dossiers, held a semicolon or a hyphenated
compound. One exact recast edge for each dossier rewrites them.

The alias file, which holds an older wording of two of the eleven, is an input
of the archive adapter and keeps its bytes. The catalogue therefore takes every
basis from the reviewed dossier and keeps the names and sources that file holds.
"""
import copy
import json
import re
import unittest

from atlas.archive import dossiers
from atlas.publication import load_catalogue_aliases, reviewed_catalogue_aliases
from recast_continuation_support import BASIS, RECAST_PROMOTIONS, ROOT, canonical, explain_recast, recast_chain

# The place of each edge in the chain of its event, and the records whose note it rewrites.
EDGES = {
    'joplin-2011': (2, {'ncei:296617'}),
    'blackwell-1955': (3, {'ncei:10096417'}),
    'greensburg-2007': (1, {'ncei:35934', 'ncei:35937'}),
    'moore-2013': (1, {'ncei:451537', 'ncei:451572'}),
    'udall-1955': (2, {'ncei:10096418', 'ncei:10027629', 'ncei:10027630', 'ncei:10027631', 'ncei:10027632'}),
}
ASSOCIATIONS = 17
COMPOUND = re.compile(r'\b[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+\b')
# The tornado is named for two towns, and the highway keeps its number.
KEPT = {'Newcastle-Moore', 'I-44'}


def bases(doc):
    return {record['id']: record['basis'] for record in doc['records']}


class AssociationBasesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.index = json.loads((ROOT / 'web/catalogue/index.json').read_bytes())
        cls.aliases = json.loads((ROOT / 'research/record-aliases.json').read_text(encoding='utf-8'))

    def setUp(self):
        # Counted from the end of each chain, so the positions hold whatever newer edges come later.
        self.edges = {}
        for event, (position, _) in EDGES.items():
            chain = recast_chain(self, self.docs[event])
            self.edges[event] = (RECAST_PROMOTIONS[event][position], chain[-1 - position][0], chain[-2 - position][0])

    def test_each_edge_changes_association_notes_and_nothing_else(self):
        for event, (_, identities) in EDGES.items():
            spec, previous, current = self.edges[event]
            with self.subTest(event=event):
                self.assertEqual((canonical(previous), canonical(current)), (spec['previous'], spec['current']))
                paths, _ = explain_recast(self, spec, previous, copy.deepcopy(current))
                self.assertEqual({(path[0], path[2]) for path in paths}, {('records', 'basis')})
                self.assertEqual({previous['records'][path[1]]['id'] for path in paths}, identities)
                self.assertEqual(len(paths), spec['strings'])
                for key in ('prose_paths', 'held_notes', 'seed_files', 'input_parts'):
                    self.assertNotIn(key, spec)
                basis = current['provenance']['publication_review']['basis']
                self.assertTrue(basis.startswith(BASIS))
                self.assertIsNone(re.search('[;–—]', basis))

    def test_every_note_reads_without_a_semicolon_or_a_compound(self):
        notes = {identity: basis for doc in self.docs.values() for identity, basis in bases(doc).items()}
        self.assertEqual(len(notes), ASSOCIATIONS)
        for identity, basis in notes.items():
            with self.subTest(record=identity):
                self.assertIsNone(re.search('[;–—]', basis))
                self.assertLessEqual(set(COMPOUND.findall(basis)), KEPT)

    def test_the_numbers_of_the_five_dossiers_stand(self):
        number = re.compile(r'\d+(?:[:.,]\d+)*')
        for event in EDGES:
            _, previous, current = self.edges[event]
            before, after = bases(previous), bases(current)
            self.assertEqual(list(before), list(after))
            for identity in before:
                with self.subTest(record=identity):
                    self.assertEqual(number.findall(before[identity]), number.findall(after[identity]))

    def test_the_catalogue_shows_the_note_of_the_reviewed_dossier(self):
        files = {row['id']: row['detail_file'] for row in self.index['records']}
        aliases = load_catalogue_aliases(ROOT)
        checked = 0
        for event, doc in self.docs.items():
            for identity, basis in bases(doc).items():
                with self.subTest(event=event, record=identity):
                    detail = json.loads((ROOT / 'web/catalogue' / files[identity]).read_bytes())[identity]
                    self.assertEqual(detail['curation'], aliases[identity])
                    self.assertEqual(detail['curation']['basis'], basis)
                    checked += 1
        self.assertEqual(checked, ASSOCIATIONS)

    def test_the_alias_file_still_gives_its_names_and_sources(self):
        links = json.loads((ROOT / 'research/catalogue-dossier-links.json').read_text(encoding='utf-8'))
        events = json.loads((ROOT / 'exhibits/events.json').read_text(encoding='utf-8'))
        docs = list(self.docs.values())
        first = reviewed_catalogue_aliases(self.aliases, links, events, docs)
        # Another note in the alias file changes nothing the catalogue shows.
        reworded = copy.deepcopy(self.aliases)
        for annotation in reworded.values():
            annotation['basis'] = 'Another note.'
        self.assertEqual(reviewed_catalogue_aliases(reworded, links, events, docs), first)
        # Another source or name there still reaches the catalogue.
        named = copy.deepcopy(self.aliases)
        named['ncei:10096417']['sources'] = ['https://www.weather.gov/oun/']
        named['ncei:10096417']['names'] = ['Another name']
        shown = reviewed_catalogue_aliases(named, links, events, docs)['ncei:10096417']
        self.assertEqual(shown['sources'], ['https://www.weather.gov/oun/'])
        self.assertIn('Another name', shown['names'])
        self.assertEqual(shown['basis'], bases(self.docs['blackwell-1955'])['ncei:10096417'])

    def test_a_change_the_edge_does_not_name_is_refused(self):
        spec, previous, current = self.edges['udall-1955']
        named, only = 'with the named phrases replaced', 'changes only the phrases it names'

        def note(old, new, position=0):
            def change(doc):
                record = doc['records'][position]
                self.assertIn(old, record['basis'])
                record['basis'] = record['basis'].replace(old, new)
            return change

        def status(doc):
            doc['records'][0]['status'] = 'proposed'

        changes = {
            'an old semicolon put back': (note('separate, and no UTC', 'separate; no UTC'), named),
            'another length': (note('56.4 miles', '56.5 miles'), named),
            'another wording of a named phrase': (note('the discrepancy is retained', 'it is retained'), named),
            'another status': (status, only),
        }
        for label, (change, message) in changes.items():
            with self.subTest(change=label):
                successor = copy.deepcopy(current)
                change(successor)
                with self.assertRaisesRegex(AssertionError, message):
                    explain_recast(self, spec, previous, successor)


if __name__ == '__main__':
    unittest.main()
