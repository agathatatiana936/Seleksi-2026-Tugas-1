from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

import mariadb

from .config import Settings

@contextmanager
def admin_connection(settings: Settings,) -> Iterator[mariadb.Connection]:
    connection = mariadb.connect(host=settings.host, port=settings.port, user=settings.admin_user, password=settings.admin_password, autocommit=False)
    try:
        yield connection
    finally:
        connection.close()

@contextmanager
def database_connection(settings: Settings,) -> Iterator[mariadb.Connection]:
    connection = mariadb.connect(host=settings.host, port=settings.port, user=settings.user, password=settings.password, database=settings.database, autocommit=False)
    try:
        yield connection
    finally:
        connection.close()
