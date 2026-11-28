#!/usr/bin/env python3
"""Carga el borrador v2 de la ficha pública de Ysolda en el artículo existente.

Idempotente: reconstruye el markdown y el infobox desde los archivos de trabajo.
No publica, no commitea y conserva slug, categoría, imagen y etiquetas previas.
El borrador ya contiene el aviso único y las notas al pie; no se añade texto extra.
"""
import collections
import json
import os
import re
import shutil
import sqlite3

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE, "data", "braviestale_wiki.db")
BACKUP = os.path.join(BASE, "data", "backups", "braviestale_wiki.db.bak-20261127-antes-ficha-publica-ysolda")
MD = "/home/gerardo/Desktop/SESION_AUTONOMA_20261127/WIKI_PUBLICA_YSOLDA_V2_BORRADOR.md"
INFOBOX = "/home/gerardo/Desktop/SESION_AUTONOMA_20261127/INFOBOX_YSOLDA_V2_BORRADOR.json"
SLUG = "ysolda"
SUBTITLE = "Sacerdotisa de Luz · gestora del refugio de la Ciudadela"
SUMMARY = (
    "Sacerdotisa de Luz en Aldenbrock y gestora del refugio de la Ciudadela; "
    "blanco de Destigio y única capaz de herirlo desde dentro del cuerpo compartido."
)


def contenido_publico():
    with open(MD, encoding="utf-8") as fh:
        lineas = fh.read().rstrip().splitlines()
    if lineas and lineas[0].startswith("# "):
        lineas = lineas[1:]
    while lineas and not lineas[0].strip():
        lineas.pop(0)
    # El índice lo genera la app desde las cabeceras reales.
    lineas = [ln for ln in lineas if not ln.strip().startswith("**Índice:**")]
    texto = "\n".join(lineas).rstrip() + "\n"

    # Las notas al pie deben estar completas y los anclas de regreso, únicos.
    citas = set(re.findall(r'href="#(fn\d+)"', texto))
    notas = re.findall(r'id="(fn\d+)"', texto)
    ids = re.findall(r'id="([^"]+)"', texto)
    repetidos = [k for k, v in collections.Counter(ids).items() if v > 1]
    if citas != set(notas) or repetidos:
        raise ValueError(f"notas rotas={sorted(citas ^ set(notas))} ids repetidos={repetidos}")
    return texto


def main():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copy2(DB, BACKUP)
        print("+ respaldo:", os.path.relpath(BACKUP, BASE))

    md = contenido_publico()
    with open(INFOBOX, encoding="utf-8") as fh:
        infobox = json.load(fh)

    con = sqlite3.connect(DB)
    cur = con.cursor()
    fila = cur.execute(
        "SELECT title, category_slug, image_path, tags, infobox_json "
        "FROM articles WHERE slug=?", (SLUG,)
    ).fetchone()
    if fila is None:
        raise SystemExit("! no existe el artículo " + SLUG)

    titulo, _categoria, imagen, tags, _infobox_anterior = fila
    infobox["title"] = titulo
    # El subtítulo lo pinta la app bajo el <h1>: duplicarlo en la ficha sobra.
    infobox["subtitle"] = ""
    infobox["image"] = infobox.get("image") or imagen
    infobox["edition"] = "Ficha pública v2 · 27-11-2026"
    nuevas_tags = ",".join(dict.fromkeys(
        [t for t in (tags or "").split(",") if t] + ["wiki-publica"]
    ))
    cur.execute(
        "UPDATE articles SET subtitle=?, summary=?, content_markdown=?, "
        "infobox_json=?, tags=?, updated_at=CURRENT_TIMESTAMP WHERE slug=?",
        (SUBTITLE, SUMMARY, md, json.dumps(infobox, ensure_ascii=False), nuevas_tags, SLUG),
    )
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (SLUG,))
    cur.execute(
        "INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags) "
        "SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE slug=?",
        (SLUG,),
    )
    con.commit()

    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    dup = cur.execute("SELECT COUNT(*) FROM (SELECT slug FROM articles GROUP BY slug HAVING COUNT(*)>1)").fetchone()[0]
    lon = cur.execute("SELECT length(content_markdown) FROM articles WHERE slug=?", (SLUG,)).fetchone()[0]
    print(f"+ ficha pública v2 cargada en {SLUG}")
    print(f"verificación: artículos={total} fts={fts} dup={dup} chars_ysolda={lon}")
    con.close()


if __name__ == "__main__":
    main()
