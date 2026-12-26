"""Replay manifest version 3 on an authored fixture. Nothing here is a historical record."""
import copy
import hashlib
import json
import re
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from atlas.event_package import build_event_packages, validate_replay
from atlas.survey_anchors import SURVEY_COVERAGE, distance_at, position_at_distance, validate_survey_anchors

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / 'tests/fixtures/survey-anchors-synthetic.json').read_text(encoding='utf-8'))


def changed(steps):
    """The fixture after one refusal's steps. Each step sets or deletes the value at a path."""
    document = {'config': copy.deepcopy(FIXTURE['config']), 'bundle': copy.deepcopy(FIXTURE['bundle'])}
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


def all_tip_package(total=4000, minutes=10):
    """The fixture cut down to its two tips, on a midline of a given length and a clock of a given number of minutes."""
    config, bundle = changed([])
    end = f'2000-01-01T{minutes // 60:02d}:{minutes % 60:02d}:00Z'
    config['placement_sources'] = []
    config['clock']['end_utc'] = end
    features = bundle['geometry']['features']
    features[1]['properties']['cumulative_m'][-1] = total
    features[-1]['properties'].update(utc=end, along_m=total)
    bundle['geometry']['features'] = features[:3] + features[-1:]
    rows = bundle['anchor_rows']['rows']
    rows[-1].update(utc=end, along_m=total)
    bundle['anchor_rows']['rows'] = [rows[0], rows[-1]]
    bundle['anchor_rows']['legs'] = [{'from': 'start', 'to': 'end', 'basis': 'interpolation', 'length_m': total}]
    bundle['clock_notes']['notes'] = []
    return config, bundle


def survey_replay_root(root):
    """A publication root that holds El Reno and the synthetic version 3 event."""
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


