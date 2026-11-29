"""Utilidades compartidas por los tests: rutas, base temporal y subprocessos."""

from __future__ import annotations

import hashlib
import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def ejecutar(script, *argumentos, env=None):
    """Ejecuta un script del repo con un entorno determinista."""
    entorno = {**os.environ, **(env or {})}
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / script), *[str(a) for a in argumentos]],
        cwd=ROOT, env=entorno, capture_output=True, text=True, timeout=120,
    )


def copiar_contenido(destino):
    """Copia content/ a un directorio temporal (nunca se escribe el real)."""
    destino = Path(destino)
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(ROOT / "content", destino)
    return destino


def construir_base(db, contenido=None):
    """Construye una base desechable desde content/."""
    env = {"WIKI_DB_PATH": str(db)}
    if contenido is not None:
        env["WIKI_CONTENT_PATH"] = str(contenido)
    return ejecutar("build.py", "--db", db, env=env)


def volcado_hash(db):
    """Hash del volcado lógico: comprueba idempotencia del build."""
    con = sqlite3.connect(str(db))
    try:
        sql = "\n".join(con.iterdump())
    finally:
        con.close()
    return hashlib.sha256(sql.encode("utf-8")).hexdigest()


def base_temporal(db, ruta_contenido=None):
    """Copia coherente de la base viva sin tocar los ficheros originales."""
    db = Path(db)
    for sufijo in ("", "-wal", "-shm"):
        ruta = Path(str(db) + sufijo)
        if ruta.exists() and sufijo:
            ruta.unlink()
    origen = sqlite3.connect(f"file:{ROOT / 'data' / 'braviestale_wiki.db'}?mode=ro", uri=True)
    destino = sqlite3.connect(str(db))
    try:
        origen.backup(destino)
        destino.execute("PRAGMA journal_mode=DELETE")
        destino.commit()
    finally:
        origen.close()
        destino.close()
    if ruta_contenido:
        copiar_contenido(ruta_contenido)
    return db
