import argparse
import logging
import os
import sys
from pathlib import Path
from urllib.parse import urlparse

import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = ROOT / "database" / "schemas"
SEED_FILE  = ROOT / "database" / "seed_data.sql"

RESET_FILE = SCHEMA_DIR / "reset.sql"

SQL_FILES = [
    SCHEMA_DIR / "tables.sql",
    SCHEMA_DIR / "indexes.sql",
    SCHEMA_DIR / "views.sql",
    SEED_FILE,
]

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


def parse_db_url(url: str) -> dict:
    """Break a postgres:// URL into psycopg2 connect kwargs."""
    p = urlparse(url)
    return {
        "host":     p.hostname or "localhost",
        "port":     p.port or 5432,
        "user":     p.username or "postgres",
        "password": p.password or "",
        "dbname":   p.path.lstrip("/"),
    }


def create_database_if_missing(params: dict) -> None:
    """Connect to the default 'postgres' DB and create target DB if absent."""
    target_db = params["dbname"]
    admin_params = {**params, "dbname": "postgres"}

    log.info("Connecting to PostgreSQL as '%s'@%s:%s …",
             params["user"], params["host"], params["port"])
    conn = psycopg2.connect(**admin_params)
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (target_db,))
    if cur.fetchone():
        log.info("Database '%s' already exists — skipping creation.", target_db)
    else:
        cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(target_db)))
        log.info("Database '%s' created.", target_db)

    cur.close()
    conn.close()


def apply_sql_file(conn, filepath: Path) -> None:
    """Read and execute a SQL file against the given connection."""
    log.info("Applying %s …", filepath.relative_to(ROOT))
    sql_text = filepath.read_text(encoding="utf-8")
    with conn.cursor() as cur:
        cur.execute(sql_text)
    conn.commit()
    log.info("  ✓ %s applied.", filepath.name)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create the f1_strategy database and apply schema + seed data."
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help=(
            "Drop all tables and views before re-applying the schema. "
            "This erases ALL fetched data — use only for a clean rebuild."
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    load_dotenv(ROOT / ".env")

    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        log.error("DATABASE_URL is not set. Copy .env.example to .env and fill in the values.")
        sys.exit(1)

    params = parse_db_url(db_url)

    # 1 — Create database
    create_database_if_missing(params)

    # 2 — Connect to target database
    log.info("Connecting to '%s' …", params["dbname"])
    conn = psycopg2.connect(**params)
    try:
        # 3 — Optional hard reset
        if args.reset:
            if not RESET_FILE.exists():
                log.error("Reset file not found: %s", RESET_FILE)
                sys.exit(1)
            log.warning("--reset: dropping all tables and views …")
            apply_sql_file(conn, RESET_FILE)

        # 4 — Apply schema + seed data
        for sql_file in SQL_FILES:
            if not sql_file.exists():
                log.warning("File not found, skipping: %s", sql_file)
                continue
            apply_sql_file(conn, sql_file)

    except Exception as exc:
        conn.rollback()
        log.error("Error applying SQL: %s", exc)
        raise
    finally:
        conn.close()

    log.info("Database setup complete.")
    log.info(
        "Verify with:  psql -U %s -d %s -c \"\\dt\"",
        params["user"], params["dbname"],
    )


if __name__ == "__main__":
    main()
