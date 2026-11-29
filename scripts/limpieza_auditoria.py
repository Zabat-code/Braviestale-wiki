#!/usr/bin/env python3
"""Limpieza idempotente DAT-01/CON-01/CON-03..07/DAT-05/DAT-06.

No inventa canon: traslada el texto interno a metadatos, elimina bloques
repetidos, normaliza slugs y genera content/*.md como fuente de verdad.
"""
import json
import re
import sqlite3
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "braviestale_wiki.db"
CONTENT = ROOT / "content"

FUGA_RE = re.compile(
    r"(Nuevo enlace para revisión de Gerardo|ID interno|ID de código|ID de catálogo|Datos de código|"
    r"Ficha generada desde los datos reales|DOCUMENTADO EN JH|"
    r"Ficha preexistente, conservada íntegra|\[PENDIENTE\]|\[LÍMITE / NO CANON\]|"
    r"\[CONFIRMADO POR EL AUTOR\]|dataweb\.db::|Autoridad:|Revisión de fuentes:|"
    r"Código original:)", re.I)
RUTA_PRIVADA_RE = re.compile(r"(?:/home/|/media/|/mnt/)[^\s`'\"|,)]*(?:/game/|/docs/)([A-Za-z0-9_./-]+)")
FUENTE_RE = re.compile(r"((?:game|docs)/[A-Za-z0-9_./-]+|BESTIARIO_FLAVOR|historias_postdemo\.json)")
ID_RE = re.compile(r"`([a-z][a-z0-9_]{4,})`", re.I)
SPOILER_RE = re.compile(r"(muerte|fallec|final|desenlace|secta|postgame|traici|asesin|desapar|derrot)", re.I)
CATEGORIAS = {
    "personajes-principales": "un compañero principal",
    "personajes-secundarios": "un personaje secundario",
    "bestiario-enemigos": "un enemigo del bestiario",
    "regiones": "una región",
    "facciones": "una facción",
    "sistemas-juego": "un sistema de juego",
    "lore-mundo": "una entrada de lore",
}

FUENTES_POR_SLUG = {
    "aldenbrock": ["docs/wiki_lore/regiones/aldenbrock.md", "game/21_aldenbrock_dialogos.rpy"],
    "ciudadela-del-valle-hondo": ["docs/wiki_lore/regiones/ciudadela.md"],
    "puerto-ballenar": ["docs/wiki_lore/regiones/ballenar.md"],
    "lumensia": ["docs/wiki_lore/regiones/lumensia.md"],
    "caleta-rovena": ["docs/wiki_lore/regiones/rovena.md"],
    "bahia-wyndmere": ["docs/wiki_lore/regiones/wyndmere.md"],
    "slevferia": ["docs/wiki_lore/regiones/slevferia.md"],
    "extenia": ["docs/wiki_lore/regiones/extenia.md"],
    "quazelia": ["docs/wiki_lore/regiones/quazelia.md"],
    "continente-olvidado": ["docs/wiki_lore/regiones/continente_olvidado.md"],
    "los-elfos-de-slevferia": ["docs/wiki_lore/pueblos/elfos.md"],
    "los-clanes-enanos": ["docs/wiki_lore/pueblos/enanos.md"],
    "las-comunidades-orcas": ["docs/wiki_lore/pueblos/orcos.md"],
    "el-miasma": ["docs/wiki_lore/mundo/cosmologia.md", "registro_autoral_20261128_deidades_ciclo_y_fases.md"],
    "la-gran-batalla-y-el-ano-cero": ["docs/wiki_lore/mundo/cronologia.md"],
    "la-cronologia-del-mundo": ["docs/wiki_lore/mundo/cronologia.md"],
    "europa-y-el-continente-olvidado": ["docs/wiki_lore/mundo/geografia_antigua.md"],
    "los-templos-fundacionales": ["docs/wiki_lore/mundo/cosmologia.md"],
    "cinco-deidades-y-ciclo-de-almas": ["registro_autoral_20261128_deidades_ciclo_y_fases.md"],
    "batalla-final": ["game/99_btm_final_battle_b.rpy"],
    "cumpleanos-19-y-reunion": ["game/data/historias_postdemo.json"],
}

