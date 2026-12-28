"""The offsets of the center line in Figure 8 of Speheger and colleagues (2002), computed again from the record of its positions.

The record prints pixel positions read from the six panels of the figure, the
road crossings that place each panel, and where each position falls beside
the midline of the build. This test reads the tables of the record and
computes the last from the first two. Nothing here checks the pixel positions
against the figure, which the repository does not keep. Of the crossings, only
the one on Sooner Road is checked against the kept extract of the road files.
"""
import json
import math
import unittest
from pathlib import Path

from atlas.bridge_creek_moore import Placement

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / 'research' / 'bridge-creek-moore-center-line-2026-12-26.md'
PANELS = ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth']
# The width and the rows of pixels that each panel fills in its page image.
FRAMES = {'First': (3200, 0, 2400), 'Second': (3200, 2400, 4801), 'Third': (3116, 0, 2413), 'Fourth': (3116, 2413, 4826),
          'Fifth': (3100, 0, 2413), 'Sixth': (3100, 2413, 4826)}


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


def fit(pairs):
    """One scale and turn, as a complex number, and one shift that take pixels to the plane with the least squares."""
    a, b = sum(p for p, _ in pairs) / len(pairs), sum(q for _, q in pairs) / len(pairs)
    turn = sum((p - a).conjugate() * (q - b) for p, q in pairs) / sum(abs(p - a) ** 2 for p, _ in pairs)
    return turn, b - turn * a


def signed(value):
    """A whole number with its sign, and a bare zero."""
    whole = round(value)
    return f'{whole:+d}' if whole else '0'


class CenterLineReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = RECORD.read_text(encoding='utf-8')
        cls.flat = ' '.join(cls.text.split())
        cls.placement = Placement(ROOT)
        cls.midline, cls.plane = cls.placement.midline, cls.placement.plane
        cls.crossings = {}
        for panel, _, x, y, west, north in table_after(cls.text, '### The road crossings'):
            pixel, place = complex(float(x), -float(y)), complex(*cls.plane.to_xy(-float(west), float(north)))
            cls.crossings.setdefault(panel, []).append((pixel, place))
        cls.fits = {panel: fit(pairs) for panel, pairs in cls.crossings.items()}
        cls.rows = []
        for panel, x, y, *printed in table_after(cls.text, '### The positions'):
            point = cls.placed(panel, float(x), float(y))
            along, left = cls.beside(point)
            cls.rows.append({'panel': panel, 'x': float(x), 'y': float(y), 'printed': printed, 'point': point, 'along': along, 'left': left})
        cls.pins = {row['id']: row['along_m'] for row in cls.placement.bundle()['anchor_rows']['rows']
                    if row['along_m'] is not None and row['placement'] != 'outline_tip'}

    @classmethod
    def placed(cls, panel, x, y):
        turn, shift = cls.fits[panel]
        point = turn * complex(x, -y) + shift
        return point.real, point.imag

    @classmethod
    def beside(cls, point):
        """The distance along the midline and the distance from it, positive to the left of travel."""
        along, off = cls.midline.project(point)
        on = cls.midline.at(along)
        ahead, behind = cls.midline.at(min(along + 25, cls.midline.length)), cls.midline.at(max(along - 25, 0))
        side = (ahead[0] - behind[0]) * (point[1] - on[1]) - (ahead[1] - behind[1]) * (point[0] - on[0])
        return along, math.copysign(off, side)

    def of(self, panel):
        return [row for row in self.rows if row['panel'] == panel]

    def test_the_record_holds_fifty_crossings_and_107_positions_in_six_panels(self):
        self.assertEqual({panel: len(pairs) for panel, pairs in self.crossings.items()},
                         {'First': 6, 'Second': 6, 'Third': 14, 'Fourth': 8, 'Fifth': 9, 'Sixth': 7})
        self.assertEqual({panel: len(self.of(panel)) for panel in PANELS},
                         {'First': 9, 'Second': 14, 'Third': 21, 'Fourth': 29, 'Fifth': 17, 'Sixth': 17})
        self.assertEqual(len(self.rows), 107)
        self.assertIn('This record holds 107 positions of that line', self.flat)
        for panel, (width, top, bottom) in FRAMES.items():
            for x, y in [(row['x'], row['y']) for row in self.of(panel)] + [(p.real, -p.imag) for p, _ in self.crossings[panel]]:
                self.assertTrue(0 < x < width and top < y < bottom, (panel, x, y))

    def test_each_panel_lies_on_the_ground_as_the_summary_says(self):
        printed = table_after(self.text, '### What each panel gives')
        self.assertEqual([row[0] for row in printed], PANELS)
        largest = 0.0
        for panel, *cells in printed:
            turn, shift = self.fits[panel]
            left = [abs(turn * p + shift - q) for p, q in self.crossings[panel]]
            rows = self.of(panel)
            offsets = [row['left'] for row in rows]
            self.assertEqual(cells, [
                str(len(left)), f'{abs(turn):.3f}', f'{math.degrees(math.atan2(turn.imag, turn.real)):+.2f}',
                f'{math.sqrt(sum(value * value for value in left) / len(left)):.0f}', f'{max(left):.0f}', str(len(rows)),
                f"{rows[0]['along'] / 1000:.2f} to {rows[-1]['along'] / 1000:.2f}", f'{signed(min(offsets))} to {signed(max(offsets))}'], panel)
            largest = max(largest, *left)
        self.assertEqual(round(largest), 37)
        self.assertIn('The largest among the 50 kept is 37 m', self.flat)

    def test_the_crossing_on_sooner_road_is_a_point_of_the_kept_extract(self):
        row = next(row for row in table_after(self.text, '### The road crossings') if row[1] == 'SE 59th St, S Sooner Rd')
        here = self.plane.to_xy(-float(row[4]), float(row[5]))
        near = min(math.dist(here, point) for part in self.placement.features['road-sooner-road'] for point in part)
        self.assertLess(near, 1.0)

    def test_each_position_falls_where_its_row_says(self):
        for panel in PANELS:
            alongs = [row['along'] for row in self.of(panel)]
            self.assertEqual(alongs, sorted(alongs), panel)
        for row in self.rows:
            longitude, latitude = self.plane.to_ll(*row['point'])
            self.assertEqual(row['printed'], [f'{-longitude:.4f}', f'{latitude:.4f}', f"{row['along'] / 1000:.2f}", signed(row['left'])],
                             (row['panel'], row['x']))
            self.assertLessEqual(abs(row['along'] - 500 * round(row['along'] / 500)), 160, (row['panel'], row['x']))
        eye = [f"{row['along'] / 1000:.2f}" for row in self.of('Sixth') if (row['x'], row['y']) in
               {(1089.1, 4398.9), (1400.4, 3981.8), (1797.6, 2683.5), (1794.1, 2605.4)}]
        self.assertEqual(eye, ['50.06', '52.54', '59.10', '59.47'])
        self.assertIn('Four positions of the sixth panel, at 50.06, 52.54, 59.10 and 59.47 km, were read by eye', self.flat)

    def test_two_panels_that_show_the_same_ground_agree_as_the_record_says(self):
        pairs = []
        for first, second in zip(PANELS, PANELS[1:]):
            for row in self.of(first):
                near = min(self.of(second), key=lambda other: abs(other['along'] - row['along']))
                if abs(near['along'] - row['along']) <= 60:
                    pairs.append((near['left'] - row['left'], first, second, row['along']))
        self.assertEqual(len(pairs), 26)
        worst = max(pairs, key=lambda pair: abs(pair[0]))
        self.assertEqual((round(abs(worst[0])), worst[1], worst[2], f'{worst[3] / 1000:.1f}'), (59, 'Fifth', 'Sixth', '48.5'))
        for sentence in ('In 26 cases a position of one panel has a position of the next panel within 60 m along the midline',
                         'The two offsets of such a pair differ by up to 59 m',
                         'The largest difference is between the fifth and the sixth panel at 48.5 km'):
            self.assertIn(sentence, self.flat)
        shift = [round(abs(pair[0])) for pair in pairs if pair[1] == 'Fifth' and pair[0] < 0]
        self.assertEqual((shift, sum(pair[1] == 'Fifth' for pair in pairs)), ([46, 59], 2))
        self.assertIn('both differ the same way, by 46 and 59 m', self.flat)
        there = [pair for pair in pairs if pair[1] == 'Third' and f'{pair[3] / 1000:.1f}' == '24.4']
        self.assertEqual([round(abs(pair[0])) for pair in there], [4])
        self.assertIn('at 24.4 km they differ by 4 m', self.flat)

    def test_the_comparison_in_words_follows_from_the_positions(self):
        offsets = [row['left'] for row in self.rows]
        self.assertEqual((round(max(offsets)), round(-min(offsets)), sum(abs(value) <= 60 for value in offsets)), (159, 202, 49))
        # The sides are counted from the printed whole metres, so an offset printed as 0 is on neither side.
        early = [round(row['left']) for row in self.rows if row['along'] < 17000]
        late = [round(row['left']) for row in self.rows if row['along'] > 32000]
        self.assertEqual((len(early), sum(value > 0 for value in early), sum(value > 60 for value in early), max(early)), (23, 22, 19, 159))
        self.assertEqual((len(late), sum(value < 0 for value in late), sum(value < -60 for value in late), -min(late)), (47, 44, 24, 144))
        turns = {f"{row['along'] / 1000:.2f}": round(row['left']) for row in self.rows if 22000 < row['along'] < 29000}
        self.assertEqual((turns['22.90'], turns['24.43'], turns['28.99']), (145, -202, 158))
        self.assertEqual((max(turns.values()), min(turns.values())), (158, -202))
        width = next(row for row in self.placement.bundle()['anchor_rows']['rows'] if row['id'] == 'row-2')
        self.assertEqual([f'{value / 1000:.1f}' for value in width['outline_width_m']], ['1.1', '1.4'])
        self.assertEqual(f"{width['range_m'][1] / 1000:.2f}", '24.72')
        alongs = sorted(row['along'] for row in self.rows)
        gaps = [f'{a / 1000:.2f} to {b / 1000:.2f}' for a, b in zip(alongs, alongs[1:]) if b - a > 1000]
        self.assertEqual(gaps, ['16.05 to 19.00', '29.50 to 30.63', '38.62 to 46.09', '52.95 to 54.14', '54.51 to 56.05', '56.60 to 59.10'])
        self.assertEqual(f'{alongs[0] / 1000:.2f}', '9.44')
        for sentence in ('between 159 m left and 202 m right of the midline', 'Of the 107, 49 lie within 60 m of it',
                         'left of the midline at 22 of 23 positions, 19 of them by more than 60 m, and by up to 159 m',
                         'right of the midline at 44 of 47 positions, 24 of them by more than 60 m, and by up to 144 m',
                         '145 m to the left at 22.90 km, 202 m to the right at 24.43 km and 158 m to the left at 28.99 km',
                         '1.1 to 1.4 km wide in the stretch of row 2, which ends at 24.72 km', 'No dash was found before 9.44 km',
                         'Six more stretches longer than 1 km hold no position. They are ' + ', '.join(gaps[:-1]) + ' and ' + gaps[-1] + ' km'):
            self.assertIn(sentence, self.flat)

    def test_the_positions_beside_the_pins_are_the_nearest_ones(self):
        self.assertEqual(len(self.pins), 11)
        places = {row['id']: row['place_as_printed'] for row in self.placement.bundle()['anchor_rows']['rows']}
        expected, without = [], []
        for name, at in self.pins.items():
            near = min(self.rows, key=lambda row: abs(row['along'] - at))
            number = name.split('-')[1]
            if abs(near['along'] - at) > 200:
                without.append(number)
                continue
            expected.append([number, places[name], f'{at / 1000:.2f}', near['panel'], f"{near['along'] / 1000:.2f}", signed(near['left'])])
        self.assertEqual(table_after(self.text, '### Beside the pins'), expected)
        self.assertEqual(without, ['1', '3', '7', '8'])
        self.assertIn('Rows 1, 3, 7 and 8 have none within 200 m', self.flat)
        second = {}
        for name, at in self.pins.items():
            close = sorted((row for row in self.rows if abs(row['along'] - at) <= 200), key=lambda row: abs(row['along'] - at))
            if len(close) > 1:
                second[name] = [(row['panel'], round(at - row['along']), signed(row['left'])) for row in close[1:]]
        self.assertEqual(second, {'row-4': [('Third', 193, '+37')], 'row-10': [('Sixth', 32, '-99')]})
        for sentence in ('Row 4 has a second position 193 m before the pin, in the third panel, at +37 m',
                         'Row 10 has a second position 32 m before the pin, in the sixth panel, at -99 m'):
            self.assertIn(sentence, self.flat)

    def test_the_overpass_label_points_beside_the_pin_of_row_eight(self):
        self.assertIn('a pointer that ends on the path at about x 2190 and y 525', self.flat)
        here, pin = self.placed('Fifth', 2190, 525), self.midline.at(self.pins['row-8'])
        self.assertEqual(round(math.dist(here, pin)), 112)
        self.assertEqual(round(20 * abs(self.fits['Fifth'][0])), 95)
        self.assertIn('lies 112 m from the pin of that row. It was read by eye to about 20 px, which is 95 m', self.flat)

    def test_the_other_pages_give_the_same_result(self):
        note = ' '.join((ROOT / 'docs' / 'bridge-creek-moore-survey-anchors.md').read_text(encoding='utf-8').split())
        figures = ' '.join((ROOT / 'research' / 'bridge-creek-moore-figures-2026-12-23.md').read_text(encoding='utf-8').split())
        page = json.loads((ROOT / 'exhibits' / 'bridge-creek-moore-1999' / 'page.json').read_text(encoding='utf-8'))
        largest = max(abs(row['left']) for row in self.rows)
        self.assertEqual(round(largest, -2), 200)
        self.assertIn('107 positions read from its six panels lie between 159 m left and 202 m right of the midline', note)
        self.assertIn('At the 107 positions read there it lies up to 202 m from the midline of the package', figures)
        self.assertIn('the marker of the replay passes up to 202 m to one side of the line the survey drew', self.flat)
        self.assertIn('At the 107 positions read from the figure that line lies within about 200 m of the midline.', page['sections']['placement']['before'][1])
        for text in (note, figures):
            self.assertIn('bridge-creek-moore-center-line-2026-12-26.md', text)
            self.assertNotIn('was not traced', text)
        self.assertEqual([record['url'].rsplit('/', 1)[1] for record in page['records']].count(RECORD.name), 1)


if __name__ == '__main__':
    unittest.main()
