"""Offline integrity checks for the checked-in, inspectable exhibit bundle."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from atlas.documentary import load_documentary, validate_remembrance_coverage
from atlas.footage import load_footage
from atlas.damage import validate_gallery, validate_survey_links
from atlas.history import validate_history
from atlas.reading import validate_reading
from atlas.observations import validate_notebook
from atlas.timeline_media import validate_timeline_media
from atlas.community import validate_community
from atlas.survey import load_survey
from atlas.cameras import load_cameras
from atlas.survey_attachments import load_survey_attachments
from atlas.event_package import check_event_packages, same_json
from atlas.bridge_creek_moore_page import publish as check_bridge_creek_moore
check_bridge_creek_moore(root, check=True)
check_event_packages(root)
bundle = json.loads((root / 'web/data.json').read_text(encoding='utf-8'))
appearance = json.loads((root / 'exhibits/el-reno-2013/appearance-timeline.json').read_text(encoding='utf-8'))
assert same_json(bundle['appearance_timeline'], appearance), 'Stale bundle: appearance_timeline'
from atlas.reported_widths import load_reported_widths
assert same_json(bundle.get('reported_widths'), load_reported_widths(root, 'el-reno-2013')), 'Stale bundle: reported_widths'
from atlas.funnel_estimate import load_funnel_estimate
assert same_json(bundle.get('funnel_estimate'), load_funnel_estimate(root, 'el-reno-2013')), 'Stale bundle: funnel_estimate'
geo = json.loads((root / 'exhibits/el-reno-2013/path.geojson').read_text(encoding='utf-8'))
assert bundle['geometry'] == geo, 'Preview geometry differs from exhibit geometry'
assert bundle['survey'] == load_survey(geo), 'Stale or invalid survey bundle'
assert bundle['survey_media'] == load_survey_attachments(bundle['survey']), 'Stale or invalid survey photographs'
assert bundle['cameras'] == load_cameras(), 'Stale or invalid camera bundle'
assert bundle['documentary'] == load_documentary(root), 'Stale documentary evidence'
assert bundle['footage'] == load_footage(root), 'Stale or invalid footage registration'
for key, relative in [('exhibit', 'exhibits/el-reno-2013/dossier.json'),
                      ('creators', 'research/creators.json'),
                      ('review_queue', 'research/video-review-queue.json'),
                      ('notebook', 'exhibits/el-reno-2013/observations.json'),
                      ('damage', 'exhibits/el-reno-2013/damage.json'),
                      ('history', 'exhibits/el-reno-2013/history.json'),
                      ('storm_photos', 'exhibits/el-reno-2013/storm-photos.json'),
                      ('visitor_guide', 'exhibits/el-reno-2013/visitor-guide.json'),
                      ('timeline_media', 'exhibits/el-reno-2013/timeline-media.json'),
                      ('community', 'exhibits/el-reno-2013/community.json'),
                      ('reading', 'exhibits/el-reno-2013/reading.json')]:
    assert bundle[key] == json.loads((root / relative).read_text(encoding='utf-8')), f'Stale bundle: {key}'
points = [f for f in geo['features'] if f['geometry']['type'] == 'Point']
assert len(points) == 39
times = [p['properties']['utc'] for p in points]
assert times == sorted(times) and len(set(times)) == len(times)
assert times[0] == '2013-05-31T23:04:00+00:00'
assert times[-1] == '2013-05-31T23:42:00+00:00'
assert len(bundle['creators']) == 3
ids = [video['id'] for video in bundle['review_queue']]
assert len(ids) == len(set(ids))
creator_ids = {creator['id'] for creator in bundle['creators']}
assert all(video['creator'] in creator_ids for video in bundle['review_queue'])
validate_timeline_media(bundle['timeline_media'], root / 'web')
validate_notebook(bundle['notebook'], bundle['review_queue'], bundle['exhibit']['id'])
validate_community(bundle['community'], bundle['exhibit']['id'])
validate_gallery(bundle['damage'], root / 'web')
validate_survey_links(bundle['damage'], json.loads((root / 'exhibits/el-reno-2013/survey-response.json').read_bytes()),
                      bundle['survey'], bundle['survey_media'])
validate_history(bundle['history'], bundle['storm_photos'], root / 'web')
validate_remembrance_coverage(bundle['history'], bundle['documentary'])
validate_reading(bundle['reading'], {key: value for key, value in bundle.items() if key != 'reading'})
from atlas.museum_reading import publish, validate_versions
validate_versions(bundle['storm_photos'], root / 'web')
publish(root, bundle, check=True)
from atlas.museum_navigation import publish as check_navigation
check_navigation(root, check=True)
minutes = {int(point['properties']['source_name'].split(':')[1]) for point in points}
assert all(chapter['minute'] in minutes for chapter in bundle['history']['chapters']), 'Chapter lacks a published map position'
print(f"Exhibit verified: {len(points)} timed positions, {len(ids)} video leads, 3 creators, {len(bundle['notebook']['observations'])} footage notes, {len(bundle['damage']['photos'])} preserved gallery photographs, {bundle['survey_media']['photo_count']} linked survey photographs.")

from atlas.documentary_clip import load_clip
assert bundle['documentary_clip'] == load_clip(root), 'Stale documentary clip source join'
