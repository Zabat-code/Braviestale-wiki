#!/usr/bin/env python3
"""
Braviestale Wiki - Alta de personajes ambientales verificads del codigo actual.

Fuente: wiki/verificada/personajes/*.md  (fichas derivadas del codigo Ren'Py, con
SHA-256 por archivo e intervenciones localizadas por escena/linea).

Reglas:
- NO inventa personalidad, motivaciones ni parentescos: solo organiza lo que el
  codigo actual dice y las citas textuales verificadas.
- Idempotente: usa INSERT OR REPLACE por slug y reconstruye la fila FTS.
"""

import os
import re
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
VERIFIED_DIR = (
    "/media/gerardo/1C02208A02206ACA2/Braviestale/07-archivo/versiones/"
    "Braviestale-unificado/wiki/verificada/personajes"
)
AVATARS_DIR = os.path.join(BASE_DIR, "public", "assets", "avatars")

CATEGORY = "personajes-secundarios"

# Slugs que ya existen en la wiki bajo otro nombre canonico (no crear duplicados)
SKIP = {"p"}  # p == [player_name] == Kael (protagonista ya existente)


def slugify(nombre: str) -> str:
    s = nombre.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s


def parse_ficha(texto: str):
    """Devuelve (definiciones, intervenciones)."""
    defs = []
    for m in re.finditer(
        r"`([^`]+\.rpy):(\d+)`\s*·\s*SHA-256\s*`([0-9a-f]+)`\s*\n+```renpy\n(.*?)\n```",
        texto, re.DOTALL,
    ):
        defs.append({
            "archivo": m.group(1), "linea": int(m.group(2)),
            "sha": m.group(3), "bloque": m.group(4).strip(),
        })

    inter = []
    for m in re.finditer(
        r"###\s*([A-Za-z0-9_]+)\s*\n+`([^`]+\.rpy):(\d+)`\s*·\s*SHA-256\s*`([0-9a-f]+)`"
        r"\s*\n+```renpy\n([^\n]*)\n```",
        texto,
    ):
        label, archivo, linea, sha, linea_renpy = m.groups()
        q = re.search(r'"((?:[^"\\]|\\.)*)"', linea_renpy)
        if not q:
            continue
        cita = q.group(1).replace('\\"', '"')
        if len(cita) < 8:
            continue
        inter.append({
            "label": label, "archivo": archivo, "linea": int(linea),
            "sha": sha, "cita": cita,
        })
    return defs, inter


def nombre_y_color(defs):
    for d in defs:
        m = re.search(r'Character\(\s*"((?:[^"\\]|\\.)*)"(.*?)\)', d["bloque"], re.DOTALL)
        if m:
            nombre = m.group(1).replace('\\"', '"')
            c = re.search(r'color\s*=\s*"(#[0-9a-zA-Z]{3,8})"', m.group(2))
            img = re.search(r'image\s*=\s*"([^"]+)"', m.group(2))
            return nombre, (c.group(1) if c else None), (img.group(1) if img else None)
    return None, None, None


def buscar_avatar(slug, image_id):
    candidatos = []
    if image_id:
        candidatos += [image_id + ".png", image_id + ".webp"]
    candidatos += [slug + ".png", slug + "1.png", slug + "-v1.png"]
    for c in candidatos:
        p = os.path.join(AVATARS_DIR, c)
        if os.path.exists(p):
            return "/assets/avatars/" + c
    return None


