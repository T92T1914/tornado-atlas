"""The two entry pages say what the Atlas is before any control, and every header links the project."""
import re
from pathlib import Path
import unittest

from atlas.museum_navigation import PROJECT_LINKS, ROUTES

ROOT = Path(__file__).resolve().parents[1]
ENTRIES = ('index', 'atlas')
TITLE = '<title>Tornado Atlas | Trinidy Farris</title>'


def header(route):
    page = (ROOT / 'web' / (route + '.html')).read_text(encoding='utf-8')
    match = re.search(r'<header>(.*?)</header>', page, flags=re.S)
    assert match, route
    return page, match.group(1)


class SiteEntryTest(unittest.TestCase):
    def test_entry_pages_name_the_project_before_any_control(self):
        for route in ENTRIES:
            with self.subTest(route=route):
                page, head = header(route)
                self.assertEqual(page.count('<title>'), 1)
                self.assertIn(TITLE, page)
                lead = re.search(r'<div class="site-identity"><a class="brand"[^>]*>.*?TORNADO ATLAS</a>'
                                 r'<p class="site-lead">([^<]+)</p></div>', head)
                self.assertIsNotNone(lead)
                sentence = lead.group(1)
                self.assertTrue(sentence.startswith('Tornado Atlas is '))
                self.assertEqual(sentence.count('.'), 1)
                self.assertFalse(re.search(r'[;–—]|\w-\w', sentence), sentence)
                # Nothing a visitor can operate, and no notice, comes before the sentence.
                before = page[:page.index(lead.group(0))]
                for control in ('<nav', '<details', '<select', '<button', '<input', 'role="status"', '<noscript'):
                    self.assertNotIn(control, before)

    def test_every_museum_header_links_the_project_once(self):
        for route in ROUTES:
            with self.subTest(route=route):
                _, head = header(route)
                links = re.search(r'<nav class="project-links" aria-label="Project links">(.*?)</nav>', head)
                self.assertIsNotNone(links)
                found = re.findall(r'<a href="([^"]+)"[^>]*>([^<]+)</a>', links.group(1))
                self.assertEqual([(label, url) for url, label in found], list(PROJECT_LINKS))
                self.assertEqual(head.count('class="project-links"'), 1)
                # An open menu panel drops below its menus, so no other control may follow them.
                after = head[head.index('<nav class="museum-nav"'):]
                after = after[after.index('</nav>') + len('</nav>'):]
                for control in ('<a ', '<select', '<button', '<input', '<details'):
                    self.assertNotIn(control, after)

    def test_status_notice_follows_the_storm_name_and_quiets_when_ready(self):
        page = (ROOT / 'web/index.html').read_text(encoding='utf-8')
        self.assertLess(page.index('<h1>El Reno'), page.index('id="enhancement-status"'))
        css = (ROOT / 'web/museum.css').read_text(encoding='utf-8')
        self.assertIn('@media (scripting: enabled) {#enhancement-status {display:none} '
                      'body[data-exhibit-ready="error"] #enhancement-status {display:block;position:fixed;', css)


if __name__ == '__main__':
    unittest.main()
