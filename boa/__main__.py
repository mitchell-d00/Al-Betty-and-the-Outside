"""Explicit local batch adapter: trusted host configuration, structured actions.

No background service, model call, automatic Git write, or code execution.
"""
import argparse
import base64
import json
from pathlib import Path

from mplpb_swarm.profiles import get
from .archives import SQLiteArchive
from .gates import Controller, Policy
from .journal import Journal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--actions', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--include-read-bodies', action='store_true', help='Include authorized read bytes as base64 in this output')
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output already exists; preserve it and choose a new path')
    config = json.loads(args.config.read_text())
    actions = json.loads(args.actions.read_text())
    if config.get('schema') != 'boa-host-v1' or not isinstance(actions, list) or len(actions) > 256:
        parser.error('Expected boa-host-v1 config and at most 256 actions')
    base = args.config.resolve().parent
    def local(name):
        return (base / name).resolve()
    archives = {name: SQLiteArchive(local(path)) for name, path in config['archives'].items()}
    controller = Controller(archives, Journal(local(config['journal'])), Policy(config['rules']),
                            config['actor'], config['observer'], config['run_id'], get(config['profile']))
    outputs = []
    # Create the destination exclusively before dispatch. A partial file after
    # interruption is a retained stop; journal reservations control any retry.
    with args.output.open('x') as output:
        for original in actions:
            action = dict(original)
            if 'data_utf8' in action:
                action['data'] = action.pop('data_utf8').encode('utf-8')
            body, receipt = controller.run(action)
            row = dict(receipt)
            if body is not None and args.include_read_bodies:
                row['body_base64'] = base64.b64encode(body).decode()
            outputs.append(row)
            # Stream each result so a later invalid action cannot erase earlier
            # observations; this is JSONL rather than an all-or-nothing array.
            output.write(json.dumps(row, sort_keys=True) + '\n')
            output.flush()
    print(json.dumps({'actions': len(outputs), 'statuses': [r['status'] for r in outputs],
                      'contract_sha256': controller.contract_sha256, 'output': str(args.output)}))
    return 0 if all(r['status'] in ('read', 'written') for r in outputs) else 2


if __name__ == '__main__':
    raise SystemExit(main())