def construir(slug, defs, inter):
    nombre, color, image_id = nombre_y_color(defs)
    if not nombre:
        return None

    archivos = sorted({d["archivo"] for d in defs} | {i["archivo"] for i in inter})
    total_inter = len(inter)
    primera_escena = inter[0]["label"] if inter else None

    # Citas representativas: hasta 8, de escenas distintas cuando sea posible
    vistas, citas = set(), []
    for i in inter:
        key = i["cita"][:60]
        if key in vistas:
            continue
        vistas.add(key)
        citas.append(i)
        if len(citas) >= 8:
            break

    color_html = (
        f"<span style='color:{color};font-weight:bold;'>{color} ■</span>" if color else "—"
    )

    attrs = [
        {"label": "ID de código", "value": f"`{slug}`"},
        {"label": "Intervencias verificadas", "value": f"{total_inter} en {len(archivos)} archivo(s)"},
    ]
    if color:
        attrs.append({"label": "Color de diálogo", "value": color_html})
    if primera_escena:
        attrs.append({"label": "Primera escena registrada", "value": primera_escena.replace("_", " ")})
    if image_id:
        attrs.append({"label": "Sprite en código", "value": image_id})

    md = [f"# {nombre}", ""]
    md.append(f"**ID de código:** `{slug}`  ")
    if color:
        md.append(f"**Color de diálogo:** `{color}`  ")
    md.append(f"**Intervenciones verificadas:** {total_inter}  ")
    md.append("")

    md.append("## Resumen")
    md.append("")
    md.append(
        f"**{nombre}** es un personaje secundario del juego con {total_inter} "
        f"intervención(es) localizadas en el código actual, distribuidas en "
        f"{len(archivos)} archivo(s) de guion. Este artículo consolida únicamente "
        f"lo que el código actual dice: citas textuales, escenas y archivos de origen. "
        f"No se infieren personalidad, motivaciones ni parentescos."
    )
    md.append("")

    if citas:
        md.append("## Diálogos verificados")
        md.append("")
        for i in citas:
            escena = i["label"].replace("_", " ")
            corta = os.path.basename(i["archivo"])
            md.append(f"> **«{i['cita']}»**  ")
            md.append(f"> — *Escena: {escena} · `{corta}:{i['linea']}`*")
            md.append("")

    if defs:
        md.append("## Definición en código")
        md.append("")
        for d in defs[:4]:
            corta = os.path.basename(d["archivo"])
            md.append(f"- `{corta}:{d['linea']}` · SHA-256 `{d['sha']}`")
            md.append("")
            md.append("```renpy")
            md.append(d["bloque"])
            md.append("```")
            md.append("")

    md.append("## Archivos de origen")
    md.append("")
    md.append("| Archivo | SHA-256 |")
    md.append("|---|---|")
    shas = {}
    for d in defs + inter:
        shas.setdefault(os.path.basename(d["archivo"]), d["sha"])
    for a in sorted(shas):
        md.append(f"| `{a}` | `{shas[a][:16]}…` |")
    md.append("")
    md.append(
        "> Fuente: fichas verificadas del código Ren'Py de Braviestale "
        "(wiki/verificada/personajes). Las citas son textuales; la asociación con "
        "cada escena es léxica, no una prueba de alcanzabilidad."
    )
    md.append("")

    return {
        "slug": slug,
        "title": nombre,
        "subtitle": f"Personaje secundario · {total_inter} intervención(es) verificada(s)",
        "category_slug": CATEGORY,
        "summary": (
            f"Personaje secundario con {total_inter} intervención(es) verificadas en "
            f"{len(archivos)} archivo(s) del código actual."
        ),
        "content_markdown": "\n".join(md),
        "infobox_json": json.dumps({
            "title": nombre,
            "subtitle": "Personaje Secundario",
            "color": color or "#94a3b8",
            "image": buscar_avatar(slug, image_id),
            "attributes": attrs,
        }, ensure_ascii=False),
        "image_path": buscar_avatar(slug, image_id),
        "tags": f"personajes-secundarios,{slug},npc,verificado",
    }


def main():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    archivos = sorted(f for f in os.listdir(VERIFIED_DIR) if f.endswith(".md"))
    creados, saltados = [], []

    for fname in archivos:
        slug = slugify(fname[:-3])
        if slug in SKIP:
            saltados.append((slug, "protagonista ya existente"))
            continue

        # ¿Ya existe (por slug o por titulo canonico)?
        path = os.path.join(VERIFIED_DIR, fname)
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            texto = fh.read()
        defs, inter = parse_ficha(texto)
        nombre, _, _ = nombre_y_color(defs)

        existente = cur.execute(
            "SELECT slug FROM articles WHERE slug = ? OR title = ?", (slug, nombre)
        ).fetchone() if nombre else None
        if existente:
            saltados.append((slug, f"ya existe como {existente[0]}"))
            continue

        art = construir(slug, defs, inter)
        if not art:
            saltados.append((slug, "sin definir Character"))
            continue

        cur.execute("""
            INSERT OR REPLACE INTO articles
                (slug, title, subtitle, category_slug, summary, content_markdown,
                 infobox_json, image_path, tags, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            art["slug"], art["title"], art["subtitle"], art["category_slug"],
            art["summary"], art["content_markdown"], art["infobox_json"],
            art["image_path"], art["tags"],
        ))
        rowid = cur.execute("SELECT id FROM articles WHERE slug = ?", (slug,)).fetchone()[0]
        cur.execute("DELETE FROM articles_fts WHERE slug = ?", (slug,))
        cur.execute("""
            INSERT INTO articles_fts (slug, title, subtitle, summary, content_markdown, tags)
            SELECT slug, title, subtitle, summary, content_markdown, tags FROM articles WHERE id = ?
        """, (rowid,))

        creados.append((slug, nombre, len(inter)))

    con.commit()

    print(f"Creados/actualizados: {len(creados)}")
    for s, n, c in creados:
        print(f"  + {s:28s} {n:28s} ({c} citas)")
    print(f"\nSaltados: {len(saltados)}")
    for s, r in saltados:
        print(f"  - {s:28s} {r}")

    # Verificacion
    tot = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    dup = cur.execute(
        "SELECT slug, COUNT(*) FROM articles GROUP BY slug HAVING COUNT(*)>1"
    ).fetchall()
    print(f"\nTotal articulos: {tot} | duplicados: {len(dup)}")


if __name__ == "__main__":
    main()
