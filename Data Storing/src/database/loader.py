from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .config import Settings
from .connection import database_connection
from .data_reader import DataBundle, load_bundle

DELETE_ORDER = ("document", "recording", "concert", "venue", "location", "artist", "collection")

def _as_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()

def _execute_rows(cursor, sql: str, rows: Iterable[tuple[Any, ...]],) -> int:
    count = 0
    for row in rows:
        cursor.execute(sql, row)
        count += 1
    return count

def clear_domain_data(cursor) -> None:
    for table_name in DELETE_ORDER:
        cursor.execute(f"DELETE FROM `{table_name}`")

def _insert_artists(cursor, bundle: DataBundle) -> int:
    sql = """
        INSERT INTO `artist` (
            artist_id,
            artist_name
        )
        VALUES (?, ?)
        ON DUPLICATE KEY UPDATE
            artist_name = VALUES(artist_name)
    """
    rows = ((row["artist_id"],row["artist_name"],)
        for row in bundle.artists
    )
    return _execute_rows(cursor, sql, rows)

def _insert_locations(cursor, bundle: DataBundle) -> int:
    sql = """
        INSERT INTO `location` (
            location_id,
            city,
            state_or_region,
            country
        )
        VALUES (?, ?, ?, ?)
        ON DUPLICATE KEY UPDATE
            city = VALUES(city),
            state_or_region = VALUES(state_or_region),
            country = VALUES(country)
    """
    rows = ((row["location_id"],row.get("city"),row.get("state_or_region"),row.get("country"),)
        for row in bundle.locations
    )
    return _execute_rows(cursor, sql, rows)


def _insert_venues(cursor, bundle: DataBundle) -> int:
    sql = """
        INSERT INTO `venue` (
            venue_id,
            location_id,
            venue_name
        )
        VALUES (?, ?, ?)
        ON DUPLICATE KEY UPDATE
            location_id = VALUES(location_id),
            venue_name = VALUES(venue_name)
    """
    rows = ((row["venue_id"],row.get("location_id"), row["venue_name"],)
        for row in bundle.venues
    )
    return _execute_rows(cursor, sql, rows)


def _insert_concerts(cursor, bundle: DataBundle) -> int:
    sql = """
        INSERT INTO `concert` (
            concert_id,
            artist_id,
            venue_id,
            event_date
        )
        VALUES (?, ?, ?, ?)
        ON DUPLICATE KEY UPDATE
            artist_id = VALUES(artist_id),
            venue_id = VALUES(venue_id),
            event_date = VALUES(event_date)
    """
    rows = ((row["concert_id"], row["artist_id"], row["venue_id"], _as_date(row["event_date"]))
        for row in bundle.concerts
    )
    return _execute_rows(cursor, sql, rows)


def _insert_collections(cursor, bundle: DataBundle) -> int:
    sql = """
        INSERT INTO `collection` (
            collection_id,
            collection_identifier,
            collection_name,
            source_url
        )
        VALUES (?, ?, ?, ?)
        ON DUPLICATE KEY UPDATE
            collection_identifier = VALUES(collection_identifier),
            collection_name = VALUES(collection_name),
            source_url = VALUES(source_url)
    """
    rows = ((row["collection_id"], row["collection_identifier"], row["collection_name"], row["source_url"])
        for row in bundle.collections
    )
    return _execute_rows(cursor, sql, rows)


def _insert_recordings(cursor, bundle: DataBundle) -> int:
    sql = """
        INSERT INTO `recording` (
            recording_id,
            collection_id,
            archive_identifier,
            title,
            item_url
        )
        VALUES (?, ?, ?, ?, ?)
        ON DUPLICATE KEY UPDATE
            collection_id = VALUES(collection_id),
            archive_identifier = VALUES(archive_identifier),
            title = VALUES(title),
            item_url = VALUES(item_url)
    """
    rows = ((row["recording_id"], row["collection_id"], row["archive_identifier"], row["title"], row["item_url"])
        for row in bundle.recordings
    )
    return _execute_rows(cursor, sql, rows)


def _insert_documents(cursor, bundle: DataBundle) -> int:
    sql = """
        INSERT INTO `document` (
            recording_id,
            concert_id
        )
        VALUES (?, ?)
        ON DUPLICATE KEY UPDATE
            concert_id = VALUES(concert_id)
    """
    rows = ((row["recording_id"],row["concert_id"],)
        for row in bundle.documents
    )
    return _execute_rows(cursor, sql, rows)


def _database_counts(cursor) -> dict[str, int]:
    counts: dict[str, int] = {}
    for table_name in ("artist", "location", "venue", "concert", "collection", "recording", "document"):
        cursor.execute(
            f"SELECT COUNT(*) FROM `{table_name}`"
        )
        counts[table_name] = int(cursor.fetchone()[0])
    return counts


def load_data(settings: Settings, *, clear_existing: bool = False) -> dict[str, Any]:
    bundle = load_bundle(settings.data_dir)
    inserted = {
        "artist": 0,
        "location": 0,
        "venue": 0,
        "concert": 0,
        "collection": 0,
        "recording": 0,
        "document": 0,
    }

    with database_connection(settings) as connection:
        cursor = connection.cursor()

        try:
            if clear_existing:
                clear_domain_data(cursor)

            inserted["location"] = _insert_locations(cursor, bundle)
            inserted["venue"] = _insert_venues(cursor, bundle)
            inserted["artist"] = _insert_artists(cursor, bundle)
            inserted["collection"] = _insert_collections(cursor, bundle)
            inserted["concert"] = _insert_concerts(cursor, bundle)
            inserted["recording"] = _insert_recordings(cursor, bundle)
            inserted["document"] = _insert_documents(cursor, bundle)

            connection.commit()
            database_counts = _database_counts(cursor)
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()

    report = {
        "status": "loaded",
        "database": settings.database,
        "data_directory": str(settings.data_dir),
        "loaded_at": datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat(),
        "source_counts": bundle.counts(),
        "processed_rows": inserted,
        "database_counts": database_counts,
        "ignored_source_fields": [
            "scraped_at",
            "source_collection_url",
            "source_url pada recordings.json",
            "title_source",
        ],
        "document_mapping": (
            "document(recording_id, concert_id) dibentuk dari recordings.json"
        ),
    }

    settings.report_dir.mkdir(parents=True, exist_ok=True)
    report_path = settings.report_dir / "load_report.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    return report
