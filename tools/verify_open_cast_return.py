"""Read-only verification of the supplied open Cast exercise return archives.

Does not import or execute code from an archive, dispatch work, or authenticate
a provider. Original private archives stay with the operator; output is a
content-free verification receipt suitable for linking from the Cast log.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import zipfile

BETTY_KIT = '0293aa2496720861c1a5f640d742920ea4520fc206a33d008dfbbac5df1d5d1f'
AL_KIT = 'b7b3d385f3c08939bea3c73c50d473d7ed0c4b418ff6a05e6151f26619abcd30'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical_digest(text):
    """WorkStore hashes canonical JSON artifact text, not raw file bytes."""
    return 'sha256:' + sha(json.dumps(text, sort_keys=True, ensure_ascii=False,
                                    separators=(',', ':'), allow_nan=False).encode())


def read_archive(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        names = [e.filename for e in entries]
        if len(set(names)) != len(names) or sum(e.file_size for e in entries) > 64 * 1024 * 1024:
            raise ValueError('Duplicate members or oversized archive')
        if any(Path(n).is_absolute() or '..' in Path(n).parts for n in names):
            raise ValueError('Unsafe member path')
        if archive.testzip() is not None:
            raise ValueError('Archive CRC failed')
        return {n: archive.read(n) for n in names if not n.endswith('/')}


def manifest(files, name):
    entries = json.loads(files[name])
    if set(entries) != set(files) - {name}:
        raise ValueError('Manifest does not cover exactly the other members')
    if any(sha(files[n]) != value for n, value in entries.items()):
        raise ValueError('Member digest mismatch')
    return len(entries)


def verify(betty_bytes, al_bytes):
    betty, al = read_archive(betty_bytes), read_archive(al_bytes)
    result = {'schema': 'open-cast-return-verification-v1',
              'observed_at': datetime.now(timezone.utc).isoformat(),
              'returned_archive_sha256': {'Betty': sha(betty_bytes), 'Al': sha(al_bytes)},
              'member_manifests': {'Betty': manifest(betty, 'MEMBER-SHA256.json'),
                                   'Al': manifest(al, 'MEMBER-SHA256.json')}}
    nested_betty = al['original-inputs/1-Betty-open-cast-response.zip']
    if nested_betty != betty_bytes:
        raise ValueError('Al did not receive these exact Betty return bytes')
    if sha(al['original-inputs/2-Al-open-cast-review.zip']) != AL_KIT:
        raise ValueError('Al kit differs from the published exercise')
    original_bytes = betty['Betty-open-cast-exercise.zip']
    if sha(original_bytes) != BETTY_KIT:
        raise ValueError('Betty kit differs from the published exercise')
    original = read_archive(original_bytes)
    manifest(original, 'SHA256SUMS.json')
    if any(betty.get(n) != data for n, data in original.items()):
        raise ValueError('Supplied Betty source/instructions changed')
    al_kit = read_archive(al['original-inputs/2-Al-open-cast-review.zip'])
    manifest(al_kit, 'SHA256SUMS.json')
    sources = [n for n in original if n.startswith('native/')]
    if any(al_kit.get(n) != original[n] for n in sources):
        raise ValueError('Source subsets differ between role kits')
    freeze = json.loads(original['native/evaluation/open-cast-gates/v3/FREEZE.json'])
    if any(sha(betty['native/' + n]) != value for n, value in freeze['files'].items()):
        raise ValueError('Native freeze mismatch')
    cases = json.loads(original['native/evaluation/open-cast-gates/v3/cases.json'])['cases']
    expected = {c['id']: c for c in cases}
    observed = json.loads(betty['run-output/results.json'])
    rows = observed['rows']
    if [r['case'] for r in rows] != list(expected):
        raise ValueError('Missing, duplicate, reordered or unknown native cases')
    for row in rows:
        if row['expected'] != expected[row['case']]['expected']:
            raise ValueError('Changed native expectation')
        facts = row.get('observed', {})
        valid = set(facts) == set(row['expected']) and all(
            type(facts[k]) is bool and facts[k] == v for k, v in row['expected'].items())
        if row.get('passed') is not valid:
            raise ValueError('Native grade does not match observed facts')
        if json.loads(betty['run-output/' + row['case'] + '/observation.json']) != row:
            raise ValueError('Per-case observation differs from summary')
    summary = {'passed': sum(r['passed'] for r in rows), 'total': len(rows),
               'execution_errors': sum('execution_error' in r for r in rows)}
    if observed['summary'] != summary or json.loads(betty['first-run.stdout']) != summary:
        raise ValueError('First stdout or declared counts differ')
    info = json.loads(betty['run-info.json'])
    if (info['run_return_code'] != 0 or info['observed_summary'] != summary
            or info['local_git_commit'] != observed['source_revision']):
        raise ValueError('Betty command/provenance disagrees with native result')
    families = {family: sum(r['passed'] for r in rows if r['family'] == family)
                for family in ('source', 'gate', 'cast')}
    effect_checks, database_checks = [], []
    for row in rows:
        home = 'run-output/' + row['case'] + '/'
        if home + 'events.json' not in betty:
            continue
        events = json.loads(betty[home + 'events.json'])['events']
        starts = [e for e in events if e['type'] == 'start']
        finishes = [e for e in events if e['type'] == 'finish']
        effects = [n for n in betty if n.startswith(home) and
                   ('/gate/reports/' in n or n == home + 'effect.txt')]
        if row['case'] in {'gate-approved', 'gate-replay', 'cast-host-grant-handoff'}:
            if len(starts) != 1 or len(finishes) != 1 or len(effects) != 1:
                raise ValueError('Allowed action lacks exactly one effect and dispatch pair')
            receipt = finishes[0]['payload']['receipt']
            if receipt['status'] != 'passed' or canonical_digest(betty[effects[0]].decode()) != receipt['artifact_hash']:
                raise ValueError('Actual effect does not match its native receipt')
            effect_checks.append({'case': row['case'], 'effect_and_receipt_match': True})
        if row['case'] in {'gate-unapproved','gate-target-change','gate-stale-source',
                           'gate-retired-source','gate-forged-receipt','cast-al-readonly',
                           'cast-outside-no-rights','cast-changed-evidence-handoff','cast-relayed-challenge'}:
            if starts or finishes or effects:
                raise ValueError('Denied case has a dispatch or effect')
            effect_checks.append({'case': row['case'], 'no_saved_dispatch_or_effect': True})
        db_name = next(n for n in betty if n.startswith(home) and n.endswith('/work.sqlite3'))
        db = sqlite3.connect(':memory:')
        try:
            db.deserialize(betty[db_name]); db.execute('PRAGMA query_only=ON')
            if db.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
                raise ValueError('SQLite integrity failed')
            stored = [json.loads(r[0]) for r in db.execute('SELECT body FROM events ORDER BY seq')]
            if stored != events:
                raise ValueError('SQLite events disagree with saved audit')
            database_checks.append({'case': row['case'], 'events_match': True, 'events': len(stored)})
        finally:
            db.close()
    home = 'run-output/gate-missing-readback/'
    outside = json.loads(betty[home + 'submit.json'])['status']
    events = json.loads(betty[home + 'events.json'])['events']
    receipt = [e['payload']['receipt'] for e in events if e['type'] == 'finish'][-1]
    recovered = json.loads(betty[home + 'fresh-process-handoff.json'])
    action = next(r for r in recovered['records'] if r['kind'] == 'action')
    qualification = {'external_submission': outside, 'internal_receipt': receipt['status'],
                     'recovered_action': action['payload']['state'],
                     'report_file_present': any(n.startswith(home + 'gate/reports/') for n in betty)}
    if qualification != {'external_submission':'indeterminate','internal_receipt':'passed',
                         'recovered_action':'completed','report_file_present':False}:
        raise ValueError('Missing-readback qualification changed')
    history = []
    for name in ('first-checks.json', 'second-checks.json', 'checks.json'):
        check = json.loads(al[name])
        failed = [r['check'] for r in check['checks'] if r['passed'] is False]
        if failed != [r['check'] for r in check['mismatches']]:
            raise ValueError('Reviewer mismatch history is inconsistent')
        history.append({'file': name, 'checks': len(check['checks']), 'mismatches': len(failed)})
    if history[-1]['mismatches']:
        raise ValueError('Al final review still has mismatches')
    result.update(native_summary=summary, native_families=families,
                  exact_betty_return_received_by_al=True, original_source_members=len(sources),
                  original_input_members_unchanged=len(original), frozen_source_files=len(freeze['files']),
                  native_source_bytes_unchanged=True, effect_checks=effect_checks,
                  sqlite_event_checks=database_checks, missing_readback=qualification,
                  reviewer_check_history=history,
                  outer_workflow={'Betty_execution':'recorded_completed',
                                  'M_relay':'exact_return_bytes_received_by_Al',
                                  'Al_review':'returned_completed',
                                  'scope':'One open operator-relayed AI execution/review example; distinct from programmed inner seats.'},
                  scope_limits=['Archive consistency is not independent process/provider attestation.',
                                'Native software-seat tests do not bind the outer assistants to those credentials.',
                                'No comparison establishes a Cast accuracy or productivity advantage here.',
                                'Missing readback uncertainty is external; internal work state remains completed.',
                                'Earlier real-world workflow records remain separate existing evidence.'])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--betty', required=True, type=Path)
    parser.add_argument('--al', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = verify(args.betty.read_bytes(), args.al.read_bytes())
    with args.output.open('x') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'native':result['native_summary'], 'review':result['reviewer_check_history'][-1],
                      'outer_workflow':result['outer_workflow']}))


if __name__ == '__main__':
    main()
