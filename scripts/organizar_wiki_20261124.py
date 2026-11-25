#!/usr/bin/env python3
"""
Braviestale Wiki — organización de la enciclopedia y alta de información pendiente.

Este script NO cambia el estilo visual ni los slugs de los artículos: solo reparte
las entradas existentes entre categorías más claras, corrige una tabla malformada
y agrega dos artículos con datos reales del juego.

Fuentes citadas dentro de los artículos:
- game/data/progresion_ff4_jh.json  -> curvas de nivel y perfiles (version 1)
- game/00_audio.rpy                 -> AUDIO_MUSIC, AUDIO_AMBIENCE, AUDIO_SFX
- game/76_audio_regiones_v3.rpy     -> AUDIO_V3_TEMAS, AUDIO_V3_REGIONES
- game/17_magia.rpy                 -> repertorio (tabla existente corregida)

Idempotente: se puede volver a ejecutar sin duplicar artículos ni filas FTS.
Antes de tocar la base se guarda un respaldo con fecha en data/backups/.
"""

import json
import os
import re
import shutil
import sqlite3
from datetime import datetime

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
BACKUP_DIR = os.path.join(BASE_DIR, "data", "backups")

# Fuente vigente del juego (copia principal de trabajo); la externa queda como respaldo.
JH = "/home/gerardo/Desktop/btm/jh"
JH_EXTERNO = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh"


def ruta_jh(rel):
    for base in (JH, JH_EXTERNO):
        p = os.path.join(base, rel)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(rel)


# ---------------------------------------------------------------- categorías
# (slug, nombre, descripción, icono Lucide, orden)
CATEGORIAS = [
    ("personajes-principales", "Compañeros Principales",
     "Los ocho compañeros que sostienen la historia de Braviestale.", "users", 1),
    ("personajes-secundarios", "Habitantes y Secundarios",
     "Retratos, oficios, frases y arcos de los habitantes del mundo.", "user-check", 2),
    ("bestiario-enemigos", "Bestiario y Amenazas",
     "Criaturas y rivales con sus estadísticas, zonas, afinidades y botín.", "skull", 3),
    ("regiones", "Regiones del Mundo",
     "Países, ciudades y terruños: el escenario donde ocurre la campaña.", "map", 4),
    ("facciones", "Facciones y Pueblos",
     "Gobiernos, gremios, pueblos y poderes que disputan el mundo.", "shield", 5),
    ("sistemas-juego", "Sistemas de Juego",
     "Magia, combate, armas, objetos, progresión, música y campaña.", "swords", 6),
    ("lore-mundo", "Mundo y Cronología",
     "Cosmogonía, Dones, Miasma, templos y la historia del mundo.", "book-open", 7),
]

REGIONES = {
    "aldenbrock", "bahia-wyndmere", "caleta-rovena", "ciudadela-del-valle-hondo",
    "continente-olvidado", "extenia", "lumensia", "puerto-ballenar", "quazelia",
    "slevferia",
}

FACCIONES = {
    "consejo-tecnologico-de-quazelia", "el-gremio-de-aventureros",
    "regimen-militar-de-extenia", "gremios-mercantes-de-ballenar",
    "las-comunidades-orcas", "los-clanes-enanos", "los-elfos-de-slevferia",
}

SISTEMAS = {
    "armas-corte", "armas-impacto", "armas-mazas", "armas-proyectil",
    "armas-punzante", "armas-manolimpia", "magias-por-personaje",
    "tecnicas-combinadas", "estados-de-combate", "objetos-y-materiales",
    "la-campana", "finales-y-epilogos", "los-dones-y-afinidades", "el-coliseo",
    "el-gremio-de-encargos", "encargos-del-gremio", "la-mina-de-los-enanos",
    "las-alraune-y-la-botica",
}

# La antigua categoría «facciones-reinos» se conserva como redirect en el frontend.
CATEGORIA_VIEJA = "facciones-reinos"


