#!/usr/bin/env python3
"""Quita bloques '## Biografía y detalles útiles' repetidos en fichas vec_*.

Los bloques son idénticos; se conserva la última copia porque es la que lleva
el marcador VECINOS-AUTORIDAD-20261127 añadido por el script anterior.
Idempotente: una segunda ejecución no cambia nada.
"""
import re
import sqlite3
import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "data" / "braviestale_wiki.db"
BACKUP = DB.parent / "backups" / "braviestale_wiki.db.pre-dedup-biografias-20261127"
MARK = "## Biografía y detalles útiles"

if DB.exists() and not BACKUP.exists():
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(DB, BACKUP)

con = sqlite3.connect(DB)
rows = con.execute(
    "select id, slug, content_markdown from articles where content_markdown like ?",
    (f"%{MARK}%",),
).fetchall()

changed = 0
removed_blocks = 0
for aid, slug, txt in rows:
    if txt.count(MARK) < 2:
        continue
    parts = txt.split(MARK)
    segs = []
    for p in parts[1:]:
        seg = re.split(r"\n(?:## |<!-- )", p)[0].strip()
        segs.append(seg)
    # Solo actuar si todas las copias son idénticas (la última puede traer el marker)
    base = segs[0]
    if not all(s == base or s.startswith(base) for s in segs[1:]):
        continue
    head = parts[0]
    tail_marker = ""
    # reconstruir: cabecera + última copia + el resto tras el último bloque
    last = txt.rfind(MARK)
    after = txt[last + len(MARK):]
    # 'after' incluye el contenido de la última copia y todo lo posterior;
    # como ya se conservó la última copia, solo hay que pegar cabecera + MARK + after
    new = head + MARK + after
    if new != txt:
        con.execute(
            "update articles set content_markdown=? where id=?", (new, aid)
        )
        changed += 1
        removed_blocks += txt.count(MARK) - 1

# Reconstruir FTS completa
con.execute("delete from articles_fts")
con.execute(
    """insert into articles_fts(rowid, slug, title, subtitle, summary,
       content_markdown, tags)
       select id, slug, title, subtitle, summary, content_markdown, tags
       from articles"""
)
con.commit()
print(f"articulos_actualizados={changed} bloques_eliminados={removed_blocks}")
print(f"articulos={con.execute('select count(*) from articles').fetchone()[0]} "
      f"fts={con.execute('select count(*) from articles_fts').fetchone()[0]}")
con.close()
