from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

from .browser_client import ArchiveBrowserClient, ScraperError
from .config import RAW_DATA_DIR, SCRAPING_REPORT_DIR, DEFAULT_URL_FILE, SETTINGS
from .entity_builder import build_relational_bundle
from .utils import read_single_url, utc_now_iso, write_json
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
            "Scrape satu halaman collection Internet Archive dan bentuk "
            "entitas relasional yang lebih kaya."
        )
    )
    parser.add_argument(
        "--url-file", type=Path, default=DEFAULT_URL_FILE,
        help="File yang berisi tepat satu URL collection."
    )
    parser.add_argument(
        "--max-items", type=int, default=100,
        help="Jumlah maksimum item recording. Default: 100."
    )
    parser.add_argument(
        "--max-scrolls", type=int, default=40,
        help="Jumlah maksimum infinite-scroll. Default: 40."
    )
    parser.add_argument(
        "--headed", action="store_true",
        help="Tampilkan browser untuk debugging."
    )
    parser.add_argument(
        "--slow-mo", type=int, default=0,
        help="Delay aksi browser dalam milidetik."
    )
    return parser.parse_args()


def _write_bundle(bundle):
    RAW_DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )
    for entity, filename in OUTPUT_FILES.items():
        write_json(
            RAW_DATA_DIR / filename,
            bundle.get(entity, []),
        )


def run() -> int:
    args = _parse_args()
    if not 1 <= args.max_items <= 500:
        raise ValueError("--max-items harus berada pada rentang 1–500.")
    if not 1 <= args.max_scrolls <= 200:
        raise ValueError("--max-scrolls harus berada pada rentang 1–200.")
    if args.slow_mo < 0:
        raise ValueError("--slow-mo tidak boleh negatif.")

    SETTINGS.validate()
    source_url = read_single_url(args.url_file)
    started_at = utc_now_iso()
    failures: list[dict[str, Any]] = []

    print("[INFO] Sumber tepat satu URL:")
    print(f"       {source_url}")
    print(
        f"[INFO] Batas item={args.max_items}, "
        f"batas scroll={args.max_scrolls}."
    )

    try:
        with ArchiveBrowserClient(
            headless=not args.headed,
            slow_mo_ms=args.slow_mo,
        ) as client:
            print("Membuka dan merender collection...")
            render_result = client.open_collection(source_url)
            collection_header = client.extract_collection_header(
                source_url=render_result.final_url,
                page_title=render_result.page_title,
            )
            collection_identifier = collection_header["collection_identifier"]

            print("Infinite scroll secara terbatas...")
            scroll_stats = client.scroll_until_loaded(
                collection_identifier=collection_identifier,
                max_items=args.max_items,
                max_scrolls=args.max_scrolls,
            )
            print(
                "Link item unik terlihat: "
                f"{scroll_stats['unique_item_links_visible']}"
            )

            print("Ekstraksi tile dan metadata ringkas...")
            raw_items = client.extract_item_cards(
                collection_identifier=collection_identifier,
                max_items=args.max_items,
            )
            if not raw_items:
                debug_path = SCRAPING_REPORT_DIR / "debug_rendered_page.html"
                debug_path.parent.mkdir(parents=True, exist_ok=True)
                debug_path.write_text(client.rendered_html(), encoding="utf-8")
                raise ScraperError(
                    "Tidak ada tile recording yang berhasil diekstrak. "
                    f"Rendered HTML disimpan pada {debug_path}."
                )

        print("Cleaning, parsing, normalisasi, dan audit batch...")
        bundle = build_relational_bundle(
            collection_header,
            raw_items,
            started_at=started_at,
            max_items=args.max_items,
            max_scrolls=args.max_scrolls,
            scroll_statistics=scroll_stats,
        )

        print("Validasi PK, FK, dan kualitas data...")
        validation_issues = validate_bundle(bundle)
        error_count = sum(
            issue["severity"] == "error" for issue in validation_issues
        )
        warning_count = sum(
            issue["severity"] == "warning" for issue in validation_issues
        )

        _write_bundle(bundle)
        write_json(RAW_DATA_DIR / "raw_collection_items.json", raw_items)
        write_json(SCRAPING_REPORT_DIR / "failed_pages.json", failures)
        write_json(SCRAPING_REPORT_DIR / "validation_errors.json", validation_issues)
        write_json(
            SCRAPING_REPORT_DIR / "unparsed_items.json",
            bundle.get("unparsed_items", []),
        )
        write_json(
            SCRAPING_REPORT_DIR / "parsing_issues.json",
            bundle.get("parsing_issues", []),
        )

        finished_at = utc_now_iso()
        report = {
            "status": "completed" if error_count == 0 else "completed_with_errors",
            "started_at": started_at,
            "finished_at": finished_at,
            "source_url": source_url,
            "direct_navigation_url_count": 1,
            "method": (
                "Rendered collection-page scraping with Playwright; no direct "
                "navigation to individual item detail pages."
            ),
            "max_items": args.max_items,
            "max_scrolls": args.max_scrolls,
            "scroll_statistics": scroll_stats,
            "record_counts": {
                **{
                    entity: len(bundle.get(entity, []))
                    for entity in OUTPUT_FILES
                },
                "raw_collection_items": len(raw_items),
            },
            "validation_error_count": error_count,
            "validation_warning_count": warning_count,
        }
        write_json(SCRAPING_REPORT_DIR / "scraping_report.json", report)

        print("\n[HASIL]")
        for entity in OUTPUT_FILES:
            print(f"- {entity}: {len(bundle[entity])}")
        print(f"- raw_collection_items: {len(raw_items)}")
        print(f"- failed pages: {len(failures)}")
        print(f"- validation errors: {error_count}")
        print(f"- validation warnings: {warning_count}")
        return 0 if error_count == 0 else 2

    except Exception as exc:
        failures.append(
            {
                "url": source_url,
                "stage": "collection_page",
                "error_type": type(exc).__name__,
                "error": str(exc),
            }
        )
        SCRAPING_REPORT_DIR.mkdir(parents=True, exist_ok=True)
        write_json(SCRAPING_REPORT_DIR / "failed_pages.json", failures)
        write_json(
            SCRAPING_REPORT_DIR / "scraping_report.json",
            {
                "status": "failed",
                "started_at": started_at,
                "finished_at": utc_now_iso(),
                "source_url": source_url,
                "direct_navigation_url_count": 1,
                "error_type": type(exc).__name__,
                "error": str(exc),
            },
        )
        raise


def main() -> None:
    try:
        exit_code = run()
    except KeyboardInterrupt:
        print("\n[DIBATALKAN] Proses dihentikan pengguna.", file=sys.stderr)
        raise SystemExit(130)
    except Exception as exc:
        print(f"\n[GAGAL] {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1)
    raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
