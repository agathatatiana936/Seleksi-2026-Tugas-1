from __future__ import annotations

from collections import Counter
from typing import Any

from .config import SETTINGS
from .utils import (
    clean_subjects,
    normalize_artist_name,
    normalize_text,
    parse_displayed_creator,
    parse_media_type,
    parse_recording_statistics,
    parse_recording_title,
    stable_id,
    utc_now_iso,
)


ENTITY_KEYS: dict[str, tuple[str, ...]] = {
    "collections": ("collection_id",),
    "subjects": ("subject_id",),
    "collection_subjects": ("collection_id", "subject_id"),
    "artists": ("artist_id",),
    "locations": ("location_id",),
    "venues": ("venue_id",),
    "concerts": ("concert_id",),
    "contributors": ("contributor_id",),
    "media_types": ("media_type_id",),
    "recordings": ("recording_id",),
    "recording_contributors": (
        "recording_id", "contributor_id", "contributor_role"
    ),
    "recording_subjects": ("recording_id", "subject_id"),
    "recording_statistics": ("recording_statistic_id",),
    "scraping_batches": ("scraping_batch_id",),
    "scraping_batch_items": ("scraping_batch_id", "recording_id"),
    "parsing_issues": ("parsing_issue_id",),
    "unparsed_items": ("archive_identifier",),
}


def _deduplicate(
    records: list[dict[str, Any]],
    key_fields: tuple[str, ...],
) -> list[dict[str, Any]]:
    by_key: dict[tuple[Any, ...], dict[str, Any]] = {}
    for record in records:
        key = tuple(record.get(field) for field in key_fields)
        existing = by_key.get(key)
        if existing is None:
            by_key[key] = dict(record)
            continue
        for field, value in record.items():
            if existing.get(field) in (None, "", []):
                existing[field] = value
    return list(by_key.values())


