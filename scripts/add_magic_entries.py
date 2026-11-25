#!/usr/bin/env python3
"""
Braviestale Wiki - Magia y tecnicas combinadas.

Fuentes:
- game/17_magia.rpy              -> MAGIAS, MAGIAS_ESPIRITU, PRIMEROS_AUXILIOS,
                                    MAGIA_PROTA, DEFINITIVAS
- game/15_tecnicas_combinadas.rpy -> COMBOS_INICIALES, DUAL_TECHS, TRIPLE_TECHS
"""

import os
import re
import ast
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
JH = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh/game"
CATEGORY = "lore-mundo"

PERSONAS = {"dorian": "Dorian", "mira": "Mira", "theron": "Theron", "elyra": "Elyra",
            "wren": "Wren", "sable": "Sable", "prota": "Kael (protagonista)"}


def extraer_dict(fuente, nombre):
    m = re.search(rf"^\s*{re.escape(nombre)}\s*=\s*\{{", fuente, re.MULTILINE)
    if not m:
        return {}
    i = m.end() - 1
    prof = 0
    for j in range(i, len(fuente)):
        c = fuente[j]
        if c == "{":
            prof += 1
        elif c == "}":
            prof -= 1
            if prof == 0:
                return ast.literal_eval(fuente[i:j + 1])
    return {}


def extraer_lista(fuente, nombre):
    m = re.search(rf"^\s*{re.escape(nombre)}\s*=\s*\[", fuente, re.MULTILINE)
    if not m:
        return []
    i = m.end() - 1
    prof = 0
    for j in range(i, len(fuente)):
        c = fuente[j]
        if c == "[":
            prof += 1
        elif c == "]":
            prof -= 1
            if prof == 0:
                return ast.literal_eval(fuente[i:j + 1])
    return []


def fila_magia(m):
    partes = [f"Nivel {m.get('nivel','—')}", f"MP {m.get('mp','—')}"]
    if m.get("tipo"):
        partes.append(str(m["tipo"]).replace("_", " "))
    if m.get("elemento"):
        partes.append(m["elemento"].capitalize())
    if m.get("poder") is not None:
        partes.append(f"poder {m['poder']}")
    extras = []
    if m.get("estado"):
        extras.append(f"estado {m['estado']}")
    if m.get("efecto"):
        extras.append(f"efecto {m['efecto']}")
    if m.get("area"):
        extras.append("en área")
    if m.get("drenaje") is not None:
        extras.append(f"drenaje {int(m['drenaje']*100)}%")
    if m.get("crit_bonus") is not None:
        extras.append(f"crítico +{int(m['crit_bonus']*100)}%")
    if extras:
        partes.append(" · ".join(extras))
    return " | ".join(partes)


