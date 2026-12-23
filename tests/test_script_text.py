import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LITERAL = re.compile(r"'((?:\\.|[^'\\\n])*)'|\"((?:\\.|[^\"\\\n])*)\"|`((?:\\.|[^`\\])*)`")
# A semicolon before a space or at the end, so a piece that joins two values counts too.
JOINED = re.compile(r';(?: |$)')
# Not reader text: shader source, style rules, a permissions list and two
# validator errors that repeat the wording of atlas/event_package.py.
SHADER = re.compile(r'precision |gl_|vec[234]|void main|uniform |float ')
STYLE = re.compile(r'\{[^}$]*:[^}]*;')
KEPT = {
    'encrypted-media; picture-in-picture; fullscreen',
    'Condensation closure is display support only; optical completeness remains partial.',
    'Duplicate photographic exposure; crops are not new exposures.',
}


def joined_sentences(source):
    found = []
    for literal in LITERAL.finditer(source):
        text = next(group for group in literal.groups() if group is not None)
        if text in KEPT or SHADER.search(text) or STYLE.search(re.sub(r'\$\{[^}]*\}', '', text)):
            continue
        if JOINED.search(text):
            found.append((source.count('\n', 0, literal.start()) + 1, text[:120]))
    return found


class ScriptText(unittest.TestCase):
    def test_scan_reads_each_kind_of_string(self):
        self.assertEqual(len(joined_sentences("a='One thing; another';\nb=`${n} here; ${m} there`;")), 2)
        self.assertEqual(joined_sentences("a='One thing. Another';b=2; c='x'"), [])
        self.assertEqual(len(joined_sentences("a=x+'; '+y;")), 1)

    def test_page_scripts_do_not_join_sentences_with_semicolons(self):
        scripts = sorted([*(ROOT / 'web').glob('*.js'), *(ROOT / 'web').glob('*.mjs')])
        self.assertGreater(len(scripts), 40)
        for path in scripts:
            with self.subTest(path.name):
                self.assertEqual(joined_sentences(path.read_text(encoding='utf-8')), [])


if __name__ == '__main__':
    unittest.main()
