"""Build and provenance notes stay out of the El Reno captions and dialogs.

The captions of the hosted photographs, the film still and the short clip on
the El Reno page, and the dialogs its scripts fill, keep the credit, the
license, whether a copy was changed and what is not known about time and
viewpoint. How each file was made, its byte count, its hash and what was
inspected are held by the dossier and by the research record named below. This
test fails when a listed note returns to those captions or dialogs, when a
caption loses its statement of change or a link it owes, when the dossier
loses a value the captions dropped, and when the record stops matching the
seed, the served files and the tool that makes the copies.

Six seeds (the article, the visitor guide, the layer notes, the documentary
record, the exhibit summary and the source list) and the sentences written on
the page itself also no longer call a view registered. They say in plain words what is and
is not established about its time, its camera and its place, and a test here
fails when the word returns to them. The seeds the research dossier repeats
are outside that test.

The notes of the source list say what each source contributes and, in one
plain sentence where it matters, how much of it was read. The working log of
each reading is held by a second research record, and the last tests here
fail when a log entry returns to a note and when that record stops quoting
the notes the page shows.
"""

import datetime
import hashlib
import html
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
WEB = ROOT / 'web'
RECORD = ROOT / 'research' / 'el-reno-page-media-2026-12-23.md'
RECORD_URL = 'https://github.com/T92T1914/tornado-atlas/blob/main/research/el-reno-page-media-2026-12-23.md'
REGIONS = ('hero-photograph', 'storm-photographs', 'early-condensation', 'documentary-photographs', 'bohac-opening-motion')
SCRIPTS = ('app.js', 'timeline-media.mjs', 'documentary-view.mjs')
BY_3 = 'https://creativecommons.org/licenses/by/3.0/'
PLAIN_SEEDS = {'history.json': 'history', 'visitor-guide.json': 'visitor_guide', 'documentary.json': 'documentary',
               'dossier.json': 'exhibit', 'reading.json': 'reading', 'layers.json': None}
SOURCES = ROOT / 'research' / 'el-reno-page-sources-2026-12-23.md'
SOURCES_URL = 'https://github.com/T92T1914/tornado-atlas/blob/main/research/el-reno-page-sources-2026-12-23.md'
# Entries of a reading log: what was opened, when and through which service,
# and which working files were kept or hosted. A source note keeps none of
# them. It may still say that a work is linked and not copied.
LOG = (r'(?i:\binspect(?:ed|ion)\b)|\bConsensus\b|\bhosted\b|\bwatch link only\b|\bin this (?:update|review)\b'
       r'|\bdid not settle\b|\b(?:October|November|December) \d+(?:, 2026\b|:)|\b2026-\d\d-\d\d\b|\bscreenshots?\b|\bdecoded\b')
# The notes as they stood on the page, which the record must keep word for word.
OLD_NOTES_SHA256 = 'ae2b611f9c28389006ed8f197e89afac2615a8b200a85413c42d1f6f9ff6d579'
REGISTERED = r'\b(?:un|co)?regist(?:er|ers|ered|ering|ration|rations)\b'

# The listed notes. Each pattern names wording that says how a served file was
# built, stored or inspected, or uses a term of the project's own that a
# visitor cannot read.
NOTES = {
    'reading version': r'\breading versions?\b',
    'compression': r'JPEG compressed|\blossless\b|\blossy\b|transcod',
    'codec': r'H\.264|\bVP8\b|(?-i:\bPTS\b)|quantized|\boriginal cadence\b',
    'hash': r'\bSHA-?256\b|\b[0-9a-f]{64}\b',
    'byte count': r'\b\d[\d,]{3,} bytes\b',
    'byte identity': r'image bytes preserved|scaled by the browser',
    'frame count': r'consecutive (?:source |full-frame )?presentations|frame presentations',
    'inspection log': r'browser request, callback|were inspected in the earlier review',
    'registration': r'\bnot registered\b|\bunregistered\b|\bregistered to\b',
    'simulator clock': r'\bsimulator time\b',
    'decoding': r'\bdecoded\b',
    'navigation guide': r'navigation guide, not a source frame',
}

