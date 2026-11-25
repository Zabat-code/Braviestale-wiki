#!/usr/bin/env python3
"""
Braviestale Wiki - Bestiario real del codigo actual.

Fuentes:
- game/data/enemigos.json          -> 44 enemigos con stats, drops, zona, sprite, oro.
- game/13_bestiario.rpy            -> BESTIARIO_FLAVOR (linea narrativa),
                                      ZONA_BESTIARIO, JOB_BESTIARIO, AFIN_BESTIARIO,
                                      BESTIARIO_EXTRA (jefes y enemigos de historia).

Reglas:
- Cada ficha se deriva de datos reales del codigo; nada se inventa.
- Idempotente (INSERT OR REPLACE + reconstruccion de FTS).
- No toca los articulos genericos preexistentes (Ghoul, Lich, Vampiro, ...) que
  provienen del documento de worldbuilding; solo crea los especificos del juego.
"""

import os
import re
import ast
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
JH = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh"
ENEMIGOS_JSON = os.path.join(JH, "game", "data", "enemigos.json")
BESTIARIO_RPY = os.path.join(JH, "game", "13_bestiario.rpy")

CATEGORY = "bestiario-enemigos"

COLORES = {
    "fuego": "#ef4444", "agua": "#3b82f6", "tierra": "#a16207",
    "aire": "#22d3ee", "luz": "#facc15", "sombra": "#a855f7",
}

PROB_AFIL = {"normal": "20%", "resiste": "10%", "debil": "60%", "nulo": "0%", "absorbe": "0% + absorción"}

# Personajes que ya tienen su propio articulo y no requieren ficha de bestiario
SKIP = {"sable", "gorrak"}


def slugify(n):
    s = n.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-+", "-", s).strip("-")


def extraer_dict(fuente, nombre):
    """Saca el literal Python de `NOMBRE = {...}` con indentacion Ren'Py."""
    m = re.search(rf"^\s*{re.escape(nombre)}\s*=\s*\{{", fuente, re.MULTILINE)
    if not m:
        return {}
    i = m.end() - 1
    profundidad = 0
    for j in range(i, len(fuente)):
        c = fuente[j]
        if c == "{":
            profundidad += 1
        elif c == "}":
            profundidad -= 1
            if profundidad == 0:
                return ast.literal_eval(fuente[i:j + 1])
    return {}


def item_visible(item):
    return str(item).replace("_", " ").capitalize()


def construir(eid, d, flavor, zona_txt, job_txt, afil_txt, extra_tipo):
    nombre = d.get("nombre") or flavor.get("nombre") or eid.replace("_", " ").capitalize()
    elemento = d.get("elemento")
    job = d.get("job")
    nivel = d.get("nivel")
    zona = d.get("zona")
    drops = d.get("drops", [])
    arma = d.get("arma")
    sprite = d.get("sprite")
    jefe = d.get("jefe", False)
    oro = (d.get("oro_min"), d.get("oro_max"))
    afin = d.get("afin", {})

    if eid in SKIP:
        return None

    titulo = flavor.get("nombre") or nombre
    color = COLORES.get(elemento, "#94a3b8")
    tipo = extra_tipo if not d else ("jefe" if jefe else (zona_txt.get(zona, "zona desconocida") if zona else "sin zona"))

    attrs = []
    if nivel is not None:
        attrs.append({"label": "Nivel base", "value": str(nivel)})
    if job:
        attrs.append({"label": "Clase de combate", "value": job.capitalize()})
    if elemento:
        attrs.append({"label": "Elemento", "value": elemento.capitalize()})
    if zona:
        attrs.append({"label": "Zona habitual", "value": zona_txt.get(zona, zona)})
    if arma:
        attrs.append({"label": "Arma / tipo de golpe", "value": arma.capitalize()})
    if jefe:
        attrs.append({"label": "Jefe", "value": "Sí"})
    if sprite:
        attrs.append({"label": "Sprite en código", "value": sprite})

    md = [f"# {titulo}", ""]

    lineas_resumen = []
    if eid in flavor and "basica" in flavor[eid]:
        lineas_resumen.append(flavor[eid]["basica"])
    if job and job in job_txt:
        lineas_resumen.append(job_txt[job] + ".")
    md.append("## Resumen")
    md.append("")
    md.append(f"**{titulo}** es una entrada del bestiario del juego. " + " ".join(lineas_resumen))
    md.append("")

    md.append("## Hábitat")
    md.append("")
    if zona:
        md.append(f"Su zona habitual registrada es **{zona_txt.get(zona, zona)}** "
                  f"(`{zona}` en el catálogo de enemigos).")
    else:
        md.append("Sin zona asignada en el catálogo: aparece por escena, no por encuentro aleatorio.")
    md.append("")

    md.append("## Rol de combate")
    md.append("")
    if job and job in job_txt:
        md.append(f"- **{job.capitalize()}:** {job_txt[job]}.")
    if nivel is not None:
        md.append(f"- **Nivel base:** {nivel}.")
    if arma:
        md.append(f"- **Arma / tipo de golpe:** {arma.capitalize()}.")
    if afin:
        md.append("- **Afinidades elementales:**")
        md.append("")
        md.append("| Elemento | Relación | Probabilidad de estado |")
        md.append("|---|---|---|")
        for k, v in afin.items():
            md.append(f"| {k.capitalize()} | {afil_txt.get(v, v)} | {PROB_AFIL.get(v, '—')} |")
        md.append("")
    md.append("")

    md.append("## Botín")
    md.append("")
    if drops:
        md.append("| Objeto | Probabilidad | Cantidad | Valor |")
        md.append("|---|---|---|---|")
        for dr in drops:
            cant = f"{dr.get('cantidad_min', 1)}–{dr.get('cantidad_max', 1)}"
            md.append(f"| {item_visible(dr['item'])} | {int(round(dr['probabilidad'] * 100))}% | {cant} | {dr.get('valor', '—')} |")
        md.append("")
    else:
        md.append("No registra botín en el catálogo actual.")
        md.append("")

    if oro and oro[0] is not None:
        md.append(f"**Oro que suelta:** entre {oro[0]} y {oro[1]}.")
        md.append("")

    md.append("## Datos de código")
    md.append("")
    md.append(f"- ID de catálogo: `{eid}`")
    md.append(f"- Fuente: `game/data/enemigos.json` + `game/13_bestiario.rpy`")
    if sprite:
        md.append(f"- Sprite: `{sprite}`")
    md.append("")
    md.append("> Ficha generada desde los datos reales del juego. El catálogo define nivel, "
              "clase, elemento, zona, afinidades, botín y oro; el flavor narrativo "
              "proviene de `BESTIARIO_FLAVOR`.")
    md.append("")

    summary = (f"{tipo.capitalize()}"
               + (f" de nivel {nivel}" if nivel is not None else "")
               + (f" · {job.capitalize()}" if job else "")
               + (f" · {zona_txt.get(zona, zona)}" if zona else "")
               + ". Datos reales del catálogo de enemigos del juego.")

    return {
        "slug": f"enemigo-{slugify(titulo)}",
        "title": titulo,
        "subtitle": summary,
        "category_slug": CATEGORY,
        "summary": summary,
        "content_markdown": "\n".join(md),
        "infobox_json": json.dumps({
            "title": titulo, "subtitle": tipo.capitalize(), "color": color,
            "image": f"/assets/avatars/enemies/{sprite}.png" if sprite else None,
            "attributes": attrs,
        }, ensure_ascii=False),
        "image_path": f"/assets/avatars/enemies/{sprite}.png" if sprite else None,
        "tags": f"bestiario-enemigos,{eid},enemigo,{job or 'sin-clase'}",
    }


