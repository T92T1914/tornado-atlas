"""The readings of two published figures of the 1999 path, computed again from the record that holds them.

The record prints the pixel positions that were read from Figure 1 of Burgess
and colleagues (2002) and from two panels of Figure 8 of Speheger and
colleagues (2002), and what they come to on the midline of the build. This
test reads the tables of the record and computes the second from the first.
The pixel positions are readings by eye. Nothing here checks them against
the figures, which the repository does not keep.
"""
import math
import unittest
from datetime import datetime
from pathlib import Path

from atlas.bridge_creek_moore import Placement
from atlas.outline_midline import cuts_of, inside, shared_border
from atlas.survey_anchors import distance_at

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / 'research' / 'bridge-creek-moore-figures-2026-12-23.md'
TIMES = ['2332', '2337', '2341', '2346', '2351', '2356', '0002', '0007', '0012', '0017', '0022', '0027', '0032', '0037', '0042']


def table_after(text, heading):
    """The body rows of the first table under a heading, as lists of cell text."""
    lines = text[text.index(heading):].splitlines()
    first = next(index for index, line in enumerate(lines) if line.startswith('|'))
    rows = []
    for line in lines[first + 2:]:
        if not line.startswith('|'):
            break
        rows.append([cell.strip() for cell in line.strip('|').split('|')])
    return rows


class FigureOneReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = RECORD.read_text(encoding='utf-8')
        cls.flat = ' '.join(cls.text.split())
        cls.placement = Placement(ROOT)
        cls.midline = cls.placement.midline
        bundle = cls.placement.bundle()
        start = datetime.fromisoformat(cls.placement.config['clock']['start_utc'].replace('Z', '+00:00'))
        cls.clock = start
        cls.pins = [((datetime.fromisoformat(feature['properties']['utc'].replace('Z', '+00:00')) - start).total_seconds(),
                     feature['properties']['along_m'], feature['properties']['row'])
                    for feature in bundle['geometry']['features'] if feature['properties']['role'] == 'estimated_anchor_position']
        marks = {row[0]: (float(row[1]), float(row[2])) for row in table_after(cls.text, '### The marks that fix the picture')}
        cls.marks = marks
        cls.ticks = [(row[0], float(row[1]), float(row[2]), row[3:]) for row in table_after(cls.text, '### The fifteen ticks')]
        # The picture's y runs down, so it is turned over before the two tips are laid on the two tips of the ring.
        cls.a = complex(marks['Southwest tip of the track'][0], -marks['Southwest tip of the track'][1])
        cls.b = complex(marks['Northeast tip of the track'][0], -marks['Northeast tip of the track'][1])
        cls.A, cls.B = complex(*cls.midline.at(0.0)), complex(*cls.midline.at(cls.midline.length))
        cls.scale = (cls.B - cls.A) / (cls.b - cls.a)

    def placed(self, x, y, scale=None):
        point = self.A + (scale or self.scale) * (complex(x, -y) - self.a)
        return (point.real, point.imag), self.midline.project((point.real, point.imag))

    def bar_columns(self):
        return self.marks['Right end of the scale bar'][0] - self.marks['Left end of the scale bar'][0] + 1

    def marker(self, label):
        seconds = ((int(label[:2]) - 23) % 24) * 3600 + (int(label[2:]) - 26) * 60
        return distance_at([(second, along) for second, along, _ in self.pins], seconds), seconds

    def test_the_record_holds_the_two_tips_the_scale_bar_and_fifteen_ticks_in_order(self):
        self.assertEqual(sorted(self.marks), ['Left end of the scale bar', 'Northeast tip of the track', 'Right end of the scale bar',
                                              'Southwest tip of the track'])
        self.assertEqual([label for label, *_ in self.ticks], TIMES)
        self.assertEqual(self.clock.isoformat(), '1999-05-03T23:26:00+00:00')
        for _, x, y, _ in self.ticks:
            self.assertTrue(0 <= x <= 926 and 0 <= y <= 708)

    def test_the_two_scales_and_the_rotation_are_the_ones_the_record_prints(self):
        bar = self.bar_columns()
        self.assertEqual(bar, 167)
        self.assertEqual(round(abs(self.B - self.A)), 57365)
        self.assertEqual(round(abs(self.b - self.a), 1), 939.2)
        self.assertEqual(round(abs(self.scale), 2), 61.08)
        self.assertEqual(round(10000 / bar, 2), 59.88)
        self.assertEqual(round((abs(self.scale) / (10000 / bar) - 1) * 100, 1), 2.0)
        self.assertEqual(round(math.degrees(math.atan2(self.scale.imag, self.scale.real)), 2), 0.58)
        for sentence in ('61.08 m per px', '59.88 m per px', '2.0 percent', '0.58 degrees', '57,365 m', '939.2 px'):
            self.assertIn(sentence, self.flat)

    def test_each_row_of_the_tick_table_follows_from_its_pixel_position(self):
        differences, offsets, within = [], [], 0
        for label, x, y, printed in self.ticks:
            point, (along, off) = self.placed(x, y)
            marker, _ = self.marker(label)
            self.assertEqual(printed, [f'{along / 1000:.2f}', f'{off:.0f}', f'{marker / 1000:.2f}', f'{(along - marker) / 1000:+.2f}'], label)
            differences.append(along - marker)
            offsets.append(off)
            within += inside(self.midline.outline.ring, *point)
        self.assertEqual((round(min(differences)), round(max(differences))), (-1458, 1932))
        self.assertEqual((round(min(offsets)), round(max(offsets))), (9, 336))
        self.assertEqual(within, 14)
        self.assertFalse(inside(self.midline.outline.ring, *self.placed(*self.ticks[TIMES.index('0012')][1:3])[0]))
        # The prose gives the sign of each run of ticks and the two ends of the run that lies behind.
        signs = ''.join('+' if difference > 0 else '-' for difference in differences)
        self.assertEqual(signs, '-' + '+' * 6 + '-' * 7 + '+')
        behind = [-difference / 1000 for difference in differences[TIMES.index('0007'):TIMES.index('0042')]]
        self.assertEqual((f'{min(behind):.2f}', f'{max(behind):.2f}', f'{differences[-1] / 1000:.2f}'), ('0.32', '1.31', '0.30'))
        speed = self.midline.length / 4920
        self.assertEqual((round(speed, 1), round(max(differences) / speed, -1)), (12.1, 160))
        for sentence in ('1.46 km behind', '1.93 km ahead', '9 to 336 m', 'Fourteen of the fifteen', 'From 2337 to 0002 it is ahead',
                         'behind by 0.32 to 1.31 km', 'at 0042 it is 0.30 km ahead', '12.1 m per second', 'about 160 seconds of travel'):
            self.assertIn(sentence, self.flat)

    def test_the_ticks_at_the_minute_of_a_pin_are_the_four_the_record_names(self):
        by_second = {second: (along, row) for second, along, row in self.pins}
        found = {}
        for label, x, y, _ in self.ticks:
            seconds = self.marker(label)[1]
            if seconds in by_second:
                _, (along, _) = self.placed(x, y)
                found[label] = (by_second[seconds][1], f'{(along - by_second[seconds][0]) / 1000:+.2f}')
        self.assertEqual(found, {'0002': ('row-4', '+0.92'), '0012': ('row-6', '-0.52'), '0022': ('row-7', '-0.90'), '0027': ('row-8', '-0.32')})
        rows = {row[0]: row[1:] for row in table_after(self.text, '### At the minute of a pin')}
        self.assertEqual(rows, {'0002': ['4', '+0.92'], '0012': ['6', '-0.52'], '0022': ['7', '-0.90'], '0027': ['8', '-0.32']})

    def test_the_bar_scale_and_the_reading_error_give_the_bounds_the_record_states(self):
        bar = 10000 / self.bar_columns()
        turned = self.scale / abs(self.scale) * bar
        differences = []
        for label, x, y, _ in self.ticks:
            _, (along, _) = self.placed(x, y, turned)
            differences.append(along - self.marker(label)[0])
        self.assertEqual((round(min(differences)), round(max(differences))), (-2240, 1663))
        self.assertEqual(round(abs(self.B - (self.A + turned * (self.b - self.a)))), 1125)
        # Two pixels either way along the track on each tip and on the tick move no tick by more than this.
        unit = (self.b - self.a) / abs(self.b - self.a)
        worst = 0.0
        for first in (-2, 0, 2):
            for second in (-2, 0, 2):
                a, b = self.a + first * unit, self.b + second * unit
                scale = (self.B - self.A) / (b - a)
                for label, x, y, _ in self.ticks:
                    base = self.placed(x, y)[1][0]
                    for third in (-2, 0, 2):
                        point = self.A + scale * (complex(x, -y) + third * unit - a)
                        worst = max(worst, abs(self.midline.project((point.real, point.imag))[0] - base))
        self.assertEqual(round(worst), 253)
        for sentence in ('2.24 km behind', '1.66 km ahead', '1,125 m', '253 m'):
            self.assertIn(sentence, self.flat)

    def test_three_ticks_and_no_other_lie_in_the_stretch_of_row_two(self):
        row = next(row for row in self.placement.bundle()['anchor_rows']['rows'] if row['id'] == 'row-2')
        found = {}
        for label, x, y, _ in self.ticks:
            along = self.placed(x, y)[1][0]
            if row['range_m'][0] <= along <= row['range_m'][1]:
                found[label] = f'{along / 1000:.2f}'
        self.assertEqual(found, {'2346': '17.14', '2351': '19.95', '2356': '22.58'})
        self.assertEqual([f'{value / 1000:.2f}' for value in row['range_m']], ['14.98', '24.72'])
        for sentence in ('Three ticks, 2346, 2351 and 2356, fall in the stretch of row 2, at 17.14, 19.95 and 22.58 km',
                         'The stretch runs from 14.98 to 24.72 km'):
            self.assertIn(sentence, self.flat)

    def test_the_design_note_states_the_largest_difference_no_tighter_than_the_two_scales_allow(self):
        note = ' '.join((ROOT / 'docs' / 'bridge-creek-moore-survey-anchors.md').read_text(encoding='utf-8').split())
        self.assertIn('as much as about 2 km from the marker, which is close to three minutes of travel at the speed of the whole path', note)
        bar = self.scale / abs(self.scale) * (10000 / self.bar_columns())
        worst = []
        for scale in (None, bar):
            worst.append(max(abs(self.placed(x, y, scale)[1][0] - self.marker(label)[0]) for label, x, y, _ in self.ticks))
        self.assertEqual([round(value / 1000) for value in worst], [2, 2])
        self.assertTrue(150 <= 2000 / (self.midline.length / 4920) <= 180)


