"""The member `history` of replay manifest versions 3 and 4, and the chapters of Bridge Creek and Moore."""
import copy
import json
import re
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from atlas.bridge_creek_moore import EVENT, Placement
from atlas.event_package import validate_replay

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / 'exhibits' / EVENT


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


SURVEY = read(ROOT / 'tests/fixtures/survey-anchors-synthetic.json')
RADAR = read(ROOT / 'tests/fixtures/radar-track-synthetic.json')
FIXTURE = read(ROOT / 'tests/fixtures/survey-history-synthetic.json')


def changed(steps, source=SURVEY):
    """A synthetic package with the authored history after one refusal's steps."""
    document = copy.deepcopy({'config': source['config'], 'bundle': {**source['bundle'], 'history': FIXTURE['history']}})
    for step in steps:
        path = step.get('set', step.get('delete'))
        target = document
        for key in path[:-1]:
            target = target[key]
        if 'delete' in step:
            del target[path[-1]]
        else:
            target[path[-1]] = step['value']
    return document['config'], document['bundle']


class SurveyHistoryTests(unittest.TestCase):
    def test_a_version_3_and_a_version_4_package_may_hold_chapters_or_none(self):
        for source in (SURVEY, RADAR):
            validate_replay(source['config'], source['bundle'])
            validate_replay(*changed([], source))

    def test_each_listed_change_is_refused_for_its_own_reason(self):
        self.assertEqual(len(FIXTURE['refusals']), 42)
        for source in (SURVEY, RADAR):
            for refusal in FIXTURE['refusals']:
                with self.subTest(refusal['name'], version=source['config']['schema_version']), \
                        self.assertRaisesRegex(ValueError, re.escape(refusal['python'])):
                    validate_replay(*changed(refusal['steps'], source))

    def test_each_change_inside_a_limit_is_still_admitted(self):
        self.assertEqual(len(FIXTURE['admitted']), 5)
        for change in FIXTURE['admitted']:
            with self.subTest(change['name']):
                validate_replay(*changed(change['steps']))

    def test_the_list_of_chapters_is_bounded(self):
        chapter = FIXTURE['history']['chapters'][0]
        many = [{**chapter, 'id': f'segment-{index}'} for index in range(33)]
        with self.assertRaisesRegex(ValueError, 'bounded list of chapters'):
            validate_replay(*changed([{'set': ['bundle', 'history', 'chapters'], 'value': many}]))
        # At 32 the list is short enough, and the next rule refuses chapters that share a minute.
        with self.assertRaisesRegex(ValueError, 'begin at different times'):
            validate_replay(*changed([{'set': ['bundle', 'history', 'chapters'], 'value': many[:32]}]))


class BridgeCreekMooreChapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.placement = Placement(ROOT)
        cls.bundle = cls.placement.bundle()
        cls.history = read(FOLDER / 'history.json')

    def test_the_package_holds_the_seed_after_everything_else(self):
        self.assertEqual(self.bundle['history'], self.history)
        self.assertEqual(list(self.bundle)[-1], 'history')
        self.assertEqual(read(ROOT / 'web/events' / f'{EVENT}-bundle.json')['history'], self.history)

    def test_the_four_chapters_are_the_segments_the_intake_record_quotes(self):
        record = (ROOT / 'research/bridge-creek-moore-intake-2026-12-04.md').read_text(encoding='utf-8')
        rows = {cells[0]: cells for cells in ([cell.strip() for cell in line.strip('|').split('|')] for line in record.splitlines())
                if len(cells) == 8 and cells[0] in ('Grady', 'McClain', 'Cleveland', 'Oklahoma')}
        self.assertEqual([chapter['title'] for chapter in self.history['chapters']], [f'{county} County' for county in rows])
        for chapter, (county, time, places, _, _, _, killed, injured) in zip(self.history['chapters'], rows.values()):
            with self.subTest(county):
                begins, ends = time.split(' to ')
                self.assertEqual((chapter['begins_as_printed'], chapter['ends_as_printed']), (f'{begins}CST', f'{ends}CST'))
                self.assertEqual(chapter['place_as_printed'], places)
                self.assertEqual((chapter['killed'], chapter['injured']), (int(killed), int(injured)))
                self.assertEqual(chapter['locator'].count(f'Tornado A9 ({county} County portion)'), 1)
        self.assertIn(self.history['source']['sha256'], record)
        self.assertIn(self.history['source']['url'], record)

    def test_each_chapter_begins_where_its_segment_does_and_on_the_row_that_names_the_line(self):
        rows = {row['utc']: row for row in self.bundle['anchor_rows']['rows'] if row['placement'] != 'stretch'}
        self.assertEqual([rows[chapter['utc']]['id'] for chapter in self.history['chapters']], ['start', 'row-3', 'row-6', 'row-10'])
        ends = []
        for chapter in self.history['chapters']:
            begins, end = (re.fullmatch(r'(\d{4})CST', chapter[key]).group(1) for key in ('begins_as_printed', 'ends_as_printed'))
            # Storm Data prints Central Standard Time, six hours behind UTC, all of it on the evening of May 3.
            stamp = datetime.strptime('1999-05-03 ' + begins, '%Y-%m-%d %H%M') + timedelta(hours=6)
            self.assertEqual(chapter['utc'], stamp.strftime('%Y-%m-%dT%H:%M:00Z'))
            ends.append((begins, end))
        # Each segment ends in the minute the next one begins, and the last one in the last minute of the clock.
        self.assertEqual([end for _, end in ends[:-1]], [begins for begins, _ in ends[1:]])
        last = datetime.strptime('1999-05-03 ' + ends[-1][1], '%Y-%m-%d %H%M') + timedelta(hours=6)
        self.assertEqual(self.placement.config['clock']['end_utc'], last.strftime('%Y-%m-%dT%H:%M:00Z'))
        # Rows 3, 6 and 10 name the county or the county line a segment begins at.
        for chapter, words in zip(self.history['chapters'][1:], ('McClain County', 'Cleveland County line', 'Oklahoma County line')):
            self.assertIn(words, rows[chapter['utc']]['place_as_printed'])

    def test_the_segments_add_up_to_one_of_the_two_counts(self):
        counts = [item['count'] for item in self.history['injured']]
        self.assertEqual(counts, [583, 295])
        self.assertEqual(sum(chapter['injured'] for chapter in self.history['chapters']), 583)
        self.assertEqual(sum(chapter['killed'] for chapter in self.history['chapters']), 36)

    def test_a_count_that_differs_from_the_clock_note_stops_the_build(self):
        for change in (lambda item: item.update(count=296), lambda item: item.update(locator='Another tab')):
            placement = copy.copy(self.placement)
            placement.history = copy.deepcopy(self.history)
            change(placement.history['injured'][1])
            with self.assertRaisesRegex(ValueError, 'different counts of injured'):
                placement.bundle()

    def test_the_member_leaves_out_every_size_and_rating(self):
        words = json.dumps(self.history)
        self.assertIsNone(re.search(r'(?i)\b(?:yards?|miles?|width|F[0-5]|wind)\b', words))


if __name__ == '__main__':
    unittest.main()
