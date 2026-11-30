#!/usr/bin/env python3
"""Migración idempotente 0003: plantilla única de fichas de personaje.

El infobox sigue siendo texto libre en ``articles.infobox_json`` (fuente:
content/), pero la base pasa a tener una clasificación consultable y
determinista en ``character_profiles`` y ``character_fields``.
"""
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[2] / "data" / "braviestale_wiki.db"


def main():
    con = sqlite3.connect(DB)
    try:
        con.execute("""
            CREATE TABLE IF NOT EXISTS character_profiles (
                slug TEXT PRIMARY KEY REFERENCES articles(slug) ON DELETE CASCADE,
                profile_json TEXT NOT NULL,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS character_fields (
                slug TEXT NOT NULL REFERENCES articles(slug) ON DELETE CASCADE,
                field_key TEXT NOT NULL,
                label TEXT NOT NULL,
                group_key TEXT NOT NULL,
                group_label TEXT NOT NULL,
                group_order INTEGER NOT NULL,
                field_order INTEGER NOT NULL,
                value TEXT NOT NULL,
                missing INTEGER NOT NULL DEFAULT 0,
                spoiler INTEGER NOT NULL DEFAULT 0,
                source_label TEXT,
                PRIMARY KEY (slug, field_key)
            )
        """)
        con.execute("CREATE INDEX IF NOT EXISTS idx_character_fields_key "
                    "ON character_fields(field_key, value)")
        con.execute("INSERT OR IGNORE INTO schema_migrations(version) VALUES ('0003_character_fields')")
        con.commit()
        print("Migración 0003 aplicada")
    finally:
        con.close()


if __name__ == "__main__":
    main()
