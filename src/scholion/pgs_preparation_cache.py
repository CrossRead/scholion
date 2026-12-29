"""Bounded, profile-local checkpoints for completed scoring-position scans."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sqlite3
import zlib

from .pgs_scoring import PRIMARY_CONTIGS

_POLICY = 1
_MAX_PAYLOAD = 16 * 1024 * 1024


def key(fields):
    return hashlib.sha256(json.dumps([_POLICY, fields], sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


class MissingPositions:
    """A cache miss is always safe; a hit requires exact input and rule identity."""

    def __init__(self, path: Path, input_key: str):
        self.db: sqlite3.Connection | None = None
        self.input_key = input_key
        try:
            if path.is_symlink() or path.exists() and not path.is_file():
                return
            if not path.exists():
                fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                os.close(fd)
            self.db = sqlite3.connect(str(path), timeout=0.2)
            page_size = self.db.execute("PRAGMA page_size").fetchone()[0]
            self.db.execute(f"PRAGMA max_page_count={64 * 1024 * 1024 // page_size}")
            self.db.execute("CREATE TABLE IF NOT EXISTS positions (input TEXT, model TEXT PRIMARY KEY, payload BLOB, sha TEXT)")
            self.db.execute("DELETE FROM positions WHERE input != ?", (input_key,))
            self.db.commit()
        except (OSError, sqlite3.Error):
            self.close()

    def close(self):
        if self.db is not None:
            self.db.close()
            self.db = None

    def get(self, model_key):
        if self.db is None:
            return None
        try:
            row = self.db.execute("SELECT payload,sha FROM positions WHERE input=? AND model=?",
                                  (self.input_key, model_key)).fetchone()
            if row is None:
                return None
            inflater = zlib.decompressobj()
            payload = inflater.decompress(row[0], _MAX_PAYLOAD)
            if not inflater.eof or inflater.unconsumed_tail or hashlib.sha256(payload).hexdigest() != row[1]:
                return None
            data = json.loads(payload)
            if not isinstance(data, list):
                return None
            positions = set()
            for item in data:
                if (not isinstance(item, list) or len(item) != 2 or item[0] not in PRIMARY_CONTIGS
                        or type(item[1]) is not int or item[1] <= 0):
                    return None
                positions.add(tuple(item))
            return positions if len(positions) == len(data) else None
        except (ValueError, TypeError, sqlite3.Error, zlib.error):
            return None

    def put(self, model_key, positions):
        if self.db is None:
            return
        payload = json.dumps(sorted(positions), separators=(",", ":")).encode()
        if len(payload) >= _MAX_PAYLOAD:
            return
        try:
            self.db.execute("INSERT OR REPLACE INTO positions VALUES (?, ?, ?, ?)",
                            (self.input_key, model_key, zlib.compress(payload, 1), hashlib.sha256(payload).hexdigest()))
            self.db.commit()
        except sqlite3.Error:
            try:
                self.db.rollback()
            except sqlite3.Error:
                self.close()
