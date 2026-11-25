#!/usr/bin/env python3
"""
Asigna imagenes generadas por IA a las fichas pendientes.

Entrada: JSON { "<slug>": "<ruta del archivo generado>" } (ver scratch/asignar_imgs.json).
- Copia el archivo a public/assets/avatars/{enemies|personajes}/<slug>.png
- Actualiza image_path + infobox.image
- Anade una nota visible de procedencia: «Arte generado por IA (no canónico)»

Idempotente; reconstruye FTS.
"""

import os
import json
import shutil
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
SCRATCH = "/home/gerardo/.hermes/cache/scratch"
NOTA = ("## Nota de procedencia\n\n"
        "> Esta ilustración fue **generada por IA** para completar la ficha; "
        "no pertenece al arte canónico del juego.\n")


def main():
    mapa = json.load(open(os.path.join(SCRATCH, "asignar_imgs.json"), encoding="utf-8"))
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    ok, fallos = 0, []
    for slug, ruta in mapa.items():
        if not os.path.exists(ruta):
            fallos.append((slug, "archivo no encontrado"))
            continue
        fila = cur.execute("SELECT id, category_slug, content_markdown, infobox_json, image_path "
                           "FROM articles WHERE slug=?", (slug,)).fetchone()
        if not fila:
            fallos.append((slug, "sin articulo"))
            continue
        art_id, cat, md, inf_json, img_actual = fila

        carpeta = ("personajes" if cat.startswith("personajes") else "enemies")
        ext = os.path.splitext(ruta)[1].lower() or ".png"
        dest = os.path.join(BASE_DIR, "public", "assets", "avatars", carpeta, slug + ext)
        shutil.copy2(ruta, dest)
        rel = f"/assets/avatars/{carpeta}/{slug}{ext}"

        infj = json.loads(inf_json) if inf_json else {}
        infj["image"] = rel
        etiquetas = [a["label"] for a in infj.get("attributes", [])]
        if "Procedencia" not in etiquetas:
            infj.setdefault("attributes", []).append(
                {"label": "Procedencia", "value": "Generado por IA (no canónico)"})

        nuevo_md = md
        if "## Nota de procedencia" not in md:
            nuevo_md = md.rstrip() + "\n\n" + NOTA

        cur.execute("""UPDATE articles SET image_path=?, infobox_json=?, content_markdown=?,
                       updated_at=CURRENT_TIMESTAMP WHERE id=?""",
                    (rel, json.dumps(infj, ensure_ascii=False), nuevo_md, art_id))
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
        cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                       SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                    (art_id,))
        ok += 1
        print(f"  + {slug} <- {os.path.basename(ruta)}")

    con.commit()
    print(f"\nAsignadas: {ok} | fallos: {len(fallos)}")
    for s, r in fallos:
        print("   !", s, r)


if __name__ == "__main__":
    main()
