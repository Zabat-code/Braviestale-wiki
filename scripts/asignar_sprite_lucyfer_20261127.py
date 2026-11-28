#!/usr/bin/env python3
"""Asigna a Lucyfer el sprite que ya existe en public/assets (idempotente).

El PNG es copia byte-a-byte del original en jh/backup/game/images/enemigos/
y, reescalado a 720x1080, coincide con el WebP vigente en game/. El artículo
tenía image_path NULL, por eso la wiki no mostraba arte.
"""
import shutil
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DB = BASE / "data" / "braviestale_wiki.db"
BACKUP = DB.parent / "backups" / "braviestale_wiki.db.pre-sprite-lucyfer-20261127"
ASSET = "/assets/avatars/enemies/lucyfer-fase3.png"
SLUG = "lucyfer"

asset_file = BASE / "public" / ASSET.lstrip("/")
if not asset_file.is_file():
    raise SystemExit(f"Falta el asset: {asset_file}")

if DB.exists() and not BACKUP.exists():
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(DB, BACKUP)

con = sqlite3.connect(DB)
row = con.execute("select id, image_path from articles where slug=?", (SLUG,)).fetchone()
if row is None:
    raise SystemExit(f"No existe el artículo {SLUG}")

if row[1] == ASSET:
    print("sin_cambios=1")
else:
    con.execute("update articles set image_path=? where id=?", (ASSET, row[0]))
    con.commit()
    print("sin_cambios=0 image_path=" + ASSET)

print("asset_existe=1")
print("articulos=%d fts=%d" % (
    con.execute("select count(*) from articles").fetchone()[0],
    con.execute("select count(*) from articles_fts").fetchone()[0],
))
print("lucyfer_image_path=" + con.execute(
    "select image_path from articles where slug=?", (SLUG,)).fetchone()[0])
con.close()
