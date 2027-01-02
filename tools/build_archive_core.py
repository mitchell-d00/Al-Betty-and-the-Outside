"""Build a portable, standard-library BOA core kit; omit held study material."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def build(output):
    paths = []
    for folder in ['boa', 'mplpb_swarm', 'tests']:
        paths.extend(p for p in (ROOT / folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    names = ['LICENSE', 'LICENSE_SCOPE.md', 'docs/ARCHIVE-ORCHESTRATION.md',
             'docs/CLOUD-BETTY.md', 'templates/ARCHIVE-ASSIGNMENT.json',
             'papers/TeamBuilding-Governance-Prompt.pdf']
    paths.extend(ROOT / name for name in names)
    entries = {p.relative_to(ROOT).as_posix(): p.read_bytes() for p in sorted(paths)}
    entries['README.md'] = b'''# BOA portable archive core 0.1

Python 3.10+ and its standard library are sufficient. Unpack, then run:

    python -B -m boa.demo --output /path/to/NEW-output-directory
    python -B -m unittest discover -s tests -p 'test_*.py' -v

The kit contains actual pinned MPLPB-Swarm gates, the BOA permission/controller
layer, Memory/SQLite adapters, native tests, current guides and governance PDF.
No install, Git, model provider or network is required for code/tests/demo.
It does not launch a cloud worker or grant archive access. Protect host config,
identity binding, adapters, journal, verifier/reference and credentials below
the agent. Read the contract for tested semantics and limits.

Historical relative links in the guides refer to the full source repository;
older papers, held/participant kits and history are not duplicated in this kit.
Full source/history: https://github.com/mitchell-d00/Al-Betty-and-the-Outside
'''
    manifest = {'schema': 'boa-core-kit-v1', 'version': '0.1',
                'scope': 'Native portable core and current guides; no study inputs or credentials',
                'files': {name: hashlib.sha256(data).hexdigest() for name, data in sorted(entries.items())}}
    entries['MANIFEST.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name, (2027, 1, 2, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compresslevel=9)
    return {'archive': output.name, 'sha256': hashlib.sha256(output.read_bytes()).hexdigest(),
            'bytes': output.stat().st_size, 'members': len(entries), 'manifest': manifest}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = build(args.output)
    print(json.dumps({k: v for k, v in result.items() if k != 'manifest'}, indent=2))