def main():
    mag = open(os.path.join(JH, "17_magia.rpy"), encoding="utf-8").read()
    comb = open(os.path.join(JH, "15_tecnicas_combinadas.rpy"), encoding="utf-8").read()

    MAGIAS = extraer_dict(mag, "MAGIAS")
    ESPIRITU = extraer_dict(mag, "MAGIAS_ESPIRITU")
    PROTA = extraer_dict(mag, "MAGIA_PROTA")
    DEFS = extraer_dict(mag, "DEFINITIVAS")
    PAX = extraer_dict(mag, "PRIMEROS_AUXILIOS")

    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    # ── Magias ────────────────────────────────────────────────
    md = ["# Magias por personaje", "",
          "Cada compañero tiene su propio repertorio (`game/17_magia.rpy`). "
          "El protagonista aprende según el Don elegido; Sable no usa magia, solo "
          "técnicas físicas de debuff.", ""]

    total = 0
    for pid, lista in MAGIAS.items():
        md.append(f"## {PERSONAS.get(pid, pid)} (`{pid}`)")
        md.append("")
        md.append("| Magia | Detalle |")
        md.append("|---|---|")
        for m in lista:
            md.append(f"| **{m['nombre']}** | {fila_magia(m)} |")
            total += 1
        md.append("")

    md.append("## Magias de espíritu")
    md.append("")
    md.append("Recompensas de espíritu por personaje (`MAGIAS_ESPIRITU`), vinculadas a una bandera de historia:")
    md.append("")
    md.append("| Persona | Magia | Detalle | Desbloqueo |")
    md.append("|---|---|---|---|")
    for pid, d in ESPIRITU.items():
        m = d["magia"]
        md.append(f"| {PERSONAS.get(pid,pid)} | **{m['nombre']}** | {fila_magia(m)} | `{d['flag']}` |")
        total += 1
    md.append("")

    md.append("## Magia del protagonista (según Don)")
    md.append("")
    md.append("El protagonista añade **Primeros Auxilios** ("
              f"nivel {PAX.get('nivel')}, MP {PAX.get('mp')}, poder {PAX.get('poder')}) y, según su Don, este repertorio:")
    md.append("")
    for don, lista in PROTA.items():
        md.append(f"### Don {don.capitalize()}")
        md.append("")
        md.append("| Magia | Detalle |")
        md.append("|---|---|")
        for m in lista:
            md.append(f"| **{m['nombre']}** | {fila_magia(m)} |")
            total += 1
        md.append("")

    md.append("## Definitivas")
    md.append("")
    md.append("| Persona | Definitiva | Nivel | MP | Tipo |")
    md.append("|---|---|---|---|---|")
    for pid, m in DEFS.items():
        md.append(f"| {PERSONAS.get(pid,pid)} | **{m['nombre']}** | {m.get('nivel','—')} | "
                  f"{m.get('mp','—')} | {str(m.get('tipo','')).replace('_',' ')} |")
    md.append("")
    md.append("> Fuente: `game/17_magia.rpy`.")
    md.append("")

    guardar(con, "magias-por-personaje", "Magias por personaje",
            "Repertorio por personaje, magias de espíritu y definitivas",
            f"Repertorio mágico del juego: {total} entradas entre compañeros, magias de "
            f"espíritu, magia del protagonista por Don y definitivas.",
            "\n".join(md),
            [{"label": "Tipo", "value": "Sistema de magia"},
             {"label": "Entradas", "value": str(total)},
             {"label": "Fuente", "value": "17_magia.rpy"}],
            "lore-mundo,magias,combate,sistema")
    print("  + magias-por-personaje")

    # ── Técnicas combinadas ───────────────────────────────────
    INI = extraer_lista(comb, "COMBOS_INICIALES")
    DUAL = extraer_lista(comb, "DUAL_TECHS")
    TRIPLE = extraer_lista(comb, "TRIPLE_TECHS")

    def nom(mi):
        return ", ".join(PERSONAS.get(x, x) for x in mi)

    md = ["# Técnicas combinadas", "",
          "Técnicas que ejecutan dos o tres personajes a la vez "
          "(`game/15_tecnicas_combinadas.rpy`).", ""]

    md.append("## Combinaciones iniciales")
    md.append("")
    md.append("| Técnica | Miembros | Coste |")
    md.append("|---|---|---|")
    for c in INI:
        coste = ", ".join(f"{PERSONAS.get(k,k)} {v}" for k, v in c.get("costos", {}).items())
        md.append(f"| **{c['nombre']}** ({c.get('tipo','')}) | {nom(c['miembros'])} | {coste} |")
    md.append("")

    md.append("## Técnicas duales")
    md.append("")
    md.append("| Técnica | Miembros |")
    md.append("|---|---|")
    for c in DUAL:
        md.append(f"| **{c['nombre']}** | {nom(c['miembros'])} |")
    md.append("")

    md.append("## Técnicas triples")
    md.append("")
    md.append("| Técnica | Miembros |")
    md.append("|---|---|")
    for c in TRIPLE:
        md.append(f"| **{c['nombre']}** | {nom(c['miembros'])} |")
    md.append("")
    md.append("> Fuente: `game/15_tecnicas_combinadas.rpy`.")
    md.append("")

    guardar(con, "tecnicas-combinadas", "Técnicas combinadas",
            "Combos por parejas y tríos del grupo",
            f"{len(INI)} combinaciones iniciales, {len(DUAL)} técnicas duales y "
            f"{len(TRIPLE)} triples.",
            "\n".join(md),
            [{"label": "Tipo", "value": "Sistema de combate"},
             {"label": "Iniciales", "value": str(len(INI))},
             {"label": "Duales", "value": str(len(DUAL))},
             {"label": "Triples", "value": str(len(TRIPLE))}],
            "lore-mundo,tecnicas-combinadas,combate,sistema")
    print("  + tecnicas-combinadas")

    con.commit()
    tot = con.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    print("Total articulos:", tot)


def guardar(conn, slug, titulo, subtitulo, resumen, md, attrs, tags):
    cur = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO articles
            (slug, title, subtitle, category_slug, summary, content_markdown,
             infobox_json, image_path, tags, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, CURRENT_TIMESTAMP)
    """, (slug, titulo, subtitulo, CATEGORY, resumen, md,
          json.dumps({"title": titulo, "subtitle": subtitulo, "color": "#d97706",
                      "attributes": attrs}, ensure_ascii=False), tags))
    rowid = cur.execute("SELECT id FROM articles WHERE slug=?", (slug,)).fetchone()[0]
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                (rowid,))


if __name__ == "__main__":
    main()
