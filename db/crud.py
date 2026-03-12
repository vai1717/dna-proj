"""
db/crud.py
Implements CRUD (Create, Read, Update, Delete) operations for every table
in the dna_project schema.  All SQL statements use **parameterized queries**
(%s placeholders) so that user-supplied values are never interpolated
directly into SQL strings, preventing SQL-injection attacks.

Usage example
-------------
>>> from db.connection import get_connection
>>> from db.crud import ResearcherCRUD
>>> conn = get_connection()
>>> repo = ResearcherCRUD(conn)
>>> rid = repo.create("Jane Doe", "jane@example.com", "MIT")
>>> print(repo.get(rid))
>>> repo.update(rid, name="Jane Smith")
>>> repo.delete(rid)
>>> conn.close()
"""

from __future__ import annotations

from typing import Any

from mysql.connector import MySQLConnection


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _fetchone(cursor) -> dict[str, Any] | None:
    """Return a single row as a plain dict, or *None* if no row was found."""
    row = cursor.fetchone()
    if row is None:
        return None
    columns = [col[0] for col in cursor.description]
    return dict(zip(columns, row))


def _fetchall(cursor) -> list[dict[str, Any]]:
    """Return all rows as a list of plain dicts."""
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


# ---------------------------------------------------------------------------
# researchers
# ---------------------------------------------------------------------------

class ResearcherCRUD:
    """CRUD operations for the *researchers* table."""

    def __init__(self, conn: MySQLConnection) -> None:
        self._conn = conn

    # -- Create --------------------------------------------------------------
    def create(self, name: str, email: str, institution: str) -> int:
        """
        Insert a new researcher and return the generated *researcher_id*.

        Parameters
        ----------
        name:        Full name of the researcher.
        email:       Unique e-mail address.
        institution: Affiliated institution or university.
        """
        sql = (
            "INSERT INTO researchers (name, email, institution) "
            "VALUES (%s, %s, %s)"
        )
        with self._conn.cursor() as cur:
            cur.execute(sql, (name, email, institution))
        self._conn.commit()
        return cur.lastrowid

    # -- Read ----------------------------------------------------------------
    def get(self, researcher_id: int) -> dict[str, Any] | None:
        """Return a researcher by primary key, or *None* if not found."""
        sql = "SELECT * FROM researchers WHERE researcher_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, (researcher_id,))
            return _fetchone(cur)

    def get_all(self) -> list[dict[str, Any]]:
        """Return all researchers ordered by name."""
        sql = "SELECT * FROM researchers ORDER BY name"
        with self._conn.cursor() as cur:
            cur.execute(sql)
            return _fetchall(cur)

    def get_by_email(self, email: str) -> dict[str, Any] | None:
        """Return a researcher by e-mail address, or *None* if not found."""
        sql = "SELECT * FROM researchers WHERE email = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, (email,))
            return _fetchone(cur)

    # -- Update --------------------------------------------------------------
    def update(
        self,
        researcher_id: int,
        name: str | None = None,
        email: str | None = None,
        institution: str | None = None,
    ) -> bool:
        """
        Update one or more fields of an existing researcher.

        Returns *True* if a row was modified, *False* if the id was not found.
        """
        fields: list[str] = []
        values: list[Any] = []
        if name is not None:
            fields.append("name = %s")
            values.append(name)
        if email is not None:
            fields.append("email = %s")
            values.append(email)
        if institution is not None:
            fields.append("institution = %s")
            values.append(institution)
        if not fields:
            return False

        values.append(researcher_id)
        sql = f"UPDATE researchers SET {', '.join(fields)} WHERE researcher_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, values)
        self._conn.commit()
        return cur.rowcount > 0

    # -- Delete --------------------------------------------------------------
    def delete(self, researcher_id: int) -> bool:
        """
        Delete a researcher by primary key.

        Returns *True* if a row was deleted, *False* if not found.
        Note: deletion will fail if the researcher still owns samples or
        experiments (referential integrity is enforced by foreign keys).
        """
        sql = "DELETE FROM researchers WHERE researcher_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, (researcher_id,))
        self._conn.commit()
        return cur.rowcount > 0


# ---------------------------------------------------------------------------
# samples
# ---------------------------------------------------------------------------

