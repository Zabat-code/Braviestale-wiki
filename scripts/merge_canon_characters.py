#!/usr/bin/env python3
"""
Fusiona las secciones de las fichas canonicas (docs/arte/canon_personajes)
en los articulos de la wiki que aun no las tienen.

- Solo anade: nunca borra contenido verificable existente.
- Solo usa secciones presentes en la ficha canonica (no inventa).
- Idempotente: reconstruye la fila FTS en cada ejecucion.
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

# slug en la wiki -> archivo de la ficha canonica
MAPEO = {
    "cedric": "CEDRIC__Pr_ncipe_Cedric.md",
    "lothar": "LOTHAR__Rey_Lothar.md",
    "varin": "VARIN__Lord_Varin.md",
    "lia-quazelia": "LIA_QUAZELIA__L_a_de_Quazelia.md",
}

SECCIONES = [
    "## Función narrativa", "## Personalidad consolidada", "## Voz y diálogo",
    "## Relaciones clave", "## Arco / función a largo plazo",
    "## Rutina / presencia en mundo", "## Subtexto y dirección de escena",
    "## Archivos de código relacionados",
]


def secciones_de(texto):
    """{cabecera: cuerpo} preservando el orden."""
    out, actual, cuerpo = {}, None, []
    for linea in texto.splitlines():
        if linea.startswith("## "):
            if actual:
                out[actual] = "\n".join(cuerpo).strip()
            actual, cuerpo = linea.strip(), []
        elif actual:
            cuerpo.append(linea)
    if actual:
        out[actual] = "\n".join(cuerpo).strip()
    return out


def main():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    for slug, fname in MAPEO.items():
        ruta = os.path.join(CANON_DIR, fname)
        if not os.path.exists(ruta):
            print(f"  ! sin fuente canonica: {fname}")
            continue

        fila = cur.execute(
            "SELECT id, title, content_markdown, infobox_json FROM articles WHERE slug=?",
            (slug,),
        ).fetchone()
        if not fila:
            print(f"  ! sin articulo: {slug}")
            continue

        art_id, titulo, md, inf_json = fila
        canon = secciones_de(open(ruta, encoding="utf-8").read())

        faltan = [s for s in SECCIONES if s in canon and s not in md]
        if not faltan:
            print(f"  = completo: {slug}")
            continue

        bloque = "\n\n".join(f"{s}\n\n{canon[s]}" for s in faltan)
        bloque += ("\n\n> Secciones consolidadas desde la ficha canónica "
                   f"`{fname}` (docs/arte/canon_personajes).")

        # insertar antes de la seccion de citas si existe; si no, al final
        marca = "## Citas y Diálogos Notables"
        if marca in md:
            nuevo_md = md.replace(marca, bloque + "\n\n" + marca, 1)
        else:
            nuevo_md = md.rstrip() + "\n\n" + bloque + "\n"

        # infobox: estatus/origen si la ficha los trae
        infobox = json.loads(inf_json) if inf_json else {"title": titulo, "attributes": []}
        meta = secciones_de(open(ruta, encoding="utf-8").read())
        etiquetas = {a["label"] for a in infobox.get("attributes", [])}
        # cabeceras sueltas tipo "**Estatus:** ..." viven fuera de secciones; releer
        crudo = open(ruta, encoding="utf-8").read()
        for campo in ("Estatus", "Origen / vínculo geográfico", "Don", "Arma / estilo"):
            m = re.search(rf"\*\*{re.escape(campo)}:\*\*\s*(.+)", crudo)
            if m and campo not in etiquetas:
                infobox.setdefault("attributes", []).append(
                    {"label": campo, "value": m.group(1).strip()})
                etiquetas.add(campo)

        cur.execute("""
            UPDATE articles SET content_markdown=?, infobox_json=?, updated_at=CURRENT_TIMESTAMP
            WHERE id=?
        """, (nuevo_md, json.dumps(infobox, ensure_ascii=False), art_id))
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
        cur.execute("""
            INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
            SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?
        """, (art_id,))
        print(f"  + {slug}: +{len(faltan)} secciones ({', '.join(s[3:] for s in faltan)})")

    con.commit()

    tot = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    print(f"\nTotal articulos: {tot}")


if __name__ == "__main__":
    main()
