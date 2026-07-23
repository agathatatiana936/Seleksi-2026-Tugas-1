from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ARCHIVE_HOST = "archive.org"
PACKAGE_DIR = Path(__file__).resolve().parent
SRC_DIR = PACKAGE_DIR.parent
DATA_SCRAPING_DIR = SRC_DIR.parent

RAW_DATA_DIR = DATA_SCRAPING_DIR / "data" / "raw"
SCRAPING_REPORT_DIR = (
    DATA_SCRAPING_DIR
    / "data"
    / "reports"
    / "scraping"
)
ENV_FILE = PACKAGE_DIR / ".env"
DEFAULT_URL_FILE = PACKAGE_DIR / "collection_url.txt"


RAW_DATA_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

SCRAPING_REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


load_dotenv(ENV_FILE)


def _read_float(name: str, default: float) -> float:
    raw = os.getenv(name, str(default))
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"{name} harus berupa angka, ditemukan {raw!r}.") from exc


def _read_int(name: str, default: int) -> int:
    raw = os.getenv(name, str(default))
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(
            f"{name} harus berupa bilangan bulat, ditemukan {raw!r}."
        ) from exc


@dataclass(frozen=True)
class Settings:
    user_agent: str
    collection_artist_name: str
    page_load_timeout_seconds: int
    scroll_pause_seconds: float
    max_stable_scroll_rounds: int

    def validate(self) -> None:
        lowered = self.user_agent.casefold()
        placeholders = (
            "nama lengkap",
            "nama anda",
            "email-aktif",
            "domain.com",
            "mozilla/5.0",
            "python-requests",
        )

        if not self.user_agent.strip():
            raise ValueError(
                "ARCHIVE_USER_AGENT belum diisi. Salin "
                "src/scraping/.env.example menjadi src/scraping/.env "
                "dan masukkan identitas asli."
            )

        if any(item in lowered for item in placeholders):
            raise ValueError(
                "ARCHIVE_USER_AGENT masih memakai placeholder atau identitas "
                "generik. Gunakan nama aplikasi, versi, dan kontak asli."
            )

        if self.page_load_timeout_seconds < 20:
            raise ValueError("PAGE_LOAD_TIMEOUT_SECONDS minimal 20 detik.")

        if self.scroll_pause_seconds < 0.75:
            raise ValueError("SCROLL_PAUSE_SECONDS minimal 0.75 detik.")

        if not 2 <= self.max_stable_scroll_rounds <= 10:
            raise ValueError(
                "MAX_STABLE_SCROLL_ROUNDS harus berada pada rentang 2–10."
            )


SETTINGS = Settings(
    user_agent=os.getenv("ARCHIVE_USER_AGENT", "").strip(),
    collection_artist_name=os.getenv(
        "COLLECTION_ARTIST_NAME",
        "Dead & Company",
    ).strip(),
    page_load_timeout_seconds=_read_int("PAGE_LOAD_TIMEOUT_SECONDS", 90),
    scroll_pause_seconds=_read_float("SCROLL_PAUSE_SECONDS", 1.5),
    max_stable_scroll_rounds=_read_int("MAX_STABLE_SCROLL_ROUNDS", 4),
)
