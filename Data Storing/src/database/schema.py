"""Create or reset the MariaDB schema, triggers, and views."""

from __future__ import annotations

from .config import Settings
from .connection import database_connection
from .sql_runner import execute_sql_file

RESET_STATEMENTS = (
    "DROP VIEW IF EXISTS `v_recording_details`",
    "DROP VIEW IF EXISTS `v_concert_recording_counts`",
    "DROP TABLE IF EXISTS `document`",
    "DROP TABLE IF EXISTS `recording`",
    "DROP TABLE IF EXISTS `concert`",
    "DROP TABLE IF EXISTS `venue`",
    "DROP TABLE IF EXISTS `location`",
    "DROP TABLE IF EXISTS `artist`",
    "DROP TABLE IF EXISTS `collection`",
)

def apply_schema(settings: Settings, *, reset: bool = False) -> dict[str, int]:
    sql_files = (
        settings.sql_dir / "01_schema.sql",
        settings.sql_dir / "02_triggers.sql",
    )

    counts = {
        "reset_statements": 0,
        "schema_statements": 0,
        "trigger_statements": 0,
    }

    with database_connection(settings) as connection:
        cursor = connection.cursor()

        try:
            if reset:
                cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
                for statement in RESET_STATEMENTS:
                    cursor.execute(statement)
                    counts["reset_statements"] += 1
                cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

            counts["schema_statements"] = execute_sql_file(cursor, sql_files[0])
            counts["trigger_statements"] = execute_sql_file(cursor, sql_files[1])

            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()

    return counts
