"""Each engine of the full browser check runs in whole shards, each with a limit set from measured times.

The longest passing shard of each engine, in minutes, comes from the latest attempt of the
58 runs of each browser job between 2026-11-29 and 2026-12-15. WebKit ran in two shards then,
and its longest passing shard took 24.2 minutes against a limit of 25. In the first attempt of
run 49520524448 its second shard was cancelled at that limit after 25 minutes 16 seconds.
Shards split the test files, not the time, so a third shard is expected to give each part
about two thirds of that work. The first runs with three shards are the check of that estimate.

The source checks run in one job whose limit follows the same rule. Of its 60 newest runs, from
2026-12-24 to 2026-12-26, 57 passed, and the longest of them took 4.6 minutes against a limit
of 5. Three were cancelled. A newer push replaced one, one spent five minutes on the checkout,
and in the first attempt of run 52026996248 the limit came after both test steps had passed,
while the exhibit was being checked.
"""
import math
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / '.github' / 'workflows' / 'checks.yml'
# Engine: (shards when measured, longest passing shard in minutes).
MEASURED = {'chromium': (3, 15.2), 'webkit': (2, 24.2), 'firefox': (2, 19.6)}
# Longest passing run of the source checks, in minutes.
SOURCE_CHECKS = 4.6


def browser_matrix(text):
    """The include entries of the verify-browser job, as dictionaries of strings."""
    job = text[text.index('\n  verify-browser:\n'):]
    job = job[:job.index('\n    concurrency:\n')]
    block = job[job.index('        include:\n'):]
    entries = []
    for chunk in re.split(r'\n          - ', block)[1:]:
        entry = {}
        for line in chunk.splitlines():
            key, _, value = line.strip().partition(':')
            entry[key] = value.strip()
        entries.append(entry)
    return job, entries


class BrowserMatrixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job, cls.entries = browser_matrix(WORKFLOW.read_text(encoding='utf-8'))

    def test_the_job_takes_its_limit_from_the_matrix(self):
        self.assertIn('    timeout-minutes: ${{ matrix.timeout }}\n', self.job)

    def test_each_engine_runs_every_shard_once(self):
        by_engine = {}
        for entry in self.entries:
            by_engine.setdefault(entry['engine'], []).append((int(entry['part']), int(entry['total'])))
        self.assertEqual(set(by_engine), set(MEASURED))
        for engine, shards in by_engine.items():
            total = shards[0][1]
            self.assertEqual(sorted(shards), [(part, total) for part in range(1, total + 1)], engine)

    def test_webkit_has_as_many_shards_as_chromium(self):
        totals = {entry['engine']: int(entry['total']) for entry in self.entries}
        self.assertEqual(totals['webkit'], 3)
        self.assertEqual(totals['webkit'], totals['chromium'])

    def test_each_limit_covers_the_measured_time_with_room(self):
        for entry in self.entries:
            engine, total, limit = entry['engine'], int(entry['total']), int(entry['timeout'])
            shards, longest = MEASURED[engine]
            # Work per shard is expected to scale with the number of shards it is split into.
            expected = longest * shards / total
            wanted = 5 * math.ceil(1.5 * expected / 5)
            self.assertEqual(limit, wanted, f'{engine} {entry["part"]}/{total}')
            self.assertLessEqual(limit, 30, 'a limit past 30 minutes would hide a hung shard')

    def test_the_source_checks_have_the_same_room(self):
        text = WORKFLOW.read_text(encoding='utf-8')
        job = text[text.index('\n  verify-source:\n'):text.index('\n  verify-browser:\n')]
        limits = [int(value) for value in re.findall(r'^    timeout-minutes: (\d+)$', job, re.M)]
        self.assertEqual(limits, [5 * math.ceil(1.5 * SOURCE_CHECKS / 5)])


if __name__ == '__main__':
    unittest.main()