# What the captions of the three frames printed until this record was written.
# The dossier entry of each frame has to keep it.
DROPPED_FRAMES = {
    'nolte-231037-full-documentary': (1920, 1080, 216698, 'e9ad30c4fdcb6a28340bbb0e422b80cbc937ef248b497092246c7bff51fd4847'),
    'nolte-231059-full-documentary': (1920, 1080, 237567, '10de8e092a55e9f4e87650f6731fb70e0829ba90246335f48c484ce3bca47a8c'),
    'nolte-231202-full-documentary': (1920, 1080, 189386, '2232f9f7276c1a59f96464720e5295d8cad6d8a0f1ef3289d9a111a1a1a27e36'),
}


def _visible(markup):
    markup = re.sub(r'<(script|style)\b.*?</\1>', ' ', markup, flags=re.S)
    spoken = ' '.join(re.findall(r'(?:alt|aria-label|title)="([^"]*)"', markup))
    return html.unescape(re.sub(r'<[^>]+>', ' ', markup) + ' ' + spoken)


def _region(page, name):
    found = re.findall(rf'<!-- reading:{name} -->(.*?)<!-- /reading:{name} -->', page, flags=re.S)
    assert len(found) == 1, name
    return found[0]


def _film_still(page):
    found = re.findall(r'<div id="bohac-film-reading".*?</details></div>', page, flags=re.S)
    assert len(found) == 1
    return found[0]


def _literals(script):
    """Every quoted string and template literal of a script that holds a space."""
    found = re.findall(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"|`((?:[^`\\]|\\.)*)`", script)
    return [part for groups in found for part in groups if ' ' in part]


def _strings(node):
    """Every string value of a seed, without its links."""
    if isinstance(node, dict):
        for value in node.values():
            yield from _strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from _strings(value)
    elif isinstance(node, str) and not node.startswith('http'):
        yield node


def _notes_in(text):
    return sorted(name for name, pattern in NOTES.items() if re.search(pattern, text, flags=re.I))


