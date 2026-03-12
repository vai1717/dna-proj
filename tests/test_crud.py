"""
tests/test_crud.py
Unit tests for all CRUD classes in db/crud.py.

The tests use an in-memory SQLite database (via the ``unittest.mock``
module to patch the MySQL connection) so they run without a live MySQL
server.  A thin compatibility shim makes Python's sqlite3 module
surface the same dict-cursor API that the CRUD classes expect.
"""

from __future__ import annotations

import sqlite3
import unittest
from decimal import Decimal
from typing import Any
from unittest.mock import MagicMock, patch

from db.crud import (
    ExperimentCRUD,
    ResearcherCRUD,
    ResultCRUD,
    SampleCRUD,
    SequenceCRUD,
    _fetchall,
    _fetchone,
)


# ---------------------------------------------------------------------------
# SQLite shim so CRUD code works without a real MySQL server
# ---------------------------------------------------------------------------

class _SQLiteCursor:
    """
    Wraps sqlite3.Cursor to:
    * Replace %s placeholders with ? (sqlite3 style)
    * Expose ``lastrowid`` and ``rowcount`` directly
    * Support use as a context-manager (as the CRUD code uses ``with conn.cursor()``)
    """

    def __init__(self, sqlite_cursor: sqlite3.Cursor) -> None:
        self._cur = sqlite_cursor

    def execute(self, sql: str, params=()) -> None:
        sql_lite = sql.replace("%s", "?")
        # SQLite uses INSERT OR IGNORE instead of INSERT IGNORE
        sql_lite = sql_lite.replace("INSERT IGNORE INTO", "INSERT OR IGNORE INTO")
        self._cur.execute(sql_lite, params)

    @property
    def description(self):
        return self._cur.description

    @property
    def lastrowid(self) -> int | None:
        return self._cur.lastrowid

    @property
    def rowcount(self) -> int:
        return self._cur.rowcount

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass


