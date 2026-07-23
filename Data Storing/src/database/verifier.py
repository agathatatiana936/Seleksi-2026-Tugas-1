from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from .config import Settings
from .connection import database_connection
from .data_reader import load_bundle

TABLES = ("artist", "location", "venue", "concert", "collection", "recording", "document")

ORPHAN_QUERIES = {
    "venue_location": """
        SELECT COUNT(*)
        FROM venue AS v
        LEFT JOIN location AS l
            ON l.location_id = v.location_id
        WHERE v.location_id IS NOT NULL
          AND l.location_id IS NULL
    """,
    "concert_artist": """
        SELECT COUNT(*)
        FROM concert AS c
        LEFT JOIN artist AS a
            ON a.artist_id = c.artist_id
        WHERE a.artist_id IS NULL
    """,
    "concert_venue": """
        SELECT COUNT(*)
        FROM concert AS c
        LEFT JOIN venue AS v
            ON v.venue_id = c.venue_id
        WHERE v.venue_id IS NULL
    """,
    "recording_collection": """
        SELECT COUNT(*)
        FROM recording AS r
        LEFT JOIN collection AS c
            ON c.collection_id = r.collection_id
        WHERE c.collection_id IS NULL
    """,
    "document_recording": """
        SELECT COUNT(*)
        FROM document AS d
        LEFT JOIN recording AS r
            ON r.recording_id = d.recording_id
        WHERE r.recording_id IS NULL
    """,
    "document_concert": """
        SELECT COUNT(*)
        FROM document AS d
        LEFT JOIN concert AS c
            ON c.concert_id = d.concert_id
        WHERE c.concert_id IS NULL
    """,
}

EXPECTED_TRIGGERS = {"trg_location_validate_bi", "trg_location_validate_bu", "trg_collection_url_bi", "trg_collection_url_bu", "trg_recording_url_bi", "trg_recording_url_bu"}

def _fetch_counts(cursor) -> dict[str, int]:
    counts: dict[str, int] = {}
    for table_name in TABLES:
        cursor.execute(
            f"SELECT COUNT(*) FROM `{table_name}`"
        )
        counts[table_name] = int(cursor.fetchone()[0])
    return counts


def _fetch_orphans(cursor) -> dict[str, int]:
    result: dict[str, int] = {}
    for name, query in ORPHAN_QUERIES.items():
        cursor.execute(query)
        result[name] = int(cursor.fetchone()[0])
    return result


def _fetch_triggers(cursor, database: str) -> list[str]:
    cursor.execute(
        """
        SELECT TRIGGER_NAME
        FROM information_schema.TRIGGERS
        WHERE TRIGGER_SCHEMA = ?
        ORDER BY TRIGGER_NAME
        """,
        (database,),
    )
    return [str(row[0]) for row in cursor.fetchall()]


def _fetch_constraints(cursor, database: str) -> list[dict[str, str]]:
    cursor.execute(
        """
        SELECT
            TABLE_NAME,
            CONSTRAINT_NAME,
            CONSTRAINT_TYPE
        FROM information_schema.TABLE_CONSTRAINTS
        WHERE CONSTRAINT_SCHEMA = ?
          AND TABLE_NAME IN (
              'artist',
              'location',
              'venue',
              'concert',
              'collection',
              'recording',
              'document'
          )
        ORDER BY TABLE_NAME, CONSTRAINT_TYPE, CONSTRAINT_NAME
        """,
        (database,),
    )
    return [
        {
            "table": str(row[0]),
            "constraint": str(row[1]),
            "type": str(row[2]),
        }
        for row in cursor.fetchall()
    ]


def _fetch_sample(cursor) -> list[dict[str, Any]]:
    cursor.execute(
        """
        SELECT
            r.recording_id,
            r.archive_identifier,
            c.event_date,
            a.artist_name,
            v.venue_name,
            l.city,
            l.state_or_region,
            l.country,
            co.collection_name
        FROM recording AS r
        JOIN collection AS co
            ON co.collection_id = r.collection_id
        JOIN document AS d
            ON d.recording_id = r.recording_id
        JOIN concert AS c
            ON c.concert_id = d.concert_id
        JOIN artist AS a
            ON a.artist_id = c.artist_id
        JOIN venue AS v
            ON v.venue_id = c.venue_id
        LEFT JOIN location AS l
            ON l.location_id = v.location_id
        ORDER BY
            c.event_date,
            r.recording_id
        LIMIT 5
        """
    )

    columns = [
        column[0]
        for column in cursor.description
    ]

    return [
        {
            column: (
                value.isoformat()
                if hasattr(value, "isoformat")
                else value
            )
            for column, value in zip(columns, row)
        }
        for row in cursor.fetchall()
    ]

def verify_database(settings: Settings, *, strict_counts: bool = True) -> dict[str, Any]:
    bundle = load_bundle(settings.data_dir)
    expected_counts = bundle.counts()

    with database_connection(settings) as connection:
        cursor = connection.cursor()

        try:
            actual_counts = _fetch_counts(cursor)
            orphan_counts = _fetch_orphans(cursor)
            triggers = _fetch_triggers(cursor, settings.database)
            constraints = _fetch_constraints(
                cursor,
                settings.database,
            )
            sample = _fetch_sample(cursor)
        finally:
            cursor.close()

    count_mismatches = {
        table: {"expected": expected_counts[table], "actual": actual_counts[table],}
        for table in TABLES
        if expected_counts[table] != actual_counts[table]
    }

    orphan_failures = {
        name: count
        for name, count in orphan_counts.items()
        if count != 0
    }

    missing_triggers = sorted(
        EXPECTED_TRIGGERS.difference(triggers)
    )

    errors: list[str] = []

    if strict_counts and count_mismatches:
        errors.append(
            f"Jumlah row tidak sesuai: {count_mismatches}"
        )

    if orphan_failures:
        errors.append(
            f"Ditemukan foreign-key orphan: {orphan_failures}"
        )

    if missing_triggers:
        errors.append(
            f"Trigger belum tersedia: {missing_triggers}"
        )

    report = {
        "status": "passed" if not errors else "failed",
        "verified_at": datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat(),
        "database": settings.database,
        "expected_counts": expected_counts,
        "actual_counts": actual_counts,
        "count_mismatches": count_mismatches,
        "orphan_counts": orphan_counts,
        "triggers": triggers,
        "missing_triggers": missing_triggers,
        "constraint_count": len(constraints),
        "constraints": constraints,
        "sample_join_rows": sample,
        "errors": errors,
    }

    settings.report_dir.mkdir(parents=True, exist_ok=True)
    report_path = settings.report_dir / "database_report.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    if errors:
        formatted = "\n".join(f"- {error}" for error in errors)
        raise RuntimeError(
            "Verifikasi database gagal:\n"
            f"{formatted}"
        )

    return report