BOILERPLATE = [
    (re.compile(r"Su ficha consolida los datos del catálogo de historias:[^\n]*", re.I), ""),
    (re.compile(r"Ficha generada desde los datos reales del juego\.[^\n]*", re.I), ""),
    (re.compile(r"No registra botín en el catálogo actual\.?", re.I), ""),
    (re.compile(r"Datos reales del catalogo de enemigos del juego\.?", re.I), ""),
    (re.compile(r"(\w+): \1:", re.I), r"\1:"),
    (re.compile(r"\*\*(\w+):\*\*\s*\1:", re.I), r"**\1:**"),
    (re.compile(r"^\*\*(?:ID de código|ID interno|ID de catálogo|Localización|Zona|Nodo de presencia|Nombre en juego|Estatus|Origen / vínculo geográfico):\*\*[^\n]*$", re.I | re.M), ""),
    (re.compile(r"^-\s*(?:ID de catálogo|Sprite|Fuente):[^\n]*$", re.I | re.M), ""),
    (re.compile(r"(?<!\.)\.\.(?!\.)"), "."),
    (re.compile(r"^---\s*$", re.M), ""),
    (re.compile(r"^##\s+\d+\.\s*", re.M), "## "),
]


def norm(txt):
    txt = unicodedata.normalize("NFKD", txt or "")
    return "".join(c for c in txt if not unicodedata.combining(c)).lower().strip()


def slugify(txt):
    txt = norm(txt)
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", txt)).strip("-") or "entrada"


def normalizar_tags(tags, slug, categoria, status):
    """DAT-05: vocabulario controlado; nunca el slug ni la categoría como etiqueta."""
    base = {
        "personajes-principales": "companero",
        "personajes-secundarios": "habitante",
        "bestiario-enemigos": "enemigo",
        "regiones": "region",
        "facciones": "faccion",
        "sistemas-juego": "sistema",
        "lore-mundo": "lore",
    }
    validas = {base.get(categoria, "articulo"), norm(status).replace(" ", "-")}
    zonas = {"bal", "qaz", "wyn", "lum", "slv", "ext", "rov", "cdl", "ald"}
    clase = {"tanque", "guerrero", "ladron", "sanador", "arquero", "mago", "sin-clase"}
    for tag in tags:
        t = norm(tag)
        if not t or t in {norm(slug), norm(categoria)}:
            continue
        if t in zonas:
            validas.add(f"zona-{t}")
        elif t in clase:
            validas.add(f"clase-{t}")
        elif re.match(r"^(postdemo|npc|verificado|canon-confirmado|jefe|companero|habitante|enemigo|region|faccion|sistema|lore|documentado|pendiente|propuesta|no-canon|confirmado)$", t):
            validas.add(t)
    return sorted(validas)[:8]


def split_sections(md):
    lineas = (md or "").split("\n")
    intro, secciones, actual = [], [], None
    for linea in lineas:
        m = re.match(r"^##\s+(.+)$", linea)
        if m:
            if actual:
                secciones.append(actual)
            actual = {"titulo": m.group(1).strip(), "lineas": []}
        elif actual is None:
            intro.append(linea)
        else:
            actual["lineas"].append(linea)
    if actual:
        secciones.append(actual)
    return intro, secciones


