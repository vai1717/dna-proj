# DNA Project – Secure MySQL Relational Database

A Python-integrated relational database for managing DNA research data (researchers,
biological samples, nucleotide sequences, experiments, and analysis results).

## Features

| Feature | Details |
|---|---|
| **Secure SQL** | Every query uses `%s` parameterized placeholders – no string interpolation, eliminating SQL-injection risk |
| **Referential integrity** | All inter-table relationships enforced with `FOREIGN KEY` constraints and `ON UPDATE CASCADE` / `ON DELETE RESTRICT` |
| **DDL script** | `sql/ddl.sql` – creates the schema with `CHECK` constraints, unique indexes, and `utf8mb4` character set |
| **DML script** | `sql/dml.sql` – inserts representative seed data |
| **CRUD module** | `db/crud.py` – five domain classes (`ResearcherCRUD`, `SampleCRUD`, `SequenceCRUD`, `ExperimentCRUD`, `ResultCRUD`), each exposing `create`, `get`, `get_all`, `update`, and `delete` methods |
| **Connection helper** | `db/connection.py` – `DatabaseConfig` dataclass + `get_connection()` factory; all settings read from environment variables |
| **CLI demo** | `main.py` – interactive walkthrough that exercises every CRUD operation |
| **Unit tests** | `tests/test_crud.py` – 48 tests run against an in-memory SQLite shim (no live MySQL required) |

---

## Database schema

```
researchers ──< samples ──< sequences
     │                          │
     └──< experiments >──< experiment_samples
              │
              └──< results >──── sequences
```

| Table | Primary key | Notable constraints |
|---|---|---|
| `researchers` | `researcher_id` | `UNIQUE (email)` |
| `samples` | `sample_id` | FK → `researchers` |
| `sequences` | `sequence_id` | FK → `samples`; `CHECK (gc_content BETWEEN 0 AND 100)` |
| `experiments` | `experiment_id` | FK → `researchers`; `CHECK (end_date >= start_date)` |
| `experiment_samples` | `(experiment_id, sample_id)` | FK → both parent tables |
| `results` | `result_id` | FK → `experiments` + `sequences`; cascades on delete |

---

## Quick start

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Provision the database

```bash
mysql -u root -p < sql/ddl.sql   # create schema
mysql -u root -p < sql/dml.sql   # load seed data
```

### 3. Configure connection (environment variables)

| Variable | Default | Description |
|---|---|---|
| `DNA_DB_HOST` | `localhost` | MySQL server hostname |
| `DNA_DB_PORT` | `3306` | MySQL TCP port |
| `DNA_DB_USER` | `root` | MySQL username |
| `DNA_DB_PASSWORD` | *(empty)* | MySQL password |
| `DNA_DB_NAME` | `dna_project` | Database / schema name |

### 4. Run the CLI demo

```bash
python main.py
```

### 5. Run the test suite

No live MySQL connection required – tests use an in-memory SQLite shim.

```bash
python -m pytest tests/ -v
```

---

## Using the Python interface

```python
from db.connection import get_connection
from db.crud import ResearcherCRUD, SampleCRUD, SequenceCRUD

conn = get_connection()  # reads env vars automatically

# --- Create ---
r_repo = ResearcherCRUD(conn)
rid = r_repo.create("Alice Nguyen", "alice@lab.org", "Genomics Institute")

s_repo = SampleCRUD(conn)
sid = s_repo.create("SMPL-001", "Homo sapiens", "2025-01-15", rid)

seq_repo = SequenceCRUD(conn)
seq_id = seq_repo.create(sid, "ATCGGCTAGCTA", 12, 50.0)

# --- Read ---
print(r_repo.get(rid))
print(s_repo.get_all())

# --- Update ---
r_repo.update(rid, institution="Updated Institute")

# --- Delete ---
seq_repo.delete(seq_id)
s_repo.delete(sid)
r_repo.delete(rid)

conn.close()
```

---

## Security notes

* All SQL statements use **parameterized queries** (`%s` placeholders passed as a separate
  tuple to `cursor.execute()`).  User-supplied values are never concatenated into SQL strings.
* The `tests/test_crud.py::TestSQLInjectionSafety` suite explicitly verifies that classic
  injection payloads (`' OR '1'='1`, `Robert'); DROP TABLE ...;--`) are treated as data.
* Database credentials are supplied via **environment variables** and never hard-coded.