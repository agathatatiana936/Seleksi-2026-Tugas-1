from __future__ import annotations

from pathlib import Path


PACKAGE_DIR = Path(__file__).resolve().parent
SRC_DIR = PACKAGE_DIR.parent

DATA_SCRAPING_DIR = SRC_DIR.parent


DEFAULT_RAW_DIR = (
    DATA_SCRAPING_DIR
    / "data"
    / "raw"
)

DEFAULT_OUTPUT_DIR = (
    DATA_SCRAPING_DIR
    / "data"
    / "processed"
)

DEFAULT_REPORT_DIR = (
    DATA_SCRAPING_DIR
    / "data"
    / "reports"
    / "preprocessing"
)


SOURCE_COLLECTION_URL = (
    "https://archive.org/details/DeadAndCompany"
)
