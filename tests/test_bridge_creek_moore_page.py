"""The Bridge Creek and Moore page, its kept bundle and its place in the counts of the museum."""
import hashlib
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

from atlas.archive import dossiers
from atlas.bridge_creek_moore import EVENT, build, display_time
from atlas.bridge_creek_moore_page import PLACEMENT_WORDS, artifacts, kilometres, publish, render
from atlas.bridge_creek_moore_page import closed as page_closed
from atlas.bridge_creek_moore_page import radar_reason, radar_values, rounded_second
from atlas.event_package import build_event_packages, replay_inputs, reviewed_index
from atlas.evidence_coverage import LAYERS, coverage_rows, render_page, replay_only_row
from atlas.museum_navigation import ROUTES, laboratory_events, navigation

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'exhibits' / EVENT
PAGE = 'bridge-creek-moore.html'
BUNDLE = 'events/bridge-creek-moore-1999-bundle.json'


class Page(HTMLParser):
    """The rows of the three tables, the notes and the visible words of the page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows, self.notes, self.words, self.tags, self.links = [], [], [], [], []
        self.volumes, self.segments, self.row = [], [], None
        self.quoted, self.heads, self.classes, self.sheets, self.skip = [], [], set(), [], []
        self.cell = self.note = self.quote = self.head = self.skipping = None
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        if tag in ('script', 'style', 'head'):
            self.hidden += 1
        self.classes.update((attrs.get('class') or '').split())
        if tag == 'link' and attrs.get('rel') == 'stylesheet':
            self.sheets.append(attrs['href'])
        if tag == 'a':
            self.links.append(attrs.get('href'))
            if attrs.get('class') == 'skip':
                self.skipping = []
        if tag == 'q':
            self.quote = []
        if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            inside = self.note['id'] if self.note and attrs.get('class') != 'anchor-statements' else None
            self.head = {'level': int(tag[1]), 'class': attrs.get('class'), 'note': inside, 'words': []}
            self.heads.append(self.head)
        if tag == 'tr' and 'data-row' in attrs:
            self.row = {'id': attrs['data-row'], 'placement': attrs['data-placement'], 'cells': []}
            self.rows.append(self.row)
        if tag == 'tr' and 'data-segment' in attrs:
            self.row = {'id': attrs['data-segment'], 'cells': []}
            self.segments.append(self.row)
        if tag == 'tr' and 'data-volume' in attrs:
            self.row = {'volume': attrs['data-volume'], 'result': attrs['data-result'], 'cells': []}
            self.volumes.append(self.row)
        if tag in ('td', 'th') and self.row is not None and attrs.get('data-label'):
            self.cell = []
        if tag == 'div' and attrs.get('class') == 'anchor-note':
            self.note = {'id': attrs['data-note'], 'kind': attrs['data-kind'], 'words': []}
            self.notes.append(self.note)
        if tag == 'h3' and attrs.get('class') == 'anchor-statements':
            self.note = None

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'head'):
            self.hidden -= 1
        if tag == 'q' and self.quote is not None:
            self.quoted.append((self.note['id'] if self.note else None, ''.join(self.quote)))
            self.quote = None
        if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
            self.head = None
        if tag == 'a' and self.skipping is not None:
            self.skip.append(''.join(self.skipping))
            self.skipping = None
        if tag in ('td', 'th') and self.cell is not None:
            self.row['cells'].append(''.join(self.cell))
            self.cell = None
        if tag == 'tr':
            self.row = None
        if tag == 'section':
            self.note = None

    def handle_data(self, data):
        if self.hidden:
            return
        self.words.append(data)
        if self.cell is not None:
            self.cell.append(data)
        if self.note is not None:
            self.note['words'].append(data)
        for part in (self.quote, self.skipping, self.head['words'] if self.head else None):
            if part is not None:
                part.append(data)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def closed(words):
    """What the page should print: one period at the end, and none added after a quotation that ends on one."""
    return words if re.search(r'\."*$', words) else words + '.'


class BridgeCreekMoorePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = build(ROOT)
        cls.config = read(FOLDER / 'replay.json')
        cls.seed = read(FOLDER / 'page.json')
        cls.clock = read(FOLDER / 'anchors.json')['display_clock']
        cls.raw = (ROOT / 'web' / PAGE).read_text(encoding='utf-8')
        cls.page = Page()
        cls.page.feed(cls.raw)
        cls.text = re.sub(r'\s+', ' ', ' '.join(cls.page.words))

    def test_the_kept_bundle_and_page_are_what_the_build_writes(self):
        self.assertEqual(publish(ROOT, check=True), [PAGE, BUNDLE])
        written = artifacts(ROOT)
        self.assertEqual(json.loads(written[BUNDLE]), self.bundle)
        self.assertEqual((ROOT / 'web' / BUNDLE).read_bytes(), written[BUNDLE])
        self.assertEqual((ROOT / 'web' / PAGE).read_bytes(), written[PAGE])
        self.assertEqual(self.config['bundle'], BUNDLE)
        self.assertEqual(self.seed['page'], PAGE)

    def test_a_row_moved_by_one_minute_makes_both_kept_files_stale(self):
        moved = json.loads(json.dumps(self.bundle))
        row = next(row for row in moved['anchor_rows']['rows'] if row['id'] == 'row-4')
        row['time_as_printed'], row['utc'] = '0003', '1999-05-04T00:03:00Z'
        self.assertNotEqual(render(ROOT, moved), (ROOT / 'web' / PAGE).read_bytes())
        with patch('atlas.bridge_creek_moore_page.build', return_value=moved):
            with self.assertRaisesRegex(ValueError, 'Stale Bridge Creek and Moore publication: ' + re.escape(BUNDLE)):
                publish(ROOT, check=True)
        # A page that says observed where the package says estimate is stale as well.
        with patch('atlas.bridge_creek_moore_page.BASIS_WORDS', {'estimate': 'Observed'}):
            with self.assertRaisesRegex(ValueError, 'Stale Bridge Creek and Moore publication: ' + re.escape(PAGE)):
                publish(ROOT, check=True)

    def test_the_page_prints_every_row_as_the_package_holds_it(self):
        rows = self.bundle['anchor_rows']['rows']
        self.assertEqual([row['id'] for row in self.page.rows], [row['id'] for row in rows])
        self.assertEqual(len(rows), 15)
        for printed, row in zip(self.page.rows, rows):
            with self.subTest(row=row['id']):
                cells = printed['cells']
                self.assertEqual(len(cells), 7)
                # The time stands as printed, with nothing added to it.
                self.assertEqual(cells[:4], [row['label'], row['place_as_printed'], row['time_as_printed'],
                                             display_time(row['utc'], self.clock)])
                if row['along_m'] is None:
                    where = f"From {kilometres(row['range_m'][0])} to {kilometres(row['range_m'][1])} km"
                else:
                    where = f"{kilometres(row['along_m'])} km"
                self.assertEqual(cells[4], f"{where}. {PLACEMENT_WORDS[row['placement']]}. {closed(row['reference'])}")
                self.assertEqual(cells[5], 'Estimate')
                self.assertEqual(cells[6], closed(row['locator']))
                self.assertNotRegex(cells[6], r'\.\.$|\."\.$')
                self.assertEqual(printed['placement'], row['placement'])

    def test_the_page_lists_the_county_segments_as_storm_data_prints_them(self):
        history = self.bundle['history']
        self.assertEqual([(segment['id'], segment['cells']) for segment in self.page.segments], [
            ('grady-county', ['Grady County', '2 SSW Amber to 8 ESE Tuttle', '1726CST to 1800CST', '6:26 PM CDT', '12', '39',
                              'PDF page 3, the entry described as Tornado A9 (Grady County portion).']),
            ('mcclain-county', ['McClain County', '8 N Blanchard to 4 NE Newcastle', '1800CST to 1812CST', '7:00 PM CDT', '1', '17',
                                'PDF page 3, the entry described as Tornado A9 (McClain County portion).']),
            ('cleveland-county', ['Cleveland County', '6 WSW Moore to 4 NE Moore', '1812CST to 1830CST', '7:12 PM CDT', '11', '293',
                                  'PDF page 4, the entry described as Tornado A9 (Cleveland County portion).']),
            ('oklahoma-county', ['Oklahoma County', '4 S Del City to 2 W Midwest City', '1830CST to 1848CST', '7:30 PM CDT', '12', '234',
                                 'PDF page 4, the entry described as Tornado A9 (Oklahoma County portion).'])])
        self.assertEqual([segment['id'] for segment in self.page.segments], [chapter['id'] for chapter in history['chapters']])
        # The sums come from the entries. A build with another count prints another sum.
        self.assertIn('The segments add up to 36 killed and 583 injured.', self.text)
        moved = json.loads(json.dumps(self.bundle))
        moved['history']['chapters'][1].update(killed=2, injured=18)
        self.assertIn('The segments add up to 37 killed and 584 injured.', render(ROOT, moved).decode('utf-8'))
        self.assertEqual(self.text.count(history['source']['sha256']), 1)
        self.assertLess(self.raw.index('id="printed-rows"'), self.raw.index('id="county-segment-rows"'))
        # A sentence of the section names two counts, so a package with another number of them is refused.
        third = json.loads(json.dumps(self.bundle))
        third['history']['injured'].append({'count': 600, 'locator': 'A made up count', 'url': 'https://example.test/'})
        with self.assertRaisesRegex(ValueError, 'two counts of injured'):
            render(ROOT, third)
        # The sentences on placing name the table they speak of, because the times of Storm Data are not placed.
        self.assertNotRegex(self.text, r'The table above|tables above|named above|the times of this page')
        moved['history']['source']['url'] = 'https://example.test/other.pdf'
        with self.assertRaisesRegex(ValueError, 'source of its county segments'):
            render(ROOT, moved)

    def test_the_page_lists_every_radar_volume_with_its_result(self):
        track = self.bundle['radar_track']
        method, entries = track['method'], track['entries']
        self.assertEqual([row['volume'] for row in self.page.volumes], [volume['name'] for volume in self.config['radar_sources']['volumes']])
        words = {'placed': 'Placed', 'in_doubt': 'In doubt', 'not_placed': 'Not placed'}
        changes = {'diagonals_joined': 'With the diagonals joined', 'no_mending': 'Without the mending',
                   'pair_limit': 'With the limit of 1.4 km between the two gates'}
        counts = dict.fromkeys(words, 0)
        for row, entry in zip(self.page.volumes, entries, strict=True):
            with self.subTest(volume=entry['volume']):
                counts[entry['result']] += 1
                name, sweep, result, point = row['cells']
                self.assertEqual((name, row['result'], result), (entry['volume'], entry['result'], words[entry['result']]))
                # The first and the last time of the sweep, each within half a second of the printed one.
                for printed, held in zip(sweep.split(' to '), (entry['sweep']['start'], entry['sweep']['end']), strict=True):
                    whole = sum(int(part) * unit for part, unit in zip(printed.split(':'), (3600, 60, 1), strict=True))
                    exact = sum(float(part) * unit for part, unit in zip(held[11:-1].split(':'), (3600, 60, 1), strict=True))
                    self.assertLessEqual(abs(whole - exact), 0.5)
                if entry['result'] == 'placed':
                    center = entry['center']
                    self.assertEqual(point, f"{center['utc'][11:19]} UTC. Beam center {center['height_above_antenna_m']} m above the antenna. "
                                            f"Beam {center['beam_height_m']} m from top to bottom and {center['beam_width_m']:,} m from side to side. "
                                            f"Range {center['range_m'] / 1000:.2f} km.")
                    continue
                # A sweep with no radar point gives its reason and no number of a point.
                self.assertTrue(point.startswith('None. '))
                self.assertNotRegex(point, 'Beam|Range|above the antenna')
                reasons = []
                if entry['result'] == 'not_placed':
                    self.assertLess(entry['pair']['difference_ms'], method['floor_ms'])
                    reasons.append('The difference of the two gates stays below the floor of 40 m per second.')
                for variant in entry['variants'] if entry['result'] == 'in_doubt' else []:
                    if variant['away_m'] > 1000:
                        reasons.append(f"{changes[variant['name']]}, the center moves by {variant['away_m']:,} m.")
                    if variant['difference_ms'] < 40:
                        reasons.append(f"{changes[variant['name']]}, the difference falls below the floor of 40 m per second.")
                self.assertEqual(point, 'None. ' + ' '.join(reasons))
        self.assertEqual(counts, {'placed': 12, 'in_doubt': 5, 'not_placed': 3})
        self.assertIn('Of the 20 sweeps, 12 are placed, 5 are in doubt and 3 are not placed.', self.text)

    def test_a_reason_covers_every_way_a_sweep_can_lose_its_point(self):
        method, values = self.bundle['radar_track']['method'], radar_values(self.config, self.bundle)
        def variant(name, away, difference):
            return {'name': name, 'away_m': away, 'difference_ms': difference}
        doubt = {'result': 'in_doubt', 'pair': {}, 'variants': [variant('diagonals_joined', None, None), variant('no_mending', 1001, 39.9),
                                                                variant('pair_limit', 1000, 40.0)]}
        self.assertEqual(radar_reason(doubt, method, values),
                         'With the diagonals joined, the rule finds no two gates. '
                         'Without the mending, the center moves by 1,001 m and the difference falls below the floor of 40 m per second.')
        self.assertEqual(radar_reason({'result': 'not_placed', 'pair': None, 'variants': []}, method, values),
                         'The rule finds no two gates to compare in this sweep.')
        # A sweep in doubt that no changed rule puts in doubt has no reason to print.
        with self.assertRaisesRegex(ValueError, 'names no changed rule that puts it in doubt'):
            radar_reason({**doubt, 'variants': [variant('pair_limit', 1000, 40.0)]}, method, values)
        # A time goes to its nearest second, over midnight too.
        self.assertEqual([rounded_second(utc) for utc in ('1999-05-03T23:16:53.499Z', '1999-05-03T23:16:53.500Z', '1999-05-03T23:59:59.700Z')],
                         ['23:16:53', '23:16:54', '00:00:00'])

    def test_a_package_the_radar_sentences_do_not_fit_is_refused(self):
        def after(change):
            bundle, config = json.loads(json.dumps(self.bundle)), json.loads(json.dumps(self.config))
            change(bundle, config)
            return config, bundle
        first = next(feature for feature in self.bundle['geometry']['features'] if feature['properties']['role'] == 'radar_couplet_center')
        def points(bundle):
            return [feature for feature in bundle['geometry']['features'] if feature['properties']['role'] == 'radar_couplet_center']
        self.assertEqual(first['properties']['utc'], '1999-05-03T23:22:07Z')
        fits = 'The sentences on the radar volumes do not fit this package'
        for name, change, refusal in (
                ('a volume the manifest does not declare', lambda b, c: c['radar_sources']['volumes'].pop(), 'volumes the manifest does not declare'),
                ('a point for a sweep in doubt', lambda b, c: points(b)[1]['properties'].update(volume='KTLX19990503_233134'),
                 'radar points of the package are not its placed sweeps'),
                ('no point before the clock', lambda b, c: points(b)[0]['properties'].update(utc='1999-05-03T23:27:00Z'), fits),
                ('a point after the clock', lambda b, c: points(b)[-1]['properties'].update(utc='1999-05-04T00:48:01Z'), fits),
                ('a second gap beside the volumes', lambda b, c: b['radar_track']['archive']['gaps'].append(
                    {'after': 'KTLX19990504_004706', 'before': 'KTLX19990504_005204'}), fits),
                ('no short file', lambda b, c: b['radar_track']['archive']['short_files'].clear(), fits)):
            with self.subTest(change=name), self.assertRaisesRegex(ValueError, refusal):
                radar_values(*after(change))
        self.assertEqual(radar_values(*after(lambda b, c: None))['outside_times'], '23:22:07')

    def test_the_radar_section_calls_no_point_a_position_of_the_tornado(self):
        section = re.search(r'<section id="radar-volumes">([\s\S]*?)</section>', self.raw).group(1)
        words = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', section))
        self.assertIn('It is not a position of the tornado, and no funnel, width or wind is taken from it.', words)
        self.assertEqual(words.count('tornado'), 1)
        self.assertNotRegex(words, r'(?i)\b(observed|surveyed|measured|reconstruction)\b')
        # The floor of the method is the only speed the section prints.
        self.assertEqual(set(re.findall(r'([\d.,]+) m per second', words)), {'40'})
        self.assertIn('so the count is no test of the rule, and a placed sweep is not shown to be right.', words)
        # Three limits the design note states stand on the page as well.
        note = re.sub(r'\s+', ' ', (ROOT / 'docs/bridge-creek-moore-radar-track.md').read_text(encoding='utf-8'))
        for told, limit in (('a radar point can never lie far from the damage path.',
                             'The rule looks only near the published outline, so a radar point close to the path does not confirm the path.'),
                            ('and 7 to 89 breaks stay in the box after it.', 'Some breaks remain after the mending.'),
                            ('One volume is cut.', 'One of the 20 volumes is cut in its highest sweep, and the sweep read from it is whole.')):
            with self.subTest(limit=limit):
                self.assertIn(told, note)
                self.assertIn(limit, words)

    def test_the_numbers_in_the_sentences_come_from_the_package(self):
        rows = self.bundle['anchor_rows']['rows']
        self.assertEqual((rows[0]['time_as_printed'], rows[-1]['time_as_printed']), ('2326', '0048'))
        self.assertIn('print its start at 2326 UTC and its end at 0048 UTC, which is 6:26 PM CDT to 7:48 PM CDT.', self.text)
        # No sentence of the seed types a clock time. A build that moved the clock would move the opening with it.
        authored = json.dumps(self.seed['lead']) + json.dumps(self.seed['sections'])
        self.assertNotRegex(authored, r'\b\d{4} UTC\b|\b\d{1,2}:\d{2}\b')
        moved = json.loads(json.dumps(self.bundle))
        moved['anchor_rows']['rows'][0].update(time_as_printed='2325', utc='1999-05-03T23:25:00Z')
        self.assertIn('print its start at 2325 UTC and its end at 0048 UTC, which is 6:25 PM CDT to 7:48 PM CDT.',
                      render(ROOT, moved).decode('utf-8'))
        self.assertIn('which is 6:26 PM CDT to 7:48 PM CDT.', self.text)
        self.assertIn('Table 2 gives 13 times at named places.', self.text)
        self.assertIn('13 rows are pinned to one point of the midline. Row 2 and Row 12 each name an area', self.text)
        self.assertIn('computes a midline of that outline, 59.65 km long', self.text)
        self.assertIn('different values for 5 quantities', self.text)
        # The count of Census files comes from the manifest, and no sentence of the seed types a count of files.
        self.assertEqual(len(self.config['placement_sources']), 7)
        self.assertIn('The reference features come from 7 files of the 2010 TIGER/Line Shapefiles', self.text)
        self.assertIn('the reference features from 7 Census files.', self.text)
        self.assertNotRegex(authored, r'(?i)\b(?:\d+|two|three|four|five|six|seven|eight|nine|ten) (?:Census )?files\b')
        self.assertEqual(sum('Table 2' in row['locator'] for row in rows), 13)
        self.assertEqual([row['label'] for row in rows if row['along_m'] is None], ['Row 2', 'Row 12'])
        midline = next(feature for feature in self.bundle['geometry']['features']
                       if feature['properties']['role'] == 'derived_outline_midline')
        self.assertEqual(kilometres(midline['properties']['cumulative_m'][-1]), '59.65')
        self.assertIn(midline['properties']['derivation'], self.text)
        self.assertIn(self.config['clock']['basis'], self.text)

    def test_the_rating_and_the_killed_of_the_opening_stand_in_the_intake_record(self):
        # The bundle holds no rating and no count of killed. The opening takes both from the two tables of the
        # NWS Norman event page, as the intake record copied them on 2026-12-04.
        record = (ROOT / 'research/bridge-creek-moore-intake-2026-12-04.md').read_text(encoding='utf-8')
        tables = {}
        for line in record.splitlines():
            cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
            if cells[0].startswith(('Tornado Data tab', 'Storm Data tab')):
                tables[cells[0].split(' tab')[0]] = cells[-3:]
        self.assertEqual(tables, {'Tornado Data': ['F5', '36', '583'], 'Storm Data': ['F5', '36', '295']})
        self.assertIn('labels the tornado A9 and rates it F5, and both tables of its event page give 36 killed.', self.text)
        injured = next(note for note in self.bundle['clock_notes']['notes'] if note['id'] == 'injured')
        self.assertEqual([value['value'] for value in injured['values']], ['583', '295'])
        # The seed states a rating once and a count of people once, both in that sentence.
        authored = json.dumps(self.seed, ensure_ascii=False)
        self.assertEqual(re.findall(r'\bF\d\b', authored), ['F5'])
        self.assertEqual(re.findall(r'\d+ (?:killed|injured|dead|deaths)', authored), ['36 killed'])

    def test_the_page_prints_every_value_of_every_note_and_prefers_none(self):
        notes = self.bundle['clock_notes']['notes']
        self.assertEqual([note['id'] for note in self.page.notes],
                         [note['id'] for kind in ('source_conflict', 'source_statement') for note in notes if note['kind'] == kind])
        self.assertEqual(len(notes), 7)
        for note in notes:
            words = re.sub(r'\s+', ' ', ' '.join(next(item for item in self.page.notes if item['id'] == note['id'])['words']))
            with self.subTest(note=note['id']):
                self.assertTrue(words.startswith(note['quantity']))
                for value in note['values']:
                    self.assertIn(f"{value['value']} {closed(value['locator'])}", words)
                self.assertNotRegex(words, r'\.\.|\."\.')
                if note['statement'] is not None:
                    self.assertIn(note['statement'], words)
                self.assertNotRegex(words, r'(?i)\b(preferred|correct|adopted)\b')
        self.assertIn('none is preferred', self.text)
        self.assertIn('The replay runs its clock on the times of Speheger and colleagues', self.text)

    def test_a_sentence_of_a_source_stands_in_quotation_marks(self):
        notes = self.bundle['clock_notes']['notes']
        statements = [(note['id'], value['value']) for note in notes if note['kind'] == 'source_statement' for value in note['values']]
        self.assertEqual(len(statements), 3)
        self.assertEqual(self.page.quoted, statements)
        self.assertIn('We estimate that the times listed in Table 1', dict(statements)['margin'])
        # A printed figure of a conflict is a value and not a quotation.
        figures = {value['value'] for note in notes if note['kind'] == 'source_conflict' for value in note['values']}
        self.assertFalse(figures & {words for _, words in self.page.quoted})
        for words, whole in (('page 457', 'page 457.'), ('in the worst cases."', 'in the worst cases."'), ('page 457.', 'page 457.'),
                             ('named "Table 2"', 'named "Table 2".')):
            self.assertEqual((page_closed(words), closed(words)), (whole, whole))

    def test_the_headings_nest_and_each_note_sits_under_its_own(self):
        levels = [head['level'] for head in self.page.heads]
        self.assertEqual(levels[0], 1)
        for before, after in zip(levels, levels[1:]):
            self.assertLessEqual(after, before + 1)
        notes = self.bundle['clock_notes']['notes']
        kinds = {note['id']: note['kind'] for note in notes}
        named = [(head['note'], head['level']) for head in self.page.heads if head['note']]
        self.assertEqual(named, [(note['id'], 3) for note in notes if note['kind'] == 'source_conflict']
                         + [(note['id'], 4) for note in notes if note['kind'] == 'source_statement'])
        # The heading of the statements is a level above the notes it holds and comes right before them.
        order = [(head['class'], head['note']) for head in self.page.heads]
        at = order.index(('anchor-statements', None))
        self.assertEqual(self.page.heads[at]['level'], 3)
        self.assertEqual([kinds[note] for _, note in order[at + 1:at + 3]], ['source_statement'] * 2)
        self.assertEqual(self.page.skip, ['Skip to the printed times'])

    def test_every_class_of_the_page_has_a_rule_in_a_stylesheet_the_page_loads(self):
        self.assertEqual(self.page.sheets, ['style.css', 'documentary-page.css', 'appearance.css', 'museum.css'])
        rules = ' '.join((ROOT / 'web' / sheet).read_text(encoding='utf-8') for sheet in self.page.sheets)
        own = sorted(name for name in self.page.classes if name.startswith('anchor-'))
        self.assertEqual(own, ['anchor-clock-basis', 'anchor-method', 'anchor-note', 'anchor-note-locator', 'anchor-note-value',
                               'anchor-replay-link', 'anchor-statements'])
        for name in sorted(self.page.classes):
            with self.subTest(name=name):
                self.assertRegex(rules, r'\.' + re.escape(name) + r'(?![\w-])')

    def test_the_page_calls_no_position_observed_and_shows_no_image(self):
        self.assertNotRegex(self.text, r'(?i)\bobserved\b')
        self.assertNotRegex(self.text, r'(?i)\b(surveyed|measured) (position|center)')
        self.assertIn('It draws no funnel, no width and no wind.', self.text)
        self.assertIn('not a reconstruction of how the tornado looked', self.text)
        # The word stands in the one sentence that denies it and in the label of the menu.
        self.assertEqual(self.text.count('Reconstruction coverage'), 1)
        self.assertEqual(len(re.findall(r'(?i)reconstruction', self.text)), 2)
        for tag in ('img', 'video', 'canvas', 'iframe', 'picture'):
            self.assertNotIn(tag, self.page.tags)
        self.assertEqual(re.findall(r'<script[^>]*>', self.raw), ['<script src="appearance.js">'])
        self.assertIn('Tornado Atlas holds no evidence dossier for this tornado', self.text)

    def test_the_page_lists_each_declared_file_with_its_digest(self):
        declared = [self.config['geography_source'], *self.config['placement_sources']]
        self.assertEqual(len(declared), 8)
        for source in declared:
            self.assertIn(source['url'], self.page.links)
            self.assertIn('SHA-256 ' + source['sha256'], self.text)
        self.assertIn(read(FOLDER / 'reference-lines.json')['statement'], self.text)
        for paper in self.seed['papers']:
            self.assertIn(paper['url'], self.page.links)
        self.assertNotRegex(self.text, r'Wurman \(2002\)|Alexander and Wurman')
        self.assertIn('reconstruction.html?event=' + EVENT, self.page.links)
        for link in self.page.links:
            if link and not link.startswith(('http', '#')):
                self.assertTrue((ROOT / 'web' / link.split('?')[0].split('#')[0]).is_file(), link)
        ids = set(re.findall(r'id="([^"]+)"', self.raw))
        for link in self.page.links:
            if link and link.startswith('#'):
                self.assertIn(link[1:], ids)

    def test_the_sentences_of_the_page_follow_the_writing_rule(self):
        sections = self.seed['sections'].values()
        sentences = [self.seed['description'], self.seed['footer'], self.seed['replay_link'], self.seed['eyebrow'],
                     *self.seed['lead'], *(paper['use'] for paper in self.seed['papers']), *(page['use'] for page in self.seed['pages']),
                     *(record['title'] for record in self.seed['records'])]
        for section in sections:
            sentences += [section['heading'], *section.get('before', []), *section.get('after', []),
                          *(section[key] for key in ('caption', 'statements_heading') if key in section)]
        self.assertGreater(len(sentences), 25)
        for sentence in sentences:
            with self.subTest(sentence=sentence[:50]):
                self.assertNotRegex(sentence, '[\u2014\u2013;]')
                # TIGER/Line is the name of the Census files and keeps its own form.
                self.assertNotRegex(sentence, r'[A-Za-z]-[A-Za-z]| - ')
                self.assertNotRegex(sentence, r'\b(I|we|our|my)\b')

    def test_the_index_row_and_the_package(self):
        index = reviewed_index(ROOT)
        self.assertEqual(index['events'][-1], {'id': EVENT, 'title': 'Bridge Creek and Moore · 1999', 'documentary': PAGE,
                                               'replay': 'events/bridge-creek-moore-1999.json', 'chronology': None})
        packages = build_event_packages(ROOT, replay_inputs(ROOT))
        manifest = packages['events/bridge-creek-moore-1999.json']
        raw = (ROOT / 'web' / BUNDLE).read_bytes()
        self.assertEqual(manifest['bundle_sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual(manifest['coverage'], {'positions': 'survey_time_anchors', 'between_positions': 'outline_midline_constant_speed',
                                                'camera': 'free_orbit', 'appearance': 'none', 'radar': 'lowest_sweep_velocity_couplet'})
        self.assertEqual(read(ROOT / 'web/events/bridge-creek-moore-1999.json'), manifest)
        self.assertEqual(read(ROOT / 'web/events.json'), index)
        self.assertIn('bridge-creek-moore', ROUTES)

    def test_the_counts_keep_replays_estimates_and_reconstructions_apart(self):
        events = reviewed_index(ROOT)['events']
        # Geographic replays: two, and this package is the second.
        self.assertEqual([event['id'] for event in events if event['replay']], ['el-reno-2013', EVENT])
        # Researched exhibits: an event with a source dossier. This event has none.
        with_dossier = [doc['id'] for doc in dossiers(ROOT)]
        self.assertEqual(len(with_dossier), 7)
        self.assertNotIn(EVENT, with_dossier)
        self.assertEqual({event['id'] for event in events} - set(with_dossier), {EVENT})
        exhibits = next(panel for panel in read(ROOT / 'docs/atlas-overview.json')['panels'] if panel['title'] == 'Tornado exhibits')
        self.assertEqual(exhibits['figures'][0]['value'], str(len(with_dossier)))
        # Funnel estimates and appearance: the package registers none of either.
        for member in ('funnel_estimate', 'reported_widths', 'appearance_timeline', 'cameras'):
            self.assertNotIn(member, self.bundle)
        self.assertEqual((self.bundle['timeline_media']['frames'], self.bundle['footage']['sources'], self.bundle['footage']['anchors']),
                         ([], [], []))
        self.assertIn('funnel_estimate', read(ROOT / 'web/data.json'))

    def test_the_coverage_page_states_what_the_event_has_and_lacks(self):
        rows = coverage_rows(ROOT)
        row = next(row for row in rows if row['event']['id'] == EVENT)
        self.assertIsNone(row['doc'])
        self.assertEqual(list(row['layers']), list(next(other for other in rows if other['event']['id'] == 'greensburg-2007')['layers']))
        self.assertEqual({identifier: layer['state'] for identifier, layer in row['layers'].items()},
                         {'documentary': 'not_linked', 'chronology': 'geographic_clock', 'geography': 'replay', 'damage': 'not_classified',
                          'footage': 'not_linked', 'appearance': 'not_admitted', 'radar': 'context', 'gaps': 'disputed'})
        self.assertEqual(set(row['layers']), set(LAYERS))
        geography = row['layers']['geography']
        self.assertEqual(geography['label'], 'Geographic replay on survey time anchors')
        self.assertIn('13 of 15 printed rows are pinned', geography['basis'])
        self.assertIn('Each pinned position is an estimate.', geography['basis'])
        self.assertNotIn('Published minute positions', geography['basis'])
        self.assertEqual(row['layers']['chronology']['basis'], self.config['clock']['basis'])
        self.assertIn('5 quantities on which its sources differ', row['layers']['gaps']['basis'])
        self.assertTrue(all(layer['items'] == [] for layer in row['layers'].values()))
        html = render_page(rows, ROOT).decode('utf-8')
        self.assertEqual((ROOT / 'web/coverage.html').read_text(encoding='utf-8'), html)
        article = re.search(r'<article class="coverage-event" data-event="bridge-creek-moore-1999">([\s\S]*?)</article>', html).group(1)
        self.assertEqual(article.count('<section class="coverage-layer"'), 8)
        self.assertNotIn('dossier.html', article)
        # The page of printed times is no documentary chapter, and the link says what it is.
        self.assertIn('<p><a href="bridge-creek-moore.html">Read the page of printed times</a></p>', article)
        self.assertNotIn('documentary chapter', article)
        self.assertEqual(len(re.findall(r'</h2><p><a href="[^"]+">', html)), 8)
        self.assertEqual(len(re.findall(r'</h2><p><a href="[^"]+">Read documentary chapter</a></p>', html)), 7)
        # El Reno keeps the wording of published minute positions.
        el_reno = next(row for row in rows if row['event']['id'] == 'el-reno-2013')
        self.assertIn('Published minute positions', el_reno['layers']['geography']['basis'])

    def test_the_radar_layer_says_what_the_points_are_and_what_they_are_not(self):
        packages = build_event_packages(ROOT, replay_inputs(ROOT))
        event = next(event for event in reviewed_index(ROOT)['events'] if event['id'] == EVENT)
        radar = replay_only_row(event, packages)['layers']['radar']
        points = [feature['properties'] for feature in self.bundle['geometry']['features']
                  if feature['properties']['role'] == 'radar_couplet_center']
        start, end = self.config['clock']['start_utc'], self.config['clock']['end_utc']
        self.assertEqual((len(points), sum(start <= point['utc'] <= end for point in points)), (12, 11))
        self.assertEqual((radar['state'], radar['label']),
                         ('context', 'Radar points of the parent circulation, placed by a rule of the museum'))
        self.assertIn('It holds 12 radar points that a rule of the museum places from 20 archived volumes of the radar KTLX.', radar['basis'])
        self.assertIn('It is not a position of the tornado.', radar['basis'])
        self.assertIn('The replay lists every point and draws the 11 whose sweeps lie inside its clock.', radar['basis'])
        # The word stands in the one sentence that says what a point is not, and the label does without it.
        self.assertEqual(radar['basis'].count('tornado'), 1)
        self.assertEqual(radar['routes'], [('Read the result of every volume', PAGE + '#radar-volumes')])
        self.assertIn('id="radar-volumes"', self.raw)
        # A version 3 package has no radar part, and its layer stays not linked.
        path, plain = event['replay'], json.loads(json.dumps(self.bundle))
        plain['geometry']['features'] = [feature for feature in plain['geometry']['features']
                                         if feature['properties']['role'] != 'radar_couplet_center']
        del plain['radar_track']
        older = {**packages, path: {**packages[path], 'schema_version': 3}, packages[path]['bundle']: json.dumps(plain)}
        radar = replay_only_row(event, older)['layers']['radar']
        self.assertEqual((radar['state'], radar['label'], radar['basis'], radar['routes']),
                         ('not_linked', 'No reviewed radar linked', 'The package holds no radar frame.', []))

    def test_any_other_event_without_a_dossier_is_still_refused(self):
        packages = build_event_packages(ROOT, replay_inputs(ROOT))
        refusal = 'Coverage requires the selected event dossier, without borrowing another event'
        events = {event['id']: event for event in reviewed_index(ROOT)['events']}
        for event in (events['el-reno-2013'], events['joplin-2011'], events['udall-1955']):
            with self.subTest(event=event['id']), self.assertRaisesRegex(ValueError, refusal):
                replay_only_row(event, packages)
        self.assertEqual(replay_only_row(events[EVENT], packages)['event']['id'], EVENT)

    def test_a_survey_replay_beside_a_dossier_is_refused_until_its_rows_are_written(self):
        # The rows of an event with a dossier describe published minute positions. This replay has none.
        borrowed = dict(next(doc for doc in dossiers(ROOT) if doc['id'] == 'greensburg-2007'), id=EVENT)
        with patch('atlas.evidence_coverage.dossiers', return_value=[*dossiers(ROOT), borrowed]):
            with self.assertRaisesRegex(ValueError, 'Coverage of a survey time replay beside a dossier is not written'):
                coverage_rows(ROOT)

    def test_the_menu_sends_only_listed_events_to_the_laboratory(self):
        listed = laboratory_events(ROOT)
        self.assertEqual(listed, {doc['id'] for doc in dossiers(ROOT)})
        own = navigation(ROOT, 'bridge-creek-moore')
        self.assertIn('<a href="bridge-creek-moore.html" aria-current="page">Bridge Creek and Moore · 1999</a>', own)
        self.assertIn('<a href="study.html">Form study</a>', own)
        self.assertIn('<a href="wind.html">Wind laboratory</a>', own)
        self.assertNotIn('event=' + EVENT, own)
        self.assertIn('<a href="study.html?event=greensburg-2007">Form study</a>', navigation(ROOT, 'greensburg'))
        self.assertIn('<a href="wind.html?event=el-reno-2013">Wind laboratory</a>', navigation(ROOT, 'index'))
        self.assertIn(navigation(ROOT, 'bridge-creek-moore'), self.raw)


if __name__ == '__main__':
    unittest.main()