def build_relational_bundle(
    collection_header: dict[str, Any],
    raw_items: list[dict[str, Any]],
    *,
    started_at: str,
    max_items: int,
    max_scrolls: int,
    scroll_statistics: dict[str, int],
) -> dict[str, list[dict[str, Any]]]:
    observed_at = utc_now_iso()
    source_url = collection_header["source_url"]
    collection_identifier = collection_header["collection_identifier"]
    collection_id = stable_id("collection", collection_identifier)
    batch_id = stable_id("batch", source_url, started_at)

    collection = {
        "collection_id": collection_id,
        "collection_identifier": collection_identifier,
        "collection_name": normalize_text(collection_header.get("collection_name")),
        "page_title": normalize_text(collection_header.get("page_title")),
        "description": normalize_text(collection_header.get("description")),
        "reported_item_count": collection_header.get("reported_item_count"),
        "extracted_recording_count": len(raw_items),
        "source_url": source_url,
        "scraped_at": observed_at,
    }

    bundle: dict[str, list[dict[str, Any]]] = {
        entity: [] for entity in ENTITY_KEYS
    }
    bundle["collections"] = [collection]

    for subject_name in clean_subjects(collection_header.get("subjects") or []):
        subject_id = stable_id("subject", subject_name)
        bundle["subjects"].append(
            {"subject_id": subject_id, "subject_name": subject_name}
        )
        bundle["collection_subjects"].append(
            {
                "collection_id": collection_id,
                "subject_id": subject_id,
                "source_url": source_url,
            }
        )

    batch = {
        "scraping_batch_id": batch_id,
        "collection_id": collection_id,
        "source_url": source_url,
        "started_at": started_at,
        "observed_at": observed_at,
        "max_items": max_items,
        "max_scrolls": max_scrolls,
        "scrolls_performed": scroll_statistics.get("scrolls_performed"),
        "visible_item_link_count": scroll_statistics.get(
            "unique_item_links_visible"
        ),
        "extracted_item_count": len(raw_items),
    }
    bundle["scraping_batches"] = [batch]

    fallback_artist = normalize_artist_name(SETTINGS.collection_artist_name)

    for raw_item in raw_items:
        title = normalize_text(raw_item.get("title"))
        parsed = parse_recording_title(title, fallback_artist)
        archive_identifier = raw_item["archive_identifier"]
        recording_id = stable_id("recording", archive_identifier)

        artist_name = normalize_artist_name(
            parsed.get("artist_name") or fallback_artist
        )
        artist_id = stable_id("artist", artist_name) if artist_name else None
        if artist_id and artist_name:
            bundle["artists"].append(
                {
                    "artist_id": artist_id,
                    "artist_name": artist_name,
                    "source_collection_url": source_url,
                }
            )

        city = normalize_text(parsed.get("city"))
        region = normalize_text(parsed.get("state_or_region"))
        country = normalize_text(parsed.get("country"))
        location_id = None
        if city or region or country:
            location_id = stable_id("location", city, region, country)
            bundle["locations"].append(
                {
                    "location_id": location_id,
                    "city": city,
                    "state_or_region": region,
                    "country": country,
                    "parse_status": parsed.get("location_parse_status"),
                    "source_collection_url": source_url,
                }
            )

        venue_name = normalize_text(parsed.get("venue_name"))
        venue_full_text = normalize_text(parsed.get("venue_full_text"))
        venue_id = None
        if venue_name:
            venue_id = stable_id("venue", venue_name, location_id)
            bundle["venues"].append(
                {
                    "venue_id": venue_id,
                    "venue_name": venue_name,
                    "venue_full_text": venue_full_text,
                    "location_id": location_id,
                    "source_collection_url": source_url,
                }
            )

        event_date = normalize_text(parsed.get("event_date"))
        concert_id = None
        if artist_id and venue_id and event_date:
            concert_id = stable_id(
                "concert", artist_id, venue_id, event_date
            )
            bundle["concerts"].append(
                {
                    "concert_id": concert_id,
                    "artist_id": artist_id,
                    "venue_id": venue_id,
                    "event_date": event_date,
                    "event_year": parsed.get("event_year"),
                    "event_month": parsed.get("event_month"),
                    "event_day": parsed.get("event_day"),
                    "title_source": title,
                    "source_collection_url": source_url,
                }
            )

        attributes = raw_item.get("card_attributes") or {}
        media_type_name = parse_media_type(
            raw_item.get("media_type_text"),
            attributes.get("data-mediatype"),
            attributes.get("mediatype"),
            raw_item.get("raw_card_text"),
        )
        media_type_id = None
        if media_type_name:
            media_type_id = stable_id("media_type", media_type_name)
            bundle["media_types"].append(
                {
                    "media_type_id": media_type_id,
                    "media_type_name": media_type_name,
                }
            )

        contributor_name = parse_displayed_creator(
            raw_item.get("displayed_creator_text"),
            raw_item.get("raw_lines") or [],
        )
        contributor_id = None
        if contributor_name:
            contributor_id = stable_id("contributor", contributor_name)
            bundle["contributors"].append(
                {
                    "contributor_id": contributor_id,
                    "contributor_name": contributor_name,
                    "source_collection_url": source_url,
                }
            )
            bundle["recording_contributors"].append(
                {
                    "recording_id": recording_id,
                    "contributor_id": contributor_id,
                    "contributor_role": "displayed_creator",
                    "source_url": source_url,
                }
            )

        statistics = parse_recording_statistics(
            raw_item.get("statistics_text"),
            raw_item.get("raw_card_text"),
            " | ".join(raw_item.get("raw_lines") or []),
        )

        recording = {
            "recording_id": recording_id,
            "archive_identifier": archive_identifier,
            "collection_id": collection_id,
            "artist_id": artist_id,
            "concert_id": concert_id,
            "media_type_id": media_type_id,
            "title": title,
            "item_url": raw_item.get("item_url"),
            "thumbnail_url": raw_item.get("thumbnail_url"),
            "upload_date_text": normalize_text(raw_item.get("upload_date_text")),
            "page_position": raw_item.get("page_position"),
            "parse_status": parsed.get("parse_status"),
            "parse_note": parsed.get("parse_note"),
            "raw_card_text": raw_item.get("raw_card_text"),
            "source_url": source_url,
            "scraped_at": observed_at,
        }
        bundle["recordings"].append(recording)

        if any(value is not None for value in statistics.values()):
            bundle["recording_statistics"].append(
                {
                    "recording_statistic_id": stable_id(
                        "recording_stat", recording_id, batch_id
                    ),
                    "recording_id": recording_id,
                    "scraping_batch_id": batch_id,
                    **statistics,
                    "observed_at": observed_at,
                    "source_url": source_url,
                }
            )

        for subject_name in clean_subjects(raw_item.get("subjects") or []):
            subject_id = stable_id("subject", subject_name)
            bundle["subjects"].append(
                {"subject_id": subject_id, "subject_name": subject_name}
            )
            bundle["recording_subjects"].append(
                {
                    "recording_id": recording_id,
                    "subject_id": subject_id,
                    "source_url": source_url,
                }
            )

        bundle["scraping_batch_items"].append(
            {
                "scraping_batch_id": batch_id,
                "recording_id": recording_id,
                "page_position": raw_item.get("page_position"),
                "parse_status": parsed.get("parse_status"),
                "extracted_at": observed_at,
            }
        )

        if parsed.get("parse_status") != "parsed":
            issue_id = stable_id(
                "parsing_issue", recording_id, "title_pattern"
            )
            bundle["parsing_issues"].append(
                {
                    "parsing_issue_id": issue_id,
                    "recording_id": recording_id,
                    "field_name": "title",
                    "raw_value": title,
                    "issue_type": "unrecognized_or_partial_title_pattern",
                    "issue_message": parsed.get("parse_note"),
                    "detected_at": observed_at,
                }
            )
            bundle["unparsed_items"].append(
                {
                    "archive_identifier": archive_identifier,
                    "recording_id": recording_id,
                    "title": title,
                    "item_url": raw_item.get("item_url"),
                    "parse_status": parsed.get("parse_status"),
                    "parse_note": parsed.get("parse_note"),
                    "detected_event_date": event_date,
                    "source_url": source_url,
                }
            )

    for entity, keys in ENTITY_KEYS.items():
        bundle[entity] = _deduplicate(bundle[entity], keys)

    recording_count_by_concert = Counter(
        item["concert_id"]
        for item in bundle["recordings"]
        if item.get("concert_id")
    )
    for concert in bundle["concerts"]:
        concert["recording_count"] = recording_count_by_concert[
            concert["concert_id"]
        ]

    sort_config = {
        "subjects": lambda item: (item.get("subject_name") or "").casefold(),
        "artists": lambda item: (item.get("artist_name") or "").casefold(),
        "locations": lambda item: (
            item.get("country") or "", item.get("state_or_region") or "",
            item.get("city") or ""
        ),
        "venues": lambda item: (item.get("venue_name") or "").casefold(),
        "concerts": lambda item: (
            item.get("event_date") or "9999-99-99",
            item.get("venue_id") or "",
        ),
        "contributors": lambda item: (
            item.get("contributor_name") or ""
        ).casefold(),
        "recordings": lambda item: (
            item.get("page_position") or 10**9,
            item.get("archive_identifier") or "",
        ),
    }
    for entity, key_function in sort_config.items():
        bundle[entity].sort(key=key_function)

    return bundle
