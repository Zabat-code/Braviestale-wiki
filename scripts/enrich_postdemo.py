#!/usr/bin/env python3
"""
Braviestale Wiki - Imagenes y escenas reales para los articulos postdemo.

Hace dos cosas verificables:
1. Copia los sprites reales del juego a public/assets/avatars/ y los vincula en
   articles.image_path + infobox.image (NPCs: dev_ph_<pid>.webp; enemigos: su
   sprite declarado en enemigos_postdemo.json -> arte[eid].sprite).
2. Anade a cada ficha de NPC una seccion «Apariciones en arcos» con las lineas
   textuales que el propio catalogo de historias le asigna (arcos -> escenas ->
   lineas), y mejora el subtitulo con el oficio.

No inventa dialogos: solo transcribe los que aparecen en el catalogo.
"""

import os
import re
import json
import shutil
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
JH = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh"
DIR_NPC = os.path.join(JH, "game/images/dev_placeholders/personajes")
DIR_AVATAR = os.path.join(BASE_DIR, "public/assets/avatars/personajes")
DIR_ENEMY = os.path.join(BASE_DIR, "public/assets/avatars/enemies")

LIMITE_LINEAS = 12


def norm(s):
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-+", "-", s).strip("-")


def slugify(n):
    return norm(n)


def buscar_sprite(en):
    """Resuelve la ruta real del sprite de un enemigo postdemo."""
    base = re.sub(r"\.webp$", "", en["sprite"].split("/")[-1])
    candidatos = []
    for sub in ["catalogo120", "historias", ""]:
        d = os.path.join(JH, "game/images/enemigos", sub)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            stem = re.sub(r"\.webp$", "", f)
            if stem == base or stem.startswith(base.rsplit("-v", 1)[0]):
                candidatos.append(os.path.join(d, f))
    return candidatos[0] if candidatos else None


