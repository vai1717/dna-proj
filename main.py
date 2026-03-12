"""
main.py
Interactive command-line interface for the DNA Project database.

Run:
    python main.py

The script prompts for a menu selection and demonstrates every CRUD
operation through the Python interface.
"""

from __future__ import annotations

import sys

from db.connection import DatabaseConfig, get_connection
from db.crud import (
    ExperimentCRUD,
    ResearcherCRUD,
    ResultCRUD,
    SampleCRUD,
    SequenceCRUD,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _separator(title: str = "") -> None:
    width = 60
    if title:
        print(f"\n{'─' * 4} {title} {'─' * (width - len(title) - 6)}")
    else:
        print("─" * width)


def _print_rows(rows: list[dict]) -> None:
    if not rows:
        print("  (no rows)")
        return
    for row in rows:
        print("  ", row)


# ---------------------------------------------------------------------------
# Demo sections
# ---------------------------------------------------------------------------

def demo_researchers(conn) -> int:
    """Create / read / update / delete a researcher; return the new id."""
    repo = ResearcherCRUD(conn)

    _separator("RESEARCHERS – Create")
    rid = repo.create("Demo User", "demo@example.com", "Demo University")
    print(f"  Inserted researcher_id={rid}")

    _separator("RESEARCHERS – Read by id")
    print(" ", repo.get(rid))

    _separator("RESEARCHERS – Read all")
    _print_rows(repo.get_all())

    _separator("RESEARCHERS – Update")
    repo.update(rid, institution="Updated University")
    print(f"  Updated researcher_id={rid}:", repo.get(rid))

    return rid


def demo_samples(conn, researcher_id: int) -> int:
    """Create / read / update a sample; return the new id."""
    repo = SampleCRUD(conn)

    _separator("SAMPLES – Create")
    sid = repo.create("DEMO-001", "Homo sapiens", "2025-01-01", researcher_id)
    print(f"  Inserted sample_id={sid}")

    _separator("SAMPLES – Read all")
    _print_rows(repo.get_all())

    _separator("SAMPLES – Read by researcher")
    _print_rows(repo.get_by_researcher(researcher_id))

    _separator("SAMPLES – Update species")
    repo.update(sid, species="Mus musculus")
    print(f"  Updated sample_id={sid}:", repo.get(sid))

    return sid


def demo_sequences(conn, sample_id: int) -> int:
    """Create / read / update a sequence; return the new id."""
    repo = SequenceCRUD(conn)

    _separator("SEQUENCES – Create")
    seq = "ATCGATCGATCG"
    gc = round(sum(1 for b in seq if b in "GC") / len(seq) * 100, 2)
    seqid = repo.create(sample_id, seq, len(seq), gc)
    print(f"  Inserted sequence_id={seqid}  gc_content={gc}%")

    _separator("SEQUENCES – Read by sample")
    _print_rows(repo.get_by_sample(sample_id))

    _separator("SEQUENCES – Update gc_content")
    repo.update(seqid, gc_content=55.00)
    print(f"  Updated sequence_id={seqid}:", repo.get(seqid))

    return seqid


def demo_experiments(conn, researcher_id: int, sample_id: int) -> int:
    """Create / read / link sample / update an experiment; return new id."""
    repo = ExperimentCRUD(conn)

    _separator("EXPERIMENTS – Create")
    eid = repo.create(
        name="Demo Experiment",
        researcher_id=researcher_id,
        start_date="2025-03-01",
        description="CLI demo experiment",
    )
    print(f"  Inserted experiment_id={eid}")

    _separator("EXPERIMENTS – Link sample")
    repo.add_sample(eid, sample_id)
    print(f"  Linked sample_id={sample_id} to experiment_id={eid}")
    _print_rows(repo.get_samples(eid))

    _separator("EXPERIMENTS – Update end_date")
    repo.update(eid, end_date="2025-12-31")
    print(f"  Updated experiment_id={eid}:", repo.get(eid))

    return eid


def demo_results(conn, experiment_id: int, sequence_id: int) -> int:
    """Create / read / update a result; return new id."""
    repo = ResultCRUD(conn)

    _separator("RESULTS – Create")
    rid = repo.create(experiment_id, sequence_id, "DEMO", "Score: 42; demo result")
    print(f"  Inserted result_id={rid}")

    _separator("RESULTS – Read by experiment")
    _print_rows(repo.get_by_experiment(experiment_id))

    _separator("RESULTS – Update")
    repo.update(rid, result_data="Score: 99; updated demo result")
    print(f"  Updated result_id={rid}:", repo.get(rid))

    return rid


def demo_cleanup(conn, researcher_id, sample_id, sequence_id, experiment_id, result_id) -> None:
    """Delete all demo rows (in dependency order)."""
    _separator("CLEANUP – Delete demo rows")
    ResultCRUD(conn).delete(result_id)
    ExperimentCRUD(conn).delete(experiment_id)  # cascades results
    SequenceCRUD(conn).delete(sequence_id)
    SampleCRUD(conn).delete(sample_id)
    ResearcherCRUD(conn).delete(researcher_id)
    print("  All demo rows removed.")


# ---------------------------------------------------------------------------
# Entry-point
# ---------------------------------------------------------------------------

def main() -> None:
    print("╔══════════════════════════════════════════════════╗")
    print("║        DNA Project – Database Interface          ║")
    print("╚══════════════════════════════════════════════════╝")

    config = DatabaseConfig()
    print(f"\nConnecting to {config.user}@{config.host}:{config.port}/{config.database} …")

    try:
        conn = get_connection(config)
    except Exception as exc:  # noqa: BLE001
        print(f"\n[ERROR] {exc}", file=sys.stderr)
        print(
            "Ensure MySQL is running and the following environment variables "
            "are set (or use the defaults):\n"
            "  DNA_DB_HOST, DNA_DB_PORT, DNA_DB_USER, DNA_DB_PASSWORD, DNA_DB_NAME",
            file=sys.stderr,
        )
        sys.exit(1)

    print("Connected ✓\n")

    try:
        rid  = demo_researchers(conn)
        sid  = demo_samples(conn, rid)
        seqid = demo_sequences(conn, sid)
        eid  = demo_experiments(conn, rid, sid)
        resid = demo_results(conn, eid, seqid)
        demo_cleanup(conn, rid, sid, seqid, eid, resid)
    finally:
        conn.close()

    _separator()
    print("Demo complete.")


if __name__ == "__main__":
    main()
