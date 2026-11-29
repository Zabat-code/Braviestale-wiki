#!/usr/bin/env python3
"""Migración idempotente 0002: metadatos editoriales (CON-01)."""
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[2] / "data" / "braviestale_wiki.db"


def add_column(con, table, name, ddl):
    cols = {r[1] for r in con.execute(f"PRAGMA table_info({table})")}
    if name not in cols:
        con.execute(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}")


def main():
    con = sqlite3.connect(DB)
    try:
        for table in ("articles", "revisions"):
            add_column(con, table, "status", "TEXT DEFAULT 'documentado'")
            add_column(con, table, "sources", "TEXT DEFAULT '[]'")
            add_column(con, table, "internal_id", "TEXT")
            add_column(con, table, "review_note", "TEXT")
        con.execute("UPDATE articles SET status='documentado' WHERE status IS NULL OR status=''")
        con.execute("UPDATE articles SET sources='[]' WHERE sources IS NULL OR sources=''")
        con.execute("INSERT OR IGNORE INTO schema_migrations(version) VALUES ('0002_metadata')")
        con.commit()
        print("Migración 0002 aplicada")
    finally:
        con.close()


if __name__ == "__main__":
    main()
