"""Two archive adapters. Neither imports GitHub, an LLM SDK, or a network client.

The controller owns access to these adapters. Their methods are deliberately
not authentication boundaries when called directly by an unrestricted host.
"""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sqlite3
import threading
from typing import Protocol


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class Header:
    revision: int
    digest: str
    size: int
    origin: str
    depth: int
    status: str
    classification: str


class Conflict(RuntimeError):
    """The expected object version is no longer current."""


class Archive(Protocol):
    def head(self, key: str) -> Header | None: ...
    def read(self, key: str, revision: int) -> bytes: ...
    def compare_and_swap(self, key: str, expected: int | None,
                         data: bytes, metadata: dict) -> Header: ...


def header(revision, data, metadata):
    # Missing metadata never acquires upstream Page's permissive defaults.
    return Header(revision, sha256(data), len(data), metadata.get('origin'),
                  metadata.get('depth'), metadata.get('status'), metadata.get('classification'))


class MemoryArchive:
    def __init__(self):
        self._records = {}
        self._lock = threading.RLock()

    def head(self, key):
        with self._lock:
            records = self._records.get(key, [])
            return records[-1][0] if records else None

    def read(self, key, revision):
        with self._lock:
            if self.head(key) is None or self.head(key).revision != revision:
                raise Conflict('read version changed')
            return self._records[key][-1][1]

    def compare_and_swap(self, key, expected, data, metadata):
        with self._lock:
            current = self.head(key)
            if (current.revision if current else None) != expected:
                raise Conflict('write version changed')
            result = header((expected or 0) + 1, data, metadata)
            self._records.setdefault(key, []).append((result, bytes(data)))
            return result


class SQLiteArchive:
    """Durable, versioned opaque keys; atomic CAS uses SQLite's write transaction.

    Prior versions remain in objects. The public adapter deliberately exposes
    only current reads; historical/private retrieval needs a separate grant/API.
    """
    def __init__(self, path):
        self.path = Path(path)
        with self.connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS objects ('
                       'key TEXT NOT NULL, revision INTEGER NOT NULL, data BLOB NOT NULL, '
                       'metadata TEXT NOT NULL, PRIMARY KEY (key, revision))')

    def connect(self):
        return sqlite3.connect(str(self.path), timeout=10)

    def head(self, key):
        with self.connect() as db:
            row = db.execute('SELECT revision,length(data),metadata FROM objects '
                             'WHERE key=? ORDER BY revision DESC LIMIT 1', (key,)).fetchone()
        if row is None:
            return None
        version, size, raw = row
        metadata = json.loads(raw)
        return Header(version, metadata['digest'], size, metadata.get('origin'),
                      metadata.get('depth'), metadata.get('status'), metadata.get('classification'))

    def read(self, key, revision):
        with self.connect() as db:
            row = db.execute('SELECT revision,data FROM objects WHERE key=? '
                             'ORDER BY revision DESC LIMIT 1', (key,)).fetchone()
        if row is None or row[0] != revision:
            raise Conflict('read version changed')
        return bytes(row[1])

    def compare_and_swap(self, key, expected, data, metadata):
        with self.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT MAX(revision) FROM objects WHERE key=?', (key,)).fetchone()
            if row[0] != expected:
                raise Conflict('write version changed')
            result = header((expected or 0) + 1, data, metadata)
            meta = dict(metadata, digest=result.digest)
            db.execute('INSERT INTO objects VALUES (?,?,?,?)',
                       (key, result.revision, data, json.dumps(meta, sort_keys=True)))
        return result
