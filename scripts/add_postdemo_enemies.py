#!/usr/bin/env python3
"""
Braviestale Wiki - Enemigos del postdemo (data/enemigos_postdemo.json).

Cada entrada trae stats reales + `nota_kael` (observacion en mundo) y region,
tomadas del bloque "arte" del propio catalogo.
Idempotente.
"""

import os
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
JH = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh"
JSON_POSTDEMO = os.path.join(JH, "game", "data", "enemigos_postdemo.json")
CATEGORY = "bestiario-enemigos"

COLORES = {"fuego": "#ef4444", "agua": "#3b82f6", "tierra": "#a16207",
           "aire": "#22d3ee", "luz": "#facc15", "sombra": "#a855f7"}
TILDES = {"ladron": "Ladrón", "guerrero": "Guerrero", "berserker": "Berserker",
          "arquero": "Arquero", "mago": "Mago", "curandero": "Curandero",
          "saboteador": "Saboteador", "monje": "Monje", "bestia": "Bestia",
          "maquinista": "Maquinista", "oscuro": "Oscuro", "tanque": "Tanque"}
CONECTORES = {"y", "de", "del", "la", "el", "los", "las", "en"}
PROB_AFIL = {"normal": "20%", "resiste": "10%", "debil": "60%", "nulo": "0%",
            "absorbe": "0% + absorción"}


def titulo(z):
    if not z:
        return z
    p = str(z).replace("_", " ").split()
    out = []
    for i, w in enumerate(p):
        lw = w.lower()
        out.append(lw if (i > 0 and lw in CONECTORES) else w[:1].upper() + w[1:])
    return " ".join(out)


def slugify(n):
    import re
    s = n.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-+", "-", s).strip("-")


def item_visible(i):
    return str(i).replace("_", " ").capitalize()


def main():
    data = json.load(open(JSON_POSTDEMO, encoding="utf-8"))
    enemigos = data["enemigos"]
    arte = data.get("arte", {})

    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    existentes = {r[0] for r in cur.execute("SELECT slug FROM articles")}
    por_norm = {s.replace("enemigo-", "", 1): s for s in existentes}

    creados = 0
    for eid, d in enemigos.items():
        art_e = arte.get(eid, {})
        nombre = d.get("nombre") or art_e.get("nombre") or eid.replace("_", " ").capitalize()
        clave = slugify(nombre)
        if clave in por_norm:
            print(f"  = ya existe: {clave}")
            continue

        elemento = d.get("elemento")
        job = d.get("job")
        nivel = d.get("nivel")
        zona = d.get("zona") or art_e.get("region")
        afin = d.get("afin", {})
        drops = d.get("drops", [])
        arma = d.get("arma")
        jefe = bool(d.get("jefe"))
        aleatorio = d.get("encuentro_aleatorio", True)
        sprite = d.get("sprite")
        nota = art_e.get("nota_kael")
        oro = (d.get("oro_min"), d.get("oro_max"))

        attrs = []
        if nivel is not None:
            attrs.append({"label": "Nivel base", "value": str(nivel)})
        if job:
            attrs.append({"label": "Clase de combate", "value": TILDES.get(job, job.capitalize())})
        if elemento:
            attrs.append({"label": "Elemento", "value": elemento.capitalize()})
        if zona:
            attrs.append({"label": "Zona habitual", "value": titulo(zona)})
        if arma:
            attrs.append({"label": "Arma / tipo de golpe", "value": arma.capitalize()})
        if jefe:
            attrs.append({"label": "Jefe", "value": "Sí"})
        if not aleatorio:
            attrs.append({"label": "Encuentro", "value": "Solo por escena/historia"})

        tipo_txt = titulo(zona) if zona else "sin zona"
        resumen = (("Jefe" if jefe else "Enemigo") + " · " + tipo_txt
                   + (f" · nivel {nivel}" if nivel is not None else "")
                   + (f" · {TILDES.get(job, job)}" if job else "")
                   + ". Datos reales del catálogo postdemo del juego.")

        md = [f"# {nombre}", "",
              f"**ID de catálogo:** `{eid}`  ",
              f"**Región:** {titulo(zona)} (`{zona}`)  " if zona else "",
              "",
              "## Resumen", ""]
        md.append(f"**{nombre}** es una entrada del bestiario postdemo "
                  f"({'jefe' if jefe else 'enemigo'})"
                  + (f", de nivel {nivel}" if nivel is not None else "")
                  + (f" y clase **{TILDES.get(job, job)}**" if job else "")
                  + ".")
        md.append("")
        if nota:
            md.append("## Observación de campo")
            md.append("")
            md.append(f"> **«{nota}»**  ")
            md.append("> — *Nota de Kael*")
            md.append("")
        md.append("## Rol de combate")
        md.append("")
        if arma:
            md.append(f"- **Arma / tipo de golpe:** {arma.capitalize()}.")
        if afin:
            md.append("- **Afinidades elementales:**")
            md.append("")
            md.append("| Elemento | Relación | Probabilidad de estado |")
            md.append("|---|---|---|")
            for k, v in afin.items():
                md.append(f"| {k.capitalize()} | {v} | {PROB_AFIL.get(v, '—')} |")
            md.append("")
        if not aleatorio:
            md.append("- **Encuentro:** no aparece en combates aleatorios; se resuelve por escena.")
            md.append("")
        md.append("## Botín")
        md.append("")
        if drops:
            md.append("| Objeto | Probabilidad | Cantidad | Valor |")
            md.append("|---|---|---|---|")
            for dr in drops:
                cant = f"{dr.get('cantidad_min', 1)}–{dr.get('cantidad_max', 1)}"
                md.append(f"| {item_visible(dr['item'])} | {int(round(dr['probabilidad']*100))}% | {cant} | {dr.get('valor','—')} |")
            md.append("")
        else:
            md.append("Sin botín registrado en el catálogo postdemo.")
            md.append("")
        if oro and oro[0] is not None:
            md.append(f"**Oro que suelta:** entre {oro[0]} y {oro[1]}.")
            md.append("")
        md.append("## Datos de código")
        md.append("")
        md.append(f"- Fuente: `game/data/enemigos_postdemo.json` (bloques `enemigos` y `arte`)")
        if sprite:
            md.append(f"- Sprite registrado: `{sprite}`")
        md.append("")
        md.append("> Ficha generada desde el catálogo postdemo real del juego; la "
                  "observación de campo proviene de `arte[*].nota_kael`.")
        md.append("")

        infobox = {"title": nombre, "subtitle": tipo_txt,
                   "color": COLORES.get(elemento, "#94a3b8"),
                   "image": None, "attributes": attrs}
        slug = f"enemigo-{clave}"
        cur.execute("""
            INSERT OR REPLACE INTO articles
                (slug, title, subtitle, category_slug, summary, content_markdown,
                 infobox_json, image_path, tags, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, CURRENT_TIMESTAMP)
        """, (slug, nombre, resumen, CATEGORY, resumen, "\n".join(md),
              json.dumps(infobox, ensure_ascii=False),
              f"bestiario-enemigos,{eid},postdemo,enemigo"))
        rowid = cur.execute("SELECT id FROM articles WHERE slug=?", (slug,)).fetchone()[0]
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
        cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                       SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                    (rowid,))
        por_norm[clave] = slug
        creados += 1
        print(f"  + {slug:44s} {nombre}")

    con.commit()
    print(f"\nCreados: {creados} | Total articulos:",
          cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0])


if __name__ == "__main__":
    main()
