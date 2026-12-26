"""Keep principal museum routes consistent with the existing event registry."""
import json
import re
from pathlib import Path
from .museum_reading import element, link, text

ROUTES = ('atlas', 'index', 'joplin', 'blackwell', 'tuscaloosa', 'moore', 'udall', 'greensburg', 'bridge-creek-moore', 'dossier', 'coverage',
          'reconstruction', 'survey', 'radar-source', 'study', 'wind', 'japan', 'china', 'curator')
PUBLIC_MUSEUM = 'https://t92t1914.github.io/tornado-atlas/'
PROJECT_LINKS = (('Source on GitHub', 'https://github.com/T92T1914/tornado-atlas'),
                 ('More projects', 'https://github.com/T92T1914'))


def laboratory_events(root):
    """The events the laboratory holds an account for, read from the list its pages use."""
    source = (root / 'web/experiment-state.mjs').read_text(encoding='utf-8')
    listed = re.search(r'export const LAB_EVENTS=Object\.freeze\(\[(.*?)\n\]\);', source, flags=re.S)
    if listed is None:
        raise ValueError('The laboratory event list was not found')
    return set(re.findall(r"Object\.freeze\(\{id:'([a-z0-9-]+)'", listed.group(1)))


def navigation(root, route):
    events = json.loads((root / 'exhibits/events.json').read_text(encoding='utf-8'))['events']
    known = laboratory_events(root)
    def entry(label, destination):
        if route == 'curator':
            return link(label, PUBLIC_MUSEUM + destination, target='_blank', rel='noopener noreferrer')
        return link(label, destination, **({'aria_current':'page'} if destination == route+'.html' else {}))
    exhibits = ''.join(entry(event['title'], event['documentary']) for event in events)
    current = next((event for event in events if event['documentary'] == route+'.html'), None)
    def laboratory(destination):
        # A laboratory page refuses an event it holds no account for, so only a listed event is passed on.
        return destination + ('?event='+current['id'] if current and current['id'] in known else '')
    explore = ''.join(entry(label, destination) for label, destination in [
        ('Map and catalogue', 'atlas.html#catalogue'), ('Storm replay and chronology', 'reconstruction.html'),
        ('Form study', laboratory('study.html')), ('Wind laboratory', laboratory('wind.html'))])
    evidence = ''.join(entry(label, destination) for label, destination in [
        ('Event dossiers', 'dossier.html'), ('Reconstruction coverage', 'coverage.html'),
        ('Damage survey', 'survey.html'), ('Radar source reader', 'radar-source.html'),
        ('Japan source records', 'japan.html'), ('China source records', 'china.html')])
    def menu(label, content):
        return element('details', element('summary', text(label)+' '+element('span', '▾', aria_hidden='true')) + element('div', content, class_='museum-menu'), name='museum-navigation')
    museum = element('nav', entry('Collection', 'atlas.html') + menu('Exhibits', exhibits)
                     + menu('Explore', explore) + menu('Sources', evidence),
                     class_='museum-nav', aria_label='Museum navigation')
    # The same two outside links head every project site. They come before the menus,
    # so an open menu panel drops below every other header control.
    outside = {'target': '_blank', 'rel': 'noopener noreferrer'} if route == 'curator' else {}
    project = element('nav', ''.join(link(label, url, **outside) for label, url in PROJECT_LINKS),
                      class_='project-links', aria_label='Project links')
    return project + museum


def publish(root, check=False):
    for route in ROUTES:
        path = root / 'web' / (route+'.html')
        current = path.read_text(encoding='utf-8')
        start, end = '<!-- museum-navigation -->', '<!-- /museum-navigation -->'
        expected = start + navigation(root, route) + end
        generated, count = re.subn(re.escape(start)+r'.*?'+re.escape(end), lambda match:expected, current, flags=re.S)
        if count != 1:
            raise ValueError(f'Expected one museum navigation in {route}')
        if check:
            if generated != current:
                raise ValueError(f'Stale museum navigation: {route}')
        else:
            path.write_text(generated, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    publish(Path(__file__).resolve().parents[1], args.check)
    print('Museum navigation agrees with the event registry.')
