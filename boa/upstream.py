"""Byte identity of the portable gate subset and the local controller source.

Hashes establish identity against the installed reference, not host protection,
provider identity, or truth of metadata. Protect code and reference together.
"""
import hashlib
import json
from pathlib import Path


def source_identity():
    root = Path(__file__).resolve().parents[1]
    manifest = json.loads((root / 'mplpb_swarm/UPSTREAM.json').read_text())
    for name, expected in manifest['files'].items():
        if hashlib.sha256((root / 'mplpb_swarm' / name).read_bytes()).hexdigest() != expected:
            raise RuntimeError('Vendored MPLPB source pin mismatch: ' + name)
    local = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted((root / 'boa').glob('*.py'))}
    return {'mplpb_repository': manifest['repository'], 'mplpb_commit': manifest['commit'],
            'mplpb_files': manifest['files'], 'boa_files': local}
