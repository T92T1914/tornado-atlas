"""Check the published static atlas without needing the research database."""
import hashlib
import gzip
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from atlas.ncei import length_endpoint_notes
from atlas.publication import check_site_budget, location_review, load_catalogue_aliases

annotations = load_catalogue_aliases(root)
reviews = json.loads((root/'research/location-reviews.json').read_text(encoding='utf-8'))
folder = root / 'web/catalogue'
index = json.loads((folder/'index.json').read_text(encoding='utf-8'))
assert gzip.decompress((folder/'index.json.gz').read_bytes()) == (folder/'index.json').read_bytes()
records = index['records']
assert len(records) == index['coverage']['current_source_records']
assert len({row['id'] for row in records}) == len(records)
assert set(reviews).issubset({row['id'] for row in records}), 'Review references an unavailable source record'
cache = {}
counts = {}
LENGTH_NOTES = ('endpoints_farther_apart_than_reported_length',
                'reported_length_zero_with_endpoints_over_a_mile_apart')
length_counts = dict.fromkeys(LENGTH_NOTES, 0)
for row in records:
    target = (folder / row['detail_file']).resolve()
    assert target.is_relative_to(folder.resolve()), 'Detail file escaped publication directory'
    if target not in cache:
        cache[target] = json.loads(target.read_text(encoding='utf-8'))
        content = json.dumps(cache[target],ensure_ascii=False,separators=(',', ':'),allow_nan=False).encode()
        assert hashlib.sha256(content).hexdigest()[:20] in target.name, 'Detail content differs from its filename'
    detail = cache[target][row['id']]
    annotation = annotations.get(row['id'])
    assert row['aliases'] == (annotation or {}).get('names', []), 'Published catalogue names differ from reviewed annotations'
    assert row['exhibit'] == (annotation or {}).get('exhibit'), 'Published article route differs from reviewed association'
    assert detail.get('curation') == annotation, 'Published detail curation differs from reviewed annotation'
    assert detail.get('location_review') == location_review(detail, reviews), 'Published location review is stale or missing'
    assert row['rating'] == detail['rating']['reported']
    assert row['source_snapshot'] == detail['provenance']['snapshot_id']
    assert row['source_snapshot'] in index['sources']
    assert (row.get('location_quality') == 'disputed') == bool(detail.get('location_review'))
    if detail.get('location_review'):
        review = detail['location_review']
        assert review['snapshot_id'] == row['source_snapshot']
        assert review['reported_start'] == detail['spatial']['begin_point']
        assert review['reported_end'] == detail['spatial']['end_point']
        assert review['source_sha256'] == detail['provenance']['sha256']
    # The length notes say only that two source values disagree, so they must follow those values.
    flagged = [note for note in detail['quality_notes'] if note in LENGTH_NOTES]
    assert flagged == length_endpoint_notes(detail['dimensions']['reported_length_miles'],
                                            detail['spatial']['begin_point'], detail['spatial']['end_point'])
    for note in flagged:
        length_counts[note] += 1
    point = row['point']
    assert point is None or (len(point)==2 and -180<=point[0]<=180 and -90<=point[1]<=90)
    counts[str(row['year'])] = counts.get(str(row['year']),0)+1
assert counts == index['coverage']['by_year']
assert sum(len(value) for value in cache.values()) == len(records), 'Unindexed details in current shards'
size = check_site_budget(root / 'web')
print(f'Static catalogue verified: {len(records)} records, {len(cache)} immutable detail files.')
print(f'Published tree: {size} bytes, inside the publication budget.')
for note, count in length_counts.items():
    print(f'Records noted {note.replace("_", " ")}: {count}.')
