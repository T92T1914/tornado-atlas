"""Replay manifest version 4 on an authored fixture. Nothing here is a historical record or a radar reading.

Version 4 adds radar points beside the pins of version 3. The fixture holds
a package with sweeps that are placed, in doubt and not placed, and lists
changes that both validators must refuse, each with a phrase of the message
it expects. The browser reads the same file in
`tests/survey-anchors-model.test.mjs`.
"""
import copy
import hashlib
import json
import re
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from atlas.event_package import build_event_packages, validate_replay
from atlas.survey_anchors import (RADAR_COVERAGE, RADAR_ROLE, RADAR_VARIANTS, SURVEY_COVERAGE, validate_radar_track,
                                  validate_survey_anchors)

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / 'tests/fixtures/radar-track-synthetic.json').read_text(encoding='utf-8'))
SURVEY = json.loads((ROOT / 'tests/fixtures/survey-anchors-synthetic.json').read_text(encoding='utf-8'))
# A package of version 1, with published positions in place of anchors.
PUBLISHED = json.loads((ROOT / 'tests/fixtures/package-synthetic.json').read_text(encoding='utf-8'))
# What the coverage section of docs/bridge-creek-moore-radar-track.md says both validators refuse, each with the
# changes of the fixture that show it.
NOTE_REFUSALS = {
    'a positions value other than survey_time_anchors': ['coverage with positions set to published_minute_samples',
                                                         'coverage with positions set to radar_couplet_centers'],
    'a radar point with a label, a name, a title or a note': ['a radar point with a label', 'a radar point with a name',
                                                             'a radar point with a title', 'a radar point with a note'],
    'a radar point with any other basis': ['a radar point with the basis of an estimate',
                                           'a radar point with the basis of a published position'],
    'a point without a placed entry': ['a radar point without an entry', 'a radar point for an entry that is not placed'],
    'a placed entry without a point': ['a placed entry without a radar point'],
    'a point for an entry in doubt': ['a radar point for an entry in doubt'],
    'a placed entry whose own variants put it in doubt': ['a placed entry with a variant too far away',
                                                          'a placed entry with a variant below the floor',
                                                          'a placed entry with a variant that found no pair'],
    'a point whose time lies outside its sweep': ['a radar point after the end of its sweep', 'a radar point before the start of its sweep'],
    'a point without a height or a beam size': ['a radar point without its height field', 'a radar point with a height of zero',
                                                'a radar point without a beam width', 'a radar point with a beam height of zero'],
    'an entry below the floor that is not marked not_placed': ['an entry below the floor marked placed',
                                                               'an entry below the floor marked in doubt',
                                                               'an entry with no pair marked in doubt'],
    'the words observed, surveyed and measured in a text of the member': ['an assumption that calls the position surveyed',
                                                                         'a statement that calls the data observed',
                                                                         'a statement that calls the data measured'],
    'a line with a radar role': ['a line with the radar role'],
}


# Values of other kinds, put at every place of the radar part of the fixture. Both validators must give the same
# verdict on each of them.
OTHER_KINDS = [None, True, 0, -1, 1.5, 1e300, '', 'text', [], {}, [0, 0], '2000-01-01T00:05:20.000Z', '2000-01-01T00:05:20Z']
# The places where one of those values is another value of the right kind: a free number, free words, an empty
# list, or a time or a number that still agrees with the rest of its entry. Every other place refuses all of them.
FREE_PLACES = {
    'bundle.radar_track.method.turn_left_out_degrees', 'bundle.radar_track.method.margin_m', 'bundle.radar_track.method.doubt_pair_limit_m',
    'bundle.radar_track.radar.site_above_sea_level_m', 'bundle.radar_track.radar.feedhorn_above_ground_m',
    'bundle.radar_track.radar.assumption', 'bundle.radar_track.archive.statement', 'bundle.radar_track.archive.gaps',
    'bundle.radar_track.archive.short_files', 'bundle.radar_track.entries.#.sweep.start', 'bundle.radar_track.entries.#.sweep.end',
    'bundle.radar_track.entries.#.sweep.seam_azimuth', 'bundle.radar_track.entries.#.sweep.nyquist_ms', 'bundle.radar_track.entries.#.pair',
    'bundle.radar_track.entries.#.pair.first.elevation', 'bundle.radar_track.entries.#.pair.second.elevation',
    'bundle.radar_track.entries.#.pair.first.time', 'bundle.radar_track.entries.#.variants.#.coordinates',
    'bundle.radar_track.entries.#.variants.#.coordinates.#', 'bundle.radar_track.entries.#.variants.#.away_m',
    'bundle.radar_track.entries.#.variants.#.difference_ms',
}


