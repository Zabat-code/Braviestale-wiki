#!/usr/bin/env python3
"""
Braviestale Wiki - Personajes de las historias postdemo.

Fuente: game/data/historias_postdemo.json
  personajes[pid] = {nombre, nodo, oficio, ciudad, frases, arte, autoridad,
                    personalidad, fuente}
  arcos[ARCO] = {foco: [...], escenas: [{nodo, lineas: [[pid, texto], ...]}]}

Cada ficha declara su estado de verificacion en el campo "autoridad".
Idempotente.
"""

import os
import re
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
JH = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh"
JSON_PD = os.path.join(JH, "game", "data", "historias_postdemo.json")
CATEGORY = "personajes-secundarios"

REGIONES = {
    "BAL": ("Puerto Ballenar", "puerto-ballenar"),
    "ROV": ("Caleta Rovena", "caleta-rovena"),
    "WYN": ("Bahía Wyndmere", "bahia-wyndmere"),
    "LUM": ("Lumensia", "lumensia"),
    "SLV": ("Slevferia", "slevferia"),
    "EXT": ("Extenia", "extenia"),
    "QAZ": ("Quazelia", "quazelia"),
    "CIU": ("Ciudadela", "ciudadela-del-valle-hondo"),
}


def slugify(n):
    s = n.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-+", "-", s).strip("-")


def nodo_legible(n):
    if not n:
        return None
    return n.replace("_", " ").capitalize()


def main():
    d = json.load(open(JSON_PD, encoding="utf-8"))
    pers = d["personajes"]
    arcos = d.get("arcos", {})

    # en que arcos aparece cada personaje
    presencia = {}
    for aid, a in arcos.items():
        pids = set(a.get("foco", []))
        for esc in a.get("escenas", []):
            for par in esc.get("lineas", []):
                if par and par[0] != "_":
                    pids.add(par[0])
        for pid in pids:
            presencia.setdefault(pid, []).append(aid)

    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    existentes = {r[0]: r[1] for r in cur.execute("SELECT slug, title FROM articles")}

    creados, saltados = 0, 0
    for pid, f in sorted(pers.items()):
        nombre = f.get("nombre") or pid.replace("_", " ").capitalize()
        slug = slugify(pid)
        if slug in existentes or nombre in existentes.values():
            saltados += 1
            continue

        ciudad_cod = (f.get("ciudad") or "").upper()
        region, region_slug = REGIONES.get(ciudad_cod, (None, None))
        oficio = f.get("oficio")
        nodo = f.get("nodo")
        personalidad = f.get("personalidad")
        frases = f.get("frases", [])
        autoridad = f.get("autoridad")
        fuente = f.get("fuente")

        attrs = [
            {"label": "ID interno", "value": pid},
            {"label": "Bloque", "value": "Historias postdemo"},
        ]
        if region:
            attrs.append({"label": "Región", "value": region})
        if nodo:
            attrs.append({"label": "Localización (nodo)", "value": nodo})
        if oficio:
            attrs.append({"label": "Oficio / papel", "value": oficio})

        md = [f"# {nombre}", ""]
        md.append(f"**ID interno:** `{pid}`  ")
        if region:
            md.append(f"**Región:** {region}  ")
        if nodo:
            md.append(f"**Localización:** `{nodo}`  ")
        if oficio:
            md.append(f"**Oficio:** {oficio}  ")
        md.append("")

        md.append("## Resumen")
        md.append("")
        partes = []
        if oficio:
            partes.append(oficio[0].lower() + oficio[1:] if oficio.isupper() is False else oficio)
        if region:
            partes.append(f"en {region}")
        md.append(f"**{nombre}** es un habitante del bloque de **historias postdemo**"
                  + (f" ({'; '.join(partes)})" if partes else "")
                  + ". Su ficha consolida los datos del catálogo de historias: ubicación, "
                    "oficio, personalidad y frases.")
        md.append("")

        if personalidad:
            md.append("## Personalidad")
            md.append("")
            md.append(personalidad)
            md.append("")

        if frases:
            md.append("## Frases")
            md.append("")
            for fr in frases[:6]:
                md.append(f"> **«{fr}»**")
                md.append("")

        apariciones = presencia.get(pid, [])
        if apariciones:
            md.append("## Arcos en los que aparece")
            md.append("")
            md.append(", ".join(f"`{a}`" for a in sorted(apariciones)))
            md.append("")

        md.append("## Fuente y estado de verificación")
        md.append("")
        if fuente:
            md.append(f"- **Fuente:** `{fuente}`")
        if autoridad:
            md.append(f"- **Estado:** {autoridad}")
        md.append("- **Catálogo:** `game/data/historias_postdemo.json` (`personajes`, `arcos`)")
        md.append("")

        resumen = (f"Habitante de {region or 'Braviestale'}"
                   + (f" · {oficio}" if oficio else "")
                   + ". Personaje del bloque de historias postdemo.")

        cur.execute("""
            INSERT OR REPLACE INTO articles
                (slug, title, subtitle, category_slug, summary, content_markdown,
                 infobox_json, image_path, tags, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, CURRENT_TIMESTAMP)
        """, (slug, nombre, f"Historias postdemo · {region or 'mundo'}", CATEGORY,
              resumen, "\n".join(md),
              json.dumps({"title": nombre,
                          "subtitle": f"Historias postdemo · {region or 'mundo'}",
                          "color": "#94a3b8", "attributes": attrs}, ensure_ascii=False),
              f"personajes-secundarios,{slug},postdemo,npc,{ciudad_cod.lower()}"))
        rowid = cur.execute("SELECT id FROM articles WHERE slug=?", (slug,)).fetchone()[0]
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
        cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                       SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                    (rowid,))
        existentes[slug] = nombre
        creados += 1

    con.commit()
    print(f"Creados: {creados} | Saltados (ya existian): {saltados}")
    print("Total articulos:", cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0])


if __name__ == "__main__":
    main()
