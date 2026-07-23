from __future__ import annotations

from pathlib import Path
from typing import Iterable

STATEMENT_MARKER = "-- statement-break"

def read_sql_statements(path: Path) -> list[str]:
    if not path.exists():
        raise FileNotFoundError(f"SQL file tidak ditemukan: {path}")

    content = path.read_text(encoding="utf-8")
    statements = [
        part.strip()
        for part in content.split(STATEMENT_MARKER)
        if part.strip()
    ]
    return statements


def execute_statements(cursor, statements: Iterable[str],) -> int:
    count = 0
    for statement in statements:
        cursor.execute(statement)
        count += 1
    return count


def execute_sql_file(cursor, path: Path) -> int:
    return execute_statements(
        cursor,
        read_sql_statements(path),
    )