def dedupe_bloques(md):
    """Conserva la primera aparición de cada párrafo y de cada sección."""
    intro, secciones = split_sections(md)
    vistos_parrafos, vistos_cuerpos, vistos_titulos = set(), set(), set()
    resultado = []

    def limpiar_parrafos(bloque):
        saludos = []
        for parrafo in re.split(r"\n\s*\n", bloque.strip()):
            if not parrafo.strip():
                continue
            clave = norm(parrafo)
            if clave in vistos_parrafos:
                continue
            vistos_parrafos.add(clave)
            saludos.append(parrafo.strip())
        return "\n\n".join(saludos)

    intro_limpio = limpiar_parrafos("\n".join(intro))
    if intro_limpio:
        resultado.append(intro_limpio)
    for sec in secciones:
        cuerpo = limpiar_parrafos("\n".join(sec["lineas"]))
        if not cuerpo.strip():
            continue
        clave_titulo = norm(sec["titulo"])
        clave_cuerpo = norm(cuerpo)
        if clave_cuerpo in vistos_cuerpos or (clave_titulo in vistos_titulos and len(cuerpo) < 400):
            continue
        vistos_cuerpos.add(clave_cuerpo)
        vistos_titulos.add(clave_titulo)
        resultado.append(f"## {sec['titulo']}\n\n{cuerpo}")
    return "\n\n".join(resultado).strip() + "\n"


def quitar_columna_fuente(cuerpo):
    """UX-05: la tabla 'Dato | Valor | Fuente' pasa a dos columnas; la fuente va a metadatos."""
    salida, fuentes = [], []
    lineas = cuerpo.split("\n")
    i = 0
    while i < len(lineas):
        linea = lineas[i]
        if re.match(r"^\|\s*Dato\s*\|\s*Valor\s*\|\s*Fuente\s*\|", linea, re.I):
            fuentes.append("tabla de procedencia del artículo")
            i += 1
            while i < len(lineas) and lineas[i].strip().startswith("|"):
                celdas = [c.strip() for c in lineas[i].strip().strip("|").split("|")]
                if re.match(r"^:?-+:?$", celdas[1] if len(celdas) > 1 else ''):
                    salida.append("| Dato | Valor |\n|---|---|")
                elif len(celdas) >= 3:
                    for m in FUENTE_RE.finditer(celdas[2]):
                        fuentes.append(m.group(1))
                    salida.append(f"| {celdas[0]} | {celdas[1]} |")
                i += 1
            continue
        salida.append(linea)
        i += 1
    return "\n".join(salida), fuentes


def extraer_metadatos(md):
    """Devuelve (cuerpo, status, sources, internal_id, review_note)."""
    status = "DOCUMENTADO"
    notas = []
    ids = []
    fuentes = []
    lineas = []
    for linea in md.split("\n"):
        # Las rutas privadas se convierten en su forma relativa publicable.
        linea = RUTA_PRIVADA_RE.sub(lambda m: m.group(1), linea)
        linea = re.sub(r"[A-Za-z]:[\\/][^\s`'\"|,)]*(?:/game/|/docs/)([A-Za-z0-9_./-]+)", r"\1", linea)
        if FUGA_RE.search(linea):
            if "CONFIRMADO POR EL AUTOR" in linea.upper():
                status = "CONFIRMADO"
            if "PENDIENTE" in linea.upper():
                status = status if status == "CONFIRMADO" else "PENDIENTE"
            if "HISTÓRICO" in linea.upper():
                status = status if status in {"CONFIRMADO", "NO CANON"} else "HISTÓRICO"
            if "DOCUMENTADO EN JH" in linea.upper():
                notas.append(linea.strip())
            for m in FUENTE_RE.finditer(linea):
                fuentes.append(m.group(1))
            for m in ID_RE.finditer(linea):
                ids.append(m.group(1))
            continue
        for m in FUENTE_RE.finditer(linea):
            fuentes.append(m.group(1))
        lineas.append(linea)
    cuerpo = "\n".join(lineas)
    for patron, reemplazo in BOILERPLATE:
        cuerpo = patron.sub(reemplazo, cuerpo)
    cuerpo, fuentes_tabla = quitar_columna_fuente(cuerpo)
    fuentes.extend(f for f in fuentes_tabla if f != "tabla de procedencia del artículo")
    cuerpo = re.sub(r"\n{3,}", "\n\n", cuerpo).strip() + "\n"
    return cuerpo, status, list(dict.fromkeys(fuentes))[:12], ids[0] if ids else None, " ".join(notas[:6]) or None


