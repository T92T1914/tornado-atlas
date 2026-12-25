"""The Joplin chronology names the dossier version whose words the warning replay shows.

The replay beside the Joplin warning chronology reads six rows of the dossier
from one retained version: the radar sequence with its source and its creator,
and two accounts of the assessment with the source they share. The file
exhibits/joplin-2011/chronology.json names that version by its file, its
digest and the digest of its bytes. The dossier was recast after the version
it named, so the replay showed older words than the dossier page.

The two files name each other. The dossier lists the chronology among its
inputs with a digest, so a version of the dossier cannot be named by the
chronology whose digest it rests on. The order is therefore fixed. The
chronology first names the newest version there is. The dossier then takes one
more version that changes no sentence and lists the new digest of the
chronology. The rows the replay reads are the same in both.

Most of these tests hold that step as it was made. They read the chronology as
this edge left it, with what every later edge of the dossier names put back, so
a later edge does not disturb them. Three tests read the chronology as it is
now. One holds the rows of the version it names to the rows of the newest
dossier. It fails when a later version changes one of those rows, and the
reference then has to move again by the same two steps. The second holds the
document to the version the chronology names. The third reads it for one
assertion, that the newest dossier lists the digest the file has now, which
holds through every later edge.
"""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from atlas.archive import digest, dossier_history, dossiers
from atlas.chronology import validate_chronology
from recast_continuation_support import (BASIS, RECAST_PROMOTIONS, ROOT, canonical, explain_recast, recast_chain,
                                         seed_files_chain, seed_files_follow, seed_text, seed_values_put_back,
                                         text_digest)

EVENT = 'joplin-2011'
FILE = 'exhibits/joplin-2011/chronology.json'
# The edge of this step, counted from the first recast edge of the dossier.
POSITION = 4
# The version the chronology named before, which the archive keeps.
NAMED_BEFORE = '7c592efa31cda80b84ceef2928fa1582b91428f1d0c05e024fa70f6c24e35d68'
NAMED_BEFORE_WIRE = '3852134271d99837893f69987a70712901c71fa29e3c874df424c78c9d5a08cd'
CONTEXTS = ('radar_context', 'reading_context')
DOCUMENT = 'docs/event-replay-packages.md'
# The fields of the six rows that the recasts between the two named versions reworded, in 15 strings.
REWORDED = {'account', 'limits', 'review', 'alt', 'locator', 'access', 'rights', 'basis'}
REFUSED = 'A recast edge changes only the phrases it names'


def strings(value, path=()):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from strings(item, path + (key,))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from strings(item, path + (index,))
    else:
        yield path, value


def rows_read(chronology, doc):
    """The rows of doc that the replay reads, each once.

    They are the radar item with its source and its creator, and each
    observation of the reading context with its source.
    """
    media, = [item for item in doc['media'] if item['id'] == chronology['radar_context']['media_id']]
    wanted = [('media', media['id']), ('sources', media['source_id']), ('creators', media['roles']['creator'])]
    for route in chronology['reading_context']['observations']:
        wanted += [('observations', route['id']), ('sources', route['source_id'])]
    found = []
    for kind, identity in dict.fromkeys(wanted):
        row, = [item for item in doc[kind] if item['id'] == identity]
        found.append(row)
    return found


def left_by(case, specs, position, file):
    """The text of a seed file as the edge at position left it, with what every later edge names put back."""
    text = seed_text(file)
    for spec in reversed(specs[position + 1:]):
        if file in [name for name, *_ in spec.get('seed_files', ())]:
            for old, new, _ in spec['recasts']:
                text = text.replace(new, old)
            text, _ = seed_values_put_back(case, spec, file, text)
    return text


class JoplinChronologyReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.specs = RECAST_PROMOTIONS[EVENT]
        cls.spec = cls.specs[POSITION]
        # Counted from the start of the chain, so the positions hold whatever newer edges come later.
        chain = recast_chain(unittest.TestCase(), cls.docs[EVENT])
        cls.current, cls.previous = chain[-2 - POSITION][0], chain[-1 - POSITION][0]
        cls.live = json.loads((ROOT / FILE).read_bytes())
        cls.text = left_by(unittest.TestCase(), cls.specs, POSITION, FILE)
        cls.chronology = json.loads(cls.text)

    def test_the_edge_follows_the_edge_before_it_and_names_no_phrase(self):
        before = self.specs[POSITION - 1]
        self.assertEqual((self.spec['previous'], self.spec['previous_index_sha256'], self.spec['previous_history_file']),
                         (before['current'], before['current_index_sha256'], before['history_file']))
        self.assertEqual((canonical(self.previous), canonical(self.current)),
                         (self.spec['previous'], self.spec['current']))
        self.assertEqual((self.spec['strings'], self.spec['recasts']), (0, ()))
        self.assertEqual([file for file, *_ in self.spec['seed_files']], [FILE])
        self.assertEqual([(file, count) for file, _, _, count in self.spec['seed_values']], [(FILE, 2)] * 3)
        self.assertTrue(self.current['provenance']['publication_review']['basis'].startswith(BASIS))
        paths, _ = explain_recast(self, self.spec, self.previous, self.current)
        self.assertEqual(paths, [])

    def test_only_the_listed_digest_separates_the_two_versions(self):
        (file, old, new), = self.spec['seed_files']
        back = copy.deepcopy(self.current)
        self.assertEqual((self.previous['provenance']['inputs'][file], back['provenance']['inputs'][file]), (old, new))
        self.assertEqual(text_digest(self.text), new)
        back['provenance']['inputs'][file] = old
        back['provenance']['publication_review'] = self.previous['provenance']['publication_review']
        self.assertEqual(back, self.previous)
        # The newest dossier lists the digest the file has now, however many edges came later.
        now = (ROOT / FILE).read_bytes().decode('utf-8')
        self.assertEqual(self.docs[EVENT]['provenance']['inputs'][file], text_digest(now))

    def test_the_chronology_took_the_version_before_this_edge(self):
        named = {'file': self.spec['previous_file'], 'dossier_sha256': self.spec['previous'],
                 'file_sha256': self.spec['previous_wire']}
        for context in CONTEXTS:
            with self.subTest(context=context):
                self.assertEqual(self.chronology[context]['reference'], named)
        validate_chronology(self.chronology, EVENT, ROOT)
        raw = (ROOT / 'web' / named['file']).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), named['file_sha256'])
        self.assertEqual(digest(json.loads(raw)), named['dossier_sha256'])
        retained = {version['dossier_sha256'] for version in dossier_history(self.docs[EVENT])['versions']}
        self.assertLessEqual({named['dossier_sha256'], NAMED_BEFORE, self.spec['current']}, retained)

    def test_the_document_names_the_version_the_chronology_names(self):
        text = (ROOT / DOCUMENT).read_bytes().decode('utf-8')
        self.assertEqual(text.count('`' + self.live['radar_context']['reference']['dossier_sha256'] + '`'), 1)
        self.assertNotIn(NAMED_BEFORE, text)
        self.assertIn('tests/test_joplin_chronology_reference.py', text)

    def test_the_replay_reads_the_rows_of_the_newest_dossier(self):
        # As it is now. This is the check that fails when a later version changes a row the replay reads.
        reference = self.live['radar_context']['reference']
        self.assertEqual(self.live['reading_context']['reference'], reference)
        named = json.loads((ROOT / 'web' / reference['file']).read_bytes())
        self.assertEqual(digest(named), reference['dossier_sha256'])
        self.assertEqual(rows_read(self.live, named), rows_read(self.live, self.docs[EVENT]))
        # As this edge left it. The version it took and the version it made hold the same six rows.
        rows = rows_read(self.chronology, self.previous)
        self.assertEqual([row['id'] for row in rows],
                         ['nist-joplin-radar-sequence', 'nist-joplin-radar-sequence', 'noaa-radar',
                          'intake-nws-local-siren-warning-distinction-2011', 'nws-assessment',
                          'intake-nws-siren-cessation-2011'])
        self.assertEqual(rows, rows_read(self.chronology, self.current))
        # The version named before held the same rows in older words. Nothing but reworded fields differs.
        older = json.loads((ROOT / 'web/archive' / f'{EVENT}-{NAMED_BEFORE[:20]}.json').read_bytes())
        self.assertEqual(digest(older), NAMED_BEFORE)
        differing = []
        for was, now in zip(rows_read(self.chronology, older), rows):
            self.assertEqual(was['id'], now['id'])
            before, after = dict(strings(was)), dict(strings(now))
            self.assertEqual(set(before), set(after))
            differing += [path[-1] for path in before if before[path] != after[path]]
        self.assertEqual(len(differing), 15)
        self.assertLessEqual(set(differing), REWORDED)

    def test_the_chronology_changed_by_its_reference_alone(self):
        (file, old_digest, new_digest), = self.spec['seed_files']
        self.assertEqual(text_digest(self.text), new_digest)
        text = self.text
        for _, old, new, count in self.spec['seed_values']:
            self.assertEqual((text.count(new), text.count(old)), (count, 0))
            text = text.replace(new, old)
        self.assertEqual(text_digest(text), old_digest)
        before = json.loads(text)
        reference = before['radar_context']['reference']
        self.assertEqual(reference, {'file': f'archive/{EVENT}-{NAMED_BEFORE[:20]}.json', 'dossier_sha256': NAMED_BEFORE,
                                     'file_sha256': NAMED_BEFORE_WIRE})
        for context in CONTEXTS:
            self.assertEqual(before[context].pop('reference'), reference)
        after = copy.deepcopy(self.chronology)
        for context in CONTEXTS:
            after[context].pop('reference')
        self.assertEqual(before, after)
        # The same holds through every edge of the dossier that names a seed file, newest first.
        self.assertEqual(seed_files_chain(self, self.specs)[POSITION], {FILE: 6})

    def test_a_change_the_edge_does_not_name_is_refused(self):
        values = self.spec['seed_values']
        (file, old_digest, _), = self.spec['seed_files']
        elsewhere = 'exhibits/joplin-2011/layers.json'
        source, = [row['sha256'] for row in self.chronology['sources']]
        index = {row['id']: row for row in json.loads((ROOT / 'web/archive/index.json').read_bytes())['events']}
        other = index['udall-1955']
        no_version = 'A named seed value names a version of its event'
        cases = (
            ('a value left out', {'seed_values': values[1:]}, 'A seed file is its predecessor'),
            ('a value counted once', {'seed_values': ((*values[0][:3], 1),) + values[1:]}, 'as often as its edge counts'),
            ('a value that did not change', {'seed_values': values + ((FILE, '0' * 64, '0' * 64, 1),)},
             'A named seed value changes'),
            ('a value that is no digest and no version file',
             {'seed_values': values + ((FILE, '"report_page":19', '"report_page":91', 1),)}, no_version),
            ('a digest named for a version file', {'seed_values': ((FILE, values[0][1], values[1][2], 2),) + values[1:]},
             no_version),
            ('a dossier digest named for a file digest',
             {'seed_values': values[:2] + ((FILE, values[2][1], values[1][2], 2),)}, no_version),
            ('the digest of a source', {'seed_values': values + ((FILE, '0' * 64, source, 1),)}, no_version),
            ('the digest of a source that was a version before',
             {'seed_values': values + ((FILE, self.spec['current'], source, 1),)}, no_version),
            ('a history file', {'seed_values': ((FILE, self.spec['previous_history_file'], values[0][2], 2),) + values[1:]},
             no_version),
            ('a version of another event', {'seed_values': ((FILE, other['file'], values[0][2], 2),) + values[1:]},
             no_version),
            ('a value of a file the edge does not name', {'seed_values': values + ((elsewhere, 'a', 'b', 1),)},
             'A seed value belongs to a seed file its edge names'),
            ('no value at all', {'seed_values': ()}, 'A named seed file holds a phrase of its edge'),
        )
        with tempfile.TemporaryDirectory() as folder:
            # The file as this edge left it, in a folder of its own, so a later edge does not reach these cases.
            root, target = Path(folder), Path(folder) / FILE
            target.parent.mkdir(parents=True)
            target.write_bytes(self.text.encode('utf-8'))
            self.assertEqual(seed_files_follow(self, self.spec, root), {FILE: 6})
            for label, change, message in cases:
                with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                    seed_files_follow(self, {**self.spec, **change}, root)
            # A file that still holds the value before is refused, whatever digest the edge pins for it.
            stands = self.text + values[1][1]
            target.write_bytes(stands.encode('utf-8'))
            with self.assertRaisesRegex(AssertionError, 'as often as its edge counts'):
                seed_files_follow(self, {**self.spec, 'seed_files': ((file, old_digest, text_digest(stands)),)}, root)
            # A chronology that changed by one more word has another digest than the edge pins.
            word = 'It does not calibrate'
            self.assertIn(word, self.text)
            target.write_bytes(self.text.replace(word, 'It does not adjust').encode('utf-8'))
            with self.assertRaisesRegex(AssertionError, 'A seed file has the bytes its edge pins'):
                seed_files_follow(self, self.spec, root)
        for label, change, message in cases:
            with self.subTest(change=label, through='the chain'), self.assertRaisesRegex(AssertionError, message):
                seed_files_chain(self, self.specs[:POSITION] + ({**self.spec, **change},) + self.specs[POSITION + 1:])
        # A sentence of the dossier that changed with the step is refused, because the edge names no phrase.
        reworded = copy.deepcopy(self.current)
        reworded['summary'] += ' One more sentence.'
        with self.assertRaisesRegex(AssertionError, REFUSED + ': summary'):
            explain_recast(self, self.spec, self.previous, reworded)
        # So is another input that moved.
        moved = copy.deepcopy(self.current)
        other = next(name for name in moved['provenance']['inputs'] if name != FILE)
        moved['provenance']['inputs'][other] = '0' * 64
        with self.assertRaisesRegex(AssertionError, REFUSED + ': provenance/inputs/'):
            explain_recast(self, self.spec, self.previous, moved)


if __name__ == '__main__':
    unittest.main()
