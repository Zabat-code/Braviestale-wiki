#!/usr/bin/env python3
"""Braviestale Wiki — biografías, gustos y arcos de cada personaje (2026-11-27).

Fuentes (solo lectura):
  * jh/game/data/historias_postdemo.json  -> personajes, arcos, reparto
  * jh/docs/arte/canon_personajes/*.md     -> función, personalidad, arco, relaciones
  * wiki/verificada/personajes/*.md        -> intervenciones y citas literaless

Reglas: nadie inventa. Los gustos solo se extraen de frases textuales. Las
contradicciones se indican, no se resuelven. Idempotente por marcador HTML.
Respaldar antes de tocar la base y reconstruir FTS por cada fila.
"""

import json
import os
import re
import shutil
import sqlite3

BASE = "/home/gerardo/Desktop/braviestale-wiki"
DB = os.path.join(BASE, "data", "braviestale_wiki.db")
BACKUP = os.path.join(BASE, "data", "backups", "braviestale_wiki.db.pre-biografias-20261127")
JHDIR = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh"
POSTDEMO = os.path.join(JHDIR, "game", "data", "historias_postdemo.json")
CANON = os.path.join(JHDIR, "docs", "arte", "canon_personajes")
VERIF = "/media/gerardo/1C02208A02206ACA2/Braviestale/07-archivo/versiones/Braviestale-unificado/wiki/verificada/personajes"

MARK = "<!-- BIO-ARCOS-20261127 -->"
GUSTOS = re.compile(r"\b(quiero|prefiero|me gusta|me encanta|odio|no me gusta|necesito|no soporto)\b", re.I)

# Títulos de ficha que no coinciden con el ID de código. Solo alias documentados
# en las propias cabeceras (`**ID de código:**`) o en los nombres de archivo.
ALIASES = {
    "sabio_aldous": "aldous",
    "principe_cedric": "cedric",
    "lia_de_quazelia": "lia_quazelia",
    "rey_lothar": "lothar",
    "milo": "milo_orfanato",
    "nico": "nico_orfanato",
    "la_predicadora": "predicadora",
    "capitana_ree": "ree",
    "sacerdote_del_templo_de_ciudadela": "sacerdote_ciudadela",
    "lord_varin": "varin",
    "ld_companero": "ld_companero",
}


def norm(s):
    s = s.lower().replace("-", "_").replace("á", "a").replace("é", "e")
    return s.replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ñ", "n")


def respaldar():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copy2(DB, BACKUP)
        print("+ respaldo", os.path.relpath(BACKUP, BASE))