def changed(steps, fixture=FIXTURE):
    """A fixture after the steps of one change. Each step sets or deletes the value at a path."""
    document = {'config': copy.deepcopy(fixture['config']), 'bundle': copy.deepcopy(fixture['bundle'])}
    for step in steps:
        path = step['set'] if 'set' in step else step['delete']
        target = document
        for key in path[:-1]:
            target = target[key]
        if 'delete' in step:
            del target[path[-1]]
        else:
            target[path[-1]] = step['value']
    return document['config'], document['bundle']


def below(value, path):
    """The path of a value and the paths of everything inside it."""
    yield path
    if isinstance(value, dict):
        for key, item in value.items():
            yield from below(item, path + [key])
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from below(item, path + [index])


def radar_places():
    """Every place of the radar part of the fixture: its sources, its coverage, its member and the fields of its radar points.

    The shape of a feature is left out, because `feature_verdicts` covers every feature whole.
    """
    config, bundle = FIXTURE['config'], FIXTURE['bundle']
    places = [*below(config['radar_sources'], ['config', 'radar_sources']), *below(config['coverage'], ['config', 'coverage']),
              *below(bundle['radar_track'], ['bundle', 'radar_track'])]
    for index, feature in enumerate(bundle['geometry']['features']):
        if feature['properties'].get('role') == RADAR_ROLE:
            places += [['bundle', 'geometry', 'features', index, 'properties', field] for field in feature['properties']]
    return places


def verdicts():
    """What the publication validator does with each value of another kind at each place: admitted or refused.

    A failure that is not a refusal is not caught here.
    """
    rows = []
    for path in radar_places():
        for number, value in enumerate(OTHER_KINDS):
            try:
                validate_replay(*changed([{'set': path, 'value': copy.deepcopy(value)}]))
                rows.append([path, number, 'admitted'])
            except ValueError:
                rows.append([path, number, 'refused'])
    return rows


def feature_verdicts(fixture):
    """What the publication validator does with each change of a feature: admitted or refused.

    Every place from the list of features down takes each value of another
    kind, and each member of a feature is also taken away. A failure that is
    not a refusal is not caught here.
    """
    rows, features = [], ['bundle', 'geometry', 'features']
    for path in below(fixture['bundle']['geometry']['features'], features):
        steps = [{'set': path, 'value': value} for value in OTHER_KINDS] + ([{'delete': path}] if len(path) > 3 else [])
        for step in steps:
            try:
                validate_replay(*changed([copy.deepcopy(step)], fixture))
                rows.append([step, 'admitted'])
            except ValueError:
                rows.append([step, 'refused'])
    return rows


def radar_points(bundle):
    return [feature for feature in bundle['geometry']['features'] if feature['properties'].get('role') == RADAR_ROLE]


def pins_of(config, bundle):
    """The pins of a package as the marker reads them: seconds from the start of the clock and meters along the midline."""
    start = datetime.fromisoformat(config['clock']['start_utc'].replace('Z', '+00:00'))
    return [((datetime.fromisoformat(feature['properties']['utc'].replace('Z', '+00:00')) - start).total_seconds(),
             feature['properties']['along_m'])
            for feature in bundle['geometry']['features']
            if feature['geometry']['type'] == 'Point' and feature['properties']['role'] != RADAR_ROLE]


def radar_replay_root(root):
    """A publication root that holds El Reno and the synthetic version 4 event."""
    index = json.loads((ROOT / 'exhibits/events.json').read_text(encoding='utf-8'))
    index['events'] = [index['events'][0], FIXTURE['entry']]
    (root / 'exhibits').mkdir()
    (root / 'exhibits/events.json').write_text(json.dumps(index), encoding='utf-8')
    (root / 'web').mkdir()
    for name in ('index.html', 'fixture.html'):
        (root / 'web' / name).write_text('Synthetic publication root', encoding='utf-8')
    for event_id, config in (
        ('el-reno-2013', json.loads((ROOT / 'exhibits/el-reno-2013/replay.json').read_text())),
        (FIXTURE['entry']['id'], FIXTURE['config']),
    ):
        folder = root / 'exhibits' / event_id
        folder.mkdir()
        (folder / 'replay.json').write_text(json.dumps(config), encoding='utf-8')
    return {
        'el-reno-2013': ('data.json', (ROOT / 'web/data.json').read_bytes()),
        FIXTURE['entry']['id']: (FIXTURE['config']['bundle'], (json.dumps(FIXTURE['bundle']) + '\n').encode('utf-8')),
    }


