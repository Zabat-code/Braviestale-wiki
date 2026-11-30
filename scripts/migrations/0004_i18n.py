#!/usr/bin/env python3
"""Migración idempotente 0004: campos de texto EN y estado de traducción.

No modifica las migraciones anteriores ni el número de artículos: solo añade
columnas a ``articles`` para que el estado deseado de build.py pueda
compararse con la base en modo ``--check``.
"""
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
        add_column(con, "articles", "title_en", "TEXT")
        add_column(con, "articles", "summary_en", "TEXT")
        add_column(con, "articles", "translation_status", "TEXT DEFAULT 'pending'")
        con.execute("UPDATE articles SET translation_status='pending' "
                    "WHERE translation_status IS NULL OR translation_status=''")
        con.execute("INSERT OR IGNORE INTO schema_migrations(version) VALUES ('0004_i18n')")
        con.commit()
        print("Migración 0004 aplicada")
    finally:
        con.close()


if __name__ == "__main__":
    main()
