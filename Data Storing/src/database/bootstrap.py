from __future__ import annotations

from .config import Settings
from .connection import admin_connection

def _quote_identifier(value: str) -> str:
    return f"`{value.replace('`', '``')}`"

def _quote_literal(value: str) -> str:
    escaped = (
        value
        .replace("\\", "\\\\")
        .replace("'", "''")
    )
    return f"'{escaped}'"

def bootstrap_database(settings: Settings) -> None:
    database = _quote_identifier(settings.database)
    user = _quote_literal(settings.user)
    host = _quote_literal(settings.user_host)
    password = _quote_literal(settings.password)

    with admin_connection(settings) as connection:
        cursor = connection.cursor()
        try:
            cursor.execute(
                f"""
                CREATE DATABASE IF NOT EXISTS {database}
                CHARACTER SET utf8mb4
                COLLATE utf8mb4_unicode_ci
                """
            )
            cursor.execute(
                f"""
                CREATE USER IF NOT EXISTS {user}@{host}
                IDENTIFIED BY {password}
                """
            )
            cursor.execute(
                f"""
                GRANT ALL PRIVILEGES
                ON {database}.*
                TO {user}@{host}
                """
            )
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