def rebuild_fts(cur, slug):
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags
                   FROM articles WHERE slug=?""", (slug,))


def seccion(texto, *prefijos):
    for m in re.finditer(r"^##\s+([^\n]+)\n(.*?)(?=^##\s|\Z)", texto, re.M | re.S):
        titulo = m.group(1).strip().lower()
        if any(titulo.startswith(p) for p in prefijos):
            return " ".join(m.group(2).split()).strip()
    return ""


def reemplazar(markdown, bloque):
    patron = re.compile(re.escape(MARK) + r".*?(?=^##\s|\Z)", re.M | re.S)
    if patron.search(markdown):
        return patron.sub(bloque.rstrip() + "\n", markdown, count=1)
    return markdown.rstrip() + "\n\n" + bloque.rstrip() + "\n"


def arcos_de(datos, key):
    found = []
    for aid, arco in datos["arcos"].items():
        escenas = []
        for esc in arco.get("escenas", []):
            nodos = [esc.get("nodo", "")]
            for who, text in esc.get("lineas", []):
                if who == key:
                    nodos.append(text)
            if len(nodos) > 1 or key in arco.get("foco", []):
                escenas.append(esc.get("nodo", "?"))
        if escenas or key in arco.get("foco", []):
            unicos = []
            for e in escenas:
                if e and e not in unicos:
                    unicos.append(e)
            found.append((aid, unicos))
    return found


def ficha_postdemo(datos, key):
    p = datos["personajes"][key]
    lineas = [MARK, "", "## Biografía y detalles útiles", ""]
    pares = [
        ("Nombre en juego", p.get("nombre", "")),
        ("Oficio / rasgo visible", p.get("oficio", "")),
        ("Zona", p.get("ciudad", "")),
        ("Nodo de presencia", p.get("nodo", "")),
    ]
    for k, v in pares:
        if v:
            lineas.append(f"- **{k}:** {v}")
    per = p.get("personalidad", "")
    if per:
        lineas += ["", "### Personalidad registrada", "", per]
    frases = p.get("frases", [])
    if frases:
        lineas += ["", "### Frases textuales", ""]
        lineas += [f"- «{f}»" for f in frases]
    gustos = [f for f in frases if GUSTOS.search(f)]
    if gustos:
        lineas += ["", "### Gustos y prioridades (textuales)", ""]
        lineas += [f"- «{f}»" for f in gustos]
    arcs = arcos_de(datos, key)
    if arcs:
        lineas += ["", "### Arcos en los que participa", ""]
        for aid, nodos in arcs:
            lineas.append(f"- `{aid}`: " + (", ".join(f"`{n}`" for n in nodos) or "sin nodo registrado"))
    lineas += [
        "",
        f"> Fuente: `game/data/historias_postdemo.json` → `personajes.{key}`"
        + (f", `arcos.*`" if arcs else "")
        + f". Autoridad: {p.get('autoridad', 'no declarada')}.",
        "",
    ]
    return "\n".join(lineas)


def ficha_verificada(slug, ruta):
    texto = open(ruta, encoding="utf-8").read()
    citas = []
    patron = re.compile(
        r"`([^`]+\.rpy):(\d+)`[^\n]*\n\n```renpy\n(.*?)\n```", re.S)
    for m in patron.finditer(texto):
        ruta_rpy, linea, contenido = m.groups()
        if not contenido.strip() or contenido.startswith("define "):
            continue
        rpy = os.path.basename(ruta_rpy)
        citas.append((rpy, linea, " ".join(contenido.split())[:300]))
        if len(citas) == 3:
            break
    if not citas:
        mdef = re.search(r"`([^`]+\.rpy):(\d+)`[^\n]*\n\n```renpy\n(define [^\n]+)\n```", texto)
        if not mdef:
            return ""
        rpy, linea, definicion = mdef.groups()
        citas = [(os.path.basename(rpy), linea, definicion)]
    lineas = [MARK, "", "## Intervenciones registradas", ""] if len(citas) > 1 or "define " not in citas[0][2] else [MARK, "", "## Definición registrada", ""]
    lineas += [f"- `{rpy}:{linea}` — «{txt}»" for rpy, linea, txt in citas]
    lineas += [
        "",
        f"> Fuente: `wiki/verificada/personajes/{slug}.md` (ficha derivada del código; "
        "no se inventan motivaciones).",
        "",
    ]
    return "\n".join(lineas)


def ficha_canon(slug):
    target = norm(slug)
    for name in os.listdir(CANON):
        if not name.endswith(".md"):
            continue
        stem = os.path.splitext(name)[0]
        key = norm(stem.split("__")[0])
        if key and key == target:
            txt = open(os.path.join(CANON, name), encoding="utf-8").read()
            keys = ["función narrativa", "personalidad consolidada", "voz y diálogo",
                    "relaciones clave", "arco", "subtexto"]
            pares = []
            for k in keys:
                v = seccion(txt, k)
                if v:
                    pares.append((k.capitalize(), v))
            if not pares:
                return ""
            lineas = [MARK, "", "## Síntesis canónica", ""]
            lineas += [f"- **{k}:** {v}" for k, v in pares]
            lineas += ["", f"> Fuente: `docs/arte/canon_personajes/{name}`.", ""]
            return "\n".join(lineas)
    return ""


def main():
    print("Braviestale Wiki — biografías, gustos y arcos")
    respaldar()
    datos = json.load(open(POSTDEMO, encoding="utf-8"))
    post = {norm(k): k for k in datos["personajes"]}
    verif = {}
    for n in os.listdir(VERIF):
        if n.endswith(".md"):
            verif[norm(os.path.splitext(n)[0])] = os.path.join(VERIF, n)

    con = sqlite3.connect(DB)
    cur = con.cursor()
    filas = cur.execute(
        "SELECT slug,content_markdown,infobox_json FROM articles WHERE category_slug LIKE 'personajes%'"
    ).fetchall()
    stats = {"postdemo": 0, "verificada": 0, "canon": 0, "sin_fuente": 0, "sin_cambio": 0}
    for slug, content, infobox in filas:
        ns = ALIASES.get(norm(slug), norm(slug))
        bloque = ""
        if ns in post:
            bloque = ficha_postdemo(datos, post[ns])
            stats["postdemo"] += 1
        elif ns in verif:
            bloque = ficha_verificada(ns, verif[ns])
            if not bloque:
                bloque = ficha_canon(ns)
            if bloque:
                stats["verificada"] += 1
        else:
            bloque = ficha_canon(ns)
            if bloque:
                stats["canon"] += 1
        if not bloque:
            stats["sin_fuente"] += 1
            continue
        nuevo = reemplazar(content or "", bloque)
        if nuevo == (content or ""):
            stats["sin_cambio"] += 1
            continue
        cur.execute("UPDATE articles SET content_markdown=?, updated_at=CURRENT_TIMESTAMP WHERE slug=?",
                    (nuevo, slug))
        rebuild_fts(cur, slug)
    con.commit()
    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    dup = cur.execute("SELECT COUNT(*) FROM (SELECT slug FROM articles GROUP BY slug HAVING COUNT(*)>1)").fetchone()[0]
    print("stats", stats)
    print(f"verificación: artículos={total} fts={fts} slugs_duplicados={dup}")
    con.close()


if __name__ == "__main__":
    main()