def main():
    os.makedirs(DIR_AVATAR, exist_ok=True)
    os.makedirs(DIR_ENEMY, exist_ok=True)

    pd = json.load(open(os.path.join(JH, "game/data/historias_postdemo.json"), encoding="utf-8"))
    pers, arcos = pd["personajes"], pd.get("arcos", {})
    endata = json.load(open(os.path.join(JH, "game/data/enemigos_postdemo.json"), encoding="utf-8"))
    earte = endata.get("arte", {})

    # lineas por personaje
    # compañeros de nodo (mismo lugar en el catalogo `reparto`)
    por_nodo = {}
    for nodo, pids in pd.get("reparto", {}).items():
        for x in pids:
            por_nodo.setdefault(x, set()).add(nodo)
    companeros = {}
    nodos_de = {}
    for nodo, pids in pd.get("reparto", {}).items():
        for x in pids:
            nodos_de.setdefault(x, nodo)
    for pid in pers:
        nodo = nodos_de.get(pid)
        if not nodo:
            continue
        otros = [o for o in pd["reparto"].get(nodo, []) if o != pid]
        if otros:
            companeros[pid] = (nodo, otros)

    lineas = {}
    for aid, a in arcos.items():
        for esc in a.get("escenas", []):
            nodo = esc.get("nodo")
            for par in esc.get("lineas", []):
                if not par or len(par) < 2 or par[0] == "_":
                    continue
                lineas.setdefault(par[0], []).append((aid, nodo, par[1]))

    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    # ── NPCs postdemo ─────────────────────────────────────────
    n_img = n_esc = 0
    for pid, f in pers.items():
        slug = slugify(pid)
        row = cur.execute("SELECT id, content_markdown, subtitle FROM articles WHERE slug=?",
                          (slug,)).fetchone()
        if not row:
            continue
        art_id, md, sub = row
        nombre = f.get("nombre") or pid.replace("_", " ")
        oficio = f.get("oficio")
        region_cod = (f.get("ciudad") or "").upper()
        REGIONES = {"BAL": "Puerto Ballenar", "ROV": "Caleta Rovena", "WYN": "Bahía Wyndmere",
                    "LUM": "Lumensia", "SLV": "Slevferia", "EXT": "Extenia",
                    "QAZ": "Quazelia", "CIU": "Ciudadela"}
        region = REGIONES.get(region_cod, None)

        # 1) imagen
        origen = os.path.join(DIR_NPC, f"dev_ph_{pid}.webp")
        img_rel = None
        if os.path.exists(origen):
            destino = os.path.join(DIR_AVATAR, f"{pid}.webp")
            shutil.copy2(origen, destino)
            img_rel = f"/assets/avatars/personajes/{pid}.webp"
            n_img += 1

        # 2) subtitulo con oficio
        nuevo_sub = (f"{oficio.split('.')[0].strip()} · {region}" if (oficio and region)
                     else (f"Habitante · {region}" if region else sub))

        # 3) escenas
        propias = lineas.get(pid, [])
        nuevo_md = md
        if propias and "## Apariciones en arcos" not in md:
            tabla = ["## Apariciones en arcos", "",
                     "Líneas que el catálogo de historias postdemo le asigna a este personaje:", "",
                     "| Arco | Nodo | Línea |", "|---|---|---|"]
            for aid, nodo, texto in propias[:LIMITE_LINEAS]:
                txt = texto.replace("|", "\\|")
                tabla.append(f"| `{aid}` | `{nodo}` | {txt} |")
            if len(propias) > LIMITE_LINEAS:
                tabla.append(f"| … | … | *{len(propias)-LIMITE_LINEAS} líneas más* |")
            nuevo_md = md.rstrip() + "\n\n" + "\n".join(tabla) + "\n"
            n_esc += 1

        # 3b) companeros de nodo
        if pid in companeros and "## Compañeros de nodo" not in nuevo_md:
            nodo, otros = companeros[pid]
            nombres = []
            for o in otros[:8]:
                nom_o = pers.get(o, {}).get("nombre") or o.replace("_", " ").capitalize()
                nombres.append(f"{nom_o} (`{o}`)")
            bloque = ["## Compañeros de nodo", "",
                      f"Otros personajes presentes en el mismo lugar (`{nodo}`) según el "
                      f"catálogo de historias postdemo:", "",
                      "- " + "\n- ".join(nombres)]
            if len(otros) > 8:
                bloque.append(f"- … y {len(otros)-8} más")
            nuevo_md = nuevo_md.rstrip() + "\n\n" + "\n".join(bloque) + "\n"

        inf = cur.execute("SELECT infobox_json FROM articles WHERE id=?", (art_id,)).fetchone()[0]
        infj = json.loads(inf) if inf else {"title": nombre, "attributes": []}
        infj["image"] = img_rel
        if not infj.get("subtitle"):
            infj["subtitle"] = nuevo_sub

        cur.execute("""UPDATE articles SET subtitle=?, content_markdown=?, infobox_json=?,
                       image_path=COALESCE(?, image_path), updated_at=CURRENT_TIMESTAMP
                       WHERE id=?""",
                    (nuevo_sub, nuevo_md, json.dumps(infj, ensure_ascii=False), img_rel, art_id))
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
        cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                       SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                    (art_id,))

    # ── Enemigos postdemo ─────────────────────────────────────
    n_en = 0
    for eid, a in earte.items():
        # el articulo se creo con slug derivado del nombre, no del id
        row = cur.execute(
            "SELECT id, image_path FROM articles WHERE (','||tags||',') LIKE ?",
            (f"%,{eid},%",)).fetchone()
        if not row:
            continue
        art_id, img_actual = row
        origen = buscar_sprite(a)
        if not origen:
            continue
        nombre_destino = f"{eid}.webp"
        destino = os.path.join(DIR_ENEMY, nombre_destino)
        shutil.copy2(origen, destino)
        rel = f"/assets/avatars/enemies/{nombre_destino}"
        inf = cur.execute("SELECT infobox_json FROM articles WHERE id=?", (art_id,)).fetchone()[0]
        infj = json.loads(inf) if inf else {}
        infj["image"] = rel
        cur.execute("""UPDATE articles SET image_path=?, infobox_json=?, updated_at=CURRENT_TIMESTAMP
                       WHERE id=?""", (rel, json.dumps(infj, ensure_ascii=False), art_id))
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
        cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                       SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                    (art_id,))
        n_en += 1

    con.commit()
    print(f"NPCs postdemo con imagen: {n_img}/{len(pers)} | con escenas anadidas: {n_esc}")
    print(f"Enemigos postdemo con imagen: {n_en}/{len(earte)}")


if __name__ == "__main__":
    main()
