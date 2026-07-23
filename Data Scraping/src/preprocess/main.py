from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from .config import (
    DEFAULT_OUTPUT_DIR,
    DEFAULT_RAW_DIR,
    DEFAULT_REPORT_DIR,
)
from .pipeline import build_clean_bundle
from .utils import read_json, write_json
from .validation import validate_bundle


OUTPUT_FILES = {
    "collections": "collections.json",
    "artists": "artists.json",
    "locations": "locations.json",
    "venues": "venues.json",
    "concerts": "concerts.json",
    "recordings": "recordings.json",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Clean, normalize, deduplicate, remap IDs, and validate "
            "Internet Archive concert data."
        )
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=DEFAULT_RAW_DIR,
        help="Folder input JSON hasil scraping.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Folder output enam JSON domain yang sudah bersih.",
    )
    parser.add_argument(
        "--report-dir",
        type=Path,
        default=DEFAULT_REPORT_DIR,
        help="Folder laporan preprocessing dan validasi.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help=(
            "Kembalikan exit code non-zero jika terdapat warning, "
            "bukan hanya error."
        ),
    )
    return parser.parse_args()


def _load_optional_snapshots(raw_dir: Path) -> dict[str, list[dict[str, Any]]]:
    snapshots: dict[str, list[dict[str, Any]]] = {}

    for entity in OUTPUT_FILES:
        path = raw_dir / f"{entity}.json"
        value = read_json(path, required=False)
        if isinstance(value, list):
            snapshots[entity] = value

    return snapshots


def run() -> int:
    args = _parse_args()

    raw_items = read_json(
        args.raw_dir / "raw_collection_items.json"
    )
    source_collections = read_json(
        args.raw_dir / "collections.json"
    )
    snapshots = _load_optional_snapshots(args.raw_dir)

    print("Membaca raw_collection_items.json...")
    print(f"Raw item: {len(raw_items)}")

    print("Cleaning dan parsing judul recording...")
    result = build_clean_bundle(
        raw_items,
        source_collections,
        input_snapshots=snapshots,
    )

    print("Normalisasi alias dan deduplikasi entitas...")
    print("Regenerasi ID dan remapping foreign key...")
    print("Validasi primary key dan referential integrity...")

    validation_issues = validate_bundle(result.bundle)
    error_count = sum(
        issue["severity"] == "error"
        for issue in validation_issues
    )
    warning_count = sum(
        issue["severity"] == "warning"
        for issue in validation_issues
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.report_dir.mkdir(parents=True, exist_ok=True)

    for entity, filename in OUTPUT_FILES.items():
        write_json(
            args.output_dir / filename,
            result.bundle[entity],
        )

    final_report = dict(result.report)
    final_report["validation_error_count"] = error_count
    final_report["validation_warning_count"] = warning_count
    final_report["status"] = (
        "completed"
        if error_count == 0
        else "completed_with_errors"
    )

    write_json(
        args.report_dir / "preprocessing_report.json",
        final_report,
    )
    write_json(
        args.report_dir / "preprocessing_changes.json",
        result.changes,
    )
    write_json(
        args.report_dir / "rejected_records.json",
        result.rejected_records,
    )
    write_json(
        args.report_dir / "validation_errors.json",
        validation_issues,
    )

    print()
    print("[HASIL PREPROCESSING]")
    for entity in OUTPUT_FILES:
        print(f"- {entity}: {len(result.bundle[entity])}")
    print(f"- rejected records: {len(result.rejected_records)}")
    print(f"- validation errors: {error_count}")
    print(f"- validation warnings: {warning_count}")
    print()
    print(f"[OUTPUT] {args.output_dir}")
    print(f"[REPORT] {args.report_dir}")

    if error_count:
        return 2
    if args.strict and warning_count:
        return 3
    return 0


def main() -> None:
    try:
        exit_code = run()
    except KeyboardInterrupt:
        print("\n[DIBATALKAN] Proses dihentikan pengguna.", file=sys.stderr)
        raise SystemExit(130)
    except Exception as exc:
        print(
            f"\n[GAGAL] {type(exc).__name__}: {exc}",
            file=sys.stderr,
        )
        raise SystemExit(1)

    raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
