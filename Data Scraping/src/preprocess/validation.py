from __future__ import annotations

from collections import Counter
from typing import Any
from urllib.parse import urlparse

from .utils import normalize_text, validate_iso_date


PRIMARY_KEYS = {
    "collections": "collection_id",
    "artists": "artist_id",
    "locations": "location_id",
    "venues": "venue_id",
    "concerts": "concert_id",
    "recordings": "recording_id",
}


def _issue(
    severity: str,
    entity: str,
    record_key: Any,
    message: str,
) -> dict[str, Any]:
    return {
        "severity": severity,
        "entity": entity,
        "record_key": record_key,
        "message": message,
    }


def validate_bundle(
    bundle: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    issues: list[dict[str, Any]] = []

    for entity, primary_key in PRIMARY_KEYS.items():
        records = bundle.get(entity, [])
        values = [record.get(primary_key) for record in records]

        for value, count in Counter(values).items():
            if value in (None, ""):
                issues.append(
                    _issue(
                        "error",
                        entity,
                        value,
                        f"{primary_key} kosong.",
                    )
                )
            elif count > 1:
                issues.append(
                    _issue(
                        "error",
                        entity,
                        value,
                        f"{primary_key} muncul {count} kali.",
                    )
                )

    if len(bundle["collections"]) != 1:
        issues.append(
            _issue(
                "error",
                "collections",
                None,
                "Harus terdapat tepat satu collection.",
            )
        )

    collection_ids = {
        row["collection_id"] for row in bundle["collections"]
    }
    artist_ids = {row["artist_id"] for row in bundle["artists"]}
    location_ids = {
        row["location_id"] for row in bundle["locations"]
    }
    venue_ids = {row["venue_id"] for row in bundle["venues"]}
    concert_ids = {
        row["concert_id"] for row in bundle["concerts"]
    }

    for venue in bundle["venues"]:
        location_id = venue.get("location_id")
        if location_id is not None and location_id not in location_ids:
            issues.append(
                _issue(
                    "error",
                    "venues",
                    venue.get("venue_id"),
                    "location_id tidak ditemukan pada locations.json.",
                )
            )

    natural_concert_keys = []
    for concert in bundle["concerts"]:
        concert_id = concert.get("concert_id")

        if concert.get("artist_id") not in artist_ids:
            issues.append(
                _issue(
                    "error",
                    "concerts",
                    concert_id,
                    "artist_id tidak ditemukan pada artists.json.",
                )
            )

        if concert.get("venue_id") not in venue_ids:
            issues.append(
                _issue(
                    "error",
                    "concerts",
                    concert_id,
                    "venue_id tidak ditemukan pada venues.json.",
                )
            )

        if not validate_iso_date(concert.get("event_date")):
            issues.append(
                _issue(
                    "error",
                    "concerts",
                    concert_id,
                    "event_date bukan tanggal ISO YYYY-MM-DD yang valid.",
                )
            )

        natural_concert_keys.append(
            (
                concert.get("artist_id"),
                concert.get("venue_id"),
                concert.get("event_date"),
            )
        )

    for key, count in Counter(natural_concert_keys).items():
        if count > 1:
            issues.append(
                _issue(
                    "error",
                    "concerts",
                    str(key),
                    "Natural key concert masih duplikat.",
                )
            )

    archive_identifiers = []
    for recording in bundle["recordings"]:
        recording_id = recording.get("recording_id")

        if recording.get("collection_id") not in collection_ids:
            issues.append(
                _issue(
                    "error",
                    "recordings",
                    recording_id,
                    "collection_id tidak ditemukan.",
                )
            )

        if recording.get("concert_id") not in concert_ids:
            issues.append(
                _issue(
                    "error",
                    "recordings",
                    recording_id,
                    "concert_id tidak ditemukan.",
                )
            )

        identifier = normalize_text(
            recording.get("archive_identifier")
        )
        archive_identifiers.append(
            identifier.casefold() if identifier else None
        )

        item_url = normalize_text(recording.get("item_url"))
        if item_url:
            parsed = urlparse(item_url)
            if not (
                parsed.scheme == "https"
                and parsed.netloc == "archive.org"
                and parsed.path.startswith("/details/")
            ):
                issues.append(
                    _issue(
                        "error",
                        "recordings",
                        recording_id,
                        "item_url bukan URL detail Internet Archive.",
                    )
                )
        else:
            issues.append(
                _issue(
                    "error",
                    "recordings",
                    recording_id,
                    "item_url kosong.",
                )
            )

    for identifier, count in Counter(archive_identifiers).items():
        if identifier is None:
            issues.append(
                _issue(
                    "error",
                    "recordings",
                    None,
                    "archive_identifier kosong.",
                )
            )
        elif count > 1:
            issues.append(
                _issue(
                    "error",
                    "recordings",
                    identifier,
                    "archive_identifier duplikat.",
                )
            )

    venue_without_location = sum(
        venue.get("location_id") is None
        for venue in bundle["venues"]
    )
    if venue_without_location:
        issues.append(
            _issue(
                "warning",
                "venues",
                None,
                f"{venue_without_location} venue tidak memiliki lokasi "
                "eksplisit pada source title. Nilai dibiarkan NULL.",
            )
        )

    if not bundle["recordings"]:
        issues.append(
            _issue(
                "error",
                "recordings",
                None,
                "Tidak ada recording bersih yang dihasilkan.",
            )
        )

    return issues
