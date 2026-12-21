"""Check the public Cast test index and the scope of its retained receipts.

This validates recorded relationships, not private executions or AI identity.
Use verify_open_cast_return.py with operator-held ZIPs for the current protocol.
"""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(path.read_text())


def safe(base, name):
    path = Path(name)
    if path.is_absolute() or '..' in path.parts:
        raise ValueError('Unsafe receipt path')
    return base / path


def validate_record(record, verification):
    if record.get('schema') != 'cast-cycle-record-v1':
        raise ValueError('Unknown cycle record')
    for name in ('cast_baseline', 'combined_commit', 'native_freeze'):
        if not re.fullmatch('[0-9a-f]{40}', record['source'][name]):
            raise ValueError('Source requires a full commit pin')
    if record['native_result'] != verification['native_summary']:
        raise ValueError('Native result differs from verification')
    if record['outer_workflow'] != verification['outer_workflow']:
        raise ValueError('Outer workflow differs from verification')
    outer = verification['outer_workflow']
    expected_outer = ('recorded_completed' if outer['Betty_execution'] == 'recorded_completed'
        and outer['Al_review'] == 'returned_completed' else 'blocked'
        if outer['Betty_execution'] == 'blocked' else 'partial')
    if record['status_layers']['outer_ai_relay'] != expected_outer:
        raise ValueError('Outer status must match the recorded AI relay, not software actor counts')
    if record['status_layers']['controlled_pilot'] != 'not_this_study':
        raise ValueError('Ordinary use does not fill a controlled pilot slot')
    if record['finding']['facts'] != verification['missing_readback']:
        raise ValueError('Readback qualification was changed or omitted')
    facts = verification['missing_readback']
    if (facts['external_submission'] == 'indeterminate'
            and facts['recovered_action'] == 'completed' and not facts['report_file_present']
            and record['finding']['disposition'] != 'open_persistence_gap'):
        raise ValueError('Missing readback must not be silently marked resolved')
    if record['review_corrections'] != verification['reviewer_check_history']:
        raise ValueError('Preserve first reviewer check errors')
    if record['custody']['private_chat_transcripts_published'] is not False:
        raise ValueError('This record does not authorize private transcript publication')


def check(root=ROOT):
    base = Path(root) / 'docs/testing'
    index = load(base / 'index.json')
    if index['schema'] != 'cast-test-loop-v1':
        raise ValueError('Unknown index')
    ids = [c['id'] for c in index['cycles']]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate cycle IDs; preserve old records and use a new ID')
    for row in index['cycles']:
        path = safe(base, row['record'])
        if hashlib.sha256(path.read_bytes()).hexdigest() != row['sha256']:
            raise ValueError('Cycle bytes changed; append a correction record')
        record = load(path)
        if record['id'] != row['id']:
            raise ValueError('Cycle ID differs from indexed record')
        verification_path = safe(path.parent, record['verification']['path'])
        if hashlib.sha256(verification_path.read_bytes()).hexdigest() != record['verification']['sha256']:
            raise ValueError('Verification receipt changed')
        validate_record(record, load(verification_path))
    for study in index.get('studies', []):
        if not re.fullmatch('[0-9a-f]{40}', study['protocol_freeze']):
            raise ValueError('Study protocol requires a full prospective source pin')
        entry = safe(Path(root), study['path'])
        if not entry.is_file():
            raise ValueError('Study entry is missing')
        if study['status'] == 'PREPARED_AI_NOT_RUN' and 'all four new AI conditions NOT_RUN' not in entry.read_text():
            raise ValueError('Prepared study status disagrees with its entry')
    return {'cycles': len(ids), 'studies': len(index.get('studies', [])), 'status':'index_and_scope_checked',
            'meaning':'Recorded public metadata checked; no new participant or private execution inferred.'}


if __name__ == '__main__':
    print(json.dumps(check()))
