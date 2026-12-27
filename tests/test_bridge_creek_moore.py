"""The Bridge Creek and Moore placement, computed again from its retained sources.

The numbers held here are the ones `docs/bridge-creek-moore-survey-anchors.md`
prints. If the method or a source changes and a number moves, this test fails
and the note has to be brought up to date with it.
"""
import copy
import hashlib
import json
import os
import shutil
import statistics
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from atlas.bridge_creek_moore import (EVENT, FOLDER, KML_NAME, SELECTION, Placement, cut_extract, dump_references,
                                      extract_references, published_ring, ring_area, runs_near, window_of)
from atlas.event_package import validate_replay
from atlas.outline_midline import inside, point_to_line
from atlas.survey_anchors import distance_at, position_at_distance

ROOT = Path(__file__).resolve().parents[1]
# Row, distance along the midline in km, range in km, width of the outline in m, as the note's table prints them.
NOTE_ROWS = {
    'start': (0.00, None, None), 'row-1': (3.31, (3.11, 3.52), 1102), 'row-2': (None, (14.98, 24.72), (1124, 1448)),
    'row-3': (24.73, (24.39, 25.03), 1431), 'row-4': (26.13, None, 1301), 'row-5': (33.72, None, 412),
    'row-6': (34.89, (34.81, 34.90), 402), 'row-7': (42.37, (42.24, 42.57), 515), 'row-8': (44.98, None, 508),
    'row-9': (47.39, (47.04, 47.69), 501), 'row-10': (48.50, (48.23, 48.75), 516), 'row-11': (54.41, (54.31, 54.49), 450),
    'row-12': (None, (55.26, 56.13), (223, 412)), 'row-13': (56.09, None, 255), 'end': (59.65, None, None),
}
# From, to, km, minutes and m per second, as the note's table of speeds prints them.
NOTE_LEGS = [
    ('start', 'row-1', 3.31, 2, 27.6), ('row-1', 'row-3', 21.41, 32, 11.2), ('row-3', 'row-4', 1.40, 2, 11.7),
    ('row-4', 'row-5', 7.59, 7, 18.1), ('row-5', 'row-6', 1.17, 3, 6.5), ('row-6', 'row-7', 7.48, 10, 12.5),
    ('row-7', 'row-8', 2.61, 5, 8.7), ('row-8', 'row-9', 2.40, 2, 20.0), ('row-9', 'row-10', 1.11, 1, 18.6),
    ('row-10', 'row-11', 5.91, 8, 12.3), ('row-11', 'row-13', 1.69, 3, 9.4), ('row-13', 'end', 3.56, 7, 8.5),
]
# How far the meeting point of the two roads lies from the midline, in m, as the note prints it.
NOTE_JUNCTIONS = {'row-4': 1015, 'row-5': 1511, 'row-8': 66, 'row-13': 106}


