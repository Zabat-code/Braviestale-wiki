#!/usr/bin/env python3
"""Alta en la wiki de personajes documentados en docs/wiki_lore/personajes/.

Solo crea fichas que no existen ya. Marca explícitamente el estado del
documento («no ratificado automáticamente por el autor»), cita la fuente y no
asigna imagen por heurística. Idempotente; respalda y reconstruye FTS.
"""

import json
import os
import re
import shutil
import sqlite3

BASE = "/home/gerardo/Desktop/braviestale-wiki"
DB = os.path.join(BASE, "data", "braviestale_wiki.db")
BACKUP = os.path.join(BASE, "data", "backups", "braviestale_wiki.db.pre-wiki-lore-20261127")
LORE = ("/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh/"
        "docs/wiki_lore/personajes")
EXCLUIR = {"README.md", "relaciones.md"}
# Claves normalizadas de docs/wiki_lore/personajes -> slug canónico de la wiki.
# Tras la fusión de 2026-11-27 ninguno de estos archivos debe crear artículos
# nuevos: siempre apuntan a una ficha ya existente.
ALIASES = {
    "aldous": "sabio-aldous",
    "adela": "vecina-cueva",
    "ari": "vecina-elfa",
    "bastian": "showman-coliseo",
    "berto": "marido-bardo",
    "borin": "artesano-enano",
    "cedric": "cedric",
    "celia": "refugiada-costurera",
    "kael": "kael",
    "leandro": "bardo-desmemoriado",
    "lia_quazelia": "lia-quazelia",
    "lothar": "lothar",
    "maese_ferro": "maese-ferro",
    "nerea": "aprendiz-sacerdote",
    "old_nessa": "old-nessa",
    "predicadora": "predicadora",
    "ree": "ree",
    "rebeca": "viuda-marina",
    "ren": "fugitivo-ren",
    "ruk": "cargador-orco",
    "sacerdote_ciudadela": "sacerdote-del-templo-de-ciudadela",
    "sargento_kael": "sargento-kael",
    "silvan": "mercader-escolta",
    "varin": "varin",
}


def norm(s):
    s = s.lower().replace("-", "_").replace("á", "a").replace("é", "e")
    return s.replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ñ", "n")


def slugify(name):
    s = norm(name).replace("_", "-")
    return re.sub(r"[^a-z0-9-]", "", s)


def respaldar():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copy2(DB, BACKUP)


def rebuild(cur, slug):
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags
                   FROM articles WHERE slug=?""", (slug,))


def parsear(texto):
    titulo = re.search(r"^#\s+(.+)$", texto, re.M).group(1).strip()
    estado = re.search(r"\*\*Estado:\*\*\s*(.+)", texto)
    cuerpo = []
    for line in texto.splitlines():
        s = line.strip()
        if (not s or s.startswith("#") or s.startswith("[") or s.startswith("**Estado:")
                or s.startswith("## Fuente") or s.startswith("## Pendiente")):
            continue
        cuerpo.append(s)
    descripcion = " ".join(cuerpo).strip()
    fuente = re.search(r"\[Código original\]\(<([^>]+)>\)", texto)
    pendiente = re.search(r"## Pendiente\s*\n+(.+)", texto)
    return {
        "titulo": titulo,
        "estado": estado.group(1).strip() if estado else "No declarado",
        "descripcion": descripcion,
        "codigo": fuente.group(1) if fuente else "",
        "pendiente": pendiente.group(1).strip() if pendiente else "",
    }


def main():
    print("Alta de personajes desde docs/wiki_lore/personajes")
    respaldar()
    con = sqlite3.connect(DB)
    cur = con.cursor()
    existentes = {r[0] for r in cur.execute("SELECT slug FROM articles")}
    por_titulo = {norm(t): s for s, t in cur.execute("SELECT slug,title FROM articles")}
    creados = 0
    for name in sorted(os.listdir(LORE)):
        if not name.endswith(".md") or name in EXCLUIR:
            continue
        ruta = os.path.join(LORE, name)
        raw = open(ruta, encoding="utf-8").read()
        datos = parsear(raw)
        clave = norm(os.path.splitext(name)[0].split("__")[0])
        slug = ALIASES.get(clave) or por_titulo.get(norm(datos["titulo"])) \
            or slugify(datos["titulo"])
        if slug in existentes:
            continue
        codigo = datos["codigo"]
        citacod = f"`{codigo}`" if codigo else "no declarada en la ficha"
        contenido = "\n".join([
            f"# {datos['titulo']}",
            "",
            datos["descripcion"],
            "",
            "## Estado de verificación",
            "",
            f"- **Estado:** {datos['estado']}",
            f"- **Código original:** {citacod}",
            f"- **Ficha de origen:** `docs/wiki_lore/personajes/{name}`",
            "",
            "## Pendiente",
            "",
            datos["pendiente"] or "Sin nota adicional en la ficha de origen.",
            "",
        ])
        info = {
            "title": datos["titulo"],
            "subtitle": "Personaje documentado · no ratificado automáticamente",
            "color": "#64748b",
            "attributes": [
                {"label": "Estado", "value": datos["estado"]},
                {"label": "Fuente", "value": f"docs/wiki_lore/personajes/{name}"},
            ],
        }
        summary = " ".join(datos["descripcion"].split(".")[:2])[:240].strip() + "."
        cur.execute("""INSERT INTO articles
            (slug,title,subtitle,category_slug,summary,content_markdown,infobox_json,image_path,tags,views,updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,0,CURRENT_TIMESTAMP)""",
            (slug, datos["titulo"], info["subtitle"], "personajes-secundarios",
             summary, contenido, json.dumps(info, ensure_ascii=False), None,
             "personaje,lore,documentado"))
        rebuild(cur, slug)
        existentes.add(slug)
        creados += 1
        print("+", slug)
    con.commit()
    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    print(f"creados={creados} · artículos={total} fts={fts}")
    con.close()


if __name__ == "__main__":
    main()
