#!/usr/bin/env python3
"""Fusiona los duplicados creados al alta de wiki_lore (2026-11-27).

El alta anterior creó 23 artículos nuevos que ya existían con otro slug, y
además dejó al descubierto 6 pares preexistentes (p. ej. `capitana-ree`/`ree`).
Este script consolida cada grupo en un solo artículo:

* conserva el artículo más completo como destino;
* anexa el contenido íntegro de los demás bajo una sección de fusión;
* une tags, atributos del infobox, imagen y vistas;
* reescribe los enlaces internos `#/wiki/<slug>` al slug destino;
* registra cada borrado en `data/borrados-manifiesto.json`;
* reconstruye FTS y verifica que no queden títulos duplicados.

Idempotente: si el slug ya no existe, no hace nada. Respaldar antes de ejecutar.
"""

import json
import os
import re
import shutil
import sqlite3

BASE = "/home/gerardo/Desktop/braviestale-wiki"
DB = os.path.join(BASE, "data", "braviestale_wiki.db")
BACKUP = os.path.join(BASE, "data", "backups", "braviestale_wiki.db.pre-fusion-wiki-lore-20261127")
MANIFIESTO = os.path.join(BASE, "data", "borrados-manifiesto.json")

# destino -> slugs que se fusionan en él
GRUPOS = {
    "vecina-cueva": ["adela"],
    "vecina-elfa": ["ari"],
    "showman-coliseo": ["bastian"],
    "marido-bardo": ["berto"],
    "artesano-enano": ["borin"],
    "ree": ["capitana-ree", "capitanaree"],
    "refugiada-costurera": ["celia"],
    "kael": ["kaelprotagonista"],
    "lia-quazelia": ["lia-de-quazelia", "liadequazelia"],
    "lothar": ["rey-lothar", "reylothar"],
    "bardo-desmemoriado": ["leandro"],
    "maese-ferro": ["maeseferro"],
    "aprendiz-sacerdote": ["nerea"],
    "old-nessa": ["oldnessa"],
    "predicadora": ["la-predicadora", "lapredicadora"],
    "cedric": ["principe-cedric", "principecedric"],
    "viuda-marina": ["rebeca"],
    "fugitivo-ren": ["ren"],
    "cargador-orco": ["ruk"],
    "sacerdote-del-templo-de-ciudadela": ["sacerdotedeltemplodeciudadela"],
    "sargento-kael": ["sargentokael"],
    "varin": ["lord-varin", "lordvarin"],
    "mercader-escolta": ["silvan"],
}

FUENTE_NUEVA = {
    "adela": "Adela.md", "ari": "Ari.md", "bastian": "Bastián.md",
    "berto": "Berto.md", "borin": "Borin.md", "capitanaree": "REE__Capitana_Ree.md",
    "celia": "Celia.md", "kaelprotagonista": "KAEL__Protagonista.md",
    "liadequazelia": "LIA_QUAZELIA__L_a_de_Quazelia.md", "leandro": "Leandro.md",
    "maeseferro": "MAESE_FERRO__Maese_Ferro.md", "nerea": "Nerea.md",
    "oldnessa": "OLD_NESSA__Old_Nessa.md", "lapredicadora": "PREDICADORA__La_Predicadora.md",
    "principecedric": "CEDRIC__Pr_ncipe_Cedric.md", "rebeca": "Rebeca.md",
    "ren": "Ren.md", "ruk": "Ruk.md",
    "sacerdotedeltemplodeciudadela": "SACERDOTE_CIUDADELA__Sacerdote_del_Templo.md",
    "sargentokael": "SARGENTO_KAEL__Sargento_Kael.md", "silvan": "Silvan.md",
    "lordvarin": "VARIN__Lord_Varin.md", "reylothar": "LOTHAR__Rey_Lothar.md",
}


def respaldar():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copy2(DB, BACKUP)


def cargar_manifiesto():
    if os.path.exists(MANIFIESTO):
        with open(MANIFIESTO, encoding="utf-8") as f:
            return json.load(f)
    return {"borrados": [], "fusiones": []}


def guardar_manifiesto(m):
    with open(MANIFIESTO, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=1)


def registrar(m, fila, destino):
    if any(b.get("slug") == fila["slug"] and b.get("fusionado_en") == destino
           for b in m["borrados"]):
        return
    m["borrados"].append({
        "fecha": "2026-11-27",
        "slug": fila["slug"],
        "fusionado_en": destino,
        "motivo": "duplicado de personaje; consolidado sin pérdida de contenido",
        "fila": dict(fila),
    })