def stamp(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00'))


class BridgeCreekMooreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.placement = Placement(ROOT)
        cls.bundle = cls.placement.bundle()
        cls.config = cls.placement.config
        cls.features = cls.bundle['geometry']['features']
        cls.rows = {row['id']: row for row in cls.bundle['anchor_rows']['rows']}
        # The pins. A radar point of the package is a Point too, and it is no pin.
        cls.points = [feature for feature in cls.features
                      if feature['geometry']['type'] == 'Point' and feature['properties']['role'] == 'estimated_anchor_position']
        cls.line = next(feature for feature in cls.features if feature['geometry']['type'] == 'LineString')
        start = stamp(cls.config['clock']['start_utc'])
        cls.start = start
        cls.pins = [((stamp(point['properties']['utc']) - start).total_seconds(), point['properties']['along_m']) for point in cls.points]

    def marker(self, seconds):
        along = distance_at(self.pins, seconds)
        return along, position_at_distance(self.line['geometry']['coordinates'], self.line['properties']['cumulative_m'], along)

    def test_the_retained_kml_is_the_published_file(self):
        raw = (ROOT / FOLDER / KML_NAME).read_bytes()
        self.assertEqual(len(raw), 153447)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), '0382939d07a8cb1a34c2a484c8a5c86bb29cfd4f461ed0bbbb6297c3ee3053eb')
        self.assertEqual(self.config['geography_source']['sha256'], hashlib.sha256(raw).hexdigest())
        ring, description = published_ring(raw, 'A9')
        self.assertEqual(len(ring), 393)
        self.assertEqual(ring[0], ring[-1])
        for label in ('<b>F:</b> <i>5</i>', '<b>DATETIME:</b> <i>3/2326</i>', '<b>END_TIME:</b> <i>4/0048</i>', '<b>SOURCE:</b> <i>Detailed survey</i>'):
            self.assertIn(label, description)

    def test_the_outline_in_the_bundle_is_the_published_ring_untouched(self):
        ring, _ = published_ring((ROOT / FOLDER / KML_NAME).read_bytes(), 'A9')
        outline = next(feature for feature in self.features if feature['geometry']['type'] == 'Polygon')
        self.assertEqual(outline['geometry']['coordinates'], [ring])
        self.assertEqual(outline['properties']['role'], 'published_damage_outline')
        area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(self.placement.outline.ring, self.placement.outline.ring[1:]))) / 2
        self.assertEqual(round(area / 1e6, 1), 49.3)

    def test_the_two_small_rings_are_kept_as_published_and_are_not_drawn(self):
        kept = self.bundle['geometry']['source']['rings_not_drawn']
        self.assertEqual(kept['rings'], self.placement.other_rings)
        self.assertEqual([len(ring) for ring in kept['rings']], [4, 4])
        self.assertIn('are not drawn', kept['statement'])
        plane, main = self.placement.plane, self.placement.outline.ring
        areas, farthest = [], 0.0
        for ring in kept['rings']:
            flat = plane.line(ring)
            areas.append(abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(flat, flat[1:]))) / 2)
            farthest = max(farthest, max(point_to_line(point, main) for point in flat))
            self.assertFalse(any(inside(main, *point) and point_to_line(point, main) > 0.02 for point in flat))
        self.assertEqual(round(areas[0], 1), 2.2)
        self.assertLess(areas[1], 0.001)
        self.assertLess(farthest, 1.2)
        self.assertEqual(len([feature for feature in self.features if feature['geometry']['type'] == 'Polygon']), 1)

    def test_the_midline_has_the_length_and_the_tips_the_note_prints(self):
        midline = self.placement.midline
        self.assertEqual(len(midline.line), 1201)
        self.assertEqual(round(midline.length / 1e3, 2), 59.65)
        self.assertEqual(round(midline.length / 1609.344, 2), 37.06)
        first, second, apart = self.placement.outline.tips()
        self.assertEqual(round(apart / 1e3, 2), 57.36)
        coordinates = self.line['geometry']['coordinates']
        self.assertEqual([round(value, 5) for value in coordinates[0]], [-97.89297, 35.12744])
        self.assertEqual([round(value, 5) for value in coordinates[-1]], [-97.41704, 35.4667])
        self.assertEqual(self.line['properties']['cumulative_m'][0], 0)
        self.assertEqual(self.line['properties']['cumulative_m'][-1], round(midline.length, 3))
        self.assertTrue(all(inside(self.placement.outline.ring, *point) for point in midline.line[1:-1]))
        self.assertIn('It is not a center line from any survey.', self.line['properties']['derivation'])

    def test_the_width_of_the_outline_along_the_midline(self):
        midline = self.placement.midline
        widths = midline.widths(0.0, midline.length)
        self.assertEqual(round(max(widths)), 1449)
        self.assertEqual(round((50.0 + 10.0 * widths.index(max(widths))) / 1e3, 2), 25.02)
        self.assertEqual(round(statistics.median(widths)), 641)

    def test_every_row_stands_where_the_note_prints_it(self):
        self.assertEqual(list(self.rows), list(NOTE_ROWS))
        for identity, (along, span, width) in NOTE_ROWS.items():
            with self.subTest(identity):
                row = self.rows[identity]
                self.assertEqual(None if row['along_m'] is None else round(row['along_m'] / 1e3, 2), along)
                self.assertEqual(None if row['range_m'] is None else tuple(round(value / 1e3, 2) for value in row['range_m']), span)
                found = row['outline_width_m']
                self.assertEqual(tuple(found) if isinstance(found, list) else found, width)

    def test_each_junction_lies_as_far_from_the_midline_as_the_note_prints(self):
        for identity, metres in NOTE_JUNCTIONS.items():
            with self.subTest(identity):
                self.assertEqual(self.rows[identity]['placement'], 'junction_point')
                self.assertTrue(self.rows[identity]['reference'].endswith(f', {metres:,} m from the midline'))
        seed = {row['id']: row for row in self.placement.seed['rows']}
        outside = {identity: not inside(self.placement.outline.ring, *self.placement.plane.to_xy(*self.placement.place(seed[identity])['reference']))
                   for identity in NOTE_JUNCTIONS}
        self.assertEqual(outside, {'row-4': True, 'row-5': True, 'row-8': False, 'row-13': False})

    def test_the_middle_of_each_crossing_piece_lies_on_the_midline_and_the_amber_edge_does_not(self):
        seed = {row['id']: row for row in self.placement.seed['rows']}
        off = {identity: round(self.placement.place(row)['middle_from_midline_m']) for identity, row in seed.items()
               if row['placement'] in ('line_crossing', 'edge_contact')}
        self.assertEqual(off.pop('row-1'), 363)
        self.assertEqual(sorted(off), ['row-10', 'row-11', 'row-3', 'row-6', 'row-7', 'row-9'])
        self.assertTrue(all(1 <= value <= 9 for value in off.values()), off)

    def test_the_legs_and_the_speeds_that_follow_from_them(self):
        legs = self.bundle['anchor_rows']['legs']
        self.assertEqual(len(legs), len(NOTE_LEGS))
        for leg, (first, second, km, minutes, speed) in zip(legs, NOTE_LEGS):
            with self.subTest(first):
                self.assertEqual((leg['from'], leg['to'], leg['basis']), (first, second, 'interpolation'))
                self.assertEqual(round(leg['length_m'] / 1e3, 2), km)
                seconds = (stamp(self.rows[second]['utc']) - stamp(self.rows[first]['utc'])).total_seconds()
                self.assertEqual(seconds, minutes * 60)
                self.assertEqual(round(leg['length_m'] / seconds, 1), speed)
        self.assertEqual(self.pins[-1][0], 82 * 60)
        self.assertEqual(round(self.pins[-1][1] / self.pins[-1][0], 1), 12.1)
        self.assertEqual(round(sum(km for _, _, km, _, _ in NOTE_LEGS), 2), 59.64)

    def test_the_marker_stays_on_the_outline_at_every_second(self):
        ring, plane = self.placement.outline.ring, self.placement.plane
        worst = 0.0
        for second in range(int(self.pins[-1][0]) + 1):
            point = plane.to_xy(*self.marker(second)[1])
            if not inside(ring, *point):
                worst = max(worst, point_to_line(point, ring))
        self.assertLessEqual(worst, 1.0)

    def test_each_unpinned_row_holds_the_marker_at_its_printed_minute(self):
        held = {}
        for identity in ('row-2', 'row-12'):
            row = self.rows[identity]
            self.assertEqual((row['placement'], row['along_m']), ('stretch', None))
            along, _ = self.marker((stamp(row['utc']) - self.start).total_seconds())
            self.assertTrue(row['range_m'][0] <= along <= row['range_m'][1])
            held[identity] = round(along / 1e3, 2)
        self.assertEqual(held, {'row-2': 16.03, 'row-12': 55.53})
        # The two other Bridge Creek times of the clock note also fall inside the stretch.
        low, high = self.rows['row-2']['range_m']
        for minute, km in ((24, 18.04), (28, 20.71)):
            along, _ = self.marker(minute * 60)
            self.assertEqual(round(along / 1e3, 2), km)
            self.assertTrue(low <= along <= high)
        self.assertEqual(round((high - low) / 1e3, 2), 9.74)

    def test_the_package_says_estimate_and_interpolation_and_registers_no_appearance(self):
        validate_replay(self.config, copy.deepcopy(self.bundle))
        self.assertEqual(self.config['schema_version'], 4)
        self.assertEqual(self.config['coverage'], {'positions': 'survey_time_anchors', 'between_positions': 'outline_midline_constant_speed',
                                                   'camera': 'free_orbit', 'appearance': 'none', 'radar': 'lowest_sweep_velocity_couplet'})
        self.assertEqual(len(self.points), 13)
        self.assertEqual({point['properties']['basis'] for point in self.points}, {'estimate'})
        self.assertEqual({row['basis'] for row in self.rows.values()}, {'estimate'})
        self.assertEqual({leg['basis'] for leg in self.bundle['anchor_rows']['legs']}, {'interpolation'})
        for member in ('appearance_timeline', 'reported_widths', 'funnel_estimate', 'cameras'):
            self.assertNotIn(member, self.bundle)
        self.assertEqual(self.bundle['footage'], {'event': EVENT, 'sources': [], 'anchors': []})
        self.assertEqual(self.bundle['timeline_media'], {'event': EVENT, 'frames': []})
        text = json.dumps(self.bundle['anchor_rows']).lower()
        for word in ('observed', 'surveyed', 'measured', 'reconstruct', 'funnel', 'rating'):
            self.assertNotIn(word, text)

    def test_two_changes_the_package_must_not_survive(self):
        moved = copy.deepcopy(self.bundle)
        point = next(feature for feature in moved['geometry']['features'] if feature['properties'].get('row') == 'row-7')
        self.assertEqual(point['properties']['utc'], '1999-05-04T00:22:00Z')
        point['properties']['utc'] = '1999-05-04T00:23:00Z'
        with self.assertRaisesRegex(ValueError, 'A pinned row and its anchor position differ'):
            validate_replay(self.config, moved)
        labeled = copy.deepcopy(self.bundle)
        for feature in labeled['geometry']['features']:
            if feature['geometry']['type'] == 'Point':
                feature['properties']['basis'] = 'observed'
        with self.assertRaisesRegex(ValueError, 'An anchor position is an estimate and must say so'):
            validate_replay(self.config, labeled)

    def test_each_row_keeps_the_printed_words_and_names_its_files(self):
        printed = {identity: (row['place_as_printed'], row['time_as_printed']) for identity, row in self.rows.items()}
        self.assertEqual([place for place, _ in printed.values()], [
            '2 mi SSW of Amber', 'Southeast edge of Amber', 'Bridge Creek', 'Tornado A9 moves into McClain County',
            'Newcastle (near Interstate 44 and State Highway 76)', 'Newcastle (near Interstate 44 and State Highway 37)',
            'Oklahoma City (southwest city limits at Canadian River and Cleveland County line)', 'Moore (west city limits)',
            'Moore (Interstate 35 and Shields Blvd.)', 'Oklahoma City (city limits at Eastern Ave.)',
            'Oklahoma City (SE 89th St. and Oklahoma County line)', 'Del City (city limits at SE 44th St.)',
            'Tinker AFB (northwest corner of base)', 'Midwest City (city limits at SE 29th St. and Sooner Rd.)', 'Midwest City'])
        table_2 = 'Speheger, Doswell and Stumpf (2002), Table 2, page 372'
        table_1 = 'Speheger, Doswell and Stumpf (2002), Table 1, page 364, row A9'
        for number in range(1, 14):
            self.assertEqual(self.rows[f'row-{number}']['locator'], f'{table_2}, row {number} of the rows for A9')
        self.assertTrue(self.rows['start']['locator'].startswith(table_1) and self.rows['end']['locator'].startswith(table_1))
        # Each feature a row names carries the name its Census file gives it.
        named = {feature['id']: feature['attributes'] for entry in self.placement.references['files'] for feature in entry['features']}
        for row in self.placement.seed['rows']:
            for item in row['placed_from']:
                attributes = named[item['feature']]
                names = attributes['FULLNAME'] if isinstance(attributes.get('FULLNAME'), list) else [
                    attributes.get('NAMELSAD00') or attributes.get('NAMELSAD10') or attributes['FULLNAME']]
                for name in names:
                    self.assertIn(name, item['names'], row['id'])
        self.assertEqual([time for _, time in printed.values()],
                         ['2326', '2328', '2347', '0000', '0002', '0009', '0012', '0022', '0027', '0029', '0030', '0038', '0040', '0041', '0048'])
        kml = self.config['geography_source']['sha256']
        census = {source['sha256'] for source in self.config['placement_sources']}
        self.assertEqual(len(census), 7)
        used = set()
        for identity, row in self.rows.items():
            named = {item['sha256'] for item in row['placed_from']}
            self.assertIn(kml, named)
            if row['placement'] == 'outline_tip':
                self.assertEqual(named, {kml})
            else:
                self.assertTrue(named - {kml} <= census and named - {kml}, identity)
            used |= named - {kml}
        self.assertEqual(used, census)

    def test_the_times_shown_are_the_printed_minutes_in_central_daylight_time(self):
        self.assertEqual([point['properties']['display_time'] for point in self.points],
                         ['6:26 PM CDT', '6:28 PM CDT', '7:00 PM CDT', '7:02 PM CDT', '7:09 PM CDT', '7:12 PM CDT', '7:22 PM CDT',
                          '7:27 PM CDT', '7:29 PM CDT', '7:30 PM CDT', '7:38 PM CDT', '7:41 PM CDT', '7:48 PM CDT'])

    def test_every_clock_note_keeps_every_value_and_prefers_none(self):
        notes = {note['id']: note for note in self.bundle['clock_notes']['notes']}
        self.assertEqual(list(notes), ['start-time', 'bridge-creek-time', 'end-time', 'length', 'injured', 'how-timed', 'margin'])
        values = {identity: [value['value'] for value in note['values']] for identity, note in notes.items()}
        self.assertEqual(values['start-time'], ['2326', '2326:30', '1823 CDT, 2323 UTC'])
        self.assertEqual(values['bridge-creek-time'], ['2347', 'about 2350', '2354 UTC'])
        self.assertEqual(values['end-time'], ['0048', '0047'])
        self.assertEqual(values['length'], ['37 miles', '38 miles', '61 km'])
        self.assertEqual(values['injured'], ['583', '295'])
        self.assertEqual(notes['bridge-creek-time']['shown'], {'when': 'inside_stretch', 'row': 'row-2'})
        self.assertEqual(notes['start-time']['shown'], {'when': 'between_rows', 'from': 'start', 'to': 'row-1'})
        self.assertEqual(notes['end-time']['shown'], {'when': 'between_rows', 'from': 'row-13', 'to': 'end'})
        self.assertEqual({note['shown']['when'] for identity, note in notes.items() if identity in ('length', 'injured', 'how-timed', 'margin')}, {'always'})
        self.assertEqual(values['how-timed'], [
            'The video and radar data enabled the surveyors to determine the times at which the tornado crossed certain points along its path.',
            'Times along the path were calculated from known damage times and radar positions of tornado signatures.'])
        self.assertEqual(values['margin'], [
            'We estimate that the times listed in Table 1 have a margin of error of 1 min in most cases, and 3 min in the worst cases.'])
        self.assertEqual({identity: note['statement'] for identity, note in notes.items() if note['statement']}, {
            'how-timed': 'Neither paper offers its times as independent of radar.',
            'margin': 'Speheger and colleagues state this margin for the times of Table 1 and none for the times of Table 2.'})
        self.assertEqual({identity: note['kind'] for identity, note in notes.items()}, {
            'start-time': 'source_conflict', 'bridge-creek-time': 'source_conflict', 'end-time': 'source_conflict', 'length': 'source_conflict',
            'injured': 'source_conflict', 'how-timed': 'source_statement', 'margin': 'source_statement'})
        locators = [value['locator'] for note in notes.values() for value in note['values']]
        # The third start is the one the event page prints and Storm Data later changed. Its note says both.
        changed = notes['start-time']['values'][2]['locator']
        self.assertIn('in a table the page introduces as preliminary reports, which prints 1823 under the heading Time (CDT)', changed)
        self.assertIn('later changed this beginning time from 1723 CST, the same minute, to 1726 CST, 2326 UTC', changed)
        record = (ROOT / 'research/bridge-creek-moore-anchors-2026-12-15.md').read_text(encoding='utf-8')
        self.assertIn('"was changed from 1723 CST to 1726 CST"', record)
        # The page calls one count of injured an estimate and the table with the other one preliminary.
        estimated, preliminary = [value['locator'] for value in notes['injured']['values']]
        self.assertIn('The page says that the number was estimated', estimated)
        self.assertIn('in a table the page introduces as preliminary reports', preliminary)
        self.assertEqual(len(locators), 16)
        self.assertEqual(hashlib.sha256(json.dumps(locators).encode('utf-8')).hexdigest(), 'f955ffc8951dd220f10d79fe487079409d29d9e62ffe1072bfb011c2b65ddca4')
        self.assertIn('1 minute in most cases and 3 minutes in the worst', self.config['clock']['basis'])

    def test_a_rule_that_finds_another_number_of_pieces_stops_the_build(self):
        row = copy.deepcopy(next(row for row in self.placement.seed['rows'] if row['id'] == 'row-11'))
        self.assertEqual(row['rule']['pieces'], 3)
        row['rule']['pieces'] = 1
        with self.assertRaisesRegex(ValueError, 'Expected 1 pieces inside the outline and found 3'):
            self.placement.place(row)

    def test_a_stretch_rule_that_finds_another_number_of_runs_or_rings_stops_the_build(self):
        seed = next(row for row in self.placement.seed['rows'] if row['id'] == 'row-2')
        self.assertEqual(seed['rule'], {'kind': 'inside_outer_limit', 'area': 'place-bridge-creek', 'rings': 5, 'runs': 1})
        row = copy.deepcopy(seed)
        row['rule']['runs'] = 2
        with self.assertRaisesRegex(ValueError, 'Expected 2 runs of the midline inside the area and found 1'):
            self.placement.place(row)
        row = copy.deepcopy(seed)
        row['rule']['rings'] = 4
        with self.assertRaisesRegex(ValueError, 'Expected 4 rings and found 5'):
            self.placement.place(row)
        # The four rings of the base lie side by side, so none of them is an outer limit of the others.
        row = copy.deepcopy(seed)
        row['rule'].update(area='base-tinker', rings=4)
        with self.assertRaisesRegex(ValueError, 'Expected every other ring inside the outer limit'):
            self.placement.place(row)

    def test_the_bridge_creek_stretch_is_what_the_outer_limit_encloses_and_not_the_town_as_drawn(self):
        placement, row = self.placement, self.rows['row-2']
        rings = placement.features['place-bridge-creek']
        areas = sorted((ring_area(ring) for ring in rings), reverse=True)
        self.assertEqual([round(area / 1e6, 2) for area in areas], [57.94, 24.25, 16.59, 11.25, 1.63])
        self.assertEqual(round(sum(areas[1:]) / 1e6, 2), 53.71)
        # The town as drawn is the outer ring less the four rings inside it, and the file's own land area agrees.
        attributes = next(feature['attributes'] for entry in placement.references['files'] for feature in entry['features']
                          if feature['id'] == 'place-bridge-creek')
        stated = int(attributes['ALAND10']) + int(attributes['AWATER10'])
        self.assertEqual(stated, 4235737)
        self.assertLess(abs(areas[0] - sum(areas[1:]) - stated) / stated, 0.002)
        # The midline crosses that strip four times, for 111 m in all. The stretch is the span the outer limit encloses.
        strip = placement.midline.runs_inside(rings)
        self.assertEqual([[round(low / 1e3, 2), round(high / 1e3, 2)] for low, high in strip],
                         [[14.98, 15.01], [18.88, 18.92], [20.81, 20.82], [24.7, 24.72]])
        self.assertEqual(round(sum(high - low for low, high in strip)), 111)
        self.assertEqual([round(value, 3) for value in (strip[0][0], strip[-1][1])], row['range_m'])
        # At each of the three Bridge Creek times the marker is in an area the town of 2010 leaves out.
        for minute in (21, 24, 28):
            along, _ = self.marker(minute * 60)
            self.assertTrue(row['range_m'][0] <= along <= row['range_m'][1])
            self.assertFalse(any(low <= along <= high for low, high in strip))
        self.assertIn('Outer limit of the Bridge Creek town', row['reference'])
        self.assertIn('a strip that leaves out four areas', row['reference'])

    def test_a_road_that_touches_no_piece_or_two_pieces_stops_the_build(self):
        seed = next(row for row in self.placement.seed['rows'] if row['id'] == 'row-9')
        self.assertEqual(seed['rule']['touched_by'], 'road-eastern-avenue')
        row = copy.deepcopy(seed)
        row['rule']['touched_by'] = 'road-se-29th-street'
        with self.assertRaisesRegex(ValueError, 'Expected the named road to touch one piece and no other'):
            self.placement.place(row)
        row['rule']['touched_by'] = 'place-moore'
        with self.assertRaisesRegex(ValueError, 'Expected the named road to touch one piece and no other'):
            self.placement.place(row)

    def test_a_source_that_differs_from_its_declared_digest_stops_the_build(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            shutil.copytree(ROOT / FOLDER, root / FOLDER)
            kml = root / FOLDER / KML_NAME
            raw = kml.read_bytes()
            kml.write_bytes(raw.replace(b'<i>A9</i>', b'<i>A9</i> ', 1))
            with self.assertRaisesRegex(ValueError, 'The retained KML differs from the declared geography source'):
                Placement(root)
            kml.write_bytes(raw)
            Placement(root)
            seed = root / FOLDER / 'replay.json'
            config = json.loads(seed.read_text(encoding='utf-8'))
            config['placement_sources'][0]['sha256'] = '0' * 64
            seed.write_text(json.dumps(config), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'The reference extract and the declared placement sources differ'):
                Placement(root)

    def test_the_extract_declares_the_seven_census_files_and_their_terms(self):
        references = self.placement.references
        self.assertEqual([(entry['url'], entry['sha256']) for entry in references['files']],
                         [(source['url'], source['sha256']) for source in self.config['placement_sources']])
        self.assertEqual([entry['url'].split('TIGER2010/')[1] for entry in references['files']], [path for path, _, _ in SELECTION])
        self.assertIn('TIGER\u00ae and TIGER/Line\u00ae are registered trademarks of the Census Bureau', references['statement'])
        self.assertIn('makes no warranty of the accuracy of the data', references['statement'])
        self.assertIn('not legal land descriptions', references['statement'])
        self.assertIn('2010 TIGER/Line Shapefiles [machine-readable data files]/ prepared by the U.S. Census Bureau, 2012', references['statement'])
        self.assertEqual(sum(len(entry['features']) for entry in references['files']), 18)
        raw = (ROOT / FOLDER / 'reference-lines.json').read_bytes()
        self.assertEqual(dump_references(references).encode('utf-8'), raw)
        # The extract is what the placement was computed from. A changed coordinate is a changed file.
        self.assertEqual(hashlib.sha256(raw).hexdigest(), '9f8473faa18e42cc87d6fd38c786b61f53a0d4f053960e3d284827db88644e4d')
        self.assertEqual(len(raw), 255052)

    def test_the_parts_of_the_extract_cutter_that_need_no_census_file(self):
        plane = self.placement.plane
        box = window_of(self.placement.ring, plane)
        self.assertEqual({'margin_m': 3000.0, **box}, self.placement.references['window'])
        wide = max(point[0] for point in self.placement.ring) - min(point[0] for point in self.placement.ring)
        self.assertAlmostEqual((box['east'] - box['west'] - wide) * plane.east, 6000.0, places=6)
        small = {'west': 0.0, 'south': 0.0, 'east': 10.0, 'north': 10.0}
        ring = [[-5.0, 5.0], [5.0, 5.0], [15.0, 5.0], [25.0, 5.0], [25.0, 30.0], [5.0, 30.0], [5.0, 8.0], [-5.0, 30.0], [-5.0, 5.0]]
        self.assertEqual(runs_near(ring, small), [[[-5.0, 5.0], [5.0, 5.0], [15.0, 5.0]], [[5.0, 30.0], [5.0, 8.0], [-5.0, 30.0]]])
        self.assertEqual(runs_near(ring, {'west': 100.0, 'south': 100.0, 'east': 110.0, 'north': 110.0}), [])

    def test_a_census_file_that_differs_from_its_declared_source_is_refused_before_anything_is_written(self):
        with tempfile.TemporaryDirectory() as folder:
            root, census = Path(folder) / 'root', Path(folder) / 'census'
            shutil.copytree(ROOT / FOLDER, root / FOLDER)
            census.mkdir()
            for relative, _, _ in SELECTION:
                (census / relative.rsplit('/', 1)[1]).write_bytes(b'not the published file')
            before = (root / FOLDER / 'reference-lines.json').read_bytes()
            with self.assertRaisesRegex(ValueError, 'tl_2010_40_county00.zip differs from the declared placement source. Nothing was written.'):
                cut_extract(root, census)
            self.assertEqual((root / FOLDER / 'reference-lines.json').read_bytes(), before)
            # A changed outline file is refused first, before any Census file is opened.
            (root / FOLDER / KML_NAME).write_bytes((ROOT / FOLDER / KML_NAME).read_bytes() + b' ')
            with self.assertRaisesRegex(ValueError, 'The outline file differs from its declared source. Nothing was written.'):
                cut_extract(root, Path(folder) / 'no such directory')
            self.assertEqual((root / FOLDER / 'reference-lines.json').read_bytes(), before)

    def test_the_extract_is_what_the_census_files_give(self):
        """Runs where the seven Census files are present. They are too large to keep in the repository."""
        directory = os.environ.get('ATLAS_CENSUS_FILES')
        if not directory:
            self.skipTest('ATLAS_CENSUS_FILES names no directory with the seven Census files')
        references = self.placement.references
        for entry in references['files']:
            raw = (Path(directory) / entry['name']).read_bytes()
            self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), (entry['bytes'], entry['sha256']), entry['name'])
        again = extract_references(directory, self.placement.ring, self.placement.plane, references['retrieved'])
        self.assertEqual(dump_references(again), (ROOT / FOLDER / 'reference-lines.json').read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory() as folder:
            shutil.copytree(ROOT / FOLDER, Path(folder) / FOLDER)
            (Path(folder) / FOLDER / 'reference-lines.json').write_bytes(b'{"retrieved": "2026-12-23"}')
            cut_extract(folder, directory)
            self.assertEqual((Path(folder) / FOLDER / 'reference-lines.json').read_bytes(), (ROOT / FOLDER / 'reference-lines.json').read_bytes())


if __name__ == '__main__':
    unittest.main()
