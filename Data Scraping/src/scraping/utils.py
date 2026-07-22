from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import urlparse


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def normalize_text(value: Any) -> str | None:
    if value is None:
        return None

    text = unicodedata.normalize("NFKC", str(value))
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text or None


def normalize_artist_name(value: Any) -> str | None:
    text = normalize_text(value)
    if text is None:
        return None

    aliases = {
        "dead and company": "Dead & Company",
        "dead & company": "Dead & Company",
        "deadandcompany": "Dead & Company",
    }
    return aliases.get(text.casefold(), text)


def normalize_subject_name(value: Any) -> str | None:
    text = normalize_text(value)
    if text is None:
        return None
    text = re.sub(r"^(?:subject|topic|tag)\s*:\s*", "", text, flags=re.I)
    return normalize_text(text)


def stable_id(prefix: str, *parts: Any, length: int = 20) -> str:
    cleaned = [normalize_text(part) or "" for part in parts]
    raw = "\x1f".join(part.casefold() for part in cleaned)
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:length]
    return f"{prefix}_{digest}"


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temporary_path.replace(path)


def read_single_url(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"File URL tidak ditemukan: {path}")

    values = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if line and not line.startswith("#"):
            values.append(line)

    if not values:
        raise ValueError(f"Tidak ada URL aktif pada {path}.")
    if len(values) != 1:
        raise ValueError(
            f"{path} harus berisi tepat satu URL aktif; ditemukan {len(values)}."
        )

    validate_collection_url(values[0])
    return values[0]


def validate_collection_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.netloc != "archive.org":
        raise ValueError("URL harus menggunakan HTTPS dan domain archive.org.")

    parts = [part for part in parsed.path.split("/") if part]
    if len(parts) != 2 or parts[0] != "details":
        raise ValueError(
            "URL harus berbentuk https://archive.org/details/<identifier>."
        )
    if parts[1] in {"", "control", "report"}:
        raise ValueError("Identifier collection tidak valid.")


def archive_identifier_from_url(url: str) -> str | None:
    parsed = urlparse(url)
    parts = [part for part in parsed.path.split("/") if part]
    if len(parts) != 2 or parts[0] != "details":
        return None
    return parts[1]


DATE_PATTERN = re.compile(r"(?P<date>\d{4}-\d{2}-\d{2})")

TITLE_PATTERNS = (
    re.compile(
        r"^(?P<artist>.+?)\s+Live\s+at\s+(?P<venue_location>.+?)\s+"
        r"on\s+(?P<date>\d{4}-\d{2}-\d{2})(?:\s.*)?$",
        flags=re.IGNORECASE,
    ),
    re.compile(
        r"^(?P<artist>.+?)\s+Live\s*@\s*(?P<venue_location>.+?)\s+"
        r"(?:on\s+)?(?P<date>\d{4}-\d{2}-\d{2})(?:\s.*)?$",
        flags=re.IGNORECASE,
    ),
    re.compile(
        r"^(?P<artist>.+?)\s+at\s+(?P<venue_location>.+?)\s+"
        r"(?P<date>\d{4}-\d{2}-\d{2})(?:\s.*)?$",
        flags=re.IGNORECASE,
    ),
)


def split_venue_location(value: Any) -> dict[str, str | None]:
    raw = normalize_text(value)
    result = {
        "venue_name": raw,
        "venue_full_text": raw,
        "city": None,
        "state_or_region": None,
        "country": None,
        "location_parse_status": "not_available",
    }
    if raw is None:
        return result

    parts = [normalize_text(part) for part in raw.split(",")]
    parts = [part for part in parts if part]

    if len(parts) >= 4:
        result["venue_name"] = ", ".join(parts[:-3])
        result["city"] = parts[-3]
        result["state_or_region"] = parts[-2]
        result["country"] = parts[-1]
        result["location_parse_status"] = "city_region_country"
    elif len(parts) == 3:
        result["venue_name"] = parts[0]
        result["city"] = parts[1]
        result["state_or_region"] = parts[2]
        result["location_parse_status"] = "city_region"

    return result