class SurveyAnchorPackageTests(unittest.TestCase):
    def setUp(self):
        self.el_reno = json.loads((ROOT / 'exhibits/el-reno-2013/replay.json').read_text())
        self.el_reno_bundle = json.loads((ROOT / 'web/data.json').read_text(encoding='utf-8'))

    def test_fixture_is_admitted(self):
        validate_replay(*changed([]))

    def test_each_listed_change_is_refused(self):
        self.assertEqual(len(FIXTURE['refusals']), 59)
        for case in FIXTURE['refusals']:
            with self.subTest(case['name']):
                with self.assertRaisesRegex(ValueError, re.escape(case['python'])):
                    validate_replay(*changed(case['steps']))

    def test_each_change_inside_a_limit_is_still_admitted(self):
        self.assertEqual(len(FIXTURE['admitted']), 3)
        for case in FIXTURE['admitted']:
            with self.subTest(case['name']):
                validate_replay(*changed(case['steps']))

    def test_the_word_check_reads_ascii_letters_as_the_browser_does(self):
        for label, refused in (('Row 1 \u00e9observed', True), ('Row 1 ob\u017ferved', False), ('Row 1 OBSERVED', True)):
            with self.subTest(label):
                config, bundle = changed([])
                bundle['anchor_rows']['rows'][1]['label'] = label
                if refused:
                    with self.assertRaisesRegex(ValueError, 'may not call its position observed, surveyed or measured'):
                        validate_replay(config, bundle)
                else:
                    validate_replay(config, bundle)

    def test_an_unknown_version_is_refused(self):
        config, bundle = changed([])
        # Version 4 is known since the radar points, so the unknown version here is 5.
        config['schema_version'] = 5
        with self.assertRaises(ValueError):
            validate_replay(config, bundle)
        del config['placement_sources']
        with self.assertRaises(ValueError):
            validate_replay(config, bundle)

    def test_the_survey_checks_refuse_another_coverage_on_their_own(self):
        config, bundle = changed([])
        start, end = (datetime.fromisoformat(config['clock'][key].replace('Z', '+00:00')) for key in ('start_utc', 'end_utc'))
        validate_survey_anchors(config, bundle, start, end)
        config['coverage']['appearance'] = 'bounded_timeline'
        with self.assertRaisesRegex(ValueError, 'Survey anchors admit one combination'):
            validate_survey_anchors(config, bundle, start, end)

    def test_a_clock_on_a_day_the_calendar_does_not_hold_is_refused(self):
        text = json.dumps({'config': FIXTURE['config'], 'bundle': FIXTURE['bundle']})
        document = json.loads(text.replace('2000-01-01T', '2001-02-29T'))
        with self.assertRaises(ValueError):
            validate_replay(document['config'], document['bundle'])

    def test_el_reno_keeps_its_own_version_and_coverage(self):
        validate_replay(self.el_reno, self.el_reno_bundle)
        self.assertEqual(self.el_reno['schema_version'], 2)
        as_survey = {**copy.deepcopy(self.el_reno), 'schema_version': 3}
        with self.assertRaisesRegex(ValueError, 'Unexpected replay fields'):
            validate_replay(as_survey, self.el_reno_bundle)
        as_survey['placement_sources'] = []
        with self.assertRaisesRegex(ValueError, 'Unsupported coverage'):
            validate_replay(as_survey, self.el_reno_bundle)
        as_survey['coverage'] = dict(SURVEY_COVERAGE)
        with self.assertRaisesRegex(ValueError, 'Unsupported geographic feature role'):
            validate_replay(as_survey, self.el_reno_bundle)

    def test_earlier_versions_refuse_the_new_values_as_before(self):
        for key, value in SURVEY_COVERAGE.items():
            if self.el_reno['coverage'][key] == value:
                continue
            with self.subTest(key):
                config = copy.deepcopy(self.el_reno)
                config['coverage'][key] = value
                with self.assertRaisesRegex(ValueError, 'Unsupported coverage'):
                    validate_replay(config, self.el_reno_bundle)
        for version in (1, 2):
            with self.subTest(version=version):
                config, bundle = changed([])
                config['schema_version'] = version
                with self.assertRaisesRegex(ValueError, 'Unexpected replay fields'):
                    validate_replay(config, bundle)
                del config['placement_sources']
                with self.assertRaisesRegex(ValueError, 'Unsupported coverage'):
                    validate_replay(config, bundle)

    def test_an_all_tip_package_needs_no_placement_source(self):
        config, bundle = all_tip_package()
        self.assertEqual(config['placement_sources'], [])
        self.assertEqual(len(bundle['anchor_rows']['rows']), 2)
        validate_replay(config, bundle)

    def test_the_marker_reaches_the_last_pin_without_passing_it(self):
        # With this clock and this length, distance times seconds over seconds lands one rounding step past the end.
        total, seconds = 59000.03, 4920
        self.assertGreater(total * seconds / seconds, total)
        config, bundle = all_tip_package(total=total, minutes=82)
        validate_replay(config, bundle)
        pins = [(0, 0), (seconds, total)]
        self.assertEqual(distance_at(pins, seconds), total)
        self.assertTrue(all(0 <= distance_at(pins, second) <= total for second in range(seconds + 1)))
        line = bundle['geometry']['features'][1]
        self.assertEqual(position_at_distance(line['geometry']['coordinates'], line['properties']['cumulative_m'], distance_at(pins, seconds)),
                         [0.04, 0.005])

    def test_distance_is_linear_in_time_between_neighboring_pins(self):
        pins = [(0, 0), (120, 1500), (420, 3200), (600, 4000)]
        self.assertEqual(distance_at(pins, 0), 0)
        self.assertEqual(distance_at(pins, 60), 750)
        self.assertEqual(distance_at(pins, 120), 1500)
        self.assertAlmostEqual(distance_at(pins, 240), 2180)
        self.assertEqual(distance_at(pins, 600), 4000)
        for outside in (-1, 601, float('nan')):
            with self.assertRaises(ValueError):
                distance_at(pins, outside)

    def test_position_uses_the_carried_distances_and_not_the_coordinates(self):
        # The second segment is longer in degrees than the first. Its carried length is the same, and that is what counts.
        coordinates, cumulative = [[0, 0], [0.01, 0], [0.03, 0.02]], [0, 1000, 2000]
        self.assertEqual(position_at_distance(coordinates, cumulative, 0), [0, 0])
        self.assertEqual(position_at_distance(coordinates, cumulative, 1000), [0.01, 0])
        longitude, latitude = position_at_distance(coordinates, cumulative, 1500)
        self.assertAlmostEqual(longitude, 0.02)
        self.assertAlmostEqual(latitude, 0.01)
        self.assertEqual(position_at_distance(coordinates, cumulative, 2000), [0.03, 0.02])
        for outside in (-0.5, 2000.5):
            with self.assertRaises(ValueError):
                position_at_distance(coordinates, cumulative, outside)

    def test_publication_binds_the_bundle_and_keeps_the_placement_sources(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            inputs = survey_replay_root(root)
            packet = build_event_packages(root, inputs)
        event_id = FIXTURE['entry']['id']
        manifest, (name, raw) = packet[f'events/{event_id}.json'], inputs[event_id]
        self.assertEqual(manifest['bundle_sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual(manifest['placement_sources'], FIXTURE['config']['placement_sources'])
        self.assertEqual(manifest['coverage'], SURVEY_COVERAGE)
        self.assertEqual(packet[name], raw)
        self.assertEqual(packet['events/el-reno-2013.json']['schema_version'], 2)
        self.assertNotIn('placement_sources', packet['events/el-reno-2013.json'])


if __name__ == '__main__':
    unittest.main()
