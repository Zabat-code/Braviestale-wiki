#!/usr/bin/env python3
"""
Fusiona los dos duplicados confirmados por el usuario (2026-11-24):
1. `aldous` -> `sabio-aldous`: conserva la ficha canonica, le anade la septima cita
   verificada, el color de dialogo y la definicion de codigo; elimina `aldous`.
2. `el-miasma-y-la-corrupcion` -> `el-miasma`: el segundo es un subconjunto del primero;
   se elimina.

Deja manifiesto en data/borrados-manifiesto.json para recuperacion.
Idempotente.
"""

import os
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
MANIFIESTO = os.path.join(BASE_DIR, "data", "borrados-manifiesto.json")

CITA_EXTRA = (
    "> **«Que el mar te sea favorable.»**  \n"
    "> — *Escena: dialogo aldous · `40_puerto_ballenar.rpy:103`*"
)
DEF_CODIGO = (
    "## Definición en código\n\n"
    "- `02_personajes.rpy:54` · SHA-256 "
    "`12c054680ab1060cb37d74f214b2ffdfbff386b1f7bf15098b16a2900808b4a5`\n\n"
    "```renpy\ndefine aldous = Character(\"Sabio Aldous\", color=\"#b0bec5\")\n```"
)


def cargar_manifiesto():
    if os.path.exists(MANIFIESTO):
        return json.load(open(MANIFIESTO, encoding="utf-8"))
    return {"borrados": [], "fusiones": []}


def guardar_manifiesto(m):
    with open(MANIFIESTO, "w", encoding="utf-8") as fh:
        json.dump(m, fh, ensure_ascii=False, indent=1)


def registrar_borrado(cur, slug, motivo):
    fila = cur.execute(
        "SELECT id,slug,title,subtitle,category_slug,summary,content_markdown,"
        "infobox_json,image_path,tags FROM articles WHERE slug=?", (slug,)
    ).fetchone()
    if not fila:
        return None
    m = cargar_manifiesto()
    m["borrados"].append({
        "fecha": "2026-11-24", "slug": slug, "motivo": motivo,
        "fila": {k: fila[k] for k in fila.keys()},
    })
    guardar_manifiesto(m)
    return fila


def main():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    # ── 1) Aldous ─────────────────────────────────────────────
    base = cur.execute("SELECT id, content_markdown, infobox_json FROM articles "
                       "WHERE slug='sabio-aldous'").fetchone()
    dup = cur.execute("SELECT id, content_markdown FROM articles "
                      "WHERE slug='aldous'").fetchone()

    md = base["content_markdown"]
    inf = json.loads(base["infobox_json"])
    if CITA_EXTRA not in md:
        # insertar antes del cierre, al final de la seccion de citas
        md = md.rstrip() + "\n\n" + CITA_EXTRA + "\n"
    if DEF_CODIGO not in md:
        md = md.rstrip() + "\n\n" + DEF_CODIGO + "\n"

    attrs = {a["label"] for a in inf.get("attributes", [])}
    if "Color de diálogo" not in attrs:
        inf.setdefault("attributes", []).append(
            {"label": "Color de diálogo",
             "value": "<span style='color:#b0bec5;font-weight:bold;'>#b0bec5 ■</span>"})
    if "Intervenciones verificadas" not in attrs:
        inf.setdefault("attributes", []).append(
            {"label": "Intervenciones verificadas", "value": "7 (en 2 archivos)"})

    cur.execute("""UPDATE articles SET content_markdown=?, infobox_json=?,
                   updated_at=CURRENT_TIMESTAMP WHERE id=?""",
                (md, json.dumps(inf, ensure_ascii=False), base["id"]))
    cur.execute("DELETE FROM articles_fts WHERE slug='sabio-aldous'")
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                (base["id"],))

    if dup:
        registrar_borrado(cur, "aldous", "duplicado de sabio-aldous (mismo personaje)")
        cur.execute("DELETE FROM articles_fts WHERE slug='aldous'")
        cur.execute("DELETE FROM articles WHERE id=?", (dup["id"],))
        print("  - eliminado: aldous (fusionado en sabio-aldous)")

    # ── 2) Miasma ─────────────────────────────────────────────
    corto = cur.execute("SELECT id FROM articles WHERE slug='el-miasma-y-la-corrupcion'").fetchone()
    if corto:
        registrar_borrado(cur, "el-miasma-y-la-corrupcion",
                          "subconjunto de el-miasma (mismo tema)")
        cur.execute("DELETE FROM articles_fts WHERE slug='el-miasma-y-la-corrupcion'")
        cur.execute("DELETE FROM articles WHERE id=?", (corto["id"],))
        print("  - eliminado: el-miasma-y-la-corrupcion (cubierto por el-miasma)")

    con.commit()
    print("\nTotal articulos:", cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0])
    print("Titulos duplicados:",
          cur.execute("SELECT title,COUNT(*) c FROM articles GROUP BY title HAVING c>1").fetchall())
    print("FTS:", cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0])


if __name__ == "__main__":
    main()