class SampleCRUD:
    """CRUD operations for the *samples* table."""

    def __init__(self, conn: MySQLConnection) -> None:
        self._conn = conn

    # -- Create --------------------------------------------------------------
    def create(
        self,
        sample_name: str,
        species: str,
        collection_date: str,
        researcher_id: int,
    ) -> int:
        """
        Insert a new sample and return the generated *sample_id*.

        Parameters
        ----------
        sample_name:     Human-readable identifier for the sample.
        species:         Binomial species name (e.g. "Homo sapiens").
        collection_date: ISO-8601 date string ("YYYY-MM-DD").
        researcher_id:   FK referencing an existing researcher.
        """
        sql = (
            "INSERT INTO samples (sample_name, species, collection_date, researcher_id) "
            "VALUES (%s, %s, %s, %s)"
        )
        with self._conn.cursor() as cur:
            cur.execute(sql, (sample_name, species, collection_date, researcher_id))
        self._conn.commit()
        return cur.lastrowid

    # -- Read ----------------------------------------------------------------
    def get(self, sample_id: int) -> dict[str, Any] | None:
        """Return a sample by primary key, or *None* if not found."""
        sql = "SELECT * FROM samples WHERE sample_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, (sample_id,))
            return _fetchone(cur)

    def get_all(self) -> list[dict[str, Any]]:
        """Return all samples ordered by collection date."""
        sql = "SELECT * FROM samples ORDER BY collection_date"
        with self._conn.cursor() as cur:
            cur.execute(sql)
            return _fetchall(cur)

    def get_by_researcher(self, researcher_id: int) -> list[dict[str, Any]]:
        """Return all samples belonging to a specific researcher."""
        sql = "SELECT * FROM samples WHERE researcher_id = %s ORDER BY collection_date"
        with self._conn.cursor() as cur:
            cur.execute(sql, (researcher_id,))
            return _fetchall(cur)

    # -- Update --------------------------------------------------------------
    def update(
        self,
        sample_id: int,
        sample_name: str | None = None,
        species: str | None = None,
        collection_date: str | None = None,
        researcher_id: int | None = None,
    ) -> bool:
        """Update one or more fields of an existing sample."""
        fields: list[str] = []
        values: list[Any] = []
        if sample_name is not None:
            fields.append("sample_name = %s")
            values.append(sample_name)
        if species is not None:
            fields.append("species = %s")
            values.append(species)
        if collection_date is not None:
            fields.append("collection_date = %s")
            values.append(collection_date)
        if researcher_id is not None:
            fields.append("researcher_id = %s")
            values.append(researcher_id)
        if not fields:
            return False

        values.append(sample_id)
        sql = f"UPDATE samples SET {', '.join(fields)} WHERE sample_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, values)
        self._conn.commit()
        return cur.rowcount > 0

    # -- Delete --------------------------------------------------------------
    def delete(self, sample_id: int) -> bool:
        """Delete a sample by primary key."""
        sql = "DELETE FROM samples WHERE sample_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, (sample_id,))
        self._conn.commit()
        return cur.rowcount > 0


# ---------------------------------------------------------------------------
# sequences
# ---------------------------------------------------------------------------

class SequenceCRUD:
    """CRUD operations for the *sequences* table."""

    def __init__(self, conn: MySQLConnection) -> None:
        self._conn = conn

    # -- Create --------------------------------------------------------------
    def create(
        self,
        sample_id: int,
        sequence_data: str,
        length: int,
        gc_content: float,
    ) -> int:
        """
        Insert a new sequence and return the generated *sequence_id*.

        Parameters
        ----------
        sample_id:     FK referencing an existing sample.
        sequence_data: Raw nucleotide string (A/T/G/C).
        length:        Number of base pairs.
        gc_content:    Percentage of G and C bases (0.00–100.00).
        """
        sql = (
            "INSERT INTO sequences (sample_id, sequence_data, length, gc_content) "
            "VALUES (%s, %s, %s, %s)"
        )
        with self._conn.cursor() as cur:
            cur.execute(sql, (sample_id, sequence_data, length, gc_content))
        self._conn.commit()
        return cur.lastrowid

    # -- Read ----------------------------------------------------------------
    def get(self, sequence_id: int) -> dict[str, Any] | None:
        """Return a sequence by primary key, or *None* if not found."""
        sql = "SELECT * FROM sequences WHERE sequence_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, (sequence_id,))
            return _fetchone(cur)

    def get_all(self) -> list[dict[str, Any]]:
        """Return all sequences ordered by sequence_id."""
        sql = "SELECT * FROM sequences ORDER BY sequence_id"
        with self._conn.cursor() as cur:
            cur.execute(sql)
            return _fetchall(cur)

    def get_by_sample(self, sample_id: int) -> list[dict[str, Any]]:
        """Return all sequences for a given sample."""
        sql = "SELECT * FROM sequences WHERE sample_id = %s ORDER BY sequence_id"
        with self._conn.cursor() as cur:
            cur.execute(sql, (sample_id,))
            return _fetchall(cur)

    # -- Update --------------------------------------------------------------
    def update(
        self,
        sequence_id: int,
        sequence_data: str | None = None,
        length: int | None = None,
        gc_content: float | None = None,
    ) -> bool:
        """Update one or more fields of an existing sequence."""
        fields: list[str] = []
        values: list[Any] = []
        if sequence_data is not None:
            fields.append("sequence_data = %s")
            values.append(sequence_data)
        if length is not None:
            fields.append("length = %s")
            values.append(length)
        if gc_content is not None:
            fields.append("gc_content = %s")
            values.append(gc_content)
        if not fields:
            return False

        values.append(sequence_id)
        sql = f"UPDATE sequences SET {', '.join(fields)} WHERE sequence_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, values)
        self._conn.commit()
        return cur.rowcount > 0

    # -- Delete --------------------------------------------------------------
    def delete(self, sequence_id: int) -> bool:
        """Delete a sequence by primary key."""
        sql = "DELETE FROM sequences WHERE sequence_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, (sequence_id,))
        self._conn.commit()
        return cur.rowcount > 0


