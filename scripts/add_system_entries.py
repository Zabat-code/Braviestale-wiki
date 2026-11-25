#!/usr/bin/env python3
"""
Braviestale Wiki - Sistemas del juego: campana, estados de combate y objetos.

Fuentes:
- game/64_campana_estado.rpy     -> CAMPANA_ORDEN (18 etapas)
- game/data/estados_tooltips.json -> descripciones de estado (es/en)
- game/data/enemigos.json         -> catalogo de items (id -> nombre visible) y drops
- docs/ajustes_objetos_dones_20261013/CAMBIOS.md -> bonos de Don y botica
"""

import os
import re
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
JH = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh"
DOCS = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh/docs"

CATEGORY = "lore-mundo"


def slugify(n):
    s = n.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-+", "-", s).strip("-")


def guardar(conn, slug, titulo, subtitulo, resumen, md, attrs, tags):
    cur = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO articles
            (slug, title, subtitle, category_slug, summary, content_markdown,
             infobox_json, image_path, tags, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, CURRENT_TIMESTAMP)
    """, (slug, titulo, subtitulo, CATEGORY, resumen, md,
          json.dumps({"title": titulo, "subtitle": subtitulo,
                      "color": "#d97706", "attributes": attrs}, ensure_ascii=False),
          tags))
    rowid = cur.execute("SELECT id FROM articles WHERE slug=?", (slug,)).fetchone()[0]
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                (rowid,))
    return slug


def ampliar(conn, slug, seccion_md):
    cur = conn.cursor()
    fila = cur.execute("SELECT id, content_markdown FROM articles WHERE slug=?", (slug,)).fetchone()
    if not fila:
        print(f"  ! no existe: {slug}")
        return
    art_id, md = fila
    if seccion_md.splitlines()[0] in md:
        print(f"  = ya tiene seccion: {slug}")
        return
    cur.execute("UPDATE articles SET content_markdown=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (md.rstrip() + "\n\n" + seccion_md, art_id))
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                (art_id,))
    print(f"  ~ ampliado: {slug}")


ETAPAS = [
    ("previa", "Previa"),
    ("recuperacion", "Recuperación"),
    ("regreso_aldea", "Regreso a la aldea"),
    ("ballenar", "Puerto Ballenar"),
    ("rovena", "Caleta Rovena"),
    ("infiltracion", "Infiltración"),
    ("base_secta", "Base de la secta"),
    ("extenia", "Extenia"),
    ("palacio", "Palacio"),
    ("rey_escape", "La huida del rey"),
    ("persecucion", "Persecución"),
    ("quazelia_reunion", "Quazelia: reunión"),
    ("quazelia_prueba", "Quazelia: la prueba"),
    ("quazelia_curso", "Quazelia: curso"),
    ("mundo_abierto", "Mundo abierto"),
    ("continente_final", "El Continente Olvidado"),
    ("despedida", "Despedida"),
    ("terminada", "Terminada"),
]


def main():
    con = sqlite3.connect(DB_PATH)

    # ── La campaña ─────────────────────────────────────────────
    slugs = {r[0]: r[1] for r in con.execute("SELECT slug, title FROM articles")}
    md = ["# La campaña", "",
          "El juego avanza por **etapas** definidas en `CAMPANA_ORDEN` "
          "(`game/64_campana_estado.rpy`). Cada etapa marca el arco activo y desbloquea "
          "localizaciones, encargos y condiciones de historia.", "",
          "| # | Etapa | Nombre | Artículo relacionado |", "|---|---|---|---|"]
    for i, (eid, nombre) in enumerate(ETAPAS, 1):
        enlace = ""
        for s, t in slugs.items():
            base = eid.replace("_", "-")
            if base in s or s in base:
                enlace = f"[{t}](#/wiki/{s})"
                break
        md.append(f"| {i} | `{eid}` | {nombre} | {enlace or '—'} |")
    md += ["", "## Notas",
           "",
           "- El orden es lineal: la etapa actual se compara con `CAMPANA_ORDEN.index(...)` "
           "para decidir qué historias de ciudades están disponibles (`68_historias_ciudades.rpy`).",
           "- Condiciones observadas: `qaz_acogida` requiere llegar a `quazelia_prueba`; "
           "`sable_familia` requiere el arco de Sable en nivel ≥ 3.",
           "- Las etapas finales (`mundo_abierto`, `continente_final`, `despedida`) abren el "
           "postgame y el cierre.",
           "", "> Fuente: `game/64_campana_estado.rpy`, `game/68_historias_ciudades.rpy`.", ""]
    guardar(con, "la-campana", "La campaña", "Las 18 etapas de CAMPANA_ORDEN",
            "Recorrido completo de la campaña: 18 etapas ordenadas que marcan arcos, "
            "localizaciones y condiciones de historia.",
            "\n".join(md),
            [{"label": "Tipo", "value": "Estructura de la campaña"},
             {"label": "Etapas", "value": "18"},
             {"label": "Fuente", "value": "CAMPANA_ORDEN"}],
            "lore-mundo,la-campana,campana,etapas")
    print("  + la-campana")

    # ── Estados de combate ──────────────────────────────────────
    tips = json.load(open(os.path.join(JH, "game", "data", "estados_tooltips.json"), encoding="utf-8"))
    md = ["# Estados de combate", "",
          "Estados aplicados por afinidades, runas y armas, con su descripción oficial "
          "(`game/data/estados_tooltips.json`).", "",
          "| Estado | Descripción |", "|---|---|"]
    for k, v in sorted(tips.items()):
        desc = v.get("es", "") if isinstance(v, dict) else str(v)
        md.append(f"| **{k.capitalize()}** | {desc} |")
    md += ["", "La escala de afinidad que dispara estos estados es: `normal` (20% de "
           "probabilidad de estado), `resiste` (10%), `debil` (60%), `nulo` (0%) y "
           "`absorbe` (0% + absorción) (`13_bestiario.rpy`, `AFIN_BESTIARIO`).", "",
           "> Fuente: `game/data/estados_tooltips.json`, `game/13_bestiario.rpy`.", ""]
    guardar(con, "estados-de-combate", "Estados de combate",
            "Afinidades, runas y estados: descripciones oficiales",
            "Catálogo de estados con su descripción oficial y la escala de probabilidades "
            "de afinidad.",
            "\n".join(md),
            [{"label": "Tipo", "value": "Sistema de combate"},
             {"label": "Estados documentados", "value": str(len(tips))},
             {"label": "Fuente", "value": "estados_tooltips.json"}],
            "lore-mundo,estados-de-combate,combate,estados")
    print("  + estados-de-combate")

    # ── Objetos y materiales ───────────────────────────────────
    data = json.load(open(os.path.join(JH, "game", "data", "enemigos.json"), encoding="utf-8"))
    items = data.get("items", {})
    enemigos = data.get("enemigos", {})
    suelta = {}
    for eid, d in enemigos.items():
        for dr in d.get("drops", []):
            suelta.setdefault(dr["item"], []).append(d.get("nombre", eid))

    md = ["# Objetos y materiales", "",
          f"Catálogo de **{len(items)} objetos** con nombre visible, más los enemigos que los "
          "sueltan según el catálogo real (`game/data/enemigos.json`).", "",
          "| Objeto | Lo sueltan |", "|---|---|"]
    for iid, nombre in sorted(items.items(), key=lambda kv: str(kv[1])):
        quienes = suelta.get(iid, [])
        txt = ", ".join(sorted(set(quienes))) if quienes else "— (no registrado como botín)"
        md.append(f"| {nombre} (`{iid}`) | {txt} |")
    md += ["", "## Objetos de botica destacados", "",
           "- **Dupoción:** solo a la venta en boticarias; cuesta exactamente el doble que la "
           "poción de esa tienda y cura el doble de HP, hasta el máximo. No reanima.",
           "- **Runa de Ataque / Defensa / Velocidad Doble:** 70 monedas; duplican ataque, "
           "defensa o agilidad efectiva durante tres turnos del objetivo.",
           "- Máximo diez unidades por objeto.", "",
           "> Fuentes: `game/data/enemigos.json` (items y drops), "
           "`docs/ajustes_objetos_dones_20261013/CAMBIOS.md`, "
           "`game/86_objetos_botica_sable_destigio.rpy`.", ""]
    guardar(con, "objetos-y-materiales", "Objetos y materiales",
            "Catálogo de 72 objetos con nombre visible y quién los suelta",
            "Índice de objetos del juego: materiales, armas y suministros, con los enemigos "
            "que los sueltan según el catálogo real.",
            "\n".join(md),
            [{"label": "Tipo", "value": "Índice de objetos"},
             {"label": "Objetos", "value": str(len(items))},
             {"label": "Con drop registrado", "value": str(len(suelta))}],
            "lore-mundo,objetos-y-materiales,objetos,botin")
    print("  + objetos-y-materiales")

    # ── Ampliar Dones ──────────────────────────────────────────
    ampliar(con, "los-dones-y-afinidades", """## Bonos de Don del protagonista

Los seis Dones otorgan un bono concreto al recibirlos (`docs/ajustes_objetos_dones_20261013/CAMBIOS.md`):

| Don | Bono |
|---|---|
| Fuego | +5 puntos porcentuales de probabilidad de crítico |
| Luz | +5% ataque mágico |
| Sombra | +5% ataque físico |
| Agua | +5% defensa mágica |
| Tierra | +5% defensa física |
| Aire | +5% suerte, carisma y percepción |

El diario anota el bono al recibir el Don y los porcentajes se redondean al entero más
cercano en estadísticas de combate.

> Fuente: `docs/ajustes_objetos_dones_20261013/CAMBIOS.md`.
""")

    con.commit()
    tot = con.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = con.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    print(f"\nTotal articulos: {tot} | filas FTS: {fts}")


if __name__ == "__main__":
    main()
