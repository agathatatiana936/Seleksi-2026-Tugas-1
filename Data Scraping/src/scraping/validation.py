from __future__ import annotations

from collections import Counter
from typing import Any

from .entity_builder import ENTITY_KEYS


def _issue(
    severity: str,
    entity: str,
    record_key: str | None,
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

    for entity, key_fields in ENTITY_KEYS.items():
        keys = [
            tuple(record.get(field) for field in key_fields)
            for record in bundle[entity]
        ]
        for key, count in Counter(keys).items():
            if any(value in (None, "") for value in key):
                issues.append(
                    _issue("error", entity, str(key), "Primary key kosong.")
                )
            if count > 1:
                issues.append(
                    _issue(
                        "error", entity, str(key),
                        f"Primary key muncul {count} kali."
                    )
                )

    ids = {
        "collections": {item["collection_id"] for item in bundle["collections"]},
        "subjects": {item["subject_id"] for item in bundle["subjects"]},
        "artists": {item["artist_id"] for item in bundle["artists"]},
        "locations": {item["location_id"] for item in bundle["locations"]},
        "venues": {item["venue_id"] for item in bundle["venues"]},
        "concerts": {item["concert_id"] for item in bundle["concerts"]},
        "contributors": {
            item["contributor_id"] for item in bundle["contributors"]
        },
        "media_types": {
            item["media_type_id"] for item in bundle["media_types"]
        },
        "recordings": {
            item["recording_id"] for item in bundle["recordings"]
        },
        "scraping_batches": {
            item["scraping_batch_id"] for item in bundle["scraping_batches"]
        },
    }

    def require(
        entity: str,
        record: dict[str, Any],
        field: str,
        target: str,
        *,
        nullable: bool = False,
    ) -> None:
        value = record.get(field)
        if value is None and nullable:
            return
        if value not in ids[target]:
            issues.append(
                _issue(
                    "error",
                    entity,
                    str(next(iter(record.values()), None)),
                    f"{field} tidak ditemukan pada {target}.json.",
                )
            )

    for row in bundle["collection_subjects"]:
        require("collection_subjects", row, "collection_id", "collections")
        require("collection_subjects", row, "subject_id", "subjects")

    for row in bundle["venues"]:
        require("venues", row, "location_id", "locations", nullable=True)

    for row in bundle["concerts"]:
        require("concerts", row, "artist_id", "artists")
        require("concerts", row, "venue_id", "venues")

    for row in bundle["recordings"]:
        require("recordings", row, "collection_id", "collections")
        require("recordings", row, "artist_id", "artists", nullable=True)
        require("recordings", row, "concert_id", "concerts", nullable=True)
        require("recordings", row, "media_type_id", "media_types", nullable=True)

    for row in bundle["recording_contributors"]:
        require("recording_contributors", row, "recording_id", "recordings")
        require(
            "recording_contributors", row,
            "contributor_id", "contributors"
        )

    for row in bundle["recording_subjects"]:
        require("recording_subjects", row, "recording_id", "recordings")
        require("recording_subjects", row, "subject_id", "subjects")

    for row in bundle["recording_statistics"]:
        require("recording_statistics", row, "recording_id", "recordings")
        require(
            "recording_statistics", row,
            "scraping_batch_id", "scraping_batches"
        )
        for field in (
            "view_count", "favorite_count", "review_count", "download_count"
        ):
            value = row.get(field)
            if value is not None and value < 0:
                issues.append(
                    _issue(
                        "error", "recording_statistics",
                        row.get("recording_statistic_id"),
                        f"{field} tidak boleh negatif."
                    )
                )

    for row in bundle["scraping_batches"]:
        require("scraping_batches", row, "collection_id", "collections")

    for row in bundle["scraping_batch_items"]:
        require(
            "scraping_batch_items", row,
            "scraping_batch_id", "scraping_batches"
        )
        require(
            "scraping_batch_items", row, "recording_id", "recordings"
        )

    for row in bundle["parsing_issues"]:
        require("parsing_issues", row, "recording_id", "recordings")

    recording_count = len(bundle["recordings"])
    if recording_count == 0:
        issues.append(
            _issue(
                "error", "recordings", None,
                "Tidak ada item collection yang berhasil diekstrak."
            )
        )
    else:
        unparsed_count = len(bundle["unparsed_items"])
        if unparsed_count / recording_count > 0.40:
            issues.append(
                _issue(
                    "warning", "recordings", None,
                    f"{unparsed_count}/{recording_count} recording tidak "
                    "berhasil diparsing penuh menjadi concert."
                )
            )

    if len(bundle["collections"]) != 1:
        issues.append(
            _issue(
                "error", "collections", None,
                "Scraper harus menghasilkan tepat satu collection."
            )
        )
    if len(bundle["scraping_batches"]) != 1:
        issues.append(
            _issue(
                "error", "scraping_batches", None,
                "Satu proses run harus menghasilkan tepat satu batch."
            )
        )

    return issues
