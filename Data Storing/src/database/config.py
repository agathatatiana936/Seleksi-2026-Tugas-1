from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PACKAGE_DIR = Path(__file__).resolve().parent
SRC_DIR = PACKAGE_DIR.parent
DATA_STORING_DIR = SRC_DIR.parent
REPO_ROOT = DATA_STORING_DIR.parent
ENV_FILE = DATA_STORING_DIR / ".env"
SQL_DIR = SRC_DIR / "sql"
REPORT_DIR = DATA_STORING_DIR / "reports"

load_dotenv(ENV_FILE)

_IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_USER_HOST_PATTERN = re.compile(r"^[A-Za-z0-9_.%:-]+$")

@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    database: str
    user: str
    password: str

    admin_user: str
    admin_password: str
    user_host: str

    data_dir: Path
    sql_dir: Path
    report_dir: Path

def _required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(
            f"Environment variable {name} belum diisi pada {ENV_FILE}."
        )
    return value

def _validate_identifier(value: str, field_name: str) -> str:
    if not _IDENTIFIER_PATTERN.fullmatch(value):
        raise ValueError(
            f"{field_name} hanya boleh berisi huruf, angka, dan underscore; "
            "karakter pertama harus huruf atau underscore."
        )
    return value

def load_settings(*, data_dir_override: Path | None = None,) -> Settings:
    database = _validate_identifier(_required_env("DB_NAME"), "DB_NAME")
    user = _validate_identifier(_required_env("DB_USER"), "DB_USER")
    admin_user = _validate_identifier(os.getenv("DB_ADMIN_USER", "root").strip() or "root", "DB_ADMIN_USER")

    user_host = os.getenv("DB_USER_HOST", "%").strip() or "%"
    if not _USER_HOST_PATTERN.fullmatch(user_host):
        raise ValueError("DB_USER_HOST mengandung karakter yang tidak valid.")

    raw_data_dir = (
        data_dir_override
        if data_dir_override is not None
        else Path(
            os.getenv(
                "DATA_DIR",
                "../Data Scraping/data/processed",
            )
        )
    )

    if not raw_data_dir.is_absolute(): 
        raw_data_dir = (DATA_STORING_DIR / raw_data_dir).resolve()

    return Settings(host=os.getenv("DB_HOST", "127.0.0.1").strip(), port=int(os.getenv("DB_PORT", "3306")), database=database, user=user, password=_required_env("DB_PASSWORD"), admin_user=admin_user, admin_password=_required_env("DB_ADMIN_PASSWORD"), user_host=user_host, data_dir=raw_data_dir, sql_dir=SQL_DIR, report_dir=REPORT_DIR)
