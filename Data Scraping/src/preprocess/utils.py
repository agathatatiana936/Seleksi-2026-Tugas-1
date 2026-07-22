from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .rules import (
    ARTIST_ALIASES,
    COLLECTION_NAME_ALIASES,
    MISSING_TEXT_VALUES,
    SPECIAL_LOCATION_RULES,
    VENUE_ALIASES,
)


TITLE_PATTERN = re.compile(
    r"^(?P<artist>.+?)\s+Live\s+at\s+(?P<venue>.+?)\s+"
    r"on\s+(?P<date>\d{4}-\d{2}-\d{2})$",
    flags=re.IGNORECASE,
)


def normalize_text(value: Any) -> str | None:
    if value is None:
        return None

    text = unicodedata.normalize("NFKC", str(value))
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()

    if text.casefold() in MISSING_TEXT_VALUES:
        return None

    return text or None


def stable_id(prefix: str, *parts: Any, length: int = 20) -> str:
    normalized_parts = [
        (normalize_text(part) or "").casefold()
        for part in parts
    ]
    payload = "\x1f".join(normalized_parts)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:length]
    return f"{prefix}_{digest}"


def read_json(path: Path, *, required: bool = True) -> Any:
    if not path.exists():
        if required:
            raise FileNotFoundError(f"File input tidak ditemukan: {path}")
        return None

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON tidak valid pada {path}: {exc}") from exc


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temporary_path.replace(path)


def canonical_collection_name(
    identifier: Any,
    fallback_name: Any,
) -> str:
    normalized_identifier = normalize_text(identifier)
    if normalized_identifier:
        mapped = COLLECTION_NAME_ALIASES.get(
            normalized_identifier.casefold()
        )
        if mapped:
            return mapped

    return normalize_text(fallback_name) or "Unknown Collection"


def canonical_artist_name(value: Any) -> str | None:
    text = normalize_text(value)
    if text is None:
        return None
    return ARTIST_ALIASES.get(text.casefold(), text)


def canonical_venue_name(value: Any) -> str | None:
    text = normalize_text(value)
    if text is None:
        return None
    return VENUE_ALIASES.get(text.casefold(), text)


def parse_recording_title(title: Any) -> dict[str, Any]:
    normalized_title = normalize_text(title)

    result = {
        "source_title": normalized_title,
        "raw_artist_name": None,
        "artist_name": None,
        "raw_venue_text": None,
        "venue_name": None,
        "city": None,
        "state_or_region": None,
        "country": None,
        "event_date": None,
        "parse_status": "unparsed",
        "parse_note": None,
    }

    if normalized_title is None:
        result["parse_note"] = "Judul kosong."
        return result

    match = TITLE_PATTERN.match(normalized_title)
    if match is None:
        result["parse_note"] = (
            "Judul tidak mengikuti pola "
            "'Artist Live at Venue on YYYY-MM-DD'."
        )
        return result

    raw_artist = normalize_text(match.group("artist"))
    raw_venue = normalize_text(match.group("venue"))
    event_date = match.group("date")

    location = split_venue_location(raw_venue)

    result.update(
        {
            "raw_artist_name": raw_artist,
            "artist_name": canonical_artist_name(raw_artist),
            "raw_venue_text": raw_venue,
            "venue_name": canonical_venue_name(
                location["venue_name"]
            ),
            "city": location["city"],
            "state_or_region": location["state_or_region"],
            "country": location["country"],
            "event_date": event_date,
            "parse_status": "parsed",
            "parse_note": None,
            "location_parse_status": location["parse_status"],
        }
    )
    return result


def split_venue_location(value: Any) -> dict[str, Any]:
    raw = normalize_text(value)

    result = {
        "venue_name": raw,
        "city": None,
        "state_or_region": None,
        "country": None,
        "parse_status": "venue_only",
    }

    if raw is None:
        result["parse_status"] = "missing"
        return result

    special = SPECIAL_LOCATION_RULES.get(raw.casefold())
    if special:
        return dict(special)

    parts = [
        normalize_text(part)
        for part in raw.split(",")
    ]
    parts = [part for part in parts if part]

    if len(parts) >= 3:
        possible_region = parts[-1]
        if re.fullmatch(r"[A-Za-z]{2}", possible_region or ""):
            result.update(
                {
                    "venue_name": ", ".join(parts[:-2]),
                    "city": parts[-2],
                    "state_or_region": possible_region.upper(),
                    "country": None,
                    "parse_status": "city_region",
                }
            )

    return result


def validate_iso_date(value: Any) -> bool:
    text = normalize_text(value)
    if text is None:
        return False

    try:
        datetime.strptime(text, "%Y-%m-%d")
    except ValueError:
        return False

    return True


def archive_identifier_from_url(url: Any) -> str | None:
    text = normalize_text(url)
    if text is None:
        return None

    parsed = urlparse(text)
    parts = [part for part in parsed.path.split("/") if part]

    if (
        parsed.scheme == "https"
        and parsed.netloc == "archive.org"
        and len(parts) == 2
        and parts[0] == "details"
    ):
        return parts[1]

    return None


def canonical_item_url(identifier: Any) -> str:
    normalized_identifier = normalize_text(identifier)
    if normalized_identifier is None:
        raise ValueError("archive_identifier tidak boleh kosong.")

    return f"https://archive.org/details/{normalized_identifier}"
