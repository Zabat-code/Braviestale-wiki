#!/usr/bin/env python3
"""Migración idempotente 0001: tablas de la auditoría (revisiones, enlaces,
redirecciones, tags/categorías normalizadas) e índices. No toca artículos.
"""

import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[2] / "data" / "braviestale_wiki.db"

SQL = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS revisions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL,
  title TEXT, subtitle TEXT, category_slug TEXT, summary TEXT,
  content_markdown TEXT, infobox_json TEXT, image_path TEXT, tags TEXT, sources TEXT,
  edited_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  editor TEXT DEFAULT 'api'
);
CREATE INDEX IF NOT EXISTS revisions_slug ON revisions(slug);

CREATE TABLE IF NOT EXISTS redirects (
  old_slug TEXT PRIMARY KEY,
  new_slug TEXT NOT NULL,
  reason TEXT
);

CREATE TABLE IF NOT EXISTS links (
  from_slug TEXT NOT NULL,
  to_slug TEXT NOT NULL,
  PRIMARY KEY (from_slug, to_slug)
);
CREATE INDEX IF NOT EXISTS links_to ON links(to_slug);

CREATE TABLE IF NOT EXISTS tags (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT UNIQUE NOT NULL,
  kind TEXT DEFAULT 'tema'
);
CREATE TABLE IF NOT EXISTS article_tags (
  slug TEXT NOT NULL,
  tag_id INTEGER NOT NULL REFERENCES tags(id),
  PRIMARY KEY (slug, tag_id)
);
CREATE TABLE IF NOT EXISTS article_categories (
  slug TEXT NOT NULL,
  category_slug TEXT NOT NULL REFERENCES categories(slug),
  PRIMARY KEY (slug, category_slug)
);

CREATE INDEX IF NOT EXISTS articles_category ON articles(category_slug);
CREATE INDEX IF NOT EXISTS articles_title ON articles(title);
CREATE INDEX IF NOT EXISTS articles_updated ON articles(updated_at);
CREATE TABLE IF NOT EXISTS schema_migrations (
  version TEXT PRIMARY KEY, applied_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""


def main():
    con = sqlite3.connect(DB)
    try:
        con.executescript(SQL)
        con.execute("INSERT OR IGNORE INTO schema_migrations(version) VALUES ('0001_auditoria')")
        con.execute("INSERT OR IGNORE INTO article_categories(slug, category_slug) SELECT slug, category_slug FROM articles")
        con.commit()
        print("Migración 0001 aplicada")
    finally:
        con.close()


if __name__ == "__main__":
    main()
