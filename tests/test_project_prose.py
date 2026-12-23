import re
import unittest
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIGURES = sorted((ROOT / 'web/assets/ground-view-demo').glob('synthetic-*.svg'))
OBSCUR = {'#000000', '#252525', '#999999', '#cccccc', '#ffffff'}


def reader_text(markup):
    return unescape(re.sub(r'<[^>]+>', '\n', markup))


class ProjectProse(unittest.TestCase):
    def test_readme_speaks_in_the_third_person(self):
        text = re.sub(r'```.*?```|`[^`]*`', '', (ROOT / 'README.md').read_text(encoding='utf-8'), flags=re.S)
        self.assertEqual(re.findall(r"\b(?:I|I'm|I've|[Mm]y|[Mm]e|[Mm]ine|[Mm]yself|[Ww]e|us|[Oo]urs?|[Oo]urselves)\b[^\n]*", text), [])

    def test_synthetic_figures_hold_plain_sentences_and_obscur_colors(self):
        self.assertEqual(len(FIGURES), 6)
        for path in FIGURES:
            with self.subTest(path.name):
                markup = path.read_text(encoding='utf-8')
                self.assertEqual(re.findall('[;\u2013\u2014]| - ', reader_text(markup)), [])
                colors = set(re.findall(r'(?:fill|stroke)="([^"]+)"', markup)) - {'none'}
                self.assertLessEqual(colors, OBSCUR)

    def test_exhibit_ranges_use_words(self):
        for name in ('index.html', 'joplin.html'):
            with self.subTest(name):
                text = reader_text((ROOT / 'web' / name).read_text(encoding='utf-8'))
                self.assertEqual(re.findall('\\d\\s?[\u2013\u2014]\\s?\\d', text), [])


if __name__ == '__main__':
    unittest.main()
