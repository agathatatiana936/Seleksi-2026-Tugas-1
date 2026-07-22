from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any

from .config import SOURCE_COLLECTION_URL
from .utils import (
    canonical_collection_name,
    canonical_item_url,
    normalize_text,
    parse_recording_title,
    stable_id,
)


@dataclass
class PipelineResult:
    bundle: dict[str, list[dict[str, Any]]]
    report: dict[str, Any]
    changes: dict[str, Any]
    rejected_records: list[dict[str, Any]]


def _location_key(record: dict[str, Any]) -> tuple[str, str, str] | None:
    city = normalize_text(record.get("city"))
    region = normalize_text(record.get("state_or_region"))
    country = normalize_text(record.get("country"))

    if not any((city, region, country)):
        return None

    return (
        (city or "").casefold(),
        (region or "").casefold(),
        (country or "").casefold(),
    )


def _display_location(
    key: tuple[str, str, str],
    parsed_records: list[dict[str, Any]],
) -> dict[str, Any]:
    for record in parsed_records:
        candidate_key = _location_key(record)
        if candidate_key == key:
            city = normalize_text(record.get("city"))
            region = normalize_text(record.get("state_or_region"))
            country = normalize_text(record.get("country"))
            return {
                "city": city,
                "state_or_region": region,
                "country": country,
            }

    raise RuntimeError("Location display value tidak ditemukan.")