def parse_recording_title(
    title: Any,
    fallback_artist_name: str | None,
) -> dict[str, Any]:
    """Parse judul item menjadi artis, venue/lokasi, dan tanggal konser."""

    cleaned_title = normalize_text(title)
    fallback_artist = normalize_artist_name(fallback_artist_name)
    result: dict[str, Any] = {
        "artist_name": fallback_artist,
        "venue_name": None,
        "venue_full_text": None,
        "city": None,
        "state_or_region": None,
        "country": None,
        "location_parse_status": "not_available",
        "event_date": None,
        "event_year": None,
        "event_month": None,
        "event_day": None,
        "parse_status": "unparsed",
        "parse_note": None,
    }

    if cleaned_title is None:
        result["parse_note"] = "Judul item kosong."
        return result

    for pattern in TITLE_PATTERNS:
        match = pattern.match(cleaned_title)
        if match:
            date_value = match.group("date")
            location = split_venue_location(match.group("venue_location"))
            result.update(location)
            result.update(
                {
                    "artist_name": normalize_artist_name(match.group("artist"))
                    or fallback_artist,
                    "event_date": date_value,
                    "event_year": int(date_value[0:4]),
                    "event_month": int(date_value[5:7]),
                    "event_day": int(date_value[8:10]),
                    "parse_status": "parsed",
                    "parse_note": None,
                }
            )
            return result

    date_match = DATE_PATTERN.search(cleaned_title)
    if date_match:
        date_value = date_match.group("date")
        result.update(
            {
                "event_date": date_value,
                "event_year": int(date_value[0:4]),
                "event_month": int(date_value[5:7]),
                "event_day": int(date_value[8:10]),
                "parse_status": "partial",
                "parse_note": (
                    "Tanggal ditemukan, tetapi pola artis/venue tidak lengkap."
                ),
            }
        )
    else:
        result["parse_note"] = (
            "Judul tidak mengikuti pola konser yang didukung."
        )
    return result


NUMBER_PATTERN = r"(?P<value>\d[\d,.]*\s*[KMB]?)"
STAT_LABELS = {
    "view_count": ("view", "views"),
    "favorite_count": ("favorite", "favorites", "favourite", "favourites"),
    "review_count": ("review", "reviews"),
    "download_count": ("download", "downloads"),
}


def parse_compact_number(value: Any) -> int | None:
    text = normalize_text(value)
    if text is None:
        return None

    compact = text.replace(" ", "").replace(",", "")
    match = re.fullmatch(r"(?P<number>\d+(?:\.\d+)?)(?P<suffix>[KMB]?)", compact, re.I)
    if not match:
        return None

    number = float(match.group("number"))
    multiplier = {
        "": 1,
        "K": 1_000,
        "M": 1_000_000,
        "B": 1_000_000_000,
    }[match.group("suffix").upper()]
    return int(round(number * multiplier))


def parse_recording_statistics(*values: Any) -> dict[str, int | None]:
    text = " | ".join(filter(None, (normalize_text(value) for value in values)))
    output: dict[str, int | None] = {
        "view_count": None,
        "favorite_count": None,
        "review_count": None,
        "download_count": None,
    }
    if not text:
        return output

    for field, labels in STAT_LABELS.items():
        label_pattern = "|".join(re.escape(label) for label in labels)
        patterns = (
            rf"{NUMBER_PATTERN}\s*(?:{label_pattern})\b",
            rf"(?:{label_pattern})\s*[:\-]?\s*{NUMBER_PATTERN}",
        )
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.I)
            if match:
                output[field] = parse_compact_number(match.group("value"))
                break

    return output


def parse_displayed_creator(explicit_value: Any, raw_lines: Iterable[Any]) -> str | None:
    explicit = normalize_text(explicit_value)
    if explicit:
        explicit = re.sub(r"^(?:by|creator|uploaded by)\s*:?\s*", "", explicit, flags=re.I)
        return normalize_text(explicit)

    for raw_line in raw_lines:
        line = normalize_text(raw_line)
        if not line:
            continue
        match = re.match(r"^(?:by|creator|uploaded by)\s*:?\s*(.+)$", line, flags=re.I)
        if match:
            return normalize_text(match.group(1))
    return None


MEDIA_TYPE_ALIASES = {
    "audio": "audio",
    "etree": "audio",
    "live music archive": "audio",
    "movies": "movies",
    "movie": "movies",
    "video": "movies",
    "texts": "texts",
    "text": "texts",
    "software": "software",
    "image": "image",
    "images": "image",
    "data": "data",
    "web": "web",
}


def parse_media_type(*values: Any) -> str | None:
    for value in values:
        text = normalize_text(value)
        if not text:
            continue
        lowered = text.casefold()
        for alias, canonical in MEDIA_TYPE_ALIASES.items():
            if re.search(rf"\b{re.escape(alias)}\b", lowered):
                return canonical
    return None


def clean_subjects(values: Iterable[Any]) -> list[str]:
    results: list[str] = []
    seen: set[str] = set()
    ignored = {
        "details",
        "favorite",
        "share",
        "download",
        "internet archive",
    }
    for value in values:
        subject = normalize_subject_name(value)
        if not subject or subject.casefold() in ignored:
            continue
        key = subject.casefold()
        if key not in seen:
            seen.add(key)
            results.append(subject)
    return results
