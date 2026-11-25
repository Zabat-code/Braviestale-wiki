#!/usr/bin/env python3
"""
Genera el indice de relaciones entre personajes a partir de las fichas canonicas.

Fuente unica: docs/arte/canon_personajes/*.md, seccion "## Relaciones clave".
No inventa vinculos: transcribe lo que cada ficha declara.
"""

import os
import re
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
CANON_DIR = (
    "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh/"
    "docs/arte/canon_personajes"
)


def norm(s):
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-+", "-", s).strip("-")


def slug_de_canon(nombre_archivo):
    base = nombre_archivo[:-3]
    if "__" in base:
        base = base.split("__")[-1]
    return norm(base)


def main():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    slugs = {r[0]: r[1] for r in cur.execute("SELECT slug, title FROM articles")}

    filas = []
    for f in sorted(os.listdir(CANON_DIR)):
        if not f.endswith(".md") or f.startswith("00_"):
            continue
        texto = open(os.path.join(CANON_DIR, f), encoding="utf-8").read()
        m = re.search(r"##\s*Relaciones clave\s*\n+(.*?)(?:\n##\s|\Z)", texto, re.DOTALL)
        if not m:
            continue
        cuerpo = m.group(1).strip()
        if not cuerpo:
            continue
        # titulo del articulo real si existe; si no, H1 de la ficha
        slug_canon = slug_de_canon(f)
        destino, titulo_real = None, None
        for s, t in slugs.items():
            if norm(s) == slug_canon or slug_canon.endswith(norm(s)) or norm(s).endswith(slug_canon):
                destino, titulo_real = s, t
                break
        if not titulo_real:
            h1 = re.search(r"^#\s+(.+)$", texto, re.MULTILINE)
            titulo_real = h1.group(1).strip() if h1 else f[:-3]
        lineas = [l.strip() for l in cuerpo.splitlines() if l.strip()]
        filas.append((titulo_real, destino, lineas))

    md = ["# Relaciones entre personajes", "",
          "Indice generado desde la sección **«Relaciones clave»** de las fichas "
          "canónicas (`docs/arte/canon_personajes`). Transcribe los vínculos que cada "
          "ficha declara; no añade interpretaciones.", ""]

    principales = [t for t, d, l in filas if d and d in {
        "kael", "mira", "dorian", "theron", "wren", "elyra", "sable", "ysolda"}]
    md.append("## Grupo principal y recurrentes")
    md.append("")
    md.append("| Personaje | Vínculos declarados en su ficha |")
    md.append("|---|---|")
    for titulo, destino, lineas in filas:
        if titulo.upper() in [p.upper() for p in principales]:
            txt = "; ".join(l.lstrip("-* ").strip() for l in lineas)
            enlace = f"[{titulo}](#/wiki/{destino})" if destino else titulo
            md.append(f"| {enlace} | {txt} |")

    md.append("")
    md.append("## Resto de personajes con ficha canónica")
    md.append("")
    md.append("| Personaje | Vínculos declarados en su ficha |")
    md.append("|---|---|")
    for titulo, destino, lineas in filas:
        if titulo.upper() in [p.upper() for p in principales]:
            continue
        txt = "; ".join(l.lstrip("-* ").strip() for l in lineas)
        enlace = f"[{titulo}](#/wiki/{destino})" if destino else titulo
        md.append(f"| {enlace} | {txt} |")
    md.append("")
    md.append("> Fuente: `docs/arte/canon_personajes/*.md` (sección «Relaciones clave»).")
    md.append("")

    contenido = "\n".join(md)
    attrs = [
        {"label": "Tipo", "value": "Índice de relaciones"},
        {"label": "Personajes listados", "value": str(len(filas))},
        {"label": "Fuente", "value": "Fichas canónicas"},
    ]

    cur.execute("""
        INSERT OR REPLACE INTO articles
            (slug, title, subtitle, category_slug, summary, content_markdown,
             infobox_json, image_path, tags, updated_at)
        VALUES ('relaciones-entre-personajes', 'Relaciones entre personajes',
                'Índice de vínculos declarado en las fichas canónicas',
                'lore-mundo', ?, ?, ?, NULL, 'lore-mundo,relaciones,personajes,indice',
                CURRENT_TIMESTAMP)
    """, ("Vínculos declarados en las fichas canónicas de personajes.",
          contenido,
          json.dumps({"title": "Relaciones entre personajes",
                      "subtitle": "Índice de vínculos", "color": "#d97706",
                      "attributes": attrs}, ensure_ascii=False)))
    rowid = cur.execute("SELECT id FROM articles WHERE slug='relaciones-entre-personajes'").fetchone()[0]
    cur.execute("DELETE FROM articles_fts WHERE slug='relaciones-entre-personajes'")
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                (rowid,))
    con.commit()
    print(f"relaciones generadas desde {len(filas)} fichas")
    print("Total artículos:", cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0])


if __name__ == "__main__":
    main()
