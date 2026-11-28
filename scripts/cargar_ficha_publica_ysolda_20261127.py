#!/usr/bin/env python3
"""Carga la ficha pública de Ysolda (27-11-2026) en el artículo existente.

Idempotente: vuelve a escribir el contenido desde el documento de trabajo,
sin duplicar bloques. Respeta slug, categoría, imagen e infobox previos.
"""
import json
import os
import shutil
import sqlite3

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE, "data", "braviestale_wiki.db")
BACKUP = os.path.join(BASE, "data", "backups", "braviestale_wiki.db.bak-20261127-antes-ficha-publica-ysolda")
MD = "/home/gerardo/Desktop/SESION_AUTONOMA_20261127/WIKI_PUBLICA_YSOLDA.md"
SLUG = "ysolda"


def contenido_publico():
    with open(MD, encoding="utf-8") as fh:
        lineas = fh.read().rstrip().splitlines()
    if lineas and lineas[0].startswith("# "):
        lineas = lineas[1:]
    while lineas and not lineas[0].strip():
        lineas.pop(0)
    # La última línea es el pie de "documento de trabajo"; no aplica ya publicada.
    if lineas and lineas[-1].startswith("*Primera entrega de la serie"):
        lineas.pop()
        while lineas and not lineas[-1].strip():
            lineas.pop()
    texto = "\n".join(lineas).rstrip() + "\n"
    texto += ("\n> **Edición pública:** documento de trabajo del 27-11-2026, "
              "adaptado de la plantilla de Red XIII sin secciones de idiomas "
              "ni apariciones cruzadas. Las citas son relativas a la raíz de JH.\n")
    return texto


def main():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copy2(DB, BACKUP)
        print("+ respaldo:", os.path.relpath(BACKUP, BASE))

    md = contenido_publico()
    con = sqlite3.connect(DB)
    cur = con.cursor()
    fila = cur.execute(
        "SELECT title, subtitle, category_slug, image_path, tags, infobox_json "
        "FROM articles WHERE slug=?", (SLUG,)
    ).fetchone()
    if fila is not None:
        titulo, _sub, categoria, imagen, tags, infobox_raw = fila
        try:
            infobox = json.loads(infobox_raw or "{}")
        except (ValueError, TypeError):
            infobox = {}
        infobox["subtitle"] = "Sacerdotisa de Luz · gestora del refugio"
        infobox["title"] = titulo
        infobox["image"] = imagen
        infobox["edition"] = "Ficha pública 27-11-2026"
        nuevas_tags = ",".join(dict.fromkeys(
            [t for t in (tags or "").split(",") if t] + ["wiki-publica"]
        ))
        cur.execute(
            "UPDATE articles SET subtitle=?, summary=?, content_markdown=?, "
            "infobox_json=?, tags=?, updated_at=CURRENT_TIMESTAMP WHERE slug=?",
            (
                "Sacerdotisa de Luz · gestora del refugio de la Ciudadela",
                "Sacerdotisa de Luz en Aldenbrock y gestora del refugio de la Ciudadela; "
                "blanco de Destigio y única capaz de herirlo desde dentro del cuerpo compartido.",
                md,
                json.dumps(infobox, ensure_ascii=False),
                nuevas_tags,
                SLUG,
            ),
        )
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (SLUG,))
        cur.execute(
            "INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags) "
            "SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE slug=?",
            (SLUG,),
        )
        con.commit()
        print("+ ficha pública cargada en", SLUG)
    else:
        print("! no existe el artículo", SLUG)

    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    dup = cur.execute("SELECT COUNT(*) FROM (SELECT slug FROM articles GROUP BY slug HAVING COUNT(*)>1)").fetchone()[0]
    lon = cur.execute("SELECT length(content_markdown) FROM articles WHERE slug=?", (SLUG,)).fetchone()[0]
    print(f"verificación: artículos={total} fts={fts} dup={dup} chars_ysolda={lon}")
    con.close()


if __name__ == "__main__":
    main()
