from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

FILE_NAMES = {
    "artists": "artists.json",
    "locations": "locations.json",
    "venues": "venues.json",
    "concerts": "concerts.json",
    "collections": "collections.json",
    "recordings": "recordings.json",
}

REQUIRED_FIELDS = {
    "artists": ("artist_id", "artist_name"),
    "locations": ("location_id", "city", "state_or_region", "country"),
    "venues": ("venue_id", "venue_name", "location_id"),
    "concerts": ("concert_id", "artist_id", "venue_id", "event_date"),
    "collections": ("collection_id", "collection_identifier", "collection_name", "source_url"),
    "recordings": ("recording_id", "archive_identifier", "collection_id", "concert_id", "title", "item_url"),
}

ID_FIELDS = {
    "artists": "artist_id",
    "locations": "location_id",
    "venues": "venue_id",
    "concerts": "concert_id",
    "collections": "collection_id",
    "recordings": "recording_id",
}

@dataclass(frozen=True)
class DataBundle:
    artists: list[dict[str, Any]]
    locations: list[dict[str, Any]]
    venues: list[dict[str, Any]]
    concerts: list[dict[str, Any]]
    collections: list[dict[str, Any]]
    recordings: list[dict[str, Any]]

    @property
    def documents(self) -> list[dict[str, str]]:
        return [
            {
                "recording_id": row["recording_id"],
                "concert_id": row["concert_id"],
            }
            for row in self.recordings
        ]

    def counts(self) -> dict[str, int]:
        return {
            "artist": len(self.artists),
            "location": len(self.locations),
            "venue": len(self.venues),
            "concert": len(self.concerts),
            "collection": len(self.collections),
            "recording": len(self.recordings),
            "document": len(self.documents),
        }

def _read_json_array(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"File data tidak ditemukan: {path}")

    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON tidak valid pada {path}: {exc}") from exc

    if not isinstance(value, list):
        raise TypeError(f"{path} harus berisi JSON array.")

    if not all(isinstance(row, dict) for row in value):
        raise TypeError(f"Semua item dalam {path} harus berupa object.")

    return value

def _check_required_fields(entity: str, rows: list[dict[str, Any]],) -> list[str]:
    issues: list[str] = []
    required = REQUIRED_FIELDS[entity]

    for index, row in enumerate(rows):
        for field in required:
            if field not in row:
                issues.append(
                    f"{entity}[{index}] tidak memiliki field {field}."
                )

    return issues

def _check_unique(entity: str, rows: list[dict[str, Any]], fields: tuple[str, ...],) -> list[str]:
    values = [
        tuple(row.get(field) for field in fields)
        for row in rows
    ]
    issues: list[str] = []

    for value, count in Counter(values).items():
        if count > 1:
            issues.append(
                f"{entity}: kombinasi {fields}={value} muncul {count} kali."
            )

    return issues

def _validate_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return False
    return True

def validate_bundle(bundle: DataBundle) -> list[str]:
    issues: list[str] = []

    entity_rows = {
        "artists": bundle.artists,
        "locations": bundle.locations,
        "venues": bundle.venues,
        "concerts": bundle.concerts,
        "collections": bundle.collections,
        "recordings": bundle.recordings,
    }

    for entity, rows in entity_rows.items():
        issues.extend(_check_required_fields(entity, rows))
        issues.extend(
            _check_unique(
                entity,
                rows,
                (ID_FIELDS[entity],),
            )
        )

    issues.extend(_check_unique("artists", bundle.artists, ("artist_name",)))
    issues.extend(_check_unique("collections", bundle.collections, ("collection_identifier",)))
    issues.extend(_check_unique("collections", bundle.collections, ("source_url",)))
    issues.extend(_check_unique("recordings", bundle.recordings, ("archive_identifier",)))
    issues.extend(_check_unique("recordings", bundle.recordings, ("item_url",)))
    issues.extend(_check_unique("concerts", bundle.concerts, ("artist_id", "venue_id", "event_date")))

    artist_ids = {row.get("artist_id") for row in bundle.artists}
    location_ids = {row.get("location_id") for row in bundle.locations}
    venue_ids = {row.get("venue_id") for row in bundle.venues}
    concert_ids = {row.get("concert_id") for row in bundle.concerts}
    collection_ids = {row.get("collection_id") for row in bundle.collections}

    for row in bundle.locations:
        if not any(
            isinstance(row.get(field), str)
            and row[field].strip()
            for field in ("city", "state_or_region", "country")
        ):
            issues.append(f"location {row.get('location_id')} tidak memiliki komponen lokasi.")

    for row in bundle.venues:
        location_id = row.get("location_id")
        if location_id is not None and location_id not in location_ids:
            issues.append(f"venue {row.get('venue_id')} memiliki location_id yang tidak ditemukan.")

    for row in bundle.concerts:
        concert_id = row.get("concert_id")

        if row.get("artist_id") not in artist_ids:
            issues.append(f"concert {concert_id} memiliki artist_id yang tidak ditemukan.")

        if row.get("venue_id") not in venue_ids:
            issues.append(f"concert {concert_id} memiliki venue_id yang tidak ditemukan.")

        if not _validate_date(row.get("event_date")):
            issues.append(f"concert {concert_id} memiliki event_date tidak valid.")

    for row in bundle.collections:
        expected_url = (
            "https://archive.org/details/"
            f"{row.get('collection_identifier')}"
        )
        if row.get("source_url") != expected_url:
            issues.append(f"collection {row.get('collection_id')} memiliki source_url yang tidak sesuai identifier.")

    for row in bundle.recordings:
        recording_id = row.get("recording_id")

        if row.get("collection_id") not in collection_ids:
            issues.append(f"recording {recording_id} memiliki collection_id yang tidak ditemukan.")

        if row.get("concert_id") not in concert_ids:
            issues.append(f"recording {recording_id} memiliki concert_id yang tidak ditemukan.")

        expected_url = (
            "https://archive.org/details/"
            f"{row.get('archive_identifier')}"
        )
        if row.get("item_url") != expected_url:
            issues.append(f"recording {recording_id} memiliki item_url yang tidak sesuai archive_identifier.")

    return issues

def load_bundle(data_dir: Path) -> DataBundle:
    raw = {
        entity: _read_json_array(data_dir / filename)
        for entity, filename in FILE_NAMES.items()
    }

    bundle = DataBundle(artists=raw["artists"], locations=raw["locations"], venues=raw["venues"], concerts=raw["concerts"], collections=raw["collections"], recordings=raw["recordings"])

    issues = validate_bundle(bundle)
    if issues:
        formatted = "\n".join(f"- {issue}" for issue in issues)
        raise ValueError(
            "Validasi processed JSON gagal:\n"
            f"{formatted}"
        )

    return bundle