class FigureEightReadingTests(unittest.TestCase):
    LONGITUDES = {'Second': (-97.8, -97.7), 'Third': (-97.7, -97.6)}

    @classmethod
    def setUpClass(cls):
        cls.text = RECORD.read_text(encoding='utf-8')
        cls.flat = ' '.join(cls.text.split())
        cls.placement = Placement(ROOT)
        cls.midline, cls.plane = cls.placement.midline, cls.placement.plane
        cls.marks = {}
        for panel, mark, x, y in table_after(cls.text, '### The marks that fix the two panels'):
            cls.marks.setdefault(panel, {})[mark] = (None if x == 'not used' else float(x), None if y == 'not used' else float(y))
        bundle = cls.placement.bundle()
        start = datetime.fromisoformat(cls.placement.config['clock']['start_utc'].replace('Z', '+00:00'))
        cls.pins = [((datetime.fromisoformat(feature['properties']['utc'].replace('Z', '+00:00')) - start).total_seconds(),
                     feature['properties']['along_m']) for feature in bundle['geometry']['features']
                    if feature['properties']['role'] == 'estimated_anchor_position']
        cls.row = next(row for row in bundle['anchor_rows']['rows'] if row['id'] == 'row-2')

    def frame(self, panel):
        """The two label positions, the parallel, the plane point of the west label and the scale of a panel."""
        west, east = self.LONGITUDES[panel]
        marks = self.marks[panel]
        left = marks[f'Middle of the printed label {-west:.1f} W'][0]
        right = marks[f'Middle of the printed label {-east:.1f} W'][0]
        parallel = marks['Middle of the printed label 35.2 N'][1]
        origin, other = self.plane.to_xy(west, 35.2), self.plane.to_xy(east, 35.2)
        return left, right, parallel, origin, (other[0] - origin[0]) / (right - left)

    def placed(self, panel, x, y):
        """A pixel of a panel on the plane, with one scale and north straight up."""
        left, _, parallel, origin, per_px = self.frame(panel)
        return origin[0] + per_px * (x - left), origin[1] + per_px * (parallel - y)

    def label_point(self, panel):
        mark = self.marks[panel]['Where the two leader lines of the label meet']
        return mark, self.placed(panel, *mark)

    def test_the_record_holds_four_marks_for_the_second_panel_and_five_for_the_third(self):
        self.assertEqual({panel: len(marks) for panel, marks in self.marks.items()}, {'Second': 4, 'Third': 5})
        for panel, marks in self.marks.items():
            for mark, (x, y) in marks.items():
                self.assertEqual((x is None, y is None), (mark.endswith(' N'), mark.endswith(' W')), (panel, mark))

    def test_the_scale_of_each_panel_follows_from_its_two_longitude_labels(self):
        found = {}
        for panel in ('Second', 'Third'):
            left, right, _, origin, per_px = self.frame(panel)
            self.assertEqual(round(self.plane.to_xy(self.LONGITUDES[panel][1], 35.2)[0] - origin[0]), 9096)
            found[panel] = (right - left, round(per_px, 2))
        self.assertEqual(found, {'Second': (1916.0, 4.75), 'Third': (1908.0, 4.77)})
        for sentence in ('1,916 px apart in the second panel and 1,908 px apart in the third', '9,096 m', '4.75 and 4.77 m per px'):
            self.assertIn(sentence, self.flat)

    def test_the_road_on_the_county_line_falls_where_the_extract_has_it_to_within_the_printed_residual(self):
        features, limit = self.placement.features, self.placement.seed['method']['shared_border_limit_m']
        border = shared_border(features['county-grady'], features['county-mcclain'], limit)
        found = {(round(a[0] + (b[0] - a[0]) * t, 3), round(a[1] + (b[1] - a[1]) * t, 3)) for line in border for a, b in zip(line, line[1:])
                 for part in features['road-interstate-44'] for t in cuts_of(a, b, part)}
        self.assertEqual(len(found), 1)
        crossing = next(iter(found))
        here = self.placed('Third', *self.marks['Third']['Interstate 44 on the Grady and McClain county line'])
        self.assertEqual((round(here[0] - crossing[0]), round(crossing[1] - here[1])), (27, 18))
        self.assertIn('27 m east and 18 m south', self.flat)

    def test_each_label_point_lies_where_the_record_says_on_the_midline(self):
        printed = {row[0]: row[1:] for row in table_after(self.text, '### Where the two labels point')}
        self.assertEqual(sorted(printed), ['Second', 'Third'])
        marker = distance_at(self.pins, 21 * 60)
        self.assertEqual(f'{marker / 1000:.2f}', '16.03')
        alongs, worst = {}, 0.0
        for panel in ('Second', 'Third'):
            mark, point = self.label_point(panel)
            longitude, latitude = self.plane.to_ll(*point)
            along, off = self.midline.project(point)
            reached = next(second for second in range(4921) if distance_at(self.pins, second) >= along)
            self.assertEqual(printed[panel], [f'{-longitude:.4f}', f'{latitude:.4f}', f'{along / 1000:.2f}', f'{off:.0f}', f'{(along - marker) / 1000:.2f}',
                                              f'23:{26 + reached // 60:02d}:{reached % 60:02d}'], panel)
            self.assertTrue(inside(self.midline.outline.ring, *point), panel)
            self.assertTrue(self.row['range_m'][0] <= along <= self.row['range_m'][1], panel)
            worst = max(worst, max(abs(self.midline.project(self.placed(panel, mark[0] + dx, mark[1] + dy))[0] - along)
                                   for dx in (-10, 0, 10) for dy in (-10, 0, 10)))
            alongs[panel] = along
        self.assertEqual(round(worst), 67)
        apart = alongs['Third'] - alongs['Second']
        self.assertEqual(f'{apart / 1000:.2f}', '0.33')
        # The prose gives the two readings outward to a tenth of a kilometre.
        self.assertEqual((math.floor(alongs['Second'] / 100) / 10, math.ceil(alongs['Third'] / 100) / 10), (17.6, 18.0))
        self.assertEqual((math.floor((alongs['Second'] - marker) / 100) / 10, math.ceil((alongs['Third'] - marker) / 100) / 10), (1.6, 2.0))
        for sentence in ('16.03 km along the midline', 'The two points are 0.33 km apart along the midline', 'no more than 67 m',
                         'between about 17.6 and 18.0 km along the midline', 'about 1.6 to 2.0 km ahead of the marker',
                         'It is the interpolation of the package. It is no time from either paper.'):
            self.assertIn(sentence, self.flat)

    def test_the_design_note_and_the_record_give_the_same_two_label_points(self):
        note = ' '.join((ROOT / 'docs' / 'bridge-creek-moore-survey-anchors.md').read_text(encoding='utf-8').split())
        printed = {row[0]: row[1:] for row in table_after(self.text, '### Where the two labels point')}
        second, third = printed['Second'], printed['Third']
        sentence = f'{second[2]} and {third[2]} km along the midline, {second[4]} and {third[4]} km ahead of the marker at 23:47'
        self.assertEqual(sentence, '17.65 and 17.98 km along the midline, 1.62 and 1.95 km ahead of the marker at 23:47')
        self.assertIn(sentence, note)


if __name__ == '__main__':
    unittest.main()