def apertura(articulo, categoria):
    """Primera frase enciclopédica construida solo con datos ya presentes."""
    titulo = articulo["title"]
    attrs = {}
    try:
        info = json.loads(articulo.get("infobox_json") or "{}")
        attrs = {a["label"].lower(): a["value"] for a in info.get("attributes", [])}
    except (ValueError, KeyError, TypeError):
        pass
    cat = articulo["category_slug"]
    if cat == "personajes-principales":
        rol = attrs.get("papel en la historia", "compañero principal")
        origen = attrs.get("lugar de origen", "")
        don = attrs.get("don", "")
        frases = [f"{titulo} es {rol[0].lower() + rol[1:]}" + (f" de {origen}" if origen else "") + "."]
        if don:
            frases.append(f"Su Don es {don}.")
        return " ".join(frases)
    if cat == "bestiario-enemigos":
        clase = attrs.get("clase de combate", "")
        elemento = attrs.get("elemento", "")
        zona = attrs.get("zona habitual", "")
        nivel = attrs.get("nivel base", "")
        partes = [f"{titulo} es un enemigo del bestiario de Braviestale"]
        if clase:
            partes[0] += f" de clase {clase}"
        if elemento:
            partes[0] += f" y elemento {elemento}"
        partes[0] += "."
        if zona:
            partes.append(f"Aparece en {zona}" + (f" desde el nivel {nivel}" if nivel else "") + ".")
        return " ".join(partes)
    resumen = re.sub(r"\s+", " ", articulo.get("summary") or "").strip()
    if resumen.endswith("."):
        resumen = resumen[:-1]
    return f"{titulo} es {CATEGORIAS.get(cat, 'una entrada')} de Braviestale" + (f": {resumen}." if resumen else ".")


def reescribir_apertura(md, texto):
    lineas = md.split("\n")
    for i, linea in enumerate(lineas):
        if linea.strip():
            lineas[i] = texto
            return "\n".join(lineas)
    return texto + "\n" + md


def limpiar(articulo):
    md = articulo["content_markdown"] or ""
    cuerpo, status, fuentes, internal_id, review_note = extraer_metadatos(md)

    # El arte y la dirección de arte son procedencia, no universo (CON-05).
    intro, secciones = split_sections(cuerpo)
    mantenidas = []
    vistas_grupos = set()
    for sec in secciones:
        titulo = sec["titulo"]
        if re.search(r"identidad visual|dirección de arte|archivos de código|regla de canon|registro de arte|biografía y detalles útiles|compañeros de nodo|^resumen$", titulo, re.I):
            review_note = (review_note or "") + " " + " ".join(sec["lineas"])[:1500]
            continue
        if re.search(r"fuente y estado de verificación|estado y fuentes|datos de código|nota de procedencia", titulo, re.I):
            for m in FUENTE_RE.finditer(" ".join(sec["lineas"])):
                fuentes.append(m.group(1))
            review_note = (review_note or "") + " " + " ".join(sec["lineas"])[:800]
            continue
        grupo = "arcos" if re.search(r"arco|aparicion", titulo, re.I) else "frases" if re.search(r"frase", titulo, re.I) else None
        if grupo and grupo in vistas_grupos:
            continue
        if grupo:
            vistas_grupos.add(grupo)
        mantenidas.append(sec)
    fuentes = list(dict.fromkeys(fuentes))[:12]
    cuerpo = "\n\n".join([x for x in ["\n".join(intro).strip()] if x] +
                         [f"## {s['titulo']}\n\n{'\n'.join(s['lineas']).strip()}" for s in mantenidas]).strip() + "\n"
    cuerpo = dedupe_bloques(cuerpo)
    cuerpo = reescribir_apertura(cuerpo, apertura(articulo, articulo["category_slug"]))

    if articulo["category_slug"] in {"regiones", "facciones", "sistemas-juego", "lore-mundo"}:
        if not fuentes:
            status = status if status != "CONFIRMADO" else "CONFIRMADO"
            review_note = (review_note or "") + " Sin fuente detectable en el contenido; revisar procedencia."
            if status == "CONFIRMADO":
                status = "PENDIENTE"
    if "los-antiguos-y-culto-de-radia" in articulo["slug"]:
        cuerpo = re.sub(r"El culto de Radia se centró en la temporada[^\n]*\n", "", cuerpo)
        cuerpo = re.sub(r"Su figura ha pasado a la sociedad[^\n]*\n", "", cuerpo)
        status = "PROPUESTA"
        review_note = (review_note or "") + " Posible colisión de nombres (Mira/Bran) con los compañeros jugables; pendiente de confirmación del autor."
    return cuerpo.strip() + "\n", status, fuentes, internal_id, (review_note or "").strip() or None


