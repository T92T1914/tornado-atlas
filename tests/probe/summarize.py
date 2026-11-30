"""Summarize a ResizeObserver probe trace. A probe kept on its own branch, never merged."""
import collections
import json
import sys

rows = [json.loads(line) for line in open(sys.argv[1], encoding='utf-8') if line.strip()]
print('PROBE rows', len(rows))
counts = collections.Counter((row['kind'], row.get('page') or row.get('url', '')) for row in rows)
for key, value in sorted(counts.items()):
    print('PROBE count', key, value)
for index, row in enumerate(rows):
    if row['kind'] in ('construct', 'observe'):
        print('PROBE', row['run'], row['kind'], row['page'], row.get('target', ''), row.get('depth', ''), row.get('site', ''))
    elif row['kind'] in ('loop_error', 'pageerror'):
        print('PROBE', row['run'], row['kind'], json.dumps(row)[:600])
        for earlier in rows[max(0, index - 6):index]:
            print('PROBE   before it:', json.dumps(earlier)[:700])
    elif row['kind'] == 'callback' and row['changed']:
        print('PROBE', row['run'], 'changed', json.dumps(row)[:900])
heights = collections.Counter((row['page'], tuple(row['entries'][0][2:])) for row in rows if row['kind'] == 'callback')
for key, value in sorted(heights.items(), key=lambda item: -item[1])[:30]:
    print('PROBE size', key, value)