def build_clean_bundle(
    raw_items: list[dict[str, Any]],
    source_collections: list[dict[str, Any]],
    *,
    input_snapshots: dict[str, list[dict[str, Any]]] | None = None,
) -> PipelineResult:
    if not isinstance(raw_items, list):
        raise TypeError("raw_collection_items.json harus berisi JSON array.")
    if not isinstance(source_collections, list) or not source_collections:
        raise ValueError("collections.json harus berisi minimal satu record.")

    source_collection = source_collections[0]
    source_url = (
        normalize_text(source_collection.get("source_url"))
        or SOURCE_COLLECTION_URL
    )
    collection_identifier = (
        normalize_text(source_collection.get("collection_identifier"))
        or "DeadAndCompany"
    )
    collection_name = canonical_collection_name(
        collection_identifier,
        source_collection.get("collection_name"),
    )
    scraped_at = normalize_text(source_collection.get("scraped_at"))

    collection_id = stable_id("collection", collection_identifier)

    parsed_records: list[dict[str, Any]] = []
    rejected_records: list[dict[str, Any]] = []

    artist_alias_counter: Counter[tuple[str, str]] = Counter()
    venue_alias_counter: Counter[tuple[str, str]] = Counter()

    for raw_item in raw_items:
        parsed = parse_recording_title(raw_item.get("title"))
        parsed["archive_identifier"] = normalize_text(
            raw_item.get("archive_identifier")
        )
        parsed["item_url"] = normalize_text(raw_item.get("item_url"))
        parsed["page_position"] = raw_item.get("page_position")
        parsed["scraped_at"] = scraped_at
        parsed["source_url"] = source_url

        if (
            parsed["parse_status"] != "parsed"
            or parsed["archive_identifier"] is None
            or parsed["artist_name"] is None
            or parsed["venue_name"] is None
            or parsed["event_date"] is None
        ):
            rejected_records.append(
                {
                    "archive_identifier": parsed.get("archive_identifier"),
                    "title": parsed.get("source_title"),
                    "parse_status": parsed.get("parse_status"),
                    "parse_note": parsed.get("parse_note"),
                }
            )
            continue

        raw_artist = parsed["raw_artist_name"]
        clean_artist = parsed["artist_name"]
        if (
            raw_artist
            and clean_artist
            and raw_artist.casefold() != clean_artist.casefold()
        ):
            artist_alias_counter[(raw_artist, clean_artist)] += 1

        raw_venue = parsed["raw_venue_text"]
        clean_venue = parsed["venue_name"]
        if (
            raw_venue
            and clean_venue
            and raw_venue.casefold() != clean_venue.casefold()
        ):
            venue_alias_counter[(raw_venue, clean_venue)] += 1

        parsed_records.append(parsed)

    # lokasi
    location_keys = {
        key
        for record in parsed_records
        if (key := _location_key(record)) is not None
    }

    locations: list[dict[str, Any]] = []
    location_id_by_key: dict[tuple[str, str, str], str] = {}

    for key in sorted(location_keys):
        display = _display_location(key, parsed_records)
        location_id = stable_id(
            "location",
            display["city"],
            display["state_or_region"],
            display["country"],
        )
        location_id_by_key[key] = location_id
        locations.append(
            {
                "location_id": location_id,
                "city": display["city"],
                "state_or_region": display["state_or_region"],
                "country": display["country"],
                "source_collection_url": source_url,
            }
        )

    # artists
    artist_names = sorted(
        {
            record["artist_name"]
            for record in parsed_records
        },
        key=str.casefold,
    )
    artist_id_by_name = {
        name.casefold(): stable_id("artist", name)
        for name in artist_names
    }

    artists = [
        {
            "artist_id": artist_id_by_name[name.casefold()],
            "artist_name": name,
            "source_collection_url": source_url,
        }
        for name in artist_names
    ]

    # Venues
    venue_records: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in parsed_records:
        venue_records[record["venue_name"].casefold()].append(record)

    venues: list[dict[str, Any]] = []
    venue_id_by_name: dict[str, str] = {}
    location_propagations: list[dict[str, Any]] = []
    conflicting_locations: list[dict[str, Any]] = []

    for folded_name, records in sorted(venue_records.items()):
        canonical_name = records[0]["venue_name"]

        candidate_keys = [
            key
            for record in records
            if (key := _location_key(record)) is not None
        ]
        counts = Counter(candidate_keys)
        selected_location_key = (
            counts.most_common(1)[0][0]
            if counts
            else None
        )

        if len(counts) > 1:
            conflicting_locations.append(
                {
                    "venue_name": canonical_name,
                    "location_candidates": [
                        {
                            "location_key": list(key),
                            "record_count": count,
                        }
                        for key, count in counts.items()
                    ],
                }
            )

        location_id = (
            location_id_by_key[selected_location_key]
            if selected_location_key is not None
            else None
        )

        known_count = len(candidate_keys)
        missing_count = len(records) - known_count
        if location_id and missing_count:
            location_propagations.append(
                {
                    "venue_name": canonical_name,
                    "location_id": location_id,
                    "records_with_explicit_location": known_count,
                    "records_receiving_propagated_location": missing_count,
                }
            )

        venue_id = stable_id(
            "venue",
            canonical_name,
            location_id,
        )
        venue_id_by_name[folded_name] = venue_id
        venues.append(
            {
                "venue_id": venue_id,
                "venue_name": canonical_name,
                "location_id": location_id,
                "source_collection_url": source_url,
            }
        )

    venues.sort(key=lambda item: item["venue_name"].casefold())

    # concerts dan recordings
    grouped_concerts: dict[
        tuple[str, str, str],
        list[dict[str, Any]],
    ] = defaultdict(list)

    for record in parsed_records:
        artist_id = artist_id_by_name[record["artist_name"].casefold()]
        venue_id = venue_id_by_name[record["venue_name"].casefold()]
        key = (artist_id, venue_id, record["event_date"])
        grouped_concerts[key].append(record)

    concerts: list[dict[str, Any]] = []
    concert_id_by_key: dict[tuple[str, str, str], str] = {}
    merged_concert_groups: list[dict[str, Any]] = []

    for key, records in grouped_concerts.items():
        artist_id, venue_id, event_date = key
        concert_id = stable_id(
            "concert",
            artist_id,
            venue_id,
            event_date,
        )
        concert_id_by_key[key] = concert_id

        source_titles = sorted(
            {
                record["source_title"]
                for record in records
                if record.get("source_title")
            }
        )

        concerts.append(
            {
                "concert_id": concert_id,
                "artist_id": artist_id,
                "venue_id": venue_id,
                "event_date": event_date,
                "title_source": source_titles[0] if source_titles else None,
                "source_collection_url": source_url,
            }
        )

        if len(records) > 1 or len(source_titles) > 1:
            merged_concert_groups.append(
                {
                    "concert_id": concert_id,
                    "event_date": event_date,
                    "recording_count": len(records),
                    "source_title_variants": source_titles,
                }
            )

    concerts.sort(
        key=lambda item: (
            item["event_date"],
            item["venue_id"],
        )
    )

    recordings: list[dict[str, Any]] = []
    seen_identifiers: set[str] = set()

    for record in sorted(
        parsed_records,
        key=lambda item: (
            item.get("page_position")
            if isinstance(item.get("page_position"), int)
            else 10**9
        ),
    ):
        identifier = record["archive_identifier"]
        folded_identifier = identifier.casefold()

        if folded_identifier in seen_identifiers:
            rejected_records.append(
                {
                    "archive_identifier": identifier,
                    "title": record.get("source_title"),
                    "parse_status": "duplicate_identifier",
                    "parse_note": (
                        "archive_identifier duplikat secara case-insensitive."
                    ),
                }
            )
            continue

        seen_identifiers.add(folded_identifier)

        artist_id = artist_id_by_name[record["artist_name"].casefold()]
        venue_id = venue_id_by_name[record["venue_name"].casefold()]
        concert_key = (artist_id, venue_id, record["event_date"])
        concert_id = concert_id_by_key[concert_key]

        recordings.append(
            {
                "recording_id": stable_id("recording", identifier),
                "archive_identifier": identifier,
                "collection_id": collection_id,
                "concert_id": concert_id,
                "title": record["source_title"],
                "item_url": canonical_item_url(identifier),
                "source_url": source_url,
                "scraped_at": scraped_at,
            }
        )

    collections = [
        {
            "collection_id": collection_id,
            "collection_identifier": collection_identifier,
            "collection_name": collection_name,
            "source_url": source_url,
            "scraped_at": scraped_at,
        }
    ]

    bundle = {
        "collections": collections,
        "artists": artists,
        "locations": locations,
        "venues": venues,
        "concerts": concerts,
        "recordings": recordings,
    }

    snapshot_counts = {
        entity: len(records)
        for entity, records in (input_snapshots or {}).items()
        if isinstance(records, list)
    }
    output_counts = {
        entity: len(records)
        for entity, records in bundle.items()
    }

    null_location_venues = sum(
        venue["location_id"] is None
        for venue in venues
    )

    report = {
        "status": "preprocessed",
        "source_url": source_url,
        "input_counts": {
            "raw_collection_items": len(raw_items),
            **snapshot_counts,
        },
        "output_counts": output_counts,
        "rejected_record_count": len(rejected_records),
        "transformations": {
            "artist_rows_collapsed": max(
                0,
                snapshot_counts.get("artists", len(artists)) - len(artists),
            ),
            "venue_rows_collapsed": max(
                0,
                snapshot_counts.get("venues", len(venues)) - len(venues),
            ),
            "concert_rows_collapsed": max(
                0,
                snapshot_counts.get("concerts", len(concerts))
                - len(concerts),
            ),
            "recording_rows_removed": max(
                0,
                snapshot_counts.get("recordings", len(recordings))
                - len(recordings),
            ),
            "venue_alias_rule_count": len(venue_alias_counter),
            "artist_alias_rule_count": len(artist_alias_counter),
            "venue_location_propagation_count": len(
                location_propagations
            ),
        },
        "data_quality": {
            "venues_without_location": null_location_venues,
            "venues_with_location": len(venues) - null_location_venues,
            "merged_concert_group_count": len(merged_concert_groups),
            "conflicting_venue_location_count": len(
                conflicting_locations
            ),
        },
        "preprocessing_steps": [
            "unicode_nfkc_normalization",
            "whitespace_normalization",
            "missing_value_to_null",
            "artist_alias_normalization",
            "venue_alias_normalization",
            "venue_location_parsing",
            "known_location_propagation_within_same_canonical_venue",
            "iso_date_validation",
            "deterministic_id_regeneration",
            "artist_venue_concert_deduplication",
            "foreign_key_remapping",
            "redundant_field_removal",
            "referential_integrity_validation",
        ],
        "removed_redundant_or_empty_fields": {
            "collections": [
                "page_title",
                "description",
                "reported_item_count",
                "extracted_recording_count",
            ],
            "concerts": [
                "event_year",
                "event_month",
                "event_day",
                "recording_count",
            ],
            "recordings": [
                "artist_id",
                "media_type_id",
                "thumbnail_url",
                "upload_date_text",
                "page_position",
                "parse_status",
                "parse_note",
                "raw_card_text",
            ],
            "venues": [
                "venue_full_text",
            ],
        },
    }

    changes = {
        "collection_correction": {
            "before": normalize_text(
                source_collection.get("collection_name")
            ),
            "after": collection_name,
        },
        "artist_aliases_applied": [
            {
                "raw_value": raw_value,
                "canonical_value": canonical_value,
                "record_count": count,
            }
            for (raw_value, canonical_value), count
            in sorted(artist_alias_counter.items())
        ],
        "venue_aliases_applied": [
            {
                "raw_value": raw_value,
                "canonical_value": canonical_value,
                "record_count": count,
            }
            for (raw_value, canonical_value), count
            in sorted(venue_alias_counter.items())
        ],
        "location_propagations": location_propagations,
        "conflicting_venue_locations": conflicting_locations,
        "merged_concert_groups": sorted(
            merged_concert_groups,
            key=lambda item: (
                item["event_date"],
                item["concert_id"],
            ),
        ),
    }

    return PipelineResult(
        bundle=bundle,
        report=report,
        changes=changes,
        rejected_records=rejected_records,
    )
