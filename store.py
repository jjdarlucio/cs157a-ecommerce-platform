"""Application logic and direct SQLite queries."""
from datetime import date
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent

class Store:
    def __init__(self, database):
        self.db = sqlite3.connect(database)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        try:
            if not self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='Products'").fetchone():
                self.db.executescript("BEGIN;\n" + (ROOT / "schema.sql").read_text()
                                      + (ROOT / "seed.sql").read_text() + "\nCOMMIT;")
        except Exception:
            self.db.close()
            raise

    def rows(self, sql, *values):
        return self.db.execute(sql, values).fetchall()