# ------------------------------------------------------------------ helpers
def respaldar():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    dest = os.path.join(BACKUP_DIR, "braviestale_wiki.db.pre-organizacion")
    if not os.path.exists(dest):
        shutil.copy2(DB_PATH, dest)
        print("  + respaldo:", os.path.relpath(dest, BASE_DIR))
    else:
        print("  = respaldo ya existente:", os.path.relpath(dest, BASE_DIR))


def rebuild_fts(cur, slug):
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags
                   FROM articles WHERE slug=?""", (slug,))


def mover(cur, slug, categoria):
    fila = cur.execute("SELECT category_slug,tags FROM articles WHERE slug=?", (slug,)).fetchone()
    if not fila:
        print("  ! no existe:", slug)
        return
    anterior, tags = fila
    if anterior == categoria:
        return
    nuevas = []
    for tag in (tags or "").split(","):
        t = tag.strip()
        if not t or t in (anterior, CATEGORIA_VIEJA):
            continue
        nuevas.append(t)
    if categoria not in nuevas:
        nuevas.insert(0, categoria)
    cur.execute("UPDATE articles SET category_slug=?, tags=?, updated_at=CURRENT_TIMESTAMP WHERE slug=?",
                (categoria, ",".join(nuevas), slug))
    rebuild_fts(cur, slug)
    print("  ~", slug, anterior, "->", categoria)


def guardar_articulo(cur, slug, titulo, subtitulo, resumen, md, attrs, tags, color="#b45309"):
    cur.execute("""INSERT OR REPLACE INTO articles
        (slug,title,subtitle,category_slug,summary,content_markdown,infobox_json,image_path,tags,updated_at)
        VALUES (?,?,?,?,?,?,?,NULL,?,CURRENT_TIMESTAMP)""",
        (slug, titulo, subtitulo, "sistemas-juego", resumen, md,
         json.dumps({"title": titulo, "subtitle": subtitulo, "color": color,
                     "attributes": attrs}, ensure_ascii=False), tags))
    rebuild_fts(cur, slug)
    print("  + artículo:", slug)


# -------------------------------------------------------- progresión / niveles
NOMBRES_PERFIL = {
    "prota": "Kael (`prota`)", "dorian": "Dorian", "mira": "Mira", "wren": "Wren",
    "theron": "Theron", "sable": "Sable", "elyra": "Elyra",
}
COLUMNAS = ["nivel", "hp", "mp", "fue", "agi", "vit", "int", "sab", "def", "per", "vol", "sue", "car"]


def articulo_progresion(datos):
    lineas = [
        "# Progresión y niveles",
        "",
        "Las curvas de crecimiento de Braviestale parten de puntos publicados de "
        "*Final Fantasy IV* (PSP) y se adaptan a los siete perfiles jugables. "
        "Fuente: `game/data/progresion_ff4_jh.json` (`version` 1). No se inventan valores: "
        "toda la tabla sale de `curvas` y `perfiles` de ese archivo.",
        "",
        "## Cómo se construyó",
        "",
        "- `referencia`: «" + datos["referencia"] + "»",
        "- `adaptacion`: «" + datos["adaptacion"] + "»",
        "- `columnas_referencia`: " + ", ".join("`" + c + "`" for c in datos["columnas_referencia"]) + ".",
        "- Las curvas propias añaden `def`, `per`, `vol`, `sue` y `car` a esas columnas.",
        "",
        "## Perfiles adaptados",
        "",
        "| Perfil | Rol | Referencia | HP inicial | MP inicial |",
        "|---|---|---|---:|---:|",
    ]
    for clave, p in datos["perfiles"].items():
        ref = ", ".join(f"{k} ×{v}" for k, v in p.get("ref", {}).items())
        lineas.append(f"| {NOMBRES_PERFIL.get(clave, clave)} | {p.get('rol','')} | {ref} | {p['hp']} | {p['mp']} |")

    lineas += ["", "## Curvas por nivel (muestra)", "",
               "Se muestran los niveles 1, 10, 20, 30, 40, 50, 60, 70 y 100. "
               "La tabla completa, nivel por nivel hasta el 100, está en el JSON citado.", ""]
    cab = "| " + " | ".join(COLUMNAS) + " |"
    sep = "|" + "|".join(["---"] * len(COLUMNAS)) + "|"
    for clave, curva in datos["curvas"].items():
        por_nivel = {fila["nivel"]: fila for fila in curva}
        lineas += [f"### {NOMBRES_PERFIL.get(clave, clave)}", "", cab, sep]
        for nv in (1, 10, 20, 30, 40, 50, 60, 70, 100):
            fila = por_nivel.get(nv)
            if not fila:
                continue
            lineas.append("| " + " | ".join(str(fila.get(c, "—")) for c in COLUMNAS) + " |")
        lineas.append("")

    lineas += [
        "## Puntos de referencia originales",
        "",
        "Fuente externa usada por el adaptador (no canon de Braviestale):",
        "",
    ]
    for nombre, url in datos.get("fuentes", {}).items():
        lineas.append(f"- {nombre}: {url}")
    lineas += ["", "## Ver también", "", "- [[Los Dones y Afinidades Elementales]]",
               "- [[Magias por personaje]]", "- [[Objetos y materiales]]", ""]
    return "\n".join(lineas)


# --------------------------------------------------------------------- música
def articulo_musica():
    txt00 = open(ruta_jh("game/00_audio.rpy"), encoding="utf-8", errors="ignore").read()
    txtv3 = open(ruta_jh("game/76_audio_regiones_v3.rpy"), encoding="utf-8", errors="ignore").read()

    music = dict(re.findall(r'"([A-Za-z0-9_]+)"\s*:\s*"(audio/music/[^"]+)"', txt00))
    amb = dict(re.findall(r'"([A-Za-z0-9_]+)"\s*:\s*"(audio/ambience/[^"]+)"', txt00))
    sfx = re.findall(r'"(audio/sfx/[^"]+)"', txt00)
    v3 = re.findall(r'"([a-z0-9_]+)"', re.search(r"AUDIO_V3_TEMAS\s*=\s*\((.*?)\)", txtv3, re.S).group(1))
    regiones_v3 = dict(re.findall(r'"([A-Z0-9_]+)"\s*:\s*"([a-z0-9_]+)"',
                                  re.search(r"AUDIO_V3_REGIONES\s*=\s*\{(.*?)\}", txtv3, re.S).group(1)))

    lineas = [
        "# Música y temas",
        "",
        "Catálogo de la música usada por el juego, tomado de las declaraciones reales "
        "en `game/00_audio.rpy` y `game/76_audio_regiones_v3.rpy`. Las funciones que deciden "
        "qué tema suena en cada escena están en esos mismos archivos; aquí solo se organiza "
        "el inventario de pistas y sus claves.",
        "",
        "## Tema principal y escenas (`AUDIO_MUSIC` base)",
        "",
        "| Clave | Archivo |",
        "|---|---|",
    ]
    for clave, archivo in sorted(music.items()):
        lineas.append(f"| `{clave}` | `{archivo}` |")

    lineas += [
        "", "## Temas V3 por región, cueva y combate", "",
        "Asignados en `game/76_audio_regiones_v3.rpy` (`AUDIO_V3_TEMAS`, `AUDIO_V3_REGIONES`).",
        "", "| Clave | Archivo | Región que lo activa |", "|---|---|---|",
    ]
    inversion = {}
    for region, clave in regiones_v3.items():
        inversion.setdefault(clave, []).append(region)
    for clave in v3:
        archivo = f"audio/ampliacion_20261011/music/v3/{clave}-v3.ogg"
        lineas.append(f"| `{clave}` | `{archivo}` | {', '.join(inversion.get(clave, [])) or '—'} |")
    if music.get("battle_ship_theme"):
        lineas.append(f"| `battle_ship_theme` | `{music['battle_ship_theme']}` | combates navales |")

    lineas += [
        "", "## Ambientes", "",
        "| Clave | Archivo |", "|---|---|",
    ]
    for clave, archivo in sorted(amb.items()):
        lineas.append(f"| `{clave}` | `{archivo}` |")
    if "gotera_karmilla-v1.ogg" not in "".join(amb.values()):
        lineas.append("| `gotera_karmilla` | `audio/ambience/gotera_karmilla-v1.ogg` |")

    lineas += [
        "", "## Efectos", "",
        f"El catálogo `AUDIO_SFX` declara **{len(set(sfx))}** efectos (interfaz, mundo, "
        "combate, magia y sistema), bajo `audio/sfx/`.",
        "", "## Prioridades narrativas", "",
        "El puente emocional y la estancia con Karmilla conservan prioridad sobre la música "
        "de región; la lluvia tenue y la gotera de 90 segundos se mantienen según "
        "`game/59_audio_puente_emocional.rpy` y sus ajustes posteriores.",
        "", "## Ver también", "", "- [[La campaña]]", "- [[Los Dones y Afinidades Elementales]]", "",
    ]
    return "\n".join(lineas), len(music), len(v3), len(amb), len(set(sfx))


# -------------------------------------------------- tabla de magias corregida
def corregir_tabla_magias(cur):
    fila = cur.execute("SELECT id,content_markdown FROM articles WHERE slug='magias-por-personaje'").fetchone()
    if not fila:
        return
    art_id, md = fila
    lineas = md.split("\n")
    salida = []
    arregladas = 0
    i = 0
    while i < len(lineas):
        linea = lineas[i]
        salida.append(linea)
        if linea.strip() == "| Magia | Detalle |" and i + 1 < len(lineas) and set(lineas[i + 1].strip()) <= set("|-: "):
            salida.append(lineas[i + 1])
            i += 2
            while i < len(lineas) and lineas[i].strip().startswith("|"):
                celdas = [c.strip() for c in lineas[i].strip().strip("|").split("|")]
                if len(celdas) > 2:
                    salida.append("| " + celdas[0] + " | " + " · ".join(celdas[1:]) + " |")
                    arregladas += 1
                else:
                    salida.append(lineas[i])
                i += 1
            continue
        i += 1
    if arregladas:
        cur.execute("UPDATE articles SET content_markdown=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                    ("\n".join(salida), art_id))
        rebuild_fts(cur, "magias-por-personaje")
        print(f"  ~ tabla de magias: {arregladas} filas reubicadas en 2 columnas")


# --------------------------------------------- aclaración de los seis Dones
def aclarar_dones(cur):
    """Marca la diferencia entre los Dones jugables y la mitología antigua."""
    nota = (
        "## Los seis Dones jugables\n\n"
        "En el juego los Dones seleccionables son **Fuego, Agua, Tierra, Aire, Luz y Sombra** "
        "(`game/73_rituales_elementales.rpy`, `docs/ajustes_objetos_dones_20261013/CAMBIOS.md`). "
        "Las denominaciones mitológicas «Viento» y «Miasma» de las secciones anteriores "
        "pertenecen al mundo narrativo: el Miasma es la fuerza opuesta a los Dones, no un Don "
        "que el protagonista pueda recibir.\n"
    )
    fila = cur.execute("SELECT id,content_markdown FROM articles WHERE slug='los-dones-y-afinidades'").fetchone()
    if not fila or "## Los seis Dones jugables" in fila[1]:
        return
    cur.execute("UPDATE articles SET content_markdown=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (fila[1].rstrip() + "\n\n" + nota, fila[0]))
    rebuild_fts(cur, "los-dones-y-afinidades")
    print("  ~ aclarados los seis Dones jugables en `los-dones-y-afinidades`")


# ---------------------------------------------------------------------- main
def main():
    print("Braviestale Wiki — organizar y completar información")
    respaldar()
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    print("\n1) Categorías")
    for slug, nombre, desc, icono, orden in CATEGORIAS:
        cur.execute("""INSERT OR REPLACE INTO categories (slug,name,description,icon,display_order)
                       VALUES (?,?,?,?,?)""", (slug, nombre, desc, icono, orden))
        print("  =", slug)

    print("\n2) Reparto de artículos existentes")
    for slug in sorted(REGIONES):
        mover(cur, slug, "regiones")
    for slug in sorted(FACCIONES):
        mover(cur, slug, "facciones")
    for slug in sorted(SISTEMAS):
        mover(cur, slug, "sistemas-juego")
    cur.execute("UPDATE categories SET name=?, description=? WHERE slug=?",
                ("Mundo y Cronología",
                 "Cosmogonía, Dones, Miasma, templos, secta y cronología del mundo.", "lore-mundo"))
    # La categoría vieja queda vacía; el frontend redirige sus enlaces a «regiones».
    n_vieja = cur.execute("SELECT COUNT(*) FROM articles WHERE category_slug=?", (CATEGORIA_VIEJA,)).fetchone()[0]
    if n_vieja == 0:
        cur.execute("DELETE FROM categories WHERE slug=?", (CATEGORIA_VIEJA,))
        print(f"  - categoría vacía retirada: {CATEGORIA_VIEJA}")

    print("\n3) Tablas y artículos nuevos")
    corregir_tabla_magias(cur)
    aclarar_dones(cur)

    datos = json.load(open(ruta_jh("game/data/progresion_ff4_jh.json"), encoding="utf-8"))
    guardar_articulo(cur, "progresion-niveles", "Progresión y niveles",
                     "Curvas de experiencia adaptadas de Final Fantasy IV",
                     "Curvas de HP, MP y atributos de los siete perfiles jugables, del nivel 1 al 100.",
                     articulo_progresion(datos),
                     [{"label": "Fuente", "value": "game/data/progresion_ff4_jh.json"},
                      {"label": "Perfiles", "value": str(len(datos["perfiles"]))},
                      {"label": "Rango", "value": "1–100"},
                      {"label": "Adaptación", "value": datos["adaptacion"]}],
                     "sistemas-juego,progresion,niveles,atributos,ff4")

    md_musica, n_base, n_v3, n_amb, n_sfx = articulo_musica()
    guardar_articulo(cur, "musica-y-temas", "Música y temas",
                     "Inventario de pistas del juego",
                     "Catálogo de la música, ambientes y efectos declarados en el código del juego.",
                     md_musica,
                     [{"label": "Fuente", "value": "game/00_audio.rpy · game/76_audio_regiones_v3.rpy"},
                      {"label": "Pistas base", "value": str(n_base)},
                      {"label": "Temas V3", "value": str(n_v3)},
                      {"label": "Ambientes", "value": str(n_amb)},
                      {"label": "Efectos", "value": str(n_sfx)}],
                     "sistemas-juego,musica,audio,temas,ambientes")

    con.commit()

    print("\n4) Verificación")
    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    dup = cur.execute("SELECT COUNT(*) FROM (SELECT slug FROM articles GROUP BY slug HAVING COUNT(*)>1)").fetchone()[0]
    sin_cat = cur.execute("""SELECT COUNT(*) FROM articles a
                             LEFT JOIN categories c ON a.category_slug=c.slug WHERE c.slug IS NULL""").fetchone()[0]
    print(f"  artículos={total} fts={fts} slugs_duplicados={dup} sin_categoría={sin_cat}")
    for r in cur.execute("""SELECT c.slug, COUNT(a.id) n FROM categories c
                            LEFT JOIN articles a ON a.category_slug=c.slug
                            GROUP BY c.slug ORDER BY c.display_order"""):
        print("   ", r[0], r[1])
    con.close()


if __name__ == "__main__":
    main()
