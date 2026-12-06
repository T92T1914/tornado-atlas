"""A recast edge can name the notes it changes under a held key and the seed files that change with it.

A visitor reads those notes like any other dossier prose, so an edge may reach
them when it writes each place out in full. These tests hold that rule on a
small made up dossier, so they do not move when a real dossier takes a new
version. An edge that names no held note is refused there as before. A status,
the roles of a row, the role of a place, a clock value, a label copied from a
source, a value a source reports and a recipe stay out of reach whatever an
edge names, and so does any string that is a single value and not prose.

A sentence the dossier shares with an exhibit seed file changes in both. The
edge names the file with its digest before and after, the dossier that lists
the file as an input names the new digest, and putting the old phrases back
into the file gives the old digest.
"""
import copy
import hashlib
import tempfile
import unittest
from pathlib import Path

from recast_continuation_support import (explain_recast, recast, recast_history_changes, recast_paths, reworded,
                                         sealed, seed_files_follow)

PREVIOUS_SHA = 'd' * 64
CANDIDATE_SHA = 'c' * 64
RECASTS = (
    ('Figure 6 label; the clock error is unquantified.', 'Figure 6 label. The clock error is unquantified.', 1),
    ('Source event association only; no coordinates.', 'Source event association only, with no coordinates.', 2),
    ('External source-page film link.', 'External film link on the source page.', 1),
    ('A damaged house; the walls remain standing.', 'A damaged house, and the walls remain standing.', 1),
)
HELD = (('observations', '*', 'time', 'capture', 'basis'), ('media', '*', 'place', 'basis'),
        ('media', '*', 'transformation'), ('media', '*', 'transformation', 'alt'))
SPEC = {'previous': PREVIOUS_SHA, 'candidate_sha256': CANDIDATE_SHA, 'recasts': RECASTS, 'strings': 5,
        'held_notes': HELD}
UNNAMED = 'cannot change a time, a place'
SEED = 'exhibits/example-1900/observations.json'
CONFIG = 'research/archive-dossiers.json'
OLD_SEED = '{"note": "A damaged house; the walls remain standing.", "id": "film"}\n'


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


NEW_SEED = recast(OLD_SEED, RECASTS)
SEED_SPEC = {**SPEC, 'seed_files': ((SEED, sha(OLD_SEED), sha(NEW_SEED)),)}


def dossier():
    review = {'reviewer_kind': 'agent', 'reviewed_at': '2026-12-01T00:00:00+00:00', 'basis': 'Wording recast. One.',
              'candidate_sha256': 'a' * 64, 'previous_dossier_sha256': 'b' * 64}
    return {
        'id': 'example-1900',
        'observations': [{
            'id': 'first',
            'account': 'A wall cloud seen from the road.',
            'status': {'intake': 'published'},
            'time': {'capture': {'basis': 'Figure 6 label; the clock error is unquantified.',
                                 'reported_utc': '1900-05-01T23:10:00Z', 'precision': 'source_label'},
                     'retrieval': '2026-10-01T00:00:00+00:00'},
            'place': {'basis': 'Attributed source text only; no registered point.',
                      'role': 'source_reported_viewpoint_context'},
        }],
        'media': [{
            'id': 'film',
            'roles': {'creator': 'a-film-maker'},
            'status': {'intake': 'published'},
            'time': {'alignment': {'basis': 'The printed label states no time zone.',
                                   'utc': '1900-05-01T23:01:37+00:00'},
                     'capture': {'label': 'frame 151; file_19000501.png',
                                 'reported': 'about 2055 CST; source caption',
                                 'visible_label': 'Tue May 1 15:57:20 CDT 1900'}},
            'place': {'basis': 'Source event association only; no coordinates.', 'role': 'unregistered',
                      'reported': {'basis': 'Upload description only; the pose is unverified.',
                                   'caption': 'North of the school; seen from the road.'}},
            'transformation': {'alt': 'A damaged house; the walls remain standing.',
                               'recipe': 'Cropped to 640 by 360; no other change.',
                               'asset': 'assets/example/house.jpg'},
        }, {
            'id': 'link',
            'roles': {'creator': 'a-film-maker'},
            'status': {'intake': 'published'},
            'time': {},
            'place': {'basis': 'Source event association only; no coordinates.', 'role': 'unregistered'},
            'transformation': 'External source-page film link.',
        }],
        'provenance': {'inputs': {CONFIG: 'f' * 64, SEED: sha(OLD_SEED)}, 'publication_review': review},
    }


