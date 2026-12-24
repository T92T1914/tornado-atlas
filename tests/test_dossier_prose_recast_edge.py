"""The El Reno dossier version that recasts the hyphenated words left in the museum's own prose.

The first three recasts rewrote the Nolte rows and the summary. The rest of the
dossier still held words of the same kind in creator bases, source notes, the
Wakimoto, Coy and Calhoun, Lang and Conrady observations, the NWS, Snyder,
Bohac, Conrady and Nolte media rows and two reading route labels. These tests hold the
version that rewrites them to a fourth exact recast edge. Terms of the field keep
their hyphen where the cited paper or the AMS Glossary writes one, and names,
license identifiers, quoted titles and processing statements keep their form.
Notes under a time, a place or a transformation record stay as they are, because
this edge names none of them. So do three sentences the exhibit seeds share
with the dossier, since the archive adapter reads those seeds. A fifth edge later
rewrote both, and its own tests hold that version.
"""
import copy
import json
import re
import unittest

from atlas.archive import dossiers
from recast_continuation_support import (PROSE_KEYS, RECAST_PROMOTIONS, ROOT, _recast_edge, canonical,
                                         explain_recast, recast_chain, recast_history_changes)

EVENT = 'el-reno-2013'
COMPOUND = re.compile(r'\b[A-Za-z]+-[A-Za-z]+\b')
# Terms of the field a new phrase may hold. Wakimoto and others (2016) write both with a hyphen.
KEPT = {'dual-Doppler', 'tornado-relative'}
SHARED_PAGES = {'web/coverage.html', 'web/archive/index.json'}
# Two of the old sentences also belonged to the Joplin dossier until its first recast, so a page that holds
# every event was allowed to keep them.
SHARED_PHRASES = {'Original hosted-image identity is retained in each media transformation record.',
                  'No human review, camera-clock verification or spatial registration is claimed.'}
# The archive adapter reads these exhibit seeds, and the curated record pins the adapter's digest. This version
# of the dossier keeps the sentences it shares with them, so the dossier and the exhibit stay in step.
SEEDS = (('exhibits/el-reno-2013/observations.json',
          "The route map's top-left portion, including the labeled observation stops, was visually checked.", 2),
         ('exhibits/el-reno-2013/observations.json',
          'A road and fields are visible beneath a low-contrast dark cloud boundary.', 1),
         ('exhibits/el-reno-2013/timeline-media.json', 'NWS public-domain information policy, unless otherwise marked', 1))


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


class DossierProseRecastEdgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = {doc['id']: doc for doc in dossiers(ROOT)}
        cls.specs = RECAST_PROMOTIONS[EVENT]
        cls.spec = cls.specs[3]

    def setUp(self):
        # Counted from the end of the chain, this edge's version comes fifth last whatever newer edges come later.
        chain = recast_chain(self, self.docs[EVENT])
        self.current, entry = chain[-5]
        if entry is None:
            index = json.loads((ROOT / 'web/archive/index.json').read_bytes())
            entry = next(item for item in index['events'] if item['id'] == EVENT)
        self.current_entry = entry
        self.previous, self.entry = chain[-4]
        # Live pages follow the newest version. Once a newer edge exists, its own tests compare them.
        self.newest = len(self.specs) == 4

    def place(self, kind, identity, *keys):
        return (kind, [row['id'] for row in self.current[kind]].index(identity)) + keys

    def test_this_edge_extends_the_words_recast(self):
        third = self.specs[2]
        self.assertEqual(canonical(self.current), self.spec['current'])
        self.assertEqual((canonical(self.previous), canonical(self.entry)),
                         (self.spec['previous'], self.spec['previous_index_sha256']))
        for name in ('', '_file', '_wire', '_index_sha256'):
            with self.subTest(pin='previous' + name):
                self.assertEqual(self.spec['previous' + name], third['current' + name])
        self.assertEqual((self.spec['previous_history_file'], self.spec['previous_history_wire']),
                         (third['history_file'], third['history_wire']))
        self.assertEqual(canonical(self.current_entry), self.spec['current_index_sha256'])
        self.assertEqual([bool(spec.get('prose_paths')) for spec in self.specs[:4]], [False, False, True, True])

    def test_the_old_words_are_gone_and_the_new_ones_are_counted(self):
        texts = [text for _, text in strings(self.current)]
        for old, new, count in self.spec['recasts']:
            with self.subTest(phrase=old):
                self.assertFalse(any(old in text for text in texts))
                self.assertEqual(sum(text.count(new) for text in texts), count)
                self.assertNotIn(';', new)
                self.assertIsNone(re.search('[–—]', new))
                self.assertEqual([word for word in COMPOUND.findall(new) if word not in KEPT], [])
        if not self.newest:
            return
        pages = ('web/index.html', 'web/data.json', 'web/coverage.html', 'web/events/el-reno-2013.json',
                 'web/archive/index.json', 'research/archive-curated/el-reno-2013.json')
        for page in pages:
            text = (ROOT / page).read_text(encoding='utf-8')
            for old, _, _ in self.spec['recasts']:
                if page in SHARED_PAGES and (len(old) < 40 or old in SHARED_PHRASES):
                    continue
                with self.subTest(page=page, phrase=old):
                    self.assertNotIn(old, text)

    def test_the_exhibit_seeds_and_the_dossier_keep_the_sentences_they_share(self):
        olds = [old for old, _, _ in self.spec['recasts']]
        texts = [text for _, text in strings(self.current)]
        for _, old, count in SEEDS:
            with self.subTest(phrase=old):
                self.assertFalse(any(named in old or old in named for named in olds))
                self.assertEqual(sum(text.count(old) for text in texts), count)
        if not self.newest:
            return
        # The seeds and the dossier the adapter builds from them hold the same sentences as this version.
        adapter = next(doc for doc in dossiers(ROOT, include_curated=False) if doc['id'] == EVENT)
        built = [text for _, text in strings(adapter)]
        for file, old, count in SEEDS:
            with self.subTest(seed=file, phrase=old):
                self.assertEqual((ROOT / file).read_text(encoding='utf-8').count(old), count)
                self.assertEqual(sum(text.count(old) for text in built), count)

    def test_terms_names_processing_and_held_notes_keep_their_form(self):
        rows = {kind: {row['id']: row for row in self.current[kind]} for kind in ('sources', 'observations', 'media')}
        observations, media = rows['observations'], rows['media']
        self.assertIn('rear-flank downdraft damage', observations['intake-wakimoto-aerial-envelope-2016']['account'])
        self.assertIn('20 m/s tornado-relative radial inflow near the feature',
                      observations['wakimoto-2016-dust-feature-radar-comparison']['account'])
        self.assertIn('cloud-to-ground flash', observations['ntrs-2014-reported-lightning-event']['account'])
        self.assertIn('rear-flanking downdraft (RFD)', media['nolte-231202-full-documentary']['account'])
        self.assertIn('phased-array', media['nwrt-151']['account'])
        self.assertIn('Lizxandra Flores-Rivera', rows['sources']['ntrs-2014-large-charge-moment']['locator'])
        self.assertIn('Ground-Based Detection Networks', rows['sources']['coy-calhoun-lightning-video-2015']['locator'])
        before = dict(strings(self.previous))
        held = 0
        for path, text in strings(self.current):
            if path[-1] == 'agent_processing' or {'time', 'place', 'transformation'} & set(path):
                held += 1
                with self.subTest(path=path):
                    self.assertEqual(text, before[path])
        self.assertGreater(held, 100)
        # A sentence that names the agents who read a paper is a statement about assistance and stays.
        self.assertIn('agents read the reported field-passage', rows['sources']['wakimoto-aerial-2016']['access'])
        self.assertEqual(at(self.current, self.place('observations', 'wakimoto-2016-early-extension', 'time',
                                                     'capture', 'basis')),
                         'Figure 6 label; capture-clock and inter-source error unquantified.')

    def test_the_edge_uses_exactly_its_extra_prose_places(self):
        paths, _ = explain_recast(self, self.spec, self.previous, copy.deepcopy(self.current))
        self.assertEqual(len(paths), self.spec['strings'])
        reached = {tuple('*' if isinstance(part, int) else part for part in path) for path in paths}
        extra = {path for path in reached if path[-1] not in PROSE_KEYS}
        self.assertEqual(extra, set(self.spec['prose_paths']))
        changes = recast_history_changes(self.previous, paths)
        self.assertEqual(changes[-1], dict(kind='dossier', id=EVENT, change='updated', fields=['routes']))
        self.assertEqual(sum(row['kind'] == 'dossier' for row in changes), 1)
        self.assertEqual({row['kind'] for row in changes}, {'creators', 'sources', 'observations', 'media', 'dossier'})
        with self.assertRaisesRegex(AssertionError, 'may only change reader prose'):
            explain_recast(self, {**self.spec, 'prose_paths': ()}, self.previous, copy.deepcopy(self.current))

    def test_a_held_note_is_refused_even_when_a_phrase_names_it(self):
        old = 'Figure 6 label; capture-clock and inter-source error unquantified.'
        new = 'Figure 6 label. The error of the capture clock and the error between sources are unquantified.'
        successor = copy.deepcopy(self.current)
        path = self.place('observations', 'wakimoto-2016-early-extension', 'time', 'capture', 'basis')
        at(successor, path[:-1])[path[-1]] = new
        spec = {**self.spec, 'recasts': self.spec['recasts'] + ((old, new, 1),), 'strings': self.spec['strings'] + 1}
        with self.assertRaisesRegex(AssertionError, 'cannot change a time, a place'):
            explain_recast(self, spec, self.previous, successor)

    def test_the_explanation_refuses_every_change_it_does_not_name(self):
        def edit(path, old, new):
            def change(doc):
                text = at(doc, path[:-1])[path[-1]]
                self.assertIn(old, text)
                at(doc, path[:-1])[path[-1]] = text.replace(old, new)
            return change

        scope = self.place('media', 'nolte-timecoded-context-231037', 'review', 'published_resource_provenance', 'scope')
        access = self.place('sources', 'wakimoto-aerial-2016', 'access')
        limits = self.place('observations', 'ntrs-2014-reported-lightning-event', 'limits')
        processing = self.place('sources', 'wakimoto-aerial-2016', 'agent_processing')
        named, only = 'with the named phrases replaced', 'changes only the phrases it names'
        changes = {
            'an old semicolon put back': (edit(access, '1280. No camera', '1280; no camera'), named),
            'another number': (edit(limits, 'not established clock accuracy', 'not established clock accuracy 2'),
                               named),
            'another wording at an extra place': (edit(scope, 'Only curated public', 'Only curated'), named),
            'a reworded route label': (lambda doc: doc['routes'][11].__setitem__('label', 'Read the radar comparison'),
                                       named),
            'a reworded processing statement': (lambda doc: at(doc, processing[:-1]).__setitem__(
                'agent_processing', 'Reviewed again.'), only),
        }
        for label, (change, message) in changes.items():
            with self.subTest(change=label):
                successor = copy.deepcopy(self.current)
                change(successor)
                with self.assertRaisesRegex(AssertionError, message):
                    explain_recast(self, self.spec, self.previous, successor)

    def test_the_named_phrases_must_explain_the_successor_exactly(self):
        recasts = self.spec['recasts']

        def with_pair(index, new=None, count=None):
            old, wording, times = recasts[index]
            changed = (old, wording if new is None else new, times if count is None else count)
            return {'recasts': recasts[:index] + (changed,) + recasts[index + 1:]}
        dated = next(index for index, (old, _, _) in enumerate(recasts) if 'read October 12' in old)
        clock = next(index for index, (old, _, _) in enumerate(recasts) if '23:12:08' in old)
        for label, change, message in (
                ('a phrase left out', {'recasts': recasts[:1] + recasts[2:]}, 'changes only the phrases it names'),
                ('one string more', {'strings': self.spec['strings'] + 1}, 'exactly its reviewed strings'),
                ('a phrase counted once more', with_pair(0, count=2), 'exactly as often as the edge counts'),
                ('a recast that changes a clock label', with_pair(clock, new=recasts[clock][1].replace('23:12:08', '23:12:09')),
                 'keeps every number'),
                ('a recast that changes nothing', with_pair(0, new=recasts[0][0]), 'must change its phrase'),
                ('a recast that drops a name', with_pair(dated, new=recasts[dated][1].replace('October', 'Oct.')),
                 'keeps every name'),
                ('another candidate', {'candidate_sha256': '0' * 64}, 'exact reviewed candidate')):
            with self.subTest(change=label), self.assertRaisesRegex(AssertionError, message):
                _recast_edge(self, self.current, {**self.spec, **change}, ROOT, self.current_entry)


if __name__ == '__main__':
    unittest.main()
