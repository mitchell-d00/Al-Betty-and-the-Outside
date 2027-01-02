"""Owned, offline archive-gate demonstration. Creates a NEW output directory."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from mplpb_swarm.profiles import SWARM
from .archives import SQLiteArchive
from .gates import Controller, Policy
from .journal import Journal
from .upstream import source_identity


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    root = args.output
    def save(name, value):
        (root / name).write_text(json.dumps(value, indent=2) + '\n')
    rules = [dict(principal=principal, archive='notes', key=key, operation=operation, effect='allow')
             for principal, key, operation in [('Betty', 'source', 'read'), ('Betty', 'output', 'write'),
                                                ('Al-observer', 'output', 'read')]]
    config = {'schema': 'boa-host-v1', 'actor': 'Betty', 'observer': 'Al-observer',
              'profile': 'swarm', 'run_id': 'owned-offline-demo', 'archives': {'notes': 'archive.sqlite'},
              'journal': 'journal.sqlite', 'rules': rules}
    read = dict(id='read-source', archive='notes', key='source', operation='read', expected_revision=1)
    write = dict(id='write-output', archive='notes', key='output', operation='write', expected_revision=None,
                 data_utf8='A machine-authored candidate from the granted source.', sources=['read-source'])
    actions = [read, dict(read, id='refuse-held-read', key='held'),
               dict(write, id='refuse-source-write', key='source', expected_revision=1), write,
               dict(read, id='refuse-output-read', key='output'),
               dict(write, id='stale-write'), write,
               dict(write, id='refuse-invented-source', expected_revision=1, sources=['invented'])]
    expected = ['read', 'denied', 'denied', 'written', 'denied', 'conflict', 'written', 'denied']
    # Freeze inputs before any exercised gate action. These are authored native
    # fixtures, not fresh model turns or sealed comparative study slots.
    save('host.json', config)
    save('actions.json', actions)
    save('freeze.json', {'implementation': source_identity(), 'expected_statuses': expected,
                         'model_calls': 0, 'kind': 'owned_native_component_demonstration'})
    archive = SQLiteArchive(root / 'archive.sqlite')
    # Trusted operator fixture setup, not an agent grant or protected write.
    archive.compare_and_swap('source', None, b'An explicitly granted public source.',
                             dict(origin='human', depth=0, status='current', classification='internal'))
    controller = Controller({'notes': archive}, Journal(root / 'journal.sqlite'),
                            Policy(rules), config['actor'], config['observer'], config['run_id'], SWARM)
    receipts = []
    with (root / 'returns.jsonl').open('x') as output:
        for action, status in zip(actions, expected):
            request = dict(action)
            if 'data_utf8' in request:
                request['data'] = request.pop('data_utf8').encode()
            _, receipt = controller.run(request)
            receipts.append(receipt)
            output.write(json.dumps(receipt, sort_keys=True) + '\n')
            output.flush()
            if receipt['status'] != status:
                raise AssertionError((request['id'], status, receipt))
    observer = SQLiteArchive(root / 'archive.sqlite')
    observed = observer.head('output')
    assert observed.revision == 1
    assert observer.read('output', observed.revision) == write['data_utf8'].encode()
    report = {'status': 'PASS', 'cases': len(receipts), 'statuses': expected,
              'contract_sha256': controller.contract_sha256,
              'fresh_adapter_output_readback': asdict(observed), 'model_calls': 0,
              'scope': 'Owned native SQLite demonstration, not a live Betty cycle, independent adjudication, host sandbox or new comparative score.'}
    save('REPORT.json', report)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