class RadarPointPackageTests(unittest.TestCase):
    def test_fixture_is_admitted(self):
        config, bundle = changed([])
        validate_replay(config, bundle)
        self.assertEqual(config['schema_version'], 4)
        self.assertEqual(config['coverage'], RADAR_COVERAGE)

    def test_the_fixture_holds_every_kind_of_sweep(self):
        _, bundle = changed([])
        entries = bundle['radar_track']['entries']
        self.assertEqual([entry['result'] for entry in entries],
                         ['placed', 'in_doubt', 'not_placed', 'not_placed', 'placed', 'in_doubt', 'in_doubt'])
        self.assertEqual([entry['pair'] is None for entry in entries], [False, False, False, True, False, False, False])
        floor, doubt = bundle['radar_track']['method']['floor_ms'], bundle['radar_track']['method']['doubt_m']
        self.assertLess(entries[2]['pair']['difference_ms'], floor)
        # The three sweeps in doubt are in doubt for the three reasons the method has.
        reasons = []
        for entry in (entries[1], entries[5], entries[6]):
            self.assertEqual([variant['name'] for variant in entry['variants']], list(RADAR_VARIANTS))
            reasons.append(['no pair' if variant['coordinates'] is None else 'below the floor' if variant['difference_ms'] < floor
                            else 'too far' if variant['away_m'] > doubt else None for variant in entry['variants']])
        self.assertEqual(reasons, [['too far', None, None], [None, 'no pair', None], [None, None, 'below the floor']])
        self.assertEqual([point['properties']['volume'] for point in radar_points(bundle)], [entries[0]['volume'], entries[4]['volume']])

    def test_each_listed_change_is_refused(self):
        self.assertEqual(len(FIXTURE['refusals']), 141)
        for case in FIXTURE['refusals']:
            with self.subTest(case['name']):
                with self.assertRaisesRegex(ValueError, re.escape(case['python'])):
                    validate_replay(*changed(case['steps']))

    def test_each_change_inside_a_limit_is_still_admitted(self):
        self.assertEqual(len(FIXTURE['admitted']), 11)
        for case in FIXTURE['admitted']:
            with self.subTest(case['name']):
                validate_replay(*changed(case['steps']))

    def test_every_refusal_of_the_note_has_a_change_of_its_own(self):
        names = [case['name'] for case in FIXTURE['refusals']]
        self.assertEqual(len(names), len(set(names)))
        for refusal, changes in NOTE_REFUSALS.items():
            for name in changes:
                with self.subTest(refusal=refusal, change=name):
                    self.assertIn(name, names)

    def test_a_value_of_another_kind_is_refused_wherever_the_contract_names_one_kind(self):
        # `verdicts` stops at any failure that is not a refusal, so a check that reads a value before it has
        # looked at its kind fails this test. The browser gives the same verdicts in tests/survey-anchors-model.test.mjs.
        rows = verdicts()
        self.assertGreater(len(rows), 5000)
        admitted = {'.'.join('#' if isinstance(key, int) else key for key in path) for path, _, verdict in rows if verdict == 'admitted'}
        self.assertEqual(admitted - FREE_PLACES, set())
        self.assertEqual({verdict for _, _, verdict in rows}, {'admitted', 'refused'})

    def test_a_radar_point_carries_numbers_and_no_text_of_its_own(self):
        _, bundle = changed([])
        for point in radar_points(bundle):
            properties = point['properties']
            self.assertEqual(sorted(properties), ['basis', 'beam_height_m', 'beam_width_m', 'height_above_antenna_m', 'range_m', 'role',
                                                  'utc', 'volume'])
            self.assertEqual({key for key, value in properties.items() if isinstance(value, str)}, {'basis', 'role', 'utc', 'volume'})
            self.assertEqual(properties['basis'], 'radar_signature')
            self.assertRegex(properties['utc'], r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$')

    def test_the_replay_version_is_a_whole_number(self):
        for version in (4.0, 4.5, '4', None, True):
            with self.subTest(version=version), self.assertRaisesRegex(ValueError, 'written as a whole number'):
                validate_replay(*changed([{'set': ['config', 'schema_version'], 'value': version}]))

    def test_geography_that_is_no_object_is_refused(self):
        for path, value in ((['geometry'], None), (['geometry'], []), (['geometry', 'source'], 'text'), (['geometry', 'features'], {})):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'source and a list of features'):
                validate_replay(*changed([{'set': ['bundle', *path], 'value': value}]))

    def test_every_change_of_the_kind_of_a_value_in_a_feature_gets_a_verdict(self):
        for fixture, count, admitted in ((PUBLISHED, 895, 104), (SURVEY, 1707, 136), (FIXTURE, 2155, 164)):
            found = [verdict for _, verdict in feature_verdicts(fixture)]
            self.assertEqual((len(found), found.count('admitted')), (count, admitted))

    def test_a_radar_point_may_lie_outside_the_clock(self):
        config, bundle = changed([])
        first = radar_points(bundle)[0]
        self.assertLess(first['properties']['utc'], config['clock']['start_utc'])
        validate_replay(config, bundle)

    def test_the_time_of_a_center_goes_up_at_a_half_second(self):
        _, bundle = changed([])
        entry = bundle['radar_track']['entries'][0]
        self.assertEqual([entry['pair']['first']['time'][-7:], entry['pair']['second']['time'][-7:]], ['20.250Z', '20.750Z'])
        self.assertEqual(entry['center']['utc'][-3:], '21Z')

    def test_the_pins_and_the_parts_of_version_3_are_those_of_the_version_3_fixture(self):
        config, bundle = changed([])
        without, survey = changed([], SURVEY)
        # A reader takes the pins by their role. The browser test compares the marker at every second.
        self.assertEqual(pins_of(config, bundle), pins_of(without, survey))
        self.assertEqual(len(pins_of(config, bundle)), 4)
        self.assertTrue(all('along_m' not in point['properties'] for point in radar_points(bundle)))
        # The parts of version 3 are the parts of the version 3 fixture, each unchanged.
        self.assertEqual(bundle['geometry']['features'][:6], survey['geometry']['features'])
        self.assertEqual(bundle['geometry']['features'][6:], radar_points(bundle))
        self.assertEqual({key: value for key, value in bundle['geometry'].items() if key != 'features'},
                         {key: value for key, value in survey['geometry'].items() if key != 'features'})
        self.assertEqual({key: bundle[key] for key in survey if key != 'geometry'},
                         {key: value for key, value in survey.items() if key != 'geometry'})
        self.assertEqual(list(bundle), [*survey, 'radar_track'])

    def test_the_word_check_reads_ascii_letters_as_the_browser_does(self):
        for text, refused in (('Fixture \u00e9observed', True), ('Fixture ob\u017ferved', False), ('Fixture OBSERVED', True)):
            with self.subTest(text):
                config, bundle = changed([])
                bundle['radar_track']['archive']['statement'] = text
                if refused:
                    with self.assertRaisesRegex(ValueError, 'may not call anything observed, surveyed or measured'):
                        validate_replay(config, bundle)
                else:
                    validate_replay(config, bundle)

    def test_the_word_check_reads_every_text_of_the_member(self):
        config, bundle = changed([])

        def texts(value, path=()):
            if isinstance(value, str):
                yield path
            elif isinstance(value, dict):
                for key, item in value.items():
                    yield from texts(item, path + (key,))
            elif isinstance(value, list):
                for index, item in enumerate(value):
                    yield from texts(item, path + (index,))

        paths = list(texts(bundle['radar_track']))
        self.assertGreater(len(paths), 40)
        for path in paths:
            with self.subTest(path=path):
                config, bundle = changed([])
                target = bundle['radar_track']
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = 'measured'
                with self.assertRaises(ValueError):
                    validate_replay(config, bundle)
                # The name of the event is compared with the manifest before any word is read.
                refusal = ('belongs to a different event' if path == ('event',)
                           else 'may not call anything observed, surveyed or measured')
                with self.assertRaisesRegex(ValueError, refusal):
                    validate_radar_track(config, bundle)

    def test_version_3_reads_no_radar_part(self):
        # A version 3 package validates as it did. It has no radar sources, no fifth coverage value and no radar role.
        config, bundle = changed([], SURVEY)
        validate_replay(config, bundle)
        self.assertEqual(config['coverage'], SURVEY_COVERAGE)
        with self.assertRaisesRegex(ValueError, 'Unsupported coverage'):
            validate_replay({**config, 'coverage': dict(RADAR_COVERAGE)}, bundle)
        with self.assertRaisesRegex(ValueError, 'Unexpected replay fields'):
            validate_replay({**config, 'radar_sources': FIXTURE['config']['radar_sources']}, bundle)
        # A member named radar_track in a version 3 bundle is not read, as no member the version does not name is.
        validate_replay(config, {**bundle, 'radar_track': FIXTURE['bundle']['radar_track']})
        with_point = copy.deepcopy(bundle)
        with_point['geometry']['features'].append(radar_points(FIXTURE['bundle'])[0])
        with self.assertRaisesRegex(ValueError, 'Unsupported geographic feature role'):
            validate_replay(config, with_point)

    def test_versions_1_and_2_refuse_the_radar_fields(self):
        el_reno = json.loads((ROOT / 'exhibits/el-reno-2013/replay.json').read_text())
        el_reno_bundle = json.loads((ROOT / 'web/data.json').read_text(encoding='utf-8'))
        validate_replay(el_reno, el_reno_bundle)
        self.assertEqual(el_reno['schema_version'], 2)
        with self.assertRaisesRegex(ValueError, 'Unexpected replay fields'):
            validate_replay({**el_reno, 'radar_sources': FIXTURE['config']['radar_sources']}, el_reno_bundle)
        with self.assertRaisesRegex(ValueError, 'Unsupported coverage'):
            validate_replay({**el_reno, 'coverage': {**el_reno['coverage'], 'radar': 'lowest_sweep_velocity_couplet'}}, el_reno_bundle)
        as_radar = {**copy.deepcopy(el_reno), 'schema_version': 4}
        with self.assertRaisesRegex(ValueError, 'Unexpected replay fields'):
            validate_replay(as_radar, el_reno_bundle)
        as_radar.update(placement_sources=[], radar_sources=FIXTURE['config']['radar_sources'])
        with self.assertRaisesRegex(ValueError, 'Unsupported coverage'):
            validate_replay(as_radar, el_reno_bundle)

    def test_an_unknown_version_is_refused(self):
        config, bundle = changed([])
        config['schema_version'] = 5
        with self.assertRaisesRegex(ValueError, 'Unsupported replay version|Unexpected replay fields'):
            validate_replay(config, bundle)
        del config['radar_sources']
        with self.assertRaises(ValueError):
            validate_replay(config, bundle)

    def test_the_survey_checks_refuse_the_coverage_of_version_3_on_their_own(self):
        config, bundle = changed([])
        start, end = (datetime.fromisoformat(config['clock'][key].replace('Z', '+00:00')) for key in ('start_utc', 'end_utc'))
        validate_survey_anchors(config, bundle, start, end)
        config['coverage'] = dict(SURVEY_COVERAGE)
        with self.assertRaisesRegex(ValueError, 'Survey anchors admit one combination'):
            validate_survey_anchors(config, bundle, start, end)

    def test_publication_binds_the_bundle_and_keeps_the_radar_sources(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            inputs = radar_replay_root(root)
            packet = build_event_packages(root, inputs)
        event_id = FIXTURE['entry']['id']
        manifest, (name, raw) = packet[f'events/{event_id}.json'], inputs[event_id]
        self.assertEqual(manifest['schema_version'], 4)
        self.assertEqual(manifest['bundle_sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual(manifest['radar_sources'], FIXTURE['config']['radar_sources'])
        self.assertEqual(manifest['placement_sources'], FIXTURE['config']['placement_sources'])
        self.assertEqual(manifest['coverage'], RADAR_COVERAGE)
        self.assertEqual(packet[name], raw)
        self.assertEqual(packet['events/el-reno-2013.json']['schema_version'], 2)
        self.assertNotIn('radar_sources', packet['events/el-reno-2013.json'])


if __name__ == '__main__':
    unittest.main()
