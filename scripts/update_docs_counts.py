#!/usr/bin/env python3
"""Actualiza las cifras de README.md y HANDOFF.md leyendo la base de la wiki.

Marcadores admitidos (se conserva el resto del archivo)::

    <!-- COUNT:articulos --> **433**
    <!-- COUNT:categorias --> **7**
    <!-- COUNT:imagenes --> **376**

Si un marcador no existe, se añade una línea al final del documento. Si ya
existe con otra cifra, solo se sustituye la cifra. El script es idempotente.

Uso::

    python3 scripts/update_docs_counts.py              # reescribe los dos archivos
    python3 scripts/update_docs_counts.py --check      # falla si están desactualizados
    python3 scripts/update_docs_counts.py --db /tmp/wiki.db --files README.md
    WIKI_DB_PATH=/tmp/wiki.db python3 scripts/update_docs_counts.py
"""

from __future__ import annotations

import argparse
import os
import re
import sqlite3
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "data" / "braviestale_wiki.db"
DEFAULT_FILES = (ROOT / "README.md", ROOT / "HANDOFF.md")

NOMBRES = {
    "articulos": "Artículos",
    "categorias": "Categorías",
    "imagenes": "Imágenes distintas enlazadas",
}
def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--db", type=Path, default=None,
                   help="base a consultar (por defecto WIKI_DB_PATH o data/braviestale_wiki.db)")
    p.add_argument("--files", type=Path, nargs="+", default=None,
                   help="archivos a actualizar (por defecto README.md y HANDOFF.md)")
    p.add_argument("--check", action="store_true", help="no escribe: comprueba las cifras")
    return p.parse_args(argv)


def contar(db):
    if not db.is_file():
        raise ValueError(f"No existe la base {db}")
    uri = f"file:{quote(str(db))}?mode=ro"
    con = sqlite3.connect(uri, uri=True, timeout=10)
    try:
        return {
            "articulos": con.execute("SELECT COUNT(*) FROM articles").fetchone()[0],
            "categorias": con.execute("SELECT COUNT(*) FROM categories").fetchone()[0],
            "imagenes": con.execute(
                "SELECT COUNT(DISTINCT image_path) FROM articles "
                "WHERE image_path IS NOT NULL AND image_path<>''").fetchone()[0],
        }
    finally:
        con.close()


def patron(clave):
    return re.compile(rf"<!--\s*COUNT:{clave}\s*-->(?:\s+\*\*\d+\*\*|\s+\d+)?")


def actualizar_texto(texto, cifras):
    fallos = []
    for clave, numero in cifras.items():
        sustituto = f"<!-- COUNT:{clave} --> **{numero}**"
        rx = patron(clave)
        encontrado = rx.search(texto)
        if encontrado:
            if encontrado.group(0) != sustituto:
                texto = texto[:encontrado.start()] + sustituto + texto[encontrado.end():]
        else:
            if texto and not texto.endswith("\n"):
                texto += "\n"
            texto += f"\n- {NOMBRES[clave]}: {sustituto}\n"
            fallos.append(clave)
    return texto, fallos


def main(argv=None):
    args = parse_args(argv)
    try:
        db = (args.db or Path(os.environ.get("WIKI_DB_PATH") or DEFAULT_DB)).expanduser().resolve()
        archivos = [(f if f.is_absolute() else ROOT / f).resolve()
                    for f in (args.files or DEFAULT_FILES)]
        cifras = contar(db)
        cambios = {}
        for archivo in archivos:
            texto = archivo.read_text(encoding="utf-8")
            nuevo, _ = actualizar_texto(texto, cifras)
            if nuevo != texto:
                cambios[archivo] = nuevo
        if args.check:
            if cambios:
                for archivo in cambios:
                    print(f"COUNT desactualizado: {archivo.name}", file=sys.stderr)
                return 1
            print("update_docs_counts.py --check: OK")
            return 0
        for archivo, nuevo in cambios.items():
            archivo.write_text(nuevo, encoding="utf-8")
            print(f"Actualizado {archivo.name}")
        if not cambios:
            print("Cifras ya actualizadas")
        return 0
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"update_docs_counts.py: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
