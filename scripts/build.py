#!/usr/bin/env python3
"""Reconstruye la base de la wiki exclusivamente desde content/*.md.

La base de datos es un artefacto generado: el texto Markdown con frontmatter
es la única fuente de verdad de los artículos. Los metadatos de categoría, las
redirecciones históricas y los enlaces se derivan de forma determinista; las
migraciones numeradas se aplican si faltan (tabla ``schema_migrations``).

Uso::

    python3 scripts/build.py                 # reescribe data/braviestale_wiki.db
    python3 scripts/build.py --check         # solo compara; no escribe nunca
    python3 scripts/build.py --db /tmp/wiki.db
    WIKI_DB_PATH=/tmp/wiki.db python3 scripts/build.py
    WIKI_CONTENT_PATH=/tmp/content python3 scripts/build.py --check

El modo ``--check`` compara el estado lógico (artículos, categorías,
redirecciones, enlaces, etiquetas y FTS), no identificadores internos ni
contadores de lectura. Devuelve 1 si la base no coincide con ``content/``.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from character_schema import (  # noqa: E402
    CAMPOS_COLUMNAS, CATEGORIAS_PERSONAJE, campos_de_perfil, estado_real_perfiles,
    perfil_personaje,
)
from i18n import load_english_article_from  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONTENT = ROOT / "content"
DEFAULT_DB = ROOT / "data" / "braviestale_wiki.db"
MIGRATIONS_DIR = ROOT / "scripts" / "migrations"

# Etiquetas visibles de las nueve secciones publicadas. No son canon: son
# solamente los nombres que ya tenía la base publicada (DAT-02).
CATEGORY_DEFAULTS = (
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
     "Cosmogonía, Dones, Miasma, templos, secta y cronología del mundo.", "book-open", 7),
    ("guia", "Guía",
     "Cómo jugar: recorrido, misiones, armas, compañeros y actividades opcionales.", "compass", 8),
    ("historia", "Historia",
     "Los doce capítulos de la historia de Braviestale, con spoilers declarados.", "scroll-text", 9),
)

BASE_SCHEMA = """
CREATE TABLE IF NOT EXISTS categories (
    slug TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    icon TEXT,
    display_order INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    subtitle TEXT,
    category_slug TEXT NOT NULL,
    summary TEXT,
    title_en TEXT,
    summary_en TEXT,
    translation_status TEXT DEFAULT 'pending',
    content_markdown TEXT NOT NULL,
    infobox_json TEXT,
    image_path TEXT,
    tags TEXT,
    views INTEGER DEFAULT 0,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_slug) REFERENCES categories (slug)
);
CREATE VIRTUAL TABLE IF NOT EXISTS articles_fts USING fts5(
    slug UNINDEXED,
    title,
    subtitle,
    summary,
    content_markdown,
    tags,
    tokenize='porter unicode61'
);
"""

# CON-02: un spoiler se declara, no se adivina por palabras del texto.
SPOILER_MARKER_RE = re.compile(r"^\s*<!--\s*spoiler\s*-->\s*$", re.I)
WIKI_LINK_RE = re.compile(r"#/wiki/([a-z0-9-]+)")
BRACKET_LINK_RE = re.compile(r"\[\[([a-z0-9-]+)(?:\|[^\]]*)?\]\]")

# Cinco artículos publicados antes del renombrado conservaron un slug legacy
# transliterado en vez del slug con la tilde convertida en guion.
LEGACY_ENEMY_OVERRIDES = {
    "oso-de-montanas",
    "manticora-menor",
    "banshee-bruja-erratica",
    "perro-de-hueso-inspiracion-tipo-cubone",
    "pie-grande-criptido",
}
# Alta posterior al renombrado: nunca tuvo slug anterior.
LEGACY_ENEMY_SIN_ANTERIOR = {"lucyfer"}

CAMPOS_TEXTO = ("title", "subtitle", "summary", "tags", "status")
CAMPOS_NULOS = ("image_path", "internal_id", "review_note")


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--db", type=Path, default=None,
                   help="ruta de la base (por defecto WIKI_DB_PATH o data/braviestale_wiki.db)")
    p.add_argument("--content", type=Path, default=None,
                   help="ruta de content/ (por defecto WIKI_CONTENT_PATH o content/)")
    p.add_argument("--check", action="store_true",
                   help="no escribe: compara la base con content/ y falla si difieren")
    return p.parse_args(argv)


def rutas(args):
    db = args.db or Path(os.environ.get("WIKI_DB_PATH") or DEFAULT_DB)
    content = args.content or Path(os.environ.get("WIKI_CONTENT_PATH") or DEFAULT_CONTENT)
    return db.expanduser().resolve(), content.expanduser().resolve()


def conectar(db, solo_lectura=False):
    if solo_lectura:
        uri = f"file:{quote(str(db))}?mode=ro"
        return sqlite3.connect(uri, uri=True, timeout=10)
    con = sqlite3.connect(db, timeout=10)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA busy_timeout=5000")
    con.execute("PRAGMA foreign_keys=ON")
    return con


def aplicar_migraciones(db):
    """Ejecuta scripts/migrations/*.py en orden; cada una es idempotente."""
    if not MIGRATIONS_DIR.is_dir():
        raise ValueError(f"No existe el directorio de migraciones {MIGRATIONS_DIR}")
    for archivo in sorted(MIGRATIONS_DIR.glob("*.py")):
        spec = importlib.util.spec_from_file_location(archivo.stem, archivo)
        if spec is None or spec.loader is None:
            raise ValueError(f"No se puede cargar la migración {archivo}")
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        if not hasattr(modulo, "main"):
            raise ValueError(f"La migración {archivo} no define main()")
        modulo.DB = db  # las migraciones usan DB a nivel de módulo
        modulo.main()


def leer_frontmatter(ruta):
    texto = ruta.read_text(encoding="utf-8")
    if not texto.startswith("---\n"):
        raise ValueError(f"{ruta}: empieza sin frontmatter '---'")
    fin = texto.find("\n---\n", 4)
    if fin < 0:
        raise ValueError(f"{ruta}: falta la segunda línea '---' del frontmatter")
    meta = {}
    for linea in texto[4:fin].split("\n"):
        if ":" not in linea:
            continue
        clave, crudo = linea.split(":", 1)
        crudo = crudo.strip()
        try:
            meta[clave.strip()] = json.loads(crudo)
        except (ValueError, TypeError):
            meta[clave.strip()] = crudo.strip('"')
    return meta, texto[fin + 5:]


def valor(meta, clave, defecto=""):
    v = meta.get(clave)
    if v is None:
        return defecto
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)


def nulo_o_texto(meta, clave):
    v = meta.get(clave)
    if v is None or v == "":
        return None
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)


def json_texto(meta, clave, vacio):
    v = meta.get(clave)
    if v is None or v == "" or v == {} or v == []:
        return json.dumps(vacio, ensure_ascii=False)
    if isinstance(v, str):
        try:
            v = json.loads(v)
        except ValueError:
            v = [v]
    return json.dumps(v, ensure_ascii=False)


def slug_legacy(titulo):
    """Slug de la generación anterior: las tildes se volvieron guiones."""
    t = str(titulo or "").lower().strip()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t)).strip("-")


def redirecciones_para(articulo):
    """Reconstruye las redirecciones publicadas sin inventar canon."""
    slug = articulo["slug"]
    iid = articulo["internal_id"] or ""
    if iid.startswith(("vec_", "bal_")):
        anterior = iid.replace("_", "-")
        if anterior != slug:
            return [(anterior, slug, "slug legible generado desde el título")]
    if articulo["category_slug"] == "bestiario-enemigos":
        if slug in LEGACY_ENEMY_SIN_ANTERIOR or slug.startswith("enemigo-"):
            return []
        if slug in LEGACY_ENEMY_OVERRIDES:
            anterior = "enemigo-" + slug
        else:
            anterior = "enemigo-" + slug_legacy(articulo["title"])
        if anterior and anterior != slug:
            return [(anterior, slug, "slug legible generado desde el título")]
    return []


def secciones_markdown(markdown):
    """Devuelve (intro, secciones) respetando ``<!-- spoiler -->`` (CON-02)."""
    intro, secciones, actual = [], [], None
    marcado = False
    for linea in (markdown or "").split("\n"):
        if SPOILER_MARKER_RE.match(linea):
            marcado = True
            continue
        encontrado = re.match(r"^##\s+(.+)$", linea)
        if encontrado:
            if actual:
                secciones.append(actual)
            actual = {"heading": encontrado.group(1).strip(), "lines": [], "spoiler": marcado}
            marcado = False
        elif actual is None:
            intro.append(linea)
        else:
            actual["lines"].append(linea)
    if actual:
        secciones.append(actual)
    return intro, secciones


def texto_fts(markdown):
    """Excluye de búsqueda solo las secciones declaradas como spoiler."""
    intro, secciones = secciones_markdown(markdown)
    partes = [" ".join(intro)]
    partes.extend(" ".join(sec["lines"]) for sec in secciones if not sec["spoiler"])
    return "\n".join(partes)


def recoger_contenido(content):
    """Devuelve el estado deseado leído solo de content/*.md."""
    if not content.is_dir():
        raise ValueError(f"No existe el directorio de contenido {content}")
    # content/i18n/** son pares EN versionados, no artículos ES: no se ingieren.
    archivos = sorted(p for p in content.rglob("*.md")
                      if "i18n" not in p.relative_to(content).parts)
    if not archivos:
        raise ValueError(f"No hay archivos .md en {content}")
    permitidas = {fila[0] for fila in CATEGORY_DEFAULTS}
    articulos, vistos = [], {}
    for archivo in archivos:
        meta, cuerpo = leer_frontmatter(archivo)
        slug = archivo.stem
        categoria = valor(meta, "category")
        if categoria != archivo.parent.name:
            raise ValueError(f"{archivo}: category '{categoria}' no coincide con {archivo.parent.name}")
        if categoria not in permitidas:
            raise ValueError(f"{archivo}: categoría desconocida '{categoria}'")
        if not valor(meta, "title").strip():
            raise ValueError(f"{archivo}: falta title en el frontmatter")
        if slug in vistos:
            raise ValueError(f"Slug duplicado: {slug} ({archivo} y {vistos[slug]})")
        vistos[slug] = archivo
        ingles = load_english_article_from(slug, content) or {}
        titulo, resumen = valor(meta, "title"), valor(meta, "summary")
        articulos.append({
            "slug": slug,
            "title": titulo,
            "subtitle": valor(meta, "subtitle"),
            "category_slug": categoria,
            "summary": resumen,
            "title_en": str(ingles.get("title") or titulo),
            "summary_en": str(ingles.get("summary") or resumen),
            "translation_status": ("reviewed" if ingles.get("translation_status") == "reviewed"
                                   else "pending"),
            "content_markdown": cuerpo,
            "infobox_json": json_texto(meta, "infobox", {}),
            "image_path": nulo_o_texto(meta, "image"),
            "tags": valor(meta, "tags"),
            "status": valor(meta, "status", "documentado") or "documentado",
            "sources": json_texto(meta, "sources", []),
            "internal_id": nulo_o_texto(meta, "internal_id"),
            "review_note": nulo_o_texto(meta, "review_note"),
        })

    # Fichas de personaje: una sola plantilla gobernada por character_schema.
    perfiles, campos_personaje = {}, {}
    for articulo in articulos:
        if articulo["category_slug"] not in CATEGORIAS_PERSONAJE:
            continue
        try:
            infobox = json.loads(articulo["infobox_json"] or "{}")
        except (TypeError, ValueError):
            infobox = {}
        perfil = perfil_personaje(infobox, articulo["status"], articulo["subtitle"])
        if not perfil:
            continue
        perfiles[articulo["slug"]] = perfil
        campos_personaje[articulo["slug"]] = {
            tuple(fila[c] for c in CAMPOS_COLUMNAS)
            for fila in campos_de_perfil(articulo["slug"], perfil)
        }

    slugs = set(vistos)
    enlaces = set()
    for articulo in articulos:
        md = articulo["content_markdown"]
        destinos = set(WIKI_LINK_RE.findall(md)) | set(BRACKET_LINK_RE.findall(md))
        for destino in destinos:
            if destino in slugs and destino != articulo["slug"]:
                enlaces.add((articulo["slug"], destino))

    redirecciones = set()
    for articulo in articulos:
        for antiguo, nuevo, motivo in redirecciones_para(articulo):
            if nuevo in slugs and antiguo not in slugs:
                redirecciones.add((antiguo, nuevo, motivo))

    etiquetas = {}
    for articulo in articulos:
        nombres = {t.strip() for t in articulo["tags"].split(",") if t.strip()}
        etiquetas[articulo["slug"]] = sorted(nombres)

    fts = {}
    for articulo in articulos:
        fts[articulo["slug"]] = (
            articulo["title"], articulo["subtitle"], articulo["summary"],
            texto_fts(articulo["content_markdown"]), articulo["tags"],
        )
    return {
        "articulos": {a["slug"]: a for a in articulos},
        "categorias": list(CATEGORY_DEFAULTS),
        "redirecciones": redirecciones,
        "enlaces": enlaces,
        "etiquetas": etiquetas,
        "categorias_por_articulo": {a["slug"]: a["category_slug"] for a in articulos},
        "fts": fts,
        "perfiles": perfiles,
        "campos_personaje": campos_personaje,
    }


def normalizar_json(valor, vacio):
    if not valor:
        return vacio
    try:
        return json.loads(valor)
    except (ValueError, TypeError):
        return valor


def estado_real(con):
    con.row_factory = sqlite3.Row
    filas = con.execute("SELECT * FROM articles").fetchall()
    articulos = {}
    for fila in filas:
        r = dict(fila)
        articulos[r["slug"]] = {
            "slug": r["slug"],
            "title": r["title"],
            "subtitle": r["subtitle"] or "",
            "category_slug": r["category_slug"],
            "summary": r["summary"] or "",
            "title_en": r.get("title_en") or "",
            "summary_en": r.get("summary_en") or "",
            "translation_status": r.get("translation_status") or "pending",
            "content_markdown": r["content_markdown"] or "",
            "infobox_json": normalizar_json(r.get("infobox_json"), {}),
            "image_path": r["image_path"] or None,
            "tags": r["tags"] or "",
            "status": r.get("status") or "documentado",
            "sources": normalizar_json(r.get("sources"), []),
            "internal_id": r.get("internal_id") or None,
            "review_note": r.get("review_note") or None,
        }
    cats = [tuple(r) for r in con.execute(
        "SELECT slug,name,description,icon,display_order FROM categories ORDER BY slug")]
    redirecciones = {tuple(r) for r in con.execute(
        "SELECT old_slug,new_slug,reason FROM redirects")}
    enlaces = {tuple(r) for r in con.execute("SELECT from_slug,to_slug FROM links")}
    etiquetas = {}
    for slug, nombre in con.execute(
            "SELECT at.slug,t.name FROM article_tags at JOIN tags t ON t.id=at.tag_id ORDER BY t.name"):
        etiquetas.setdefault(slug, []).append(nombre)
    cats_art = {r[0]: r[1] for r in con.execute("SELECT slug,category_slug FROM article_categories")}
    perfiles, campos_personaje = estado_real_perfiles(con)
    fts = {}
    for r in con.execute(
            "SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles_fts"):
        fts[r["slug"]] = tuple(r[1:])
    return {
        "articulos": articulos,
        "categorias": cats,
        "redirecciones": redirecciones,
        "enlaces": enlaces,
        "etiquetas": etiquetas,
        "categorias_por_articulo": cats_art,
        "fts": fts,
        "perfiles": perfiles,
        "campos_personaje": campos_personaje,
    }


def comparar(deseado, real):
    fallos = []

    def añadir(mensaje):
        if len(fallos) < 25:
            fallos.append(mensaje)

    ds, rs = set(deseado["articulos"]), set(real["articulos"])
    for slug in sorted(ds - rs):
        añadir(f"falta el artículo {slug} en la base")
    for slug in sorted(rs - ds):
        añadir(f"la base tiene un artículo ausente en content/: {slug}")
    for slug in sorted(ds & rs):
        a = dict(deseado["articulos"][slug])
        b = dict(real["articulos"][slug])
        a["infobox_json"] = normalizar_json(a["infobox_json"], {})
        a["sources"] = normalizar_json(a["sources"], [])
        for clave in a:
            if a[clave] != b.get(clave):
                añadir(f"{slug}.{clave}: content={a[clave]!r} base={b.get(clave)!r}")

    cats_deseadas = sorted(deseado["categorias"])
    if cats_deseadas != sorted(real["categorias"]):
        añadir("las categorías no coinciden con las definidas en build.py")
    for clave in ("redirecciones", "enlaces"):
        falta = deseado[clave] - real[clave]
        sobra = real[clave] - deseado[clave]
        for fila in sorted(falta):
            añadir(f"falta en {clave}: {fila}")
        for fila in sorted(sobra):
            añadir(f"sobra en {clave}: {fila}")
    if deseado["etiquetas"] != real["etiquetas"]:
        añadir("article_tags no coincide con el frontmatter")
    if deseado["categorias_por_articulo"] != real["categorias_por_articulo"]:
        añadir("article_categories no coincide con el frontmatter")
    if deseado["fts"] != real["fts"]:
        añadir("articles_fts no coincide con el contenido (reejecuta build.py)")
    if deseado["perfiles"] != real["perfiles"]:
        for slug in sorted(set(deseado["perfiles"]) | set(real["perfiles"])):
            if deseado["perfiles"].get(slug) != real["perfiles"].get(slug):
                añadir(f"character_profile no coincide con el esquema: {slug}")
    ds_campos = set().union(*deseado["campos_personaje"].values()) if deseado["campos_personaje"] else set()
    rs_campos = set(real["campos_personaje"])
    for fila in sorted(ds_campos - rs_campos):
        añadir(f"falta character_fields: {fila}")
    for fila in sorted(rs_campos - ds_campos):
        añadir(f"sobra character_fields: {fila}")
    total = sum(len(v) for v in
                (deseado["redirecciones"], deseado["enlaces"], deseado["fts"],
                 deseado["articulos"], deseado["perfiles"]))
    return fallos, total


def escribir(con, deseado):
    for fila in deseado["categorias"]:
        con.execute("INSERT OR IGNORE INTO categories(slug,name,description,icon,display_order) "
                    "VALUES (?,?,?,?,?)", fila)

    slugss = set(deseado["articulos"])
    for slug in [r[0] for r in con.execute("SELECT slug FROM articles") if r[0] not in slugss]:
        con.execute("DELETE FROM articles WHERE slug=?", (slug,))

    columnas = ("slug", "title", "subtitle", "category_slug", "summary", "title_en", "summary_en",
                "translation_status", "content_markdown", "infobox_json", "image_path", "tags",
                "status", "sources", "internal_id", "review_note")
    actualizacion = ", ".join(f"{c}=?" for c in columnas if c != "slug")
    sql_insert = (f"INSERT INTO articles({','.join(columnas)}) "
                  f"VALUES ({','.join('?' for _ in columnas)})")
    sql_update = f"UPDATE articles SET {actualizacion} WHERE slug=?"
    ya_existen = {r[0] for r in con.execute("SELECT slug FROM articles")}
    for slug in sorted(slugss):
        a = deseado["articulos"][slug]
        valores = tuple(a[c] for c in columnas)
        if slug in ya_existen:
            con.execute(sql_update, valores[1:] + (slug,))
        else:
            con.execute(sql_insert, valores)

    # Fichas de personaje: la tabla se reescribe completa desde el esquema.
    con.execute("DELETE FROM character_profiles")
    con.execute("DELETE FROM character_fields")
    sql_campos = ("INSERT INTO character_fields(" + ",".join(CAMPOS_COLUMNAS) + ") VALUES ("
                  + ",".join("?" for _ in CAMPOS_COLUMNAS) + ")")
    for slug in sorted(deseado["perfiles"]):
        con.execute(
            "INSERT INTO character_profiles(slug,profile_json,updated_at) VALUES (?,?,'generado')",
            (slug, json.dumps(deseado["perfiles"][slug], ensure_ascii=False, sort_keys=True)),
        )
    for filas in deseado["campos_personaje"].values():
        con.executemany(sql_campos, sorted(filas))

    con.execute("DELETE FROM article_categories")
    for slug, categoria in sorted(deseado["categorias_por_articulo"].items()):
        con.execute("INSERT INTO article_categories(slug,category_slug) VALUES (?,?)",
                    (slug, categoria))

    con.execute("DELETE FROM article_tags")
    nombres = sorted({n for lista in deseado["etiquetas"].values() for n in lista})
    ids = {}
    for nombre in nombres:
        fila = con.execute("SELECT id FROM tags WHERE name=?", (nombre,)).fetchone()
        if fila is None:
            con.execute("INSERT INTO tags(name) VALUES (?)", (nombre,))
            fila = con.execute("SELECT id FROM tags WHERE name=?", (nombre,)).fetchone()
        ids[nombre] = fila[0]
    if nombres:
        con.execute("DELETE FROM tags WHERE name NOT IN (%s)" % ",".join("?" for _ in nombres),
                    nombres)
    else:
        con.execute("DELETE FROM tags")
    for slug in sorted(deseado["etiquetas"]):
        for nombre in deseado["etiquetas"][slug]:
            con.execute("INSERT OR IGNORE INTO article_tags(slug,tag_id) VALUES (?,?)",
                        (slug, ids[nombre]))

    con.execute("DELETE FROM links")
    for fila in sorted(deseado["enlaces"]):
        con.execute("INSERT INTO links(from_slug,to_slug) VALUES (?,?)", fila)

    con.execute("DELETE FROM redirects")
    for fila in sorted(deseado["redirecciones"]):
        con.execute("INSERT INTO redirects(old_slug,new_slug,reason) VALUES (?,?,?)", fila)

    actual_fts = {}
    for r in con.execute("SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles_fts"):
        actual_fts[r[0]] = tuple(r[1:])
    if actual_fts != deseado["fts"]:
        con.execute("DELETE FROM articles_fts")
        for slug in sorted(deseado["fts"]):
            con.execute("INSERT INTO articles_fts(slug,title,subtitle,summary,content_markdown,tags) "
                        "VALUES (?,?,?,?,?,?)", (slug,) + deseado["fts"][slug])
    con.commit()


def run(args):
    db, content = rutas(args)
    deseado = recoger_contenido(content)

    if args.check:
        if not db.is_file():
            raise ValueError(f"No existe la base {db}; ejecuta primero python3 scripts/build.py")
        con = conectar(db, solo_lectura=True)
        try:
            fallos, _ = comparar(deseado, estado_real(con))
        finally:
            con.close()
        if fallos:
            print(f"build.py --check: FALLO ({len(fallos)} diferencias)")
            for fallo in fallos:
                print("  - " + fallo)
            return 1
        print(f"build.py --check: OK ({len(deseado['articulos'])} artículos, "
              f"{len(deseado['redirecciones'])} redirecciones, "
              f"{len(deseado['enlaces'])} enlaces)")
        return 0

    db.parent.mkdir(parents=True, exist_ok=True)
    con = conectar(db)
    con.executescript(BASE_SCHEMA)
    con.close()
    aplicar_migraciones(db)
    con = conectar(db)
    try:
        escribir(con, deseado)
        if list(con.execute("PRAGMA foreign_key_check")):
            raise ValueError("foreign_key_check falló tras la reconstrucción")
    finally:
        con.close()
    print(json.dumps({
        "db": str(db), "articulos": len(deseado["articulos"]),
        "categorias": len(deseado["categorias"]),
        "redirecciones": len(deseado["redirecciones"]),
        "enlaces": len(deseado["enlaces"]),
        "etiquetas": len({n for lista in deseado["etiquetas"].values() for n in lista}),
        "perfiles_personaje": len(deseado["perfiles"]),
    }, ensure_ascii=False))
    return 0


def main(argv=None):
    try:
        return run(parse_args(argv))
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"build.py: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