def como_lista(valor):
    if isinstance(valor, list):
        return valor
    if isinstance(valor, str):
        try:
            valor = json.loads(valor)
        except ValueError:
            return [valor] if valor else []
    return como_lista(valor) if isinstance(valor, str) else ([valor] if valor else [])


def parse_frontmatter(ruta):
    """Lee content/*.md: es la fuente de verdad de los metadatos."""
    if not ruta.is_file():
        return None
    texto = ruta.read_text(encoding="utf-8")
    if not texto.startswith("---\n"):
        return None
    fin = texto.find("\n---\n", 4)
    if fin < 0:
        return None
    meta = {}
    for linea in texto[4:fin].split("\n"):
        if ":" not in linea:
            continue
        clave, valor = linea.split(":", 1)
        try:
            meta[clave.strip()] = json.loads(valor.strip())
        except ValueError:
            meta[clave.strip()] = valor.strip().strip('"')
    return meta, texto[fin + 5:]


def frontmatter(payload):
    def j(v):
        return json.dumps(v or "", ensure_ascii=False)
    return "\n".join([
        "---",
        f"title: {j(payload['title'])}",
        f"subtitle: {j(payload['subtitle'])}",
        f"category: {j(payload['category_slug'])}",
        f"summary: {j(payload['summary'])}",
        f"tags: {j(payload['tags'])}",
        f"image: {j(payload['image_path'])}",
        f"status: {j(payload['status'])}",
        f"sources: {j(payload['sources'])}",
        f"internal_id: {j(payload['internal_id'])}",
        f"review_note: {j(payload['review_note'])}",
        f"infobox: {j(payload['infobox'])}",
        "---", "",
    ]) + (payload["content_markdown"] or "").rstrip() + "\n"


def fts_text(md):
    """El índice no incluye secciones con spoilers ni notas internas."""
    intro, secciones = split_sections(md)
    partes = [" ".join(intro)]
    for sec in secciones:
        if not SPOILER_RE.search(sec["titulo"]):
            partes.append(" ".join(sec["lineas"]))
    return "\n".join(partes)


