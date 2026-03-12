"""
db/connection.py
Provides a thin wrapper around mysql-connector-python that reads
configuration from environment variables and returns a live connection.

Environment variables (all optional; defaults suit a local dev MySQL):
    DNA_DB_HOST      – hostname or IP           (default: localhost)
    DNA_DB_PORT      – TCP port                 (default: 3306)
    DNA_DB_USER      – MySQL username           (default: root)
    DNA_DB_PASSWORD  – MySQL password           (default: "")
    DNA_DB_NAME      – database / schema name   (default: dna_project)
"""

import os
from dataclasses import dataclass, field

import mysql.connector
from mysql.connector import MySQLConnection, Error as MySQLError


@dataclass
class DatabaseConfig:
    """Holds all parameters needed to open a MySQL connection."""

    host: str = field(default_factory=lambda: os.environ.get("DNA_DB_HOST", "localhost"))
    port: int = field(default_factory=lambda: int(os.environ.get("DNA_DB_PORT", "3306")))
    user: str = field(default_factory=lambda: os.environ.get("DNA_DB_USER", "root"))
    password: str = field(default_factory=lambda: os.environ.get("DNA_DB_PASSWORD", ""))
    database: str = field(default_factory=lambda: os.environ.get("DNA_DB_NAME", "dna_project"))


def get_connection(config: DatabaseConfig | None = None) -> MySQLConnection:
    """
    Open and return a MySQL connection.

    Parameters
    ----------
    config:
        A :class:`DatabaseConfig` instance.  If *None* (the default) a new
        one is created, which reads values from environment variables.

    Returns
    -------
    mysql.connector.MySQLConnection
        An open, auto-commit–disabled connection.

    Raises
    ------
    mysql.connector.Error
        If the connection cannot be established.
    """
    if config is None:
        config = DatabaseConfig()

    try:
        conn = mysql.connector.connect(
            host=config.host,
            port=config.port,
            user=config.user,
            password=config.password,
            database=config.database,
            charset="utf8mb4",
            collation="utf8mb4_unicode_ci",
            autocommit=False,
            use_pure=True,
        )
        return conn
    except MySQLError as exc:
        raise MySQLError(f"Could not connect to MySQL at {config.host}:{config.port}: {exc}") from exc