def fusionar_atributos(dest_json, src_json):
    try:
        dest = json.loads(dest_json or "{}")
    except (TypeError, ValueError):
        dest = {}
    try:
        src = json.loads(src_json or "{}")
    except (TypeError, ValueError):
        src = {}
    if not isinstance(dest, dict):
        dest = {}
    if not isinstance(src, dict):
        src = {}
    existentes = set()
    for a in dest.get("attributes", []) or []:
        if isinstance(a, dict):
            existentes.add(a.get("label"))
    for a in src.get("attributes", []) or []:
        if isinstance(a, dict) and a.get("label") not in existentes:
            dest.setdefault("attributes", []).append(a)
            existentes.add(a.get("label"))
    return json.dumps(dest, ensure_ascii=False)


def limpiar_contenido(texto, slug):
    texto = re.sub(r"^#\s+.+\n", "", texto or "", count=1).strip()
    # Evita repetir el marcador de enriquecimiento dentro de la sección de fusión.
    texto = texto.replace("<!-- BIO-ARCOS-20261127 -->", "").strip()
    extra = ""
    if slug in FUENTE_NUEVA:
        extra = ("\n\n> Procedencia adicional: "
                 f"`docs/wiki_lore/personajes/{FUENTE_NUEVA[slug]}`.\n")
    return texto + extra


def rebuild(cur, slug):
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts
                   (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags
                   FROM articles WHERE slug=?""", (slug,))


def main():
    print("Fusión de duplicados de personajes (2026-11-27)")
    respaldar()
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()
    man = cargar_manifiesto()
    fusionados = 0
    enlaces = 0

    for destino, fuentes in GRUPOS.items():
        base = cur.execute("SELECT * FROM articles WHERE slug=?", (destino,)).fetchone()
        if not base:
            print(f"! destino inexistente: {destino}")
            continue
        md = base["content_markdown"] or ""
        tags = [t.strip() for t in (base["tags"] or "").split(",") if t.strip()]
        infobox = base["infobox_json"]
        image = base["image_path"]
        views = base["views"] or 0
        bloques = []

        for slug in fuentes:
            fila = cur.execute("SELECT * FROM articles WHERE slug=?", (slug,)).fetchone()
            if not fila:
                continue
            if (fila["image_path"] and not image):
                image = fila["image_path"]
            for t in (fila["tags"] or "").split(","):
                t = t.strip()
                if t and t not in tags:
                    tags.append(t)
            views += fila["views"] or 0
            infobox = fusionar_atributos(infobox, fila["infobox_json"])
            bloques.append(
                "## Contenido consolidado — " + (fila["title"] or slug) + "\n\n"
                + limpiar_contenido(fila["content_markdown"], slug) + "\n"
            )
            registrar(man, dict(fila), destino)

        if bloques:
            marca = "<!-- FUSION-WIKI-LORE-20261127 -->"
            if marca not in md:
                md = md.rstrip() + "\n\n" + marca + "\n\n" + "\n\n".join(bloques)
            cur.execute(
                """UPDATE articles SET content_markdown=?, infobox_json=?, image_path=?,
                   tags=?, views=?, updated_at=CURRENT_TIMESTAMP WHERE slug=?""",
                (md, infobox, image, ",".join(tags), views, destino),
            )
            rebuild(cur, destino)

        for slug in fuentes:
            fila = cur.execute("SELECT id FROM articles WHERE slug=?", (slug,)).fetchone()
            if not fila:
                continue
            cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
            cur.execute("DELETE FROM articles WHERE id=?", (fila["id"],))
            fusionados += 1
            print(f"  - {slug} -> {destino}")

    # Reescribe enlaces internos a los slugs eliminados.
    todos = cur.execute("SELECT id,content_markdown FROM articles").fetchall()
    reemplazos = {}
    for destino, fuentes in GRUPOS.items():
        for slug in fuentes:
            reemplazos[slug] = destino
    patron = re.compile(r"\(#/wiki/(" + "|".join(re.escape(s) for s in reemplazos) + r")\)")
    for fila in todos:
        md = fila["content_markdown"] or ""
        nuevo = patron.sub(lambda m: "(#/wiki/" + reemplazos[m.group(1)] + ")", md)
        if nuevo != md:
            enlaces += 1
            cur.execute("UPDATE articles SET content_markdown=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                        (nuevo, fila["id"]))

    # Reconstruye FTS de todo lo tocado por enlaces.
    for fila in cur.execute("SELECT slug FROM articles").fetchall():
        rebuild(cur, fila["slug"])

    con.commit()
    guardar_manifiesto(man)

    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    dup = cur.execute(
        "SELECT COUNT(*) FROM (SELECT title FROM articles GROUP BY title HAVING COUNT(*)>1)"
    ).fetchone()[0]
    rotas = cur.execute(
        "SELECT COUNT(*) FROM articles WHERE image_path IS NOT NULL AND image_path<>''"
    ).fetchone()[0]
    print(f"fusionados={fusionados} · enlaces_actualizados={enlaces}")
    print(f"verificación: artículos={total} fts={fts} títulos_duplicados={dup} con_imagen={rotas}")
    con.close()


if __name__ == "__main__":
    main()