# ---------------------------------------------------------------------------
# experiments
# ---------------------------------------------------------------------------

class ExperimentCRUD:
    """CRUD operations for the *experiments* table."""

    def __init__(self, conn: MySQLConnection) -> None:
        self._conn = conn

    # -- Create --------------------------------------------------------------
    def create(
        self,
        name: str,
        researcher_id: int,
        start_date: str,
        description: str | None = None,
        end_date: str | None = None,
    ) -> int:
        """
        Insert a new experiment and return the generated *experiment_id*.

        Parameters
        ----------
        name:          Descriptive name for the experiment.
        researcher_id: FK referencing the responsible researcher.
        start_date:    ISO-8601 start date ("YYYY-MM-DD").
        description:   Optional free-text description.
        end_date:      Optional ISO-8601 end date.
        """
        sql = (
            "INSERT INTO experiments (name, description, start_date, end_date, researcher_id) "
            "VALUES (%s, %s, %s, %s, %s)"
        )
        with self._conn.cursor() as cur:
            cur.execute(sql, (name, description, start_date, end_date, researcher_id))
        self._conn.commit()
        return cur.lastrowid

    # -- Read ----------------------------------------------------------------
    def get(self, experiment_id: int) -> dict[str, Any] | None:
        """Return an experiment by primary key, or *None* if not found."""
        sql = "SELECT * FROM experiments WHERE experiment_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, (experiment_id,))
            return _fetchone(cur)

    def get_all(self) -> list[dict[str, Any]]:
        """Return all experiments ordered by start_date."""
        sql = "SELECT * FROM experiments ORDER BY start_date"
        with self._conn.cursor() as cur:
            cur.execute(sql)
            return _fetchall(cur)

    def get_by_researcher(self, researcher_id: int) -> list[dict[str, Any]]:
        """Return all experiments for a given researcher."""
        sql = (
            "SELECT * FROM experiments WHERE researcher_id = %s "
            "ORDER BY start_date"
        )
        with self._conn.cursor() as cur:
            cur.execute(sql, (researcher_id,))
            return _fetchall(cur)

    def add_sample(self, experiment_id: int, sample_id: int) -> None:
        """Associate a sample with an experiment (many-to-many)."""
        sql = (
            "INSERT IGNORE INTO experiment_samples (experiment_id, sample_id) "
            "VALUES (%s, %s)"
        )
        with self._conn.cursor() as cur:
            cur.execute(sql, (experiment_id, sample_id))
        self._conn.commit()

    def remove_sample(self, experiment_id: int, sample_id: int) -> bool:
        """Remove the association between an experiment and a sample."""
        sql = (
            "DELETE FROM experiment_samples "
            "WHERE experiment_id = %s AND sample_id = %s"
        )
        with self._conn.cursor() as cur:
            cur.execute(sql, (experiment_id, sample_id))
        self._conn.commit()
        return cur.rowcount > 0

    def get_samples(self, experiment_id: int) -> list[dict[str, Any]]:
        """Return all samples linked to a given experiment."""
        sql = (
            "SELECT s.* FROM samples s "
            "JOIN experiment_samples es ON es.sample_id = s.sample_id "
            "WHERE es.experiment_id = %s "
            "ORDER BY s.sample_name"
        )
        with self._conn.cursor() as cur:
            cur.execute(sql, (experiment_id,))
            return _fetchall(cur)

    # -- Update --------------------------------------------------------------
    def update(
        self,
        experiment_id: int,
        name: str | None = None,
        description: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> bool:
        """Update one or more fields of an existing experiment."""
        fields: list[str] = []
        values: list[Any] = []
        if name is not None:
            fields.append("name = %s")
            values.append(name)
        if description is not None:
            fields.append("description = %s")
            values.append(description)
        if start_date is not None:
            fields.append("start_date = %s")
            values.append(start_date)
        if end_date is not None:
            fields.append("end_date = %s")
            values.append(end_date)
        if not fields:
            return False

        values.append(experiment_id)
        sql = f"UPDATE experiments SET {', '.join(fields)} WHERE experiment_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, values)
        self._conn.commit()
        return cur.rowcount > 0

    # -- Delete --------------------------------------------------------------
    def delete(self, experiment_id: int) -> bool:
        """Delete an experiment by primary key (cascades to results)."""
        sql = "DELETE FROM experiments WHERE experiment_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, (experiment_id,))
        self._conn.commit()
        return cur.rowcount > 0


# ---------------------------------------------------------------------------
# results
# ---------------------------------------------------------------------------

class ResultCRUD:
    """CRUD operations for the *results* table."""

    def __init__(self, conn: MySQLConnection) -> None:
        self._conn = conn

    # -- Create --------------------------------------------------------------
    def create(
        self,
        experiment_id: int,
        sequence_id: int,
        analysis_type: str,
        result_data: str,
    ) -> int:
        """
        Insert a new result and return the generated *result_id*.

        Parameters
        ----------
        experiment_id: FK referencing an existing experiment.
        sequence_id:   FK referencing an existing sequence.
        analysis_type: Short label for the analysis method (e.g. "BLAST").
        result_data:   Free-text result summary or structured output.
        """
        sql = (
            "INSERT INTO results (experiment_id, sequence_id, analysis_type, result_data) "
            "VALUES (%s, %s, %s, %s)"
        )
        with self._conn.cursor() as cur:
            cur.execute(sql, (experiment_id, sequence_id, analysis_type, result_data))
        self._conn.commit()
        return cur.lastrowid

    # -- Read ----------------------------------------------------------------
    def get(self, result_id: int) -> dict[str, Any] | None:
        """Return a result by primary key, or *None* if not found."""
        sql = "SELECT * FROM results WHERE result_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, (result_id,))
            return _fetchone(cur)

    def get_all(self) -> list[dict[str, Any]]:
        """Return all results ordered by result_id."""
        sql = "SELECT * FROM results ORDER BY result_id"
        with self._conn.cursor() as cur:
            cur.execute(sql)
            return _fetchall(cur)

    def get_by_experiment(self, experiment_id: int) -> list[dict[str, Any]]:
        """Return all results for a given experiment."""
        sql = (
            "SELECT * FROM results WHERE experiment_id = %s "
            "ORDER BY result_id"
        )
        with self._conn.cursor() as cur:
            cur.execute(sql, (experiment_id,))
            return _fetchall(cur)

    def get_by_sequence(self, sequence_id: int) -> list[dict[str, Any]]:
        """Return all results associated with a specific sequence."""
        sql = (
            "SELECT * FROM results WHERE sequence_id = %s "
            "ORDER BY result_id"
        )
        with self._conn.cursor() as cur:
            cur.execute(sql, (sequence_id,))
            return _fetchall(cur)

    # -- Update --------------------------------------------------------------
    def update(
        self,
        result_id: int,
        analysis_type: str | None = None,
        result_data: str | None = None,
    ) -> bool:
        """Update one or more fields of an existing result."""
        fields: list[str] = []
        values: list[Any] = []
        if analysis_type is not None:
            fields.append("analysis_type = %s")
            values.append(analysis_type)
        if result_data is not None:
            fields.append("result_data = %s")
            values.append(result_data)
        if not fields:
            return False

        values.append(result_id)
        sql = f"UPDATE results SET {', '.join(fields)} WHERE result_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, values)
        self._conn.commit()
        return cur.rowcount > 0

    # -- Delete --------------------------------------------------------------
    def delete(self, result_id: int) -> bool:
        """Delete a result by primary key."""
        sql = "DELETE FROM results WHERE result_id = %s"
        with self._conn.cursor() as cur:
            cur.execute(sql, (result_id,))
        self._conn.commit()
        return cur.rowcount > 0