def main():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    filas = [dict(r) for r in con.execute("SELECT * FROM articles")]
    columnas = {r[1] for r in con.execute("PRAGMA table_info(articles)")}
    if "status" not in columnas:
        raise SystemExit("Ejecuta primero scripts/migrations/0002_metadata.py")

    # 1. Slugs legibles y redirecciones (DAT-06).
    finales = {r["slug"] for r in filas}
    renombres = {}
    for r in filas:
        viejo = r["slug"]
        necesita = bool(re.match(r"^(?:vec|bal|enemigo)-[a-z0-9]+(?:-[a-z0-9]+)+$", viejo)) or \
                   bool(re.search(r"(guardi-n|pangol-n|fantasma-errante)", viejo))
        if not necesita:
            continue
        base = slugify(r["title"])
        candidato = base
        n = 2
        while candidato in finales and candidato != viejo:
            candidato = f"{base}-{n}"
            n += 1
        if candidato != viejo:
            renombres[viejo] = candidato
            finales.discard(viejo)
            finales.add(candidato)

    for viejo, nuevo in renombres.items():
        con.execute("INSERT OR REPLACE INTO redirects(old_slug,new_slug,reason) VALUES (?,?,?)",
                    (viejo, nuevo, "slug legible generado desde el título"))
        for tabla in ("articles", "article_categories", "article_tags", "links", "revisions"):
            try:
                con.execute(f"UPDATE {tabla} SET slug=? WHERE slug=?", (nuevo, viejo))
            except sqlite3.OperationalError:
                if tabla == "links":
                    con.execute("UPDATE links SET from_slug=? WHERE from_slug=?", (nuevo, viejo))
                    con.execute("UPDATE links SET to_slug=? WHERE to_slug=?", (nuevo, viejo))
        for tabla in ("articles_fts",):
            con.execute(f"UPDATE {tabla} SET slug=? WHERE slug=?", (nuevo, viejo))

    # 2. Contenido y metadatos.
    for r in filas:
        slug = renombres.get(r["slug"], r["slug"])
        ruta = CONTENT / r["category_slug"] / f"{slug}.md"
        previo = parse_frontmatter(ruta)
        meta = previo[0] if previo else {}
        cuerpo_md = previo[1] if previo else None
        if cuerpo_md is not None and r["content_markdown"] == cuerpo_md:
            cuerpo = cuerpo_md
            status = meta["status"] if "status" in meta else r["status"]
            fuentes = como_lista(meta["sources"]) if "sources" in meta else []
            internal_id = meta.get("internal_id") or None
            review_note = meta.get("review_note") or None
        else:
            cuerpo, status, fuentes, internal_id, review_note = limpiar(r)
            if "status" in meta:
                status = meta["status"]
            if "sources" in meta:
                fuentes = como_lista(meta["sources"])
            if "internal_id" in meta:
                internal_id = meta.get("internal_id") or None
            if "review_note" in meta:
                review_note = meta.get("review_note") or None
        for viejo, nuevo in renombres.items():
            cuerpo = re.sub(re.escape(f"#/wiki/{viejo}"), f"#/wiki/{nuevo}", cuerpo)
            cuerpo = re.sub(re.escape(f"[[{viejo}|"), f"[[{nuevo}|", cuerpo)

        tags_previos = meta.get("tags")
        tags = normalizar_tags(
            [t.strip() for t in (tags_previos.split(",") if isinstance(tags_previos, str)
                                 else (r["tags"] or "").split(",")) if t.strip()],
            slug, r["category_slug"], status)
        if not internal_id and re.match(r"^(?:vec|bal)-", r["slug"]):
            internal_id = r["slug"].replace("-", "_")
        if isinstance(meta.get("infobox"), dict):
            info = meta["infobox"]
        else:
            try:
                info = json.loads(r["infobox_json"] or "{}")
            except ValueError:
                info = {}

        # CON-04/CON-05: procedencia documental para artículos sin fuente detectable.
        if not fuentes:
            fuentes = FUENTES_POR_SLUG.get(slug, [])
            if not fuentes and r["category_slug"] in {"regiones", "facciones", "sistemas-juego", "lore-mundo"}:
                fuentes = ["docs/wiki_lore/PENDIENTES_CANON.md"]
                status = "PENDIENTE"
                review_note = (review_note or "") + " Procedencia pendiente de confirmación; no se afirma canon."

        # IMG-01 / CON-04: las criaturas generadas por IA no son datos de juego.
        es_ia = any("Generado por IA" in str(a.get("value", "")) for a in info.get("attributes", []))
        if es_ia:
            status = "NO CANON"
            nota_ia = " Ilustración generada por IA: inspiración visual, no criatura canónica."
            if nota_ia.strip() not in (review_note or ""):
                review_note = (review_note or "") + nota_ia
            if "no-canon" not in tags:
                tags.append("no-canon")
        payload = {
            "slug": slug, "title": meta.get("title") or r["title"],
            "subtitle": meta.get("subtitle") or r["subtitle"] or "",
            "category_slug": r["category_slug"], "summary": meta.get("summary") or r["summary"] or "",
            "content_markdown": cuerpo, "tags": ",".join(tags),
            "image_path": (meta["image"] or None) if "image" in meta else r["image_path"], "status": status,
            "sources": fuentes,
            "internal_id": internal_id, "review_note": review_note,
            "infobox": info,
        }
        con.execute("""UPDATE articles SET slug=?, title=?, subtitle=?, content_markdown=?, summary=?, tags=?,
                       image_path=?, status=?, sources=?, internal_id=?, review_note=? WHERE id=?""",
                    (slug, payload["title"], payload["subtitle"], cuerpo, payload["summary"], payload["tags"],
                     payload["image_path"], status, json.dumps(fuentes, ensure_ascii=False),
                     internal_id, review_note, r["id"]))
        dest = CONTENT / r["category_slug"] / f"{slug}.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(frontmatter(payload), encoding="utf-8")

    # 3. Etiquetas normalizadas y enlaces explícitos (DAT-05).
    con.execute("DELETE FROM article_tags")
    for r in con.execute("SELECT id, slug, tags FROM articles"):
        for tag in sorted({t.strip() for t in (r["tags"] or "").split(",") if t.strip()}):
            tid = con.execute("SELECT id FROM tags WHERE name=?", (tag,)).fetchone()
            if tid is None:
                cur = con.execute("INSERT INTO tags(name) VALUES (?)", (tag,))
                tid = (cur.lastrowid,)
            con.execute("INSERT OR IGNORE INTO article_tags(slug,tag_id) VALUES (?,?)", (r["slug"], tid[0]))

    con.execute("DELETE FROM links")
    slugs = {r["slug"] for r in con.execute("SELECT slug FROM articles")}
    for r in con.execute("SELECT slug, content_markdown FROM articles"):
        md = r["content_markdown"] or ""
        objetivo = sorted(set(re.findall(r"#/wiki/([a-z0-9-]+)", md)))
        for destino in objetivo:
            if destino in slugs and destino != r["slug"]:
                con.execute("INSERT OR IGNORE INTO links(from_slug,to_slug) VALUES (?,?)", (r["slug"], destino))

    # 4. FTS sin spoilers ni fugas internas. Solo se reescribe si cambió el
    # contenido: FTS5 reutiliza bloques del índice anterior y dos reescrituras
    # idénticas producirían volcados distintos (rompe la idempotencia).
    deseado = [(r["slug"], r["title"], r["subtitle"] or "", r["summary"] or "",
                fts_text(r["content_markdown"]), r["tags"] or "")
               for r in con.execute("SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles ORDER BY id")]
    actual = [tuple(r) for r in con.execute(
        "SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles_fts ORDER BY rowid")]
    if actual != deseado:
        con.execute("DELETE FROM articles_fts")
        # ORDEN determinista: FTS5 guarda segmentos en orden de inserción.
        for fila in deseado:
            con.execute("INSERT INTO articles_fts(slug,title,subtitle,summary,content_markdown,tags) VALUES (?,?,?,?,?,?)", fila)
    con.commit()

    stats = {
        "articulos": con.execute("SELECT COUNT(*) FROM articles").fetchone()[0],
        "renombrados": len(renombres),
        "redirecciones": con.execute("SELECT COUNT(*) FROM redirects").fetchone()[0],
        "enlaces": con.execute("SELECT COUNT(*) FROM links").fetchone()[0],
        "archivos_md": len(list(CONTENT.rglob("*.md"))),
    }
    con.close()
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