class ElRenoPageNotes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = (WEB / 'index.html').read_text(encoding='utf-8')
        cls.bundle = json.loads((WEB / 'data.json').read_text(encoding='utf-8'))
        cls.photos = json.loads((ROOT / 'exhibits/el-reno-2013/storm-photos.json').read_text(encoding='utf-8'))
        cls.dossier = json.loads((ROOT / 'research/archive-curated/el-reno-2013.json').read_text(encoding='utf-8'))['dossier']
        cls.record = RECORD.read_text(encoding='utf-8')

    def test_captions_hold_no_listed_note(self):
        for name in REGIONS:
            with self.subTest(region=name):
                self.assertEqual(_notes_in(_visible(_region(self.page, name))), [])
        self.assertEqual(_notes_in(_visible(_film_still(self.page))), [])

    def test_dialog_text_holds_no_listed_note(self):
        for name in SCRIPTS:
            for literal in _literals((WEB / name).read_text(encoding='utf-8')):
                with self.subTest(script=name, literal=literal[:60]):
                    self.assertEqual(_notes_in(literal), [])
        for source in (self.photos, self.bundle['storm_photos']):
            for photo in source:
                for key in ('caption', 'changes', 'timing_note', 'alt'):
                    with self.subTest(photo=photo['id'], key=key):
                        self.assertEqual(_notes_in(photo[key]), [])

    def test_the_scan_reads_every_kind_of_script_string(self):
        script = "a('One note', \"Two notes\");b(`Three ${notes} here`);c('single');"
        self.assertEqual(_literals(script), ['One note', 'Two notes', 'Three ${notes} here'])

    def test_the_scan_finds_each_note_it_lists(self):
        samples = {
            'reading version': 'Reading versions resized from the preserved original.',
            'compression': 'One frame saved as lossless PNG.',
            'codec': 'Silent H.264 conversions.',
            'hash': 'SHA256 ' + 'd4' * 32,
            'byte count': 'Unchanged JPEG, 216698 bytes',
            'byte identity': 'Original image bytes preserved.',
            'frame count': 'The 120 consecutive source presentations occupy four seconds.',
            'inspection log': 'Four frames were inspected in the earlier review.',
            'registration': 'Camera position and bearing are not registered.',
            'simulator clock': 'This photograph has no assigned simulator time.',
            'decoding': 'Decoded film still.',
            'navigation guide': '(navigation guide, not a source frame number or calibrated UTC).',
        }
        self.assertEqual(sorted(samples), sorted(NOTES))
        for name, sample in samples.items():
            with self.subTest(note=name):
                self.assertIn(name, _notes_in(sample))
        self.assertIn('byte count', _notes_in('JPEG, 216,698 bytes'))
        self.assertIn('registration', _notes_in('Its viewpoint is unregistered.'))
        self.assertIn('hash', _notes_in('Identity ' + 'd4' * 32))
        for plain in ('Shown here resized from the original. Daniel Rodriguez, CC BY 2.0.',
                      'Open the simulator timeline.', 'The storm was registered by three radars.',
                      'The film keeps a steady cadence of thunder.', 'The count rose by 3 pts.'):
            with self.subTest(plain=plain):
                self.assertEqual(_notes_in(plain), [])

    def test_a_changed_copy_still_says_so(self):
        figures = re.findall(r'<figure>.*?</figure>', _region(self.page, 'storm-photographs'), flags=re.S)
        self.assertEqual(len(figures), len(self.photos))
        hero = _region(self.page, 'hero-photograph')
        shown = [('hero', self.photos[int(re.search(r'data-storm-photo="(\d+)"', hero).group(1))], hero)]
        shown += [('article', photo, figure) for photo, figure in zip(self.photos, figures)]
        for place, photo, figure in shown:
            captions = re.findall(r'<figcaption>.*?</figcaption>', figure, flags=re.S)
            self.assertEqual(len(captions), 1)
            text = _visible(captions[0])
            changed = any(row['sha256'] != photo['sha256'] for row in photo['reading_versions'])
            with self.subTest(place=place, photo=photo['id']):
                self.assertIn(photo['credit'], text)
                self.assertIn(photo['license'], text)
                self.assertIn('Shown here resized from the original.' if changed else 'Shown here whole and unchanged.', text)
                for owed in ('file', 'source', 'license_url', 'record_url'):
                    self.assertIn(f'href="{html.escape(photo[owed])}"', captions[0], owed)

    def test_the_film_captions_say_what_was_changed(self):
        clip, still = _region(self.page, 'bohac-opening-motion'), _film_still(self.page)
        self.assertIn('The clip is cut from the film, has no sound and is compressed for the web.', _visible(clip))
        self.assertIn('This is a frame from the film, rather than a separately taken photograph.', _visible(still))
        film = next(item['url'] for item in self.dossier['media'] if item['id'] == 'bohac-archived-extended-film')
        credits = {'clip': r'<p>Ray Bohac · The opening four seconds of the archived extended film',
                   'still': rf'<a href="{re.escape(html.escape(film))}">Ray Bohac / archived source</a>'}
        for name, caption in (('clip', clip), ('still', still)):
            with self.subTest(caption=name):
                self.assertRegex(caption, credits[name])
                self.assertIn(f'href="{html.escape(film)}"', caption)
                self.assertIn(f'href="{BY_3}"', caption)

    def test_each_caption_links_a_record_that_exists(self):
        media = {item['id'] for item in self.dossier['media']}
        captions = [_region(self.page, name) for name in REGIONS] + [_film_still(self.page)]
        entries = set()
        for caption in captions:
            entries.update(re.findall(r'dossier\.html\?event=el-reno-2013&amp;media=([a-z0-9-]+)#media-\1"', caption))
        self.assertLessEqual(entries, media)
        for wanted in ('nolte-el-reno-documentary-photo', *DROPPED_FRAMES, 'bohac-opening-film-still',
                       'bohac-opening-documentary-motion', 'bohac-archived-extended-film'):
            with self.subTest(entry=wanted):
                self.assertIn(wanted, entries)
                self.assertIn(f'`{wanted}`', self.record)
        storm = _region(self.page, 'storm-photographs')
        self.assertEqual(storm.count(f'href="{RECORD_URL}"'), 2)
        self.assertEqual(_region(self.page, 'hero-photograph').count(f'href="{RECORD_URL}"'), 1)

    def test_the_dossier_holds_what_the_captions_dropped(self):
        media = {item['id']: item for item in self.dossier['media']}
        for entry, (width, height, size, digest) in DROPPED_FRAMES.items():
            held = media[entry]['review']['hosted_image']
            with self.subTest(entry=entry):
                self.assertEqual((held['width'], held['height'], held['bytes'], held['sha256']), (width, height, size, digest))
                self.assertIn('The still labels are offset by 0, 22 and 85 seconds', held['creator_report']['clock_disposition'])
        made = media['bohac-opening-documentary-motion']['transformation']
        for said in ('Opening source PTS [0,4)', '120 consecutive full-frame presentations', 'original 30000/1001 cadence',
                     'silent lossy H.264/VP8 conversions', 'WebM timestamps are quantized to milliseconds'):
            with self.subTest(recipe=said):
                self.assertIn(said, made['recipe'])
        self.assertEqual((made['frames'], made['duration_seconds'], made['audio_streams']), (120, 4.004, 0))
        self.assertIn('120 ordered source presentations inspected', media['bohac-opening-documentary-motion']['review']['inspection'])
        still = media['bohac-opening-film-still']['transformation']
        self.assertIn('written as lossless PNG', still['recipe'])
        self.assertIn('transcoded OGV', still['recipe'])
        film = media['bohac-archived-extended-film']['review']
        self.assertIn('Four complete 1280 by 720 decoded frame PNGs', film['coverage'])
        self.assertIn('120 ordered consecutive presentations', film['opening_motion_review'])
        self.assertIn('Audio', film['unreviewed'])

    def test_the_record_matches_the_seed_and_the_served_files(self):
        for photo in self.photos:
            day = datetime.datetime.fromisoformat(photo['retrieved_at'].replace('Z', '+00:00')).date()
            rows = [(photo['file'], photo['width'], photo['height'], photo['sha256'], f'{day:%B} {day.day}, {day.year}')]
            rows += [(row['file'], row['width'], row['height'], row['sha256'], '') for row in photo['reading_versions']]
            for file, width, height, digest, retrieved in dict.fromkeys(rows):
                raw = (WEB / file).read_bytes()
                with self.subTest(file=file):
                    self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
                    line = next(line for line in self.record.splitlines() if f'`{digest}`' in line)
                    self.assertIn(pathlib.PurePosixPath(file).name, line)
                    self.assertIn(f'{width} by {height}', line)
                    self.assertIn(f'{len(raw):,}', line)
                    self.assertIn(retrieved, line)
                    self.assertIn(photo['license'], next(row for row in self.record.splitlines() if f'`{photo["sha256"]}`' in row))
        self.assertEqual(len(re.findall(r'`[0-9a-f]{64}`', self.record)), 9)

    def test_the_record_gives_the_method_the_tool_uses(self):
        tool = (ROOT / 'tools/build_storm_reading_versions.py').read_text(encoding='utf-8')
        record = ' '.join(self.record.split())
        for code, said in (('for width in [640, 1280, 1920]', '640, 1280 and 1920 pixels wide'),
                           ('Image.Resampling.LANCZOS', 'resized with Lanczos resampling'),
                           ('quality=82, optimize=True, progressive=True', 'saved as a progressive JPEG at quality 82')):
            with self.subTest(method=said):
                self.assertIn(code, tool)
                self.assertIn(said, record)

    def test_the_plain_seeds_and_the_written_page_text_do_not_say_registered(self):
        for name, key in PLAIN_SEEDS.items():
            seed = json.loads((ROOT / 'exhibits/el-reno-2013' / name).read_text(encoding='utf-8'))
            if key:
                self.assertEqual(self.bundle[key], seed, name)
            found = [value[:60] for value in _strings(seed) if re.search(REGISTERED, value, flags=re.I)]
            with self.subTest(seed=name):
                self.assertEqual(found, [])
        written = re.sub(r'<!-- reading:([a-z0-9-]+) -->.*?<!-- /reading:\1 -->', ' ', self.page, flags=re.S)
        self.assertNotEqual(written, self.page)
        self.assertEqual(re.findall(REGISTERED, _visible(written), flags=re.I), [])
        self.assertIsNone(re.search(REGISTERED, 'This regional product is not a georegistered overlay.', flags=re.I))
        self.assertIsNotNone(re.search(REGISTERED, 'Its viewpoint is Unregistered.', flags=re.I))
        self.assertIsNotNone(re.search(REGISTERED, 'Two coregistered views.', flags=re.I))
        self.assertEqual(list(_strings({'label': 'Unregistered', 'url': 'https://example.org/registration'})), ['Unregistered'])
        self.assertIsNotNone(re.search(REGISTERED, 'Those samples do not register an appearance.', flags=re.I))

    def test_the_source_notes_hold_no_reading_log(self):
        seed = json.loads((ROOT / 'exhibits/el-reno-2013/reading.json').read_text(encoding='utf-8'))
        self.assertEqual(len(seed['sources']), 40)
        for source in seed['sources']:
            with self.subTest(source=source['title'][:50]):
                self.assertEqual(re.findall(LOG, source['use']), [])
                self.assertEqual(_notes_in(source['use']), [])
                self.assertIsNone(re.search(REGISTERED, source['group'], flags=re.I))
        listed = _visible(_region(self.page, 'source-register'))
        self.assertEqual(re.findall(LOG, listed), [])
        self.assertEqual(listed.count(seed['sources'][24]['use']), 1)
        self.assertNotRegex(self.bundle['documentary']['comparison']['limits'], LOG)
        for entry in ('Selected original pages inspected.', 'Inspection of selected pages.', 'Found through a Consensus search.',
                      'No figure is hosted.', 'Ordinary external watch link only.', 'Not rechecked in this update.',
                      'Access failed in this review.', 'A requested later sample did not settle.', 'Read on October 1, 2026 UTC.',
                      'October 16: page 8 read.', 'The full article text was read on 2026-11-11.', 'Two screenshots were kept.',
                      'Two frames were decoded to PNG.'):
            with self.subTest(entry=entry):
                self.assertIsNotNone(re.search(LOG, entry))
        self.assertIsNone(re.search(LOG, 'The preserved March 23, 2026 revision supplies the event record. Selected pages were read.'))

    def test_the_source_record_quotes_the_notes_the_page_shows(self):
        seed = json.loads((ROOT / 'exhibits/el-reno-2013/reading.json').read_text(encoding='utf-8'))
        notes = {source['url']: source for source in seed['sources']}
        record = SOURCES.read_text(encoding='utf-8')
        entries = re.findall(r'^## (.+)\n\n<(\S+)>\n\nThe note until December 23, 2026\n\n> (.+)\n\nThe note now\n\n> (.+)$', record, flags=re.M)
        self.assertEqual(len(entries), 22)
        self.assertEqual(len({url for _, url, _, _ in entries}), 22)
        for title, url, before, now in entries:
            with self.subTest(source=title[:50]):
                self.assertEqual(notes[url]['title'], title)
                self.assertEqual(notes[url]['use'], now)
                self.assertNotEqual(before, now)
        # The older note on the aerial survey said that one part of its abstract was not used. The note still says so.
        (before, now), = [(before, now) for title, _, before, now in entries if title.startswith('Aerial Damage Survey')]
        self.assertIn('the unfinished conclusion was not used', before)
        self.assertIn('The abstract was first read in a copy that breaks off before its end, and the unfinished conclusion of that copy was not used.', now)
        kept = hashlib.sha256('\n'.join(before for _, _, before, _ in entries).encode('utf-8')).hexdigest()
        self.assertEqual(kept, OLD_NOTES_SHA256)
        table = re.findall(r'^\| ([^|]+) \| "([^"]+)" \| "([^"]+)" \|$', record, flags=re.M)
        self.assertEqual([until for _, until, _ in table], ['Original footage and registration',
            'Two source GIF frames were decoded to PNG without cropping or retouching.', 'Each source entry records its inspection scope.'])
        rows = {where: now for where, _, now in table}
        self.assertEqual(sorted(rows), ['Foot of the page', 'Name of a source collection', 'Satellite comparison, limits'])
        self.assertEqual(sum(source['group'] == rows['Name of a source collection'] for source in seed['sources']), 3)
        self.assertIn(rows['Satellite comparison, limits'], self.bundle['documentary']['comparison']['limits'])
        self.assertEqual(self.page.count(rows['Foot of the page']), 1)
        intro = re.findall(r'<p class="section-intro">.*?</p>', self.page, flags=re.S)
        self.assertEqual(sum(part.count(f'href="{SOURCES_URL}"') for part in intro), 1)


if __name__ == '__main__':
    unittest.main()
