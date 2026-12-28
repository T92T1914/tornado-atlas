"""The route figure of the El Reno page follows one recorded video frame.

Its words name a position, a caption and a UTC time. They have to be those of
the sample in the footage register and of the shot register.
"""
import json
import re
import unittest
from datetime import datetime, timedelta
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


class MechanismFigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads(read('docs/mechanism.json'))
        footage = json.loads(read('exhibits/el-reno-2013/footage.json'))
        cls.frame = next(row for row in footage['anchors'] if row['id'] == 'robinson-06')
        utc = datetime.fromisoformat(cls.frame['utc'].replace('Z', '+00:00'))
        minutes, seconds = divmod(int(cls.frame['video_seconds']), 60)
        cls.position = f'{minutes}:{seconds:02d}'
        cls.caption = (utc - timedelta(hours=5)).strftime('%I:%M:%S PM').lstrip('0')
        cls.utc = utc.strftime('%H:%M:%S UTC')
        cls.day = utc.strftime('%B %d, %Y')

    def test_the_words_are_those_of_the_recorded_frame(self):
        self.assertEqual((self.position, self.caption, self.utc), ('11:34', '6:27:47 PM', '23:27:47 UTC'))
        self.assertIsNone(self.frame['coordinates'])
        self.assertEqual(self.config['subtitle'], f"Dan Robinson's dashcam, {self.day}")
        self.assertEqual([panel['lines'] for panel in self.config['panels']], [
            [f'Upload position {self.position}', f'Says {self.caption} CDT'],
            ['Clock jumps at 10:46', 'No camera position'],
            [f'Set to {self.utc}', 'Drawn funnel labeled']])

    def test_the_jump_is_the_one_the_shot_register_reads(self):
        register = read('research/robinson-shot-register-2026-11-16.md')
        seconds = float(re.search(r'The caption step at ([\d.]+) s is the firm case', register).group(1))
        self.assertEqual(divmod(int(seconds), 60), (10, 46))
        self.assertIn('the caption jumps 11 s', register)
        self.assertLess(seconds, self.frame['video_seconds'])
        for name in ('README.md', 'docs/mechanism.md', 'web/index.html'):
            passage = re.search(r'10:46(.{0,400}?)11 seconds', read(name), re.S)
            self.assertIsNotNone(passage, name)
            self.assertIn('robinson-shot-register-2026-11-16.md', read(name))

    def test_the_image_text_and_both_editions_say_the_same(self):
        alt = unescape(re.search(r'src="mechanism-obscur-narrow\.png"[^>]*alt="([^"]+)"', read('web/index.html')).group(1))
        for value in (self.position, self.caption, self.utc, 'the clock jumps at 10:46', 'no camera position', 'drawn funnel labeled'):
            self.assertIn(value, alt)
        receipt = json.loads(read('docs/mechanism-rendering.json'))
        for layout in ('wide', 'narrow'):
            lines = [' '.join(panel) for panel in receipt['layouts'][layout]['rendered_body_lines']]
            self.assertEqual(lines, [' '.join(panel['lines']) for panel in self.config['panels']])


if __name__ == '__main__':
    unittest.main()