class _SQLiteConnection:
    """Minimal MySQL-connection interface backed by SQLite in-memory DB."""

    def __init__(self) -> None:
        self._db = sqlite3.connect(":memory:")
        self._db.row_factory = None  # keep tuples for compatibility with _fetchone/_fetchall

        # Build the schema in SQLite (no unsigned types, simplified constraints)
        self._db.executescript("""
            CREATE TABLE IF NOT EXISTS researchers (
                researcher_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name          TEXT    NOT NULL,
                email         TEXT    NOT NULL UNIQUE,
                institution   TEXT    NOT NULL,
                created_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS samples (
                sample_id       INTEGER PRIMARY KEY AUTOINCREMENT,
                sample_name     TEXT    NOT NULL,
                species         TEXT    NOT NULL,
                collection_date TEXT    NOT NULL,
                researcher_id   INTEGER NOT NULL REFERENCES researchers(researcher_id),
                created_at      TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at      TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS sequences (
                sequence_id   INTEGER PRIMARY KEY AUTOINCREMENT,
                sample_id     INTEGER NOT NULL REFERENCES samples(sample_id),
                sequence_data TEXT    NOT NULL,
                length        INTEGER NOT NULL,
                gc_content    REAL    NOT NULL,
                created_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS experiments (
                experiment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name          TEXT    NOT NULL,
                description   TEXT,
                start_date    TEXT    NOT NULL,
                end_date      TEXT,
                researcher_id INTEGER NOT NULL REFERENCES researchers(researcher_id),
                created_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS experiment_samples (
                experiment_id INTEGER NOT NULL,
                sample_id     INTEGER NOT NULL,
                PRIMARY KEY (experiment_id, sample_id)
            );

            CREATE TABLE IF NOT EXISTS results (
                result_id     INTEGER PRIMARY KEY AUTOINCREMENT,
                experiment_id INTEGER NOT NULL REFERENCES experiments(experiment_id),
                sequence_id   INTEGER NOT NULL REFERENCES sequences(sequence_id),
                analysis_type TEXT    NOT NULL,
                result_data   TEXT    NOT NULL,
                created_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)
        self._db.commit()

    def cursor(self):
        return _SQLiteCursor(self._db.cursor())

    def commit(self) -> None:
        self._db.commit()

    def close(self) -> None:
        self._db.close()


# ---------------------------------------------------------------------------
# Base test case
# ---------------------------------------------------------------------------

class _BaseTest(unittest.TestCase):
    """Sets up a fresh in-memory SQLite connection before each test."""

    def setUp(self) -> None:
        self.conn = _SQLiteConnection()

    def tearDown(self) -> None:
        self.conn.close()


# ---------------------------------------------------------------------------
# ResearcherCRUD tests
# ---------------------------------------------------------------------------

class TestResearcherCRUD(_BaseTest):
    def _repo(self):
        return ResearcherCRUD(self.conn)

    def test_create_and_get(self):
        repo = self._repo()
        rid = repo.create("Alice", "alice@example.com", "MIT")
        self.assertIsInstance(rid, int)
        self.assertGreater(rid, 0)

        row = repo.get(rid)
        self.assertIsNotNone(row)
        self.assertEqual(row["name"], "Alice")
        self.assertEqual(row["email"], "alice@example.com")
        self.assertEqual(row["institution"], "MIT")

    def test_get_nonexistent_returns_none(self):
        repo = self._repo()
        self.assertIsNone(repo.get(9999))

    def test_get_all(self):
        repo = self._repo()
        repo.create("Alice", "alice@example.com", "MIT")
        repo.create("Bob",   "bob@example.com",   "Stanford")
        rows = repo.get_all()
        self.assertEqual(len(rows), 2)

    def test_get_by_email(self):
        repo = self._repo()
        repo.create("Carol", "carol@example.com", "Oxford")
        row = repo.get_by_email("carol@example.com")
        self.assertIsNotNone(row)
        self.assertEqual(row["name"], "Carol")

    def test_get_by_email_missing_returns_none(self):
        repo = self._repo()
        self.assertIsNone(repo.get_by_email("nobody@example.com"))

    def test_update_single_field(self):
        repo = self._repo()
        rid = repo.create("Dave", "dave@example.com", "Harvard")
        result = repo.update(rid, institution="Yale")
        self.assertTrue(result)
        self.assertEqual(repo.get(rid)["institution"], "Yale")

    def test_update_multiple_fields(self):
        repo = self._repo()
        rid = repo.create("Eve", "eve@example.com", "Caltech")
        repo.update(rid, name="Eve Updated", email="eve2@example.com")
        row = repo.get(rid)
        self.assertEqual(row["name"], "Eve Updated")
        self.assertEqual(row["email"], "eve2@example.com")

    def test_update_no_fields_returns_false(self):
        repo = self._repo()
        rid = repo.create("Frank", "frank@example.com", "Princeton")
        self.assertFalse(repo.update(rid))

    def test_update_nonexistent_returns_false(self):
        repo = self._repo()
        self.assertFalse(repo.update(9999, name="Ghost"))

    def test_delete(self):
        repo = self._repo()
        rid = repo.create("Grace", "grace@example.com", "Brown")
        self.assertTrue(repo.delete(rid))
        self.assertIsNone(repo.get(rid))

    def test_delete_nonexistent_returns_false(self):
        repo = self._repo()
        self.assertFalse(repo.delete(9999))


# ---------------------------------------------------------------------------
# SampleCRUD tests
# ---------------------------------------------------------------------------

class TestSampleCRUD(_BaseTest):
    def setUp(self):
        super().setUp()
        self._rid = ResearcherCRUD(self.conn).create("Researcher", "r@test.com", "Lab")

    def _repo(self):
        return SampleCRUD(self.conn)

    def test_create_and_get(self):
        repo = self._repo()
        sid = repo.create("S-001", "Homo sapiens", "2024-01-01", self._rid)
        self.assertGreater(sid, 0)
        row = repo.get(sid)
        self.assertEqual(row["sample_name"], "S-001")
        self.assertEqual(row["species"], "Homo sapiens")

    def test_get_nonexistent_returns_none(self):
        self.assertIsNone(self._repo().get(9999))

    def test_get_all(self):
        repo = self._repo()
        repo.create("S-001", "Homo sapiens",  "2024-01-01", self._rid)
        repo.create("S-002", "Mus musculus",   "2024-02-01", self._rid)
        self.assertEqual(len(repo.get_all()), 2)

    def test_get_by_researcher(self):
        repo = self._repo()
        rid2 = ResearcherCRUD(self.conn).create("Other", "other@test.com", "Uni")
        repo.create("S-001", "Homo sapiens", "2024-01-01", self._rid)
        repo.create("S-002", "Mus musculus", "2024-02-01", rid2)
        rows = repo.get_by_researcher(self._rid)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["sample_name"], "S-001")

    def test_update(self):
        repo = self._repo()
        sid = repo.create("S-001", "Homo sapiens", "2024-01-01", self._rid)
        repo.update(sid, species="Drosophila melanogaster")
        self.assertEqual(repo.get(sid)["species"], "Drosophila melanogaster")

    def test_update_no_fields_returns_false(self):
        repo = self._repo()
        sid = repo.create("S-001", "Homo sapiens", "2024-01-01", self._rid)
        self.assertFalse(repo.update(sid))

    def test_delete(self):
        repo = self._repo()
        sid = repo.create("S-001", "Homo sapiens", "2024-01-01", self._rid)
        self.assertTrue(repo.delete(sid))
        self.assertIsNone(repo.get(sid))


# ---------------------------------------------------------------------------
# SequenceCRUD tests
# ---------------------------------------------------------------------------

class TestSequenceCRUD(_BaseTest):
    def setUp(self):
        super().setUp()
        rid = ResearcherCRUD(self.conn).create("R", "r@test.com", "Lab")
        self._sid = SampleCRUD(self.conn).create("S-001", "Homo sapiens", "2024-01-01", rid)

    def _repo(self):
        return SequenceCRUD(self.conn)

    def test_create_and_get(self):
        repo = self._repo()
        seq_id = repo.create(self._sid, "ATCG", 4, 50.0)
        row = repo.get(seq_id)
        self.assertEqual(row["sequence_data"], "ATCG")
        self.assertEqual(row["length"], 4)

    def test_get_nonexistent_returns_none(self):
        self.assertIsNone(self._repo().get(9999))

    def test_get_by_sample(self):
        repo = self._repo()
        repo.create(self._sid, "AAAA", 4, 0.0)
        repo.create(self._sid, "GCGC", 4, 100.0)
        rows = repo.get_by_sample(self._sid)
        self.assertEqual(len(rows), 2)

    def test_update(self):
        repo = self._repo()
        seq_id = repo.create(self._sid, "ATCG", 4, 50.0)
        repo.update(seq_id, gc_content=75.0)
        self.assertAlmostEqual(float(repo.get(seq_id)["gc_content"]), 75.0, places=1)

    def test_update_no_fields_returns_false(self):
        repo = self._repo()
        seq_id = repo.create(self._sid, "ATCG", 4, 50.0)
        self.assertFalse(repo.update(seq_id))

    def test_delete(self):
        repo = self._repo()
        seq_id = repo.create(self._sid, "ATCG", 4, 50.0)
        self.assertTrue(repo.delete(seq_id))
        self.assertIsNone(repo.get(seq_id))


# ---------------------------------------------------------------------------
# ExperimentCRUD tests
# ---------------------------------------------------------------------------

class TestExperimentCRUD(_BaseTest):
    def setUp(self):
        super().setUp()
        self._rid = ResearcherCRUD(self.conn).create("R", "r@test.com", "Lab")
        self._sid = SampleCRUD(self.conn).create("S-001", "Homo sapiens", "2024-01-01", self._rid)

    def _repo(self):
        return ExperimentCRUD(self.conn)

    def test_create_and_get(self):
        repo = self._repo()
        eid = repo.create("Exp 1", self._rid, "2024-01-10")
        row = repo.get(eid)
        self.assertEqual(row["name"], "Exp 1")
        self.assertIsNone(row["end_date"])

    def test_get_nonexistent_returns_none(self):
        self.assertIsNone(self._repo().get(9999))

    def test_get_all(self):
        repo = self._repo()
        repo.create("Exp 1", self._rid, "2024-01-10")
        repo.create("Exp 2", self._rid, "2024-02-10")
        self.assertEqual(len(repo.get_all()), 2)

    def test_get_by_researcher(self):
        repo = self._repo()
        rid2 = ResearcherCRUD(self.conn).create("Other", "other@test.com", "Uni")
        repo.create("Exp 1", self._rid, "2024-01-10")
        repo.create("Exp 2", rid2,      "2024-02-10")
        rows = repo.get_by_researcher(self._rid)
        self.assertEqual(len(rows), 1)

    def test_add_and_get_samples(self):
        repo = self._repo()
        eid = repo.create("Exp 1", self._rid, "2024-01-10")
        repo.add_sample(eid, self._sid)
        samples = repo.get_samples(eid)
        self.assertEqual(len(samples), 1)
        self.assertEqual(samples[0]["sample_id"], self._sid)

    def test_remove_sample(self):
        repo = self._repo()
        eid = repo.create("Exp 1", self._rid, "2024-01-10")
        repo.add_sample(eid, self._sid)
        self.assertTrue(repo.remove_sample(eid, self._sid))
        self.assertEqual(len(repo.get_samples(eid)), 0)

    def test_remove_sample_nonexistent_returns_false(self):
        repo = self._repo()
        eid = repo.create("Exp 1", self._rid, "2024-01-10")
        self.assertFalse(repo.remove_sample(eid, 9999))

    def test_update(self):
        repo = self._repo()
        eid = repo.create("Exp 1", self._rid, "2024-01-10")
        repo.update(eid, end_date="2024-12-31", name="Exp 1 Renamed")
        row = repo.get(eid)
        self.assertEqual(row["name"], "Exp 1 Renamed")
        self.assertEqual(row["end_date"], "2024-12-31")

    def test_update_no_fields_returns_false(self):
        repo = self._repo()
        eid = repo.create("Exp 1", self._rid, "2024-01-10")
        self.assertFalse(repo.update(eid))

    def test_delete(self):
        repo = self._repo()
        eid = repo.create("Exp 1", self._rid, "2024-01-10")
        self.assertTrue(repo.delete(eid))
        self.assertIsNone(repo.get(eid))


# ---------------------------------------------------------------------------
# ResultCRUD tests
# ---------------------------------------------------------------------------

class TestResultCRUD(_BaseTest):
    def setUp(self):
        super().setUp()
        rid  = ResearcherCRUD(self.conn).create("R", "r@test.com", "Lab")
        sid  = SampleCRUD(self.conn).create("S-001", "Homo sapiens", "2024-01-01", rid)
        self._eid   = ExperimentCRUD(self.conn).create("Exp 1", rid, "2024-01-10")
        self._seqid = SequenceCRUD(self.conn).create(sid, "ATCG", 4, 50.0)

    def _repo(self):
        return ResultCRUD(self.conn)

    def test_create_and_get(self):
        repo = self._repo()
        res_id = repo.create(self._eid, self._seqid, "BLAST", "Score: 100")
        row = repo.get(res_id)
        self.assertEqual(row["analysis_type"], "BLAST")
        self.assertEqual(row["result_data"], "Score: 100")

    def test_get_nonexistent_returns_none(self):
        self.assertIsNone(self._repo().get(9999))

    def test_get_all(self):
        repo = self._repo()
        repo.create(self._eid, self._seqid, "BLAST",     "Score: 100")
        repo.create(self._eid, self._seqid, "Alignment", "28/30")
        self.assertEqual(len(repo.get_all()), 2)

    def test_get_by_experiment(self):
        repo = self._repo()
        rid2 = ResearcherCRUD(self.conn).create("Other", "other@test.com", "Uni")
        eid2 = ExperimentCRUD(self.conn).create("Exp 2", rid2, "2024-02-10")
        repo.create(self._eid, self._seqid, "BLAST",     "Score: 100")
        repo.create(eid2,      self._seqid, "Alignment", "28/30")
        rows = repo.get_by_experiment(self._eid)
        self.assertEqual(len(rows), 1)

    def test_get_by_sequence(self):
        repo = self._repo()
        repo.create(self._eid, self._seqid, "BLAST", "Score: 100")
        rows = repo.get_by_sequence(self._seqid)
        self.assertEqual(len(rows), 1)

    def test_update(self):
        repo = self._repo()
        res_id = repo.create(self._eid, self._seqid, "BLAST", "Score: 100")
        repo.update(res_id, result_data="Score: 200")
        self.assertEqual(repo.get(res_id)["result_data"], "Score: 200")

    def test_update_no_fields_returns_false(self):
        repo = self._repo()
        res_id = repo.create(self._eid, self._seqid, "BLAST", "Score: 100")
        self.assertFalse(repo.update(res_id))

    def test_delete(self):
        repo = self._repo()
        res_id = repo.create(self._eid, self._seqid, "BLAST", "Score: 100")
        self.assertTrue(repo.delete(res_id))
        self.assertIsNone(repo.get(res_id))


# ---------------------------------------------------------------------------
# Helper function tests
# ---------------------------------------------------------------------------

class TestHelpers(unittest.TestCase):
    """Tests for _fetchone and _fetchall."""

    def _make_cursor(self, rows, columns):
        cur = MagicMock()
        cur.description = [(c,) for c in columns]
        cur.fetchone.return_value = rows[0] if rows else None
        cur.fetchall.return_value = rows
        return cur

    def test_fetchone_returns_dict(self):
        cur = self._make_cursor([("Alice", "alice@test.com")], ["name", "email"])
        result = _fetchone(cur)
        self.assertEqual(result, {"name": "Alice", "email": "alice@test.com"})

    def test_fetchone_returns_none_on_empty(self):
        cur = self._make_cursor([], ["name", "email"])
        self.assertIsNone(_fetchone(cur))

    def test_fetchall_returns_list_of_dicts(self):
        cur = self._make_cursor(
            [("Alice", "alice@test.com"), ("Bob", "bob@test.com")],
            ["name", "email"],
        )
        result = _fetchall(cur)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["name"], "Alice")
        self.assertEqual(result[1]["email"], "bob@test.com")

    def test_fetchall_empty(self):
        cur = self._make_cursor([], ["name"])
        self.assertEqual(_fetchall(cur), [])


# ---------------------------------------------------------------------------
# SQL injection safety test (parameterized queries)
# ---------------------------------------------------------------------------

class TestSQLInjectionSafety(_BaseTest):
    """
    Verifies that malicious input is treated as data, not SQL.
    If parameterized queries are NOT used, ``SELECT * FROM researchers``
    after the injection attempt would return rows; with parameterized
    queries the lookup simply returns None.
    """

    def test_researcher_email_injection(self):
        repo = ResearcherCRUD(self.conn)
        repo.create("Safe User", "safe@example.com", "Lab")

        malicious_email = "' OR '1'='1"
        result = repo.get_by_email(malicious_email)
        self.assertIsNone(result, "SQL injection in email lookup must not return rows")

    def test_researcher_name_injection_on_create(self):
        repo = ResearcherCRUD(self.conn)
        # Should insert a literal name containing SQL syntax, not execute it
        malicious_name = "Robert'); DROP TABLE researchers;--"
        rid = repo.create(malicious_name, "bobby@example.com", "Hack Uni")
        row = repo.get(rid)
        self.assertIsNotNone(row)
        self.assertEqual(row["name"], malicious_name)

        # Table must still exist and be usable
        rows = repo.get_all()
        self.assertGreaterEqual(len(rows), 1)


if __name__ == "__main__":
    unittest.main()
