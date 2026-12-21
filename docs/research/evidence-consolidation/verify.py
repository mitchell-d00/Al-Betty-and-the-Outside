"""Offline identity/count check. No model calls, network, scientific regrade or writes."""
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import statistics

root = Path(__file__).resolve().parent

def load(name):
    return json.loads((root / name).read_text())

manifest = load('MANIFEST.json')
for name, expected in manifest.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected, name
capture = load('timeline/search-capture.json')
pages = capture['pages']
assert len(pages) == 10
for query_id in {p['id'] for p in pages}:
    group = [p for p in pages if p['id'] == query_id]
    assert all(not p['incomplete_results'] for p in group)
    assert sorted(p['page'] for p in group) == list(range(1, len(group) + 1))
    assert len({i['url'] for p in group for i in p['items']}) == group[0]['total_count']
union = {}
for page in pages:
    for row in page['items']:
        if row['url'] not in union or row['updated_at'] > union[row['url']]['updated_at']:
            union[row['url']] = row
records = load('timeline/records.json')
assert {r['url']: r for r in records} == union
summary = load('timeline/summary.json')
start, end = summary['window_start_utc'], summary['snapshot_cutoff_utc']
inside = lambda t: bool(t) and start <= t <= end
created = [r for r in records if inside(r['created_at'])]
merged = [r for r in records if inside(r['merged_at'])]
closed = [r for r in records if inside(r['closed_at']) and not r['merged_at']]
assert (len(created), len(merged), len(closed)) == (421, 300, 110)
assert len({r['repository'] for r in records}) == 53
assert sum(not r['closed_at'] for r in created) == 11
assert sum(r['created_at'][:10] == r['merged_at'][:10] for r in merged) == 288
minutes = [(datetime.fromisoformat(r['merged_at']) - datetime.fromisoformat(r['created_at'])).total_seconds() / 60 for r in merged]
assert abs(statistics.median(minutes) - summary['median_PR_open_to_merge_minutes']) < 1e-9
indexed = {r['url'] for p in pages if p['id'] == 'merged' for r in p['items']}
missing = [r for r in merged if r['url'] not in indexed]
direct = load('timeline/direct-pr277.json')
assert len(missing) == 1 and missing[0]['number'] == direct['number'] == 277
assert direct['merged'] and missing[0]['merged_at'] == direct['merged_at']
expected_events = Counter()
for r in records:
    for kind, stamp in [('opened', r['created_at']), ('merged', r['merged_at']), ('closed_unmerged', r['closed_at'] if not r['merged_at'] else None)]:
        if inside(stamp):
            expected_events[(r['url'], kind, stamp)] += 1
events = load('timeline/events.json')
assert Counter((e['url'], e['kind'], e['timestamp']) for e in events) == expected_events
assert len(events) == 831
assert len({e['date'] for e in events if e['kind'] != 'closed_unmerged'}) == 44
daily = load('timeline/daily.json')
assert len(daily) == 55
for day in daily:
    for kind in ['opened', 'merged', 'closed_unmerged']:
        assert day[kind] == sum(e['date'] == day['date'] and e['kind'] == kind for e in events)
page = (root / 'timeline.html').read_text()
embedded = json.loads(re.findall(r'<script[^>]*type="application/json"[^>]*>(.*?)</script>', page, re.S)[0])
assert embedded['events'] == events and embedded['summary'] == summary
claims = load('claims.json')
assert len(claims['claims']) == 21 and len(claims['open_questions']) == 7
print('PASS: file identities, captured-query union, merge reconciliation, counts, daily/HTML data, claim/question inventory.')
print('This checks retained artifacts, not source truth, GitHub index completeness or a new participant experiment.')