def successor(previous, recasts=RECASTS):
    """previous with the named phrases replaced everywhere outside its provenance, under the review SPEC names."""
    doc = {key: copy.deepcopy(item) if key == 'provenance' else reworded(item, recasts)
           for key, item in previous.items()}
    doc['provenance']['publication_review'] = {
        'reviewer_kind': 'agent', 'reviewed_at': '2026-12-06T00:00:00+00:00', 'basis': 'Wording recast. Two.',
        'candidate_sha256': CANDIDATE_SHA, 'previous_dossier_sha256': PREVIOUS_SHA}
    return doc


def starred(paths):
    return {tuple('*' if isinstance(part, int) else part for part in path) for path in paths}


class RecastHeldNotesTests(unittest.TestCase):
    def setUp(self):
        self.previous = dossier()
        self.current = successor(self.previous)

    def test_an_edge_that_names_its_held_notes_admits_them(self):
        paths, review = explain_recast(self, SPEC, self.previous, copy.deepcopy(self.current))
        self.assertEqual(len(paths), 5)
        self.assertEqual(starred(paths), set(HELD))
        self.assertEqual(review['candidate_sha256'], CANDIDATE_SHA)
        self.assertEqual(recast_history_changes(self.previous, paths), [
            dict(kind='observations', id='first', change='updated', fields=['time']),
            dict(kind='media', id='film', change='updated', fields=['place', 'transformation']),
            dict(kind='media', id='link', change='updated', fields=['place', 'transformation'])])

    def test_the_same_version_is_refused_when_the_edge_names_no_held_note(self):
        spec = {key: value for key, value in SPEC.items() if key != 'held_notes'}
        with self.assertRaisesRegex(AssertionError, UNNAMED):
            explain_recast(self, spec, self.previous, copy.deepcopy(self.current))
        for left_out in HELD:
            with self.subTest(left_out=left_out), self.assertRaisesRegex(AssertionError, UNNAMED):
                explain_recast(self, {**SPEC, 'held_notes': tuple(note for note in HELD if note != left_out)},
                               self.previous, copy.deepcopy(self.current))

    def test_a_note_at_a_place_the_edge_does_not_name_is_refused(self):
        pair = ('Attributed source text only; no registered point.',
                'Attributed source text only, with no registered point.', 1)
        spec = {**SPEC, 'recasts': RECASTS + (pair,), 'strings': 6}
        with self.assertRaisesRegex(AssertionError, UNNAMED):
            explain_recast(self, spec, self.previous, successor(self.previous, RECASTS + (pair,)))
        named = {**spec, 'held_notes': HELD + (('observations', '*', 'place', 'basis'),)}
        paths, _ = explain_recast(self, named, self.previous, successor(self.previous, RECASTS + (pair,)))
        self.assertEqual(len(paths), 6)

    def test_an_edge_changes_every_held_note_it_names(self):
        spec = {**SPEC, 'held_notes': HELD + (('observations', '*', 'place', 'basis'),)}
        with self.assertRaisesRegex(AssertionError, 'names exactly the held notes it changes'):
            explain_recast(self, spec, self.previous, copy.deepcopy(self.current))

    def test_no_edge_can_name_a_sealed_place_or_a_place_outside_the_held_keys(self):
        for pattern in (('media', '*', 'status', 'intake'), ('media', '*', 'roles', 'creator'),
                        ('media', '*', 'place', 'role'), ('media', '*', 'transformation', 'recipe'),
                        ('media', '*', 'time', 'alignment', 'utc'),
                        ('observations', '*', 'time', 'capture', 'reported_utc'),
                        ('media', '*', 'time', 'capture', 'label'),
                        ('media', '*', 'time', 'capture', 'reported'),
                        ('media', '*', 'time', 'capture', 'visible_label'),
                        ('observations', '*', 'account')):
            with self.subTest(pattern=pattern), self.assertRaisesRegex(AssertionError, 'that is not sealed'):
                explain_recast(self, {**SPEC, 'held_notes': HELD + (pattern,)}, self.previous,
                               copy.deepcopy(self.current))
        self.assertTrue(sealed(('media', 0, 'transformation', 'recipe')))
        self.assertTrue(sealed(('media', 0, 'time', 'capture', 'checked_visible_vst_labels', 2)))
        self.assertTrue(sealed(('media', '*', 'time', 'capture', 'checked_visible_vst_labels', '*')))
        self.assertFalse(sealed(('media', 0, 'transformation', 'alt')))
        # What a source reports is sealed, as a value or as a list of values. The basis note beside it is not.
        self.assertTrue(sealed(('observations', 0, 'place', 'reported')))
        self.assertTrue(sealed(('media', 0, 'time', 'event', 'reported', 1)))
        self.assertFalse(sealed(('media', 0, 'place', 'reported', 'basis')))
        # Anything else recorded under a reported value is sealed with it.
        self.assertTrue(sealed(('media', 0, 'place', 'reported', 'caption')))
        self.assertTrue(sealed(('media', '*', 'place', 'reported', 'caption')))

    def test_the_basis_beside_a_reported_place_can_be_named_and_nothing_else_under_it(self):
        pair = ('Upload description only; the pose is unverified.',
                'Upload description only. The pose is unverified.', 1)
        note = ('media', '*', 'place', 'reported', 'basis')
        spec = {**SPEC, 'recasts': RECASTS + (pair,), 'strings': 6}
        with self.assertRaisesRegex(AssertionError, UNNAMED):
            explain_recast(self, spec, self.previous, successor(self.previous, RECASTS + (pair,)))
        paths, _ = explain_recast(self, {**spec, 'held_notes': HELD + (note,)}, self.previous,
                                  successor(self.previous, RECASTS + (pair,)))
        self.assertEqual(starred(paths), set(HELD) | {note})
        caption = ('media', '*', 'place', 'reported', 'caption')
        with self.assertRaisesRegex(AssertionError, 'that is not sealed'):
            explain_recast(self, {**spec, 'held_notes': HELD + (note, caption)}, self.previous,
                           successor(self.previous, RECASTS + (pair,)))

    def test_the_walk_refuses_a_sealed_place_even_when_it_is_handed_one(self):
        cases = {
            'a recipe': (('media', '*', 'transformation', 'recipe'),
                         ('Cropped to 640 by 360; no other change.', 'Cropped to 640 by 360. No other change.', 1)),
            'a source label': (('media', '*', 'time', 'capture', 'label'),
                               ('frame 151; file_19000501.png', 'frame 151, file_19000501.png', 1)),
            'a reported value': (('media', '*', 'time', 'capture', 'reported'),
                                 ('about 2055 CST; source caption', 'about 2055 CST, source caption', 1)),
            'a caption under a reported place': (
                ('media', '*', 'place', 'reported', 'caption'),
                ('North of the school; seen from the road.', 'North of the school, seen from the road.', 1)),
            'a clock label': (('media', '*', 'time', 'capture', 'visible_label'),
                              ('Tue May 1 15:57:20 CDT 1900', 'Tuesday May 1 15:57:20 CDT 1900', 1)),
            'a clock value': (('media', '*', 'time', 'alignment', 'utc'),
                              ('1900-05-01T23:01:37+00:00', '1900-05-01 23:01:37+00:00', 1)),
            'a status': (('media', '*', 'status', 'intake'), ('published', 'made public', 2)),
        }
        for label, (pattern, pair) in cases.items():
            with self.subTest(place=label), self.assertRaisesRegex(AssertionError, 'No recast edge reaches'):
                media = {'media': self.previous['media']}
                recast_paths(self, media, reworded(media, (pair,)), (pair,), {}, held=(pattern,))

    def test_a_named_single_value_is_refused(self):
        cases = {
            'a precision token': (('observations', '*', 'time', 'capture', 'precision'),
                                  ('source_label', 'source label', 1)),
            'an asset path': (('media', '*', 'transformation', 'asset'),
                              ('assets/example/house.jpg', 'assets/example/a house.jpg', 1)),
            'a retrieval time': (('observations', '*', 'time', 'retrieval'),
                                 ('2026-10-01T00:00:00+00:00', '2026-10-01 00:00:00+00:00', 1)),
        }
        for label, (pattern, pair) in cases.items():
            with self.subTest(value=label), self.assertRaisesRegex(AssertionError, 'holds prose, not a single value'):
                spec = {**SPEC, 'recasts': RECASTS + (pair,), 'strings': 6, 'held_notes': HELD + (pattern,)}
                explain_recast(self, spec, self.previous, successor(self.previous, RECASTS + (pair,)))

    def test_a_held_note_keeps_its_digits_and_its_exact_named_wording(self):
        other = ('Figure 6 label; the clock error is unquantified.',
                 'Figure 7 label. The clock error is unquantified.', 1)
        with self.assertRaisesRegex(AssertionError, 'keeps every number'):
            explain_recast(self, {**SPEC, 'recasts': (other,) + RECASTS[1:]}, self.previous,
                           successor(self.previous, (other,) + RECASTS[1:]))
        drifted = copy.deepcopy(self.current)
        drifted['media'][0]['transformation']['alt'] = 'A damaged house, and its walls remain standing.'
        with self.assertRaisesRegex(AssertionError, 'with the named phrases replaced'):
            explain_recast(self, SPEC, self.previous, drifted)
        untouched = copy.deepcopy(self.current)
        untouched['media'][0]['transformation']['recipe'] = 'Cropped to 640 by 360. No other change.'
        with self.assertRaisesRegex(AssertionError, 'changes only the phrases it names'):
            explain_recast(self, SPEC, self.previous, untouched)

    def seeded(self):
        doc = copy.deepcopy(self.current)
        doc['provenance']['inputs'][SEED] = sha(NEW_SEED)
        return doc

    def test_a_dossier_names_the_new_digest_of_a_seed_file_its_edge_names(self):
        paths, _ = explain_recast(self, SEED_SPEC, self.previous, self.seeded())
        self.assertEqual(len(paths), 5)
        named, only = 'names the seed that changed with it', 'changes only the phrases it names'
        with self.assertRaisesRegex(AssertionError, named):
            explain_recast(self, SEED_SPEC, self.previous, copy.deepcopy(self.current))
        with self.assertRaisesRegex(AssertionError, only):
            explain_recast(self, SPEC, self.previous, self.seeded())
        other = self.seeded()
        other['provenance']['inputs'][CONFIG] = 'e' * 64
        with self.assertRaisesRegex(AssertionError, only):
            explain_recast(self, SEED_SPEC, self.previous, other)
        wrong = {**SPEC, 'seed_files': ((SEED, '0' * 64, sha(NEW_SEED)),)}
        with self.assertRaisesRegex(AssertionError, 'names the seed it was built from'):
            explain_recast(self, wrong, self.previous, self.seeded())
        still = {**SPEC, 'seed_files': ((SEED, sha(OLD_SEED), sha(OLD_SEED)),)}
        with self.assertRaisesRegex(AssertionError, 'A named seed file changes'):
            explain_recast(self, still, self.previous, copy.deepcopy(self.current))
        # A seed file the dossier does not list as an input changes nothing in the dossier.
        beside = {**SPEC, 'seed_files': (('exhibits/example-1900/timeline.json', 'a' * 64, 'b' * 64),)}
        self.assertEqual(len(explain_recast(self, beside, self.previous, copy.deepcopy(self.current))[0]), 5)

    def test_a_seed_file_is_its_predecessor_with_the_named_phrases_replaced(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / SEED).parent.mkdir(parents=True)
            (root / SEED).write_bytes(NEW_SEED.encode('utf-8'))
            self.assertEqual(seed_files_follow(self, SEED_SPEC, root), {SEED: 1})
            self.assertEqual(seed_files_follow(self, SPEC, root), {})
            other = NEW_SEED.replace('film', 'film-2')
            for label, content in (('the old sentence still there', OLD_SEED),
                                   ('another change beside the phrase', other)):
                with self.subTest(seed=label), self.assertRaisesRegex(AssertionError, 'has the bytes its edge pins'):
                    (root / SEED).write_bytes(content.encode('utf-8'))
                    seed_files_follow(self, SEED_SPEC, root)
            # A pin moved to a file that changed in another way still fails, since the old digest cannot come back.
            (root / SEED).write_bytes(other.encode('utf-8'))
            moved = {**SPEC, 'seed_files': ((SEED, sha(OLD_SEED), sha(other)),)}
            with self.assertRaisesRegex(AssertionError, 'with the named phrases replaced'):
                seed_files_follow(self, moved, root)
            unrelated = '{"note": "Nothing this edge names."}\n'
            (root / SEED).write_bytes(unrelated.encode('utf-8'))
            with self.assertRaisesRegex(AssertionError, 'holds a phrase of its edge'):
                seed_files_follow(self, {**SPEC, 'seed_files': ((SEED, sha(OLD_SEED), sha(unrelated)),)}, root)


if __name__ == '__main__':
    unittest.main()
