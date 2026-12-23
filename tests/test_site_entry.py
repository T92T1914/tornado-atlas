"""The two entry pages say what the Atlas is before any control, every header links the project and every page links the Atlas icon."""
import re
from pathlib import Path
import unittest
from xml.etree import ElementTree

from atlas.museum_navigation import PROJECT_LINKS, ROUTES

ROOT = Path(__file__).resolve().parents[1]
ENTRIES = ('index', 'atlas')
TITLE = '<title>Tornado Atlas | Trinidy Farris</title>'
ICON = '<link rel="icon" href="favicon.svg" type="image/svg+xml">'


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

    def test_pages_write_ranges_in_words(self):
        # Left out: the coverage page repeats dossier records and reported clock
        # labels. The exhibit text of El Reno and Joplin sets their time and page
        # ranges, and El Reno credits an institution whose name holds a dash.
        for route in sorted(set(ROUTES) - {'coverage', 'index', 'joplin'}):
            with self.subTest(route=route):
                page = (ROOT / f'web/{route}.html').read_text(encoding='utf-8')
                self.assertEqual(re.findall('.{0,20}[\u2013\u2014].{0,20}', page), [])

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

    def test_every_museum_page_links_the_atlas_icon_once_in_its_head(self):
        # Without an icon link a browser asks for /favicon.ico at the root of the host,
        # which the published site does not have, so every page names the Atlas icon.
        for route in ROUTES:
            with self.subTest(route=route):
                page = (ROOT / 'web' / (route + '.html')).read_text(encoding='utf-8')
                self.assertEqual(page.count(ICON), 1)
                self.assertLess(page.index(ICON), page.index('</head>'))
                self.assertEqual(page.count('rel="icon"'), 1)

    def test_atlas_icon_is_drawn_in_obscur_tokens(self):
        icon = (ROOT / 'web/favicon.svg').read_text(encoding='utf-8')
        root = ElementTree.fromstring(icon)
        self.assertEqual(root.tag, '{http://www.w3.org/2000/svg}svg')
        self.assertEqual(root.get('viewBox'), '0 0 64 64')
        self.assertEqual(root.findtext('{http://www.w3.org/2000/svg}title'), 'Tornado Atlas')
        # Obscur has no hue: canvas black, text white and the divider gray.
        self.assertEqual(set(re.findall(r'#[0-9a-fA-F]{3,8}\b', icon)), {'#000000', '#ffffff', '#505050'})
        paints = {node.get(name) for node in root.iter() for name in ('fill', 'stroke', 'color') if node.get(name)}
        self.assertEqual(paints, {'#000000', '#ffffff', '#505050', 'none'})
        self.assertNotIn('style', icon)
        # A dark field with a light mark reads against both light and dark browser chrome.
        field = root.find('{http://www.w3.org/2000/svg}rect')
        self.assertEqual((field.get('fill'), field.get('stroke')), ('#000000', '#505050'))
        self.assertNotIn('<script', icon)
        self.assertNotIn('href', icon)

    def test_status_notice_follows_the_storm_name_and_quiets_when_ready(self):
        page = (ROOT / 'web/index.html').read_text(encoding='utf-8')
        self.assertLess(page.index('<h1>El Reno'), page.index('id="enhancement-status"'))
        css = (ROOT / 'web/museum.css').read_text(encoding='utf-8')
        self.assertIn('@media (scripting: enabled) {#enhancement-status {display:none} '
                      'body[data-exhibit-ready="error"] #enhancement-status {display:block;position:fixed;', css)


if __name__ == '__main__':
    unittest.main()
