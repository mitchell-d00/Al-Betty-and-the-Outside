"""Read-only keyword/coverage inventory of a pinned BOA tree and public archives.

No archive member is executed or extracted. Held/participant areas are indexed
by name/hash only. This is source discovery, not verification of historical runs.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

TERMS = {
    'cloud_betty': r'cloud[ -]+bett(?:y|ies)',
    'scoped_betty_actor': r'/root/betty',
    'subagent': r'sub[ -]?agent|spawn_agent',
    'witness_collapse': r'witness\s+collapse',
}
TEXT = {'.md', '.txt', '.json', '.jsonl', '.log', '.py', '.yaml', '.yml'}
MAX_MEMBER = 32 * 1024 * 1024
MAX_TOTAL = 128 * 1024 * 1024


def protected(path):
    parts = set(Path(path).parts)
    return bool(parts & {'pilot', 'test_x', 'participant-kits', 'portable-handoff-eight'}) or 'Study_01_OPERATOR' in path


def inventory(root, revision):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root)
    pin = git('rev-parse', '--verify', revision + '^{commit}').decode().strip()
    files = git('ls-tree', '-rz', '--full-tree', pin).split(b'\0')
    result = {
        'schema': 'boa-archive-source-discovery-v1', 'revision': pin,
        'scope': 'All tracked paths at this BOA revision; readable public text/PDF/ZIP members within stated bounds. Linked evidence is separately pinned in sources.json. Not an internet-wide or private-chat census.',
        'terms': TERMS, 'limits': {'max_member_bytes': MAX_MEMBER, 'max_expanded_bytes': MAX_TOTAL, 'max_nested_depth': 6},
        'custody': 'No decryption, participant execution, key access or historical regrading. Protected areas receive metadata only.',
        'tracked_files': 0, 'text_units_searched': 0, 'expanded_bytes_read': 0,
        'containers': [], 'matches': [], 'not_searched': [],
    }
    patterns = {key: re.compile(value, re.I) for key, value in TERMS.items()}

    def scan(name, data, depth=0):
        suffix = Path(name).suffix.lower()
        row = {'path': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
        container = suffix in {'.zip', '.pdf', '.asc', '.enc', '.gpg', '.age'}
        if container:
            result['containers'].append(row)
        if protected(name) or suffix in {'.asc', '.enc', '.gpg', '.age'}:
            if container:
                row['status'] = 'metadata_only_custody'
            return
        if depth > 6 or len(data) > MAX_MEMBER:
            result['not_searched'].append({'path': name, 'reason': 'depth_or_member_size_limit'})
            return
        if suffix == '.zip':
            row['status'] = 'searched_readable_members'
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                row['members'] = len(archive.infolist())
                for member in archive.infolist():
                    if member.is_dir():
                        continue
                    child = name + '!/' + member.filename
                    if member.flag_bits & 1 or member.file_size > MAX_MEMBER or result['expanded_bytes_read'] + member.file_size > MAX_TOTAL:
                        result['not_searched'].append({'path': child, 'reason': 'encrypted_or_expansion_limit'})
                        continue
                    result['expanded_bytes_read'] += member.file_size
                    scan(child, archive.read(member), depth + 1)
            return
        if suffix == '.pdf':
            conversion = subprocess.run(['pdftotext', '-', '-'], input=data, capture_output=True)
            if conversion.returncode:
                row['status'] = 'conversion_failed'
                result['not_searched'].append({'path': name, 'reason': 'pdf_conversion_failed'})
                return
            text = conversion.stdout.decode('utf-8', errors='replace')
            row['status'] = 'searched_extracted_text'
        elif suffix in TEXT:
            text = data.decode('utf-8', errors='replace')
        else:
            return
        result['text_units_searched'] += 1
        matches = [key for key, pattern in patterns.items() if pattern.search(text)]
        if matches:
            result['matches'].append({'path': name, 'sha256': row['sha256'], 'terms': matches})

    for entry in files:
        if not entry:
            continue
        metadata, name = entry.split(b'\t', 1)
        mode, kind, oid = metadata.split()
        if kind != b'blob':
            continue
        result['tracked_files'] += 1
        scan(name.decode(), git('cat-file', 'blob', oid.decode()))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revision', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    result = inventory(root, args.revision)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: result[key] for key in ['revision', 'tracked_files', 'text_units_searched', 'expanded_bytes_read']}))
    print(json.dumps({'containers': len(result['containers']), 'matches': len(result['matches']), 'bounded_skips': len(result['not_searched'])}))