def main():
    source = open(BESTIARIO_RPY, encoding="utf-8").read()
    flavor = extraer_dict(source, "BESTIARIO_FLAVOR")
    zona_txt = extraer_dict(source, "ZONA_BESTIARIO")
    job_txt = extraer_dict(source, "JOB_BESTIARIO")
    afil_txt = extraer_dict(source, "AFIN_BESTIARIO")
    extra = extraer_dict(source, "BESTIARIO_EXTRA")
    jefes = extraer_dict(source, "BESTIARIO_JEFES")

    catalogo = json.load(open(ENEMIGOS_JSON, encoding="utf-8"))["enemigos"]

    # id -> datos (del JSON) o flavor (de historia/jefes)
    todos = dict(catalogo)
    for eid, nombre in extra.items():
        if eid not in todos:
            todos[eid] = {"nombre": nombre, "jefe": eid in jefes}

    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    existentes = {r[0]: r[1] for r in cur.execute("SELECT slug, title FROM articles")}
    por_norm = {}
    for slug, title in existentes.items():
        por_norm.setdefault(slug.replace("enemigo-", "", 1), slug)

    creados, saltados, colision = [], [], []

    for eid, d in todos.items():
        if eid in SKIP:
            saltados.append((eid, "ya es articulo de personaje"))
            continue
        art = construir(eid, d, flavor, zona_txt, job_txt, afil_txt,
                        "jefe" if d.get("jefe") or eid in jefes else "enemigo")
        if not art:
            saltados.append((eid, "sin datos"))
            continue

        clave = slugify(art["title"])
        if clave in por_norm:
            saltados.append((eid, f"ya existe {por_norm[clave]}"))
            continue

        cur.execute("""
            INSERT OR REPLACE INTO articles
                (slug, title, subtitle, category_slug, summary, content_markdown,
                 infobox_json, image_path, tags, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (art["slug"], art["title"], art["subtitle"], art["category_slug"],
              art["summary"], art["content_markdown"], art["infobox_json"],
              art["image_path"], art["tags"]))
        rowid = cur.execute("SELECT id FROM articles WHERE slug=?", (art["slug"],)).fetchone()[0]
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (art["slug"],))
        cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                       SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                    (rowid,))
        creados.append((art["slug"], art["title"]))
        por_norm[clave] = art["slug"]

    con.commit()
    print(f"Creados: {len(creados)}")
    for s, t in creados:
        print(f"  + {s:44s} {t}")
    print(f"\nSaltados: {len(saltados)}")
    for e, r in saltados:
        print(f"  - {e:30s} {r}")

    tot = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    dup = cur.execute("SELECT slug,COUNT(*) FROM articles GROUP BY slug HAVING COUNT(*)>1").fetchall()
    print(f"\nTotal articulos: {tot} | duplicados: {len(dup)}")


if __name__ == "__main__":
    main()
