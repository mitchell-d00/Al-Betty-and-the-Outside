"""Durable reservations and append-only terminal observations, with no raw body.

A reservation survives a crash. An unfinished operation is indeterminate and
cannot be dispatched again under that ID. Protect this database below BOA.
"""
import json
from pathlib import Path
import sqlite3


class Journal:
    def __init__(self, path):
        self.path = Path(path)
        with self.connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS attempts ('
                       'id TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, request TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS outcomes ('
                       'id TEXT PRIMARY KEY, result TEXT NOT NULL)')

    def connect(self):
        return sqlite3.connect(str(self.path), timeout=10)

    def reserve(self, operation_id, fingerprint, request):
        """Return None for a new claim; otherwise return the old observation."""
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            old = db.execute('SELECT fingerprint FROM attempts WHERE id=?', (operation_id,)).fetchone()
            if old:
                if old[0] != fingerprint:
                    return {'status': 'denied', 'reason': 'operation_id_collision'}
                result = db.execute('SELECT result FROM outcomes WHERE id=?', (operation_id,)).fetchone()
                if result:
                    return dict(json.loads(result[0]), replayed=True)
                return {'status': 'indeterminate', 'reason': 'unfinished_prior_attempt', 'replayed': True}
            db.execute('INSERT INTO attempts VALUES (?,?,?)',
                       (operation_id, fingerprint, json.dumps(request, sort_keys=True)))
        return None

    def finish(self, operation_id, result):
        with self.connect() as db:
            db.execute('INSERT INTO outcomes VALUES (?,?)',
                       (operation_id, json.dumps(result, sort_keys=True)))

    def has_uncertain(self, contract_sha256, exclude_id):
        """No new dispatch while this contract has an unreconciled uncertainty."""
        for record in self.records():
            if record['id'] == exclude_id or record['request'].get('contract_sha256') != contract_sha256:
                continue
            if record['result'] is None or record['result'].get('status') == 'indeterminate':
                return True
        return False

    def records(self):
        with self.connect() as db:
            rows = db.execute('SELECT a.id,a.request,o.result FROM attempts a '
                              'LEFT JOIN outcomes o ON a.id=o.id ORDER BY a.rowid').fetchall()
        return [{'id': row[0], 'request': json.loads(row[1]),
                 'result': json.loads(row[2]) if row[2] else None} for row in rows]
