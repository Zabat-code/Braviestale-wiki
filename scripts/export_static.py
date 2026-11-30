#!/usr/bin/env python3
"""Exporta la wiki a un sitio estático listo para GitHub Pages.

La base generada por ``build.py`` es la fuente de los artículos; el cuerpo en
inglés se lee (sin escribir) de ``content/i18n/en/<slug>.md``. No se publica
``data/**``, ``content/**`` ni ninguna ruta local: solo se copia ``public/`` y
se generan páginas con canonical, OG, JSON-LD, hreflang, sitemap y robots.

Cada artículo en español incrusta su artículo EN revisado mediante un script
externo que define ``window.WIKI_EN_ARTICLE``. La CSP pública prohíbe
``connect-src`` y no permite scripts en línea, por lo que el JSON viaja en un
fichero ``js/en/<slug>.js`` del mismo origen, nunca por ``fetch``.

Uso::

    python3 scripts/export_static.py                 # escribe site/
    python3 scripts/export_static.py --out /tmp/site
    python3 scripts/export_static.py --check         # compara el árbol con site/
    WIKI_DB_PATH=/tmp/wiki.db python3 scripts/export_static.py --check
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote, urlsplit
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_site_config import load_site_config  # noqa: E402
from i18n import load_english_article_from  # noqa: E402

DEFAULT_DB = ROOT / "data" / "braviestale_wiki.db"
DEFAULT_CONFIG = ROOT / "site-config.json"
DEFAULT_OUT = ROOT / "site"
PUBLIC = ROOT / "public"

CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data:; connect-src 'none'")

MARKER = ".wiki-export"
ATRIBUTOS_XML = {"'": "&apos;", '"': "&quot;"}
SLUG_RE = re.compile(r"^[a-z0-9-]+$")
SPOILER_RE = re.compile(r"^\s*<!--\s*spoiler\s*-->\s*$", re.I)

# Redacción dura: nada de rutas locales, correos ni credenciales llega a site/.
# Cubre /home/, /media/, /mnt/, /Users/ y unidades de Windows, incluso dentro
# de backticks o comillas (donde la ruta puede contener espacios).
RUTA_BACKTICK_RE = re.compile(
    r"`[^`\n]*(?:/(?:home|media|mnt|Users)/|[A-Za-z]:[\\/]{1,2}Users[\\/])[^`\n]*`",
    re.I,
)
RUTA_COMILLADA_RE = re.compile(
    r"([\"'])(?:/(?:home|media|mnt|Users)/|[A-Za-z]:[\\/]{1,2}Users[\\/])[^\"'\n]*\1",
    re.I,
)
RUTA_FILE_URL = (r"file:///(?:[A-Za-z]:[\\/]{1,2}Users[\\/]"
                 r"|(?:home|media|mnt|Users)/)[^\s\"'<>()`]*")
ARCHIVO_URL_RE = re.compile(RUTA_FILE_URL, re.I)
RUTA_PRIVADA_RE = re.compile(
    r"(?<![A-Za-z0-9:/\\])(?:"
    + RUTA_FILE_URL + r"|/(?:home|media|mnt|Users)/[^\s\"'<>()`]*"
    r"|[A-Za-z]:[\\/]{1,2}Users[\\/][^\s\"'<>()`]*"
    r")",
    re.I,
)
EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
SECRETO_RE = re.compile(
    r"\b(?:client_secret|api[_-]?key|access[_-]?token|WIKI_WRITE_TOKEN)\b\s*[:=]\s*[^\s,;]+",
    re.I,
)
PLACEHOLDER_RE = re.compile(r"<[A-Z_]*HANDLE[A-Z_]*>")

UI = {
    "es": {
        "html_lang": "es", "skip": "Saltar al contenido principal",
        "wiki": "Explorar wiki", "home": "Inicio", "index": "Índice",
        "biblia": "Biblia", "categories": "Categorías", "donate": "Apoya el proyecto",
        "pending": "Traducción pendiente",
        "donate_pending": "Enlace de donaciones pendiente de publicación",
        "provenance": "Procedencia y fuentes públicas",
        "spoiler": "Contenido declarado como spoiler",
        "spoiler_notice": "Aviso de spoilers: esta ficha narra la historia completa.",
        "spoiler_detail": ("Incluye el desenlace y la suerte de los personajes. "
                           "Si aún no has jugado, vuelve cuando la hayas terminado."),
        "by_category": "Artículos de esta categoría", "articles": "Artículos publicados",
        "not_found": "Página no encontrada", "not_found_detail": "La ruta solicitada no existe.",
        "footer": "Braviestale Wiki · archivo de personajes, lugares e historias",
    },
    "en": {
        "html_lang": "en", "skip": "Skip to main content",
        "wiki": "Explore wiki", "home": "Home", "index": "Index",
        "biblia": "Bible", "categories": "Categories", "donate": "Support the project",
        "pending": "Translation pending",
        "donate_pending": "Donation link pending publication",
        "provenance": "Public sources and provenance",
        "spoiler": "Content declared as a spoiler",
        "spoiler_notice": "Spoiler warning: this entry tells the whole story.",
        "spoiler_detail": ("It includes the ending and the fate of the characters. "
                           "If you have not played yet, come back after finishing."),
        "by_category": "Articles in this category", "articles": "Published articles",
        "not_found": "Page not found", "not_found_detail": "The requested path does not exist.",
        "footer": "Braviestale Wiki · archive of characters, places and stories",
    },
}

# Utilidades de maquetación que la SPA obtenía de Tailwind: sin scripts extra.
STATIC_CSS = """/* Exportador estático: maquetación mínima, sin Tailwind en tiempo de ejecución. */
.max-w-7xl { max-width: 80rem; margin-inline: auto; }
.mx-auto { margin-inline: auto; }
.px-4 { padding-inline: 1rem; }
.py-2\\.5 { padding-block: 0.625rem; }
.py-6 { padding-block: 1.5rem; }
.flex { display: flex; }
.flex-1 { flex: 1 1 0%; }
.flex-col { flex-direction: column; }
.items-center { align-items: center; }
.justify-between { justify-content: space-between; }
.gap-3 { gap: 0.75rem; }
.gap-4 { gap: 1rem; }
.space-y-4 > * + *, .space-y-5 > * + *, .space-y-6 > * + * { margin-top: 1rem; }
.sticky { position: sticky; top: 0; z-index: 50; }
.min-h-screen { min-height: 100vh; }
.text-xs { font-size: 0.75rem; }
.text-sm { font-size: 0.875rem; }
.text-base { font-size: 1rem; }
.text-lg { font-size: 1.125rem; }
.text-xl { font-size: 1.25rem; }
.text-2xl { font-size: 1.5rem; }
.text-3xl { font-size: 1.875rem; }
.font-bold, .font-extrabold { font-weight: 700; }
.text-wiki-muted { color: var(--btm-muted); }
.text-wiki-accent { color: var(--btm-gold); }
.wiki-pending-notice { border-left: 2px solid var(--btm-line); padding-left: 0.75rem; }
a { color: var(--btm-gold); }
ul { padding-left: 1.25rem; list-style: disc; }
"""

# Se genera como fichero externo: la CSP no admite scripts en línea.
STATIC_PAGE_JS = """/* Exportador estático: respeta ?lang y fija el idioma de /en/. */
(function () {
  function start() {
    if (!window.WIKI_I18N || !window.WIKI_I18N.setPageLanguage) return;
    if (new URLSearchParams(location.search).get('lang')) return;
    if (document.documentElement.lang === 'en') window.WIKI_I18N.setPageLanguage('en');
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();
"""


def limpiar(texto):
    """Redacta secretos, correos, rutas locales y el placeholder de donaciones."""
    if not isinstance(texto, str):
        return texto
    texto = RUTA_BACKTICK_RE.sub("`[ruta privada redactada]`", texto)
    texto = RUTA_COMILLADA_RE.sub(
        lambda m: m.group(1) + "[ruta privada redactada]" + m.group(1), texto)
    texto = ARCHIVO_URL_RE.sub("[ruta privada redactada]", texto)
    texto = RUTA_PRIVADA_RE.sub("[ruta privada redactada]", texto)
    texto = EMAIL_RE.sub("[correo redactado]", texto)
    texto = SECRETO_RE.sub("[dato sensible redactado]", texto)
    return PLACEHOLDER_RE.sub("[enlace pendiente de publicación]", texto)


def esc(texto):
    return html.escape(limpiar(str(texto or "")), quote=True)


def json_js(datos):
    """JSON seguro dentro de un script externo (sin etiquetas HTML literales)."""
    texto = json.dumps(datos, ensure_ascii=False, indent=2)
    return (texto.replace("<", "\\u003c").replace(">", "\\u003e")
            .replace("&", "\\u0026"))


def url_relativa(rel):
    """Quita solo la barra inicial: las rutas de directorio terminan en '/'."""
    return rel.lstrip("/")


def url_absoluta(base_url, rel):
    return base_url.rstrip("/") + "/" + url_relativa(rel)


def prefijo(base_url):
    return (urlsplit(base_url).path.rstrip("/") or "") + "/"


# El exportador genera ``category/<slug>/`` solo en español: ``pagina_categoria()``
# no crea ``en/category/<slug>/``. Los enlaces internos de categoría se dejan en
# su ruta ES también en las fichas EN para no publicar destinos inexistentes.
CATEGORIAS_EN = False


def prefijo_interno(tipo, en=False):
    """Prefijo de las rutas internas que realmente genera el exportador."""
    if tipo == "wiki":
        return "en/wiki/" if en else "wiki/"
    if tipo == "category":
        return "en/category/" if en and CATEGORIAS_EN else "category/"
    raise ValueError(f"tipo de enlace interno desconocido: {tipo!r}")


def enlace_interno(url, base_url, en=False):
    """Convierte enlaces del SPA a rutas estáticas; descarta esquemas peligrosos.

    ``base_url`` se conserva por compatibilidad de firma; las rutas son relativas
    al ``<base href>`` de la página. ``en`` elige el prefijo del idioma.
    """
    url = (url or "").strip()
    if url.startswith("#/wiki/"):
        slug = url[len("#/wiki/"):].split("#", 1)[0].strip("/")
        return prefijo_interno("wiki", en) + quote(slug, safe='') + "/" if slug else None
    if url.startswith("#/category/"):
        slug = url[len("#/category/"):].split("#", 1)[0].strip("/")
        return prefijo_interno("category", en) + quote(slug, safe='') + "/" if slug else None
    if url.startswith("#/"):
        return None
    if re.match(r"^https?://", url, re.I):
        return limpiar(url)
    return None


def enlinea(texto, base_url, en=False):
    """Markdown en línea: negrita, cursiva, código, enlaces y [[slug|texto]]."""
    partes = []
    patron = re.compile(r"(\[\[[^\]]+\]\]|\[[^\]]+\]\([^)]+\))")
    pos = 0
    for coincidencia in patron.finditer(texto):
        partes.append(("texto", texto[pos:coincidencia.start()]))
        partes.append(("enlace", coincidencia.group(0)))
        pos = coincidencia.end()
    partes.append(("texto", texto[pos:]))

    salida = []
    for tipo, trozo in partes:
        if tipo == "texto":
            seguro = esc(trozo)
            seguro = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", seguro)
            seguro = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", seguro)
            seguro = re.sub(r"`([^`]+)`", r"<code>\1</code>", seguro)
            salida.append(seguro)
            continue
        if trozo.startswith("[["):
            contenido = trozo[2:-2]
            slug, _, etiqueta = contenido.partition("|")
            if not SLUG_RE.match(slug):
                salida.append(esc(trozo))
                continue
            destino = prefijo_interno("wiki", en) + slug + "/"
            salida.append(f'<a href="{destino}">{esc(etiqueta or slug)}</a>')
            continue
        etiqueta, _, destino = trozo[1:-1].partition("](")
        if destino.endswith(")"):
            destino = destino[:-1]
        destino = enlace_interno(destino, base_url, en)
        if destino is None:
            salida.append(esc(etiqueta))
        else:
            salida.append(f'<a href="{esc(destino)}">{esc(etiqueta)}</a>')
    return "".join(salida)


def secciones_markdown(markdown):
    """Respeta el marcador ``<!-- spoiler -->`` como en build.py (CON-02)."""
    intro, secciones, actual, marcado = [], [], None, False
    for linea in (markdown or "").split("\n"):
        if SPOILER_RE.match(linea):
            marcado = True
            continue
        encontrado = re.match(r"^#{2,4}\s+(.+)$", linea)
        if encontrado:
            if actual:
                secciones.append(actual)
            actual = {"titulo": encontrado.group(1).strip(), "lineas": [],
                      "nivel": len(encontrado.group(0)) - len(encontrado.group(0).lstrip("#")),
                      "spoiler": marcado}
            marcado = False
        elif actual is None:
            intro.append(linea)
        else:
            actual["lineas"].append(linea)
    if actual:
        secciones.append(actual)
    return intro, secciones


def bloques_html(lineas, base_url, en=False):
    """Renderizador Markdown mínimo y seguro (sin HTML de contenido)."""
    salida, parrafo, lista, en_codigo, codigo = [], [], [], False, []

    def cerrar_parrafo():
        if parrafo:
            salida.append("<p>" + "<br>".join(
                enlinea(x, base_url, en) for x in parrafo) + "</p>")
            parrafo.clear()

    def cerrar_lista():
        if lista:
            salida.append("<ul>" + "".join(
                f"<li>{enlinea(x, base_url, en)}</li>" for x in lista) + "</ul>")
            lista.clear()

    for lineaOriginal in lineas:
        linea = lineaOriginal.rstrip()
        if linea.strip().startswith("```"):
            if en_codigo:
                salida.append("<pre><code>" + esc("\n".join(codigo)) + "</code></pre>")
                codigo.clear()
            en_codigo = not en_codigo
            continue
        if en_codigo:
            codigo.append(linea)
            continue
        if not linea.strip():
            cerrar_parrafo()
            cerrar_lista()
            continue
        if re.match(r"^\s*[-*]\s+", linea):
            cerrar_parrafo()
            lista.append(re.sub(r"^\s*[-*]\s+", "", linea))
            continue
        cerrar_lista()
        if linea.startswith("> "):
            cerrar_parrafo()
            salida.append("<blockquote>" + enlinea(linea[2:], base_url, en) + "</blockquote>")
            continue
        parrafo.append(linea)
    cerrar_parrafo()
    cerrar_lista()
    if codigo:
        salida.append("<pre><code>" + esc("\n".join(codigo)) + "</code></pre>")
    return "\n".join(salida)


def markdown_html(markdown, base_url, en=False):
    intro, secciones = secciones_markdown(markdown)
    partes = [bloques_html(intro, base_url, en)]
    for seccion in secciones:
        cuerpo = bloques_html(seccion["lineas"], base_url, en)
        titulo = esc(seccion["titulo"])
        nivel = min(max(seccion["nivel"], 2), 4)
        bloque = f"<h{nivel}>{titulo}</h{nivel}>\n{cuerpo}"
        if seccion["spoiler"]:
            bloque = ('<details class="wiki-spoiler wiki-accordion">'
                      "<summary>Contenido declarado como spoiler</summary>"
                      '<div class="wiki-accordion-body">' + bloque + "</div></details>")
        partes.append(bloque)
    return "\n".join(p for p in partes if p)


def infobox_html(infobox_json, base_url, en=False):
    try:
        datos = json.loads(infobox_json or "{}")
    except (TypeError, ValueError):
        datos = {}
    if not isinstance(datos, dict):
        return ""
    atributos = [a for a in datos.get("attributes", []) if isinstance(a, dict)]
    if not atributos:
        return ""
    filas = "".join(
        '<div class="fandom-infobox-row"><div class="fandom-infobox-label">%s</div>'
        '<div class="fandom-infobox-value">%s</div></div>'
        % (esc(a.get("label", "")), enlinea(str(a.get("value", "")), base_url, en))
        for a in atributos
    )
    return ('<aside class="fandom-infobox"><h2 class="wiki-title">%s</h2>%s</aside>'
            % (esc(datos.get("title") or ""), filas))


def fuentes_publicas(valor):
    """Aplana listas anidadas de fuentes y conserva solo strings no vacíos."""
    if isinstance(valor, str):
        return [valor] if valor.strip() else []
    if isinstance(valor, list):
        visibles = []
        for elemento in valor:
            visibles.extend(fuentes_publicas(elemento))
        return visibles
    return []


def tecnico_html(sources_json, status, ui, base_url):
    try:
        fuentes = json.loads(sources_json or "[]")
    except (TypeError, ValueError):
        fuentes = []
    visibles = fuentes_publicas(fuentes)
    if not visibles:
        return ""
    items = "".join("<li>%s</li>" % esc(f) for f in visibles)
    return ('<details class="wiki-accordion wiki-technical-details"><summary>%s</summary>'
            '<div class="wiki-accordion-body"><p>%s</p><ul>%s</ul></div></details>'
            % (esc(ui["provenance"]), esc(str(status or "")), items))


def cabecera(base_url, ui, titulo, descripcion, canonico, alternados, tipo,
             idioma, articulo_jsonld=None):
    """Devuelve el <head> completo con CSP, canonical, OG, JSON-LD y hreflang."""
    alternados_html = "\n".join(
        '<link rel="alternate" hreflang="%s" href="%s">' % (esc(lang), xml_escape(url, ATRIBUTOS_XML))
        for lang, url in alternados
    )
    esquema = {"@context": "https://schema.org", "@type": tipo,
               "headline": limpiar(titulo), "description": limpiar(descripcion),
               "url": canonico, "inLanguage": idioma}
    if articulo_jsonld:
        esquema.update(articulo_jsonld)
    locale = "es_ES" if idioma == "es" else "en_US"
    return f"""<!DOCTYPE html>
<html lang="{ui['html_lang']}" class="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta http-equiv="Content-Security-Policy" content="{CSP}">
  <title>{esc(titulo)}</title>
  <meta name="description" content="{esc(descripcion)}">
  <base href="{esc(prefijo(base_url))}">
  <link rel="canonical" href="{xml_escape(canonico, ATRIBUTOS_XML)}">
  {alternados_html}
  <meta property="og:type" content="{esc('article' if tipo == 'Article' else 'website')}">
  <meta property="og:title" content="{esc(titulo)}">
  <meta property="og:description" content="{esc(descripcion)}">
  <meta property="og:url" content="{xml_escape(canonico, ATRIBUTOS_XML)}">
  <meta property="og:locale" content="{locale}">
  <script type="application/ld+json">{json_js(esquema)}</script>
  <link rel="stylesheet" href="css/wiki.css">
  <link rel="stylesheet" href="css/wiki-static.css">
</head>"""


def pie(ui, donations_url):
    if donations_url:
        donacion = ('<a href="%s" rel="noopener noreferrer">%s ↗</a>'
                    % (esc(donations_url), esc(ui["donate"])))
    else:
        donacion = "<span>%s</span>" % esc(ui["donate_pending"])
    return f"""  <footer class="bg-wiki-deep border-t border-wiki-border py-6 text-center text-xs text-wiki-muted">
    <div class="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-4">
      <span>{esc(ui['footer'])}</span>
      <span>{donacion}</span>
    </div>
  </footer>
  <script src="vendor/marked.min.js"></script>
  <script src="vendor/purify.min.js"></script>
  <script src="js/i18n.js"></script>
  <script src="js/static-page.js"></script>
</body>
</html>
"""


def envoltura(base_url, ui, titulo, descripcion, canonico, alternados, tipo,
              idioma, contenido, donations_url, articulo_jsonld=None,
              scripts_articulo=None):
    cabeza = cabecera(base_url, ui, titulo, descripcion, canonico, alternados,
                      tipo, idioma, articulo_jsonld)
    scripts = ""
    if scripts_articulo:
        scripts = "\n".join(
            '  <script src="%s" data-i18n-global="window.WIKI_EN_ARTICLE" '
            'data-translation_status="%s"></script>' % (esc(src), esc(estado))
            for src, estado in scripts_articulo
        ) + "\n"
    pagina = f"""{cabeza}
<body class="bg-wiki-dark text-wiki-text min-h-screen flex flex-col font-sans antialiased">
  <a href="index.html" class="wiki-skip-link">{esc(ui['skip'])}</a>
  <header class="sticky top-0 z-50 bg-wiki-dark/95 border-b border-wiki-border px-4 py-2.5">
    <div class="max-w-7xl mx-auto flex items-center justify-between gap-3">
      <a href="index.html" class="font-extrabold tracking-wider text-lg text-wiki-accent">Braviestale</a>
      <nav aria-label="{esc(ui['wiki'])}" class="flex items-center gap-3 text-xs text-wiki-accent">
        <a href="index.html">{esc(ui['home'])}</a>
        <a href="wiki/index.html">{esc(ui['articles'])}</a>
        <a href="index.html#categorias">{esc(ui['categories'])}</a>
      </nav>
    </div>
  </header>
  <main class="flex-1 max-w-7xl w-full mx-auto px-4 py-6" id="mainContent">
{contenido}
  </main>
{scripts}{pie(ui, donations_url)}"""
    # Defensa en profundidad: aunque un fragmento escapara del renderizador,
    # ningún HTML publicado puede contener una ruta privada absoluta.
    return limpiar(pagina)


def alternados_articulo(base_url, slug):
    return [
        ("es", url_absoluta(base_url, f"wiki/{slug}/")),
        ("en", url_absoluta(base_url, f"en/wiki/{slug}/")),
        ("x-default", url_absoluta(base_url, f"wiki/{slug}/")),
    ]


def alternados_genericos(base_url, rel):
    return [
        ("es", url_absoluta(base_url, rel)),
        ("en", url_absoluta(base_url, "en/")),
        ("x-default", url_absoluta(base_url, rel)),
    ]


def banner_historia(ui, rel_guia, lang):
    return ('<aside class="wiki-spoiler-banner" role="note" aria-label="%s">'
            '<div><p class="font-bold">%s</p><p class="text-xs">%s '
            '<a href="%s">%s</a></p></div></aside>'
            % (esc("Aviso de spoilers de la historia" if lang == "es"
                   else "Story spoiler notice"),
               esc(ui["spoiler_notice"]), esc(ui["spoiler_detail"]), esc(rel_guia),
               esc("guía sin spoilers" if lang == "es" else "spoiler-free guide")))


def aviso_traduccion(ui):
    return ('<p class="wiki-pending-notice text-xs text-wiki-muted">%s</p>'
            % esc(ui["pending"]))


def pagina_articulo(articulo, base_url, config, ingles, espanol=True):
    ui = UI["es" if espanol else "en"]
    slug = articulo["slug"]
    rel = f"wiki/{slug}/" if espanol else f"en/wiki/{slug}/"
    canonico = url_absoluta(base_url, rel)
    if espanol:
        titulo = articulo["title"]
        subtitulo = articulo["subtitle"] or ""
        resumen = articulo["summary"] or ""
        cuerpo_md = articulo["content_markdown"]
        revisado = ingles["reviewed"]
    else:
        titulo = ingles["title"] if revisado_ok(ingles) else articulo["title"]
        subtitulo = articulo["subtitle"] or ""
        resumen = ingles["summary"] if revisado_ok(ingles) else articulo["summary"] or ""
        cuerpo_md = ingles["body"] if revisado_ok(ingles) else articulo["content_markdown"]
        revisado = revisado_ok(ingles)
    en = not espanol
    cuerpo = markdown_html(cuerpo_md, base_url, en)
    sides = infobox_html(articulo["infobox_json"], base_url, en)
    tecnico = tecnico_html(articulo["sources"], articulo["status"], ui, base_url)
    banner = (banner_historia(ui, "wiki/guia-indice/" if espanol else "en/wiki/guia-indice/",
                              "es" if espanol else "en")
              if articulo["category_slug"] == "historia" else "")
    aviso = aviso_traduccion(ui) if not revisado else ""
    # El acordeón público no muestra internal_id ni review_note: son datos de trabajo.
    contenido = f"""    <article class="space-y-6 animate-fadeIn">
      <header>
        <h1 class="wiki-title text-3xl font-extrabold" data-i18n-article="title">{esc(titulo)}</h1>
        {f'<p class="text-base text-wiki-accent">{esc(subtitulo)}</p>' if subtitulo else ''}
        {f'<p class="text-sm text-wiki-muted">{esc(resumen)}</p>' if resumen else ''}
      </header>
      {banner}
      {aviso}
      <div class="article-layout">
        {sides}
        <div class="article-main wiki-prose" data-i18n-article="body" data-article-body>{cuerpo}</div>
      </div>
      <p class="text-xs text-wiki-muted">{esc(articulo['status'] or '')}</p>
      {tecnico}
    </article>"""
    jsonld = {
        "headline": limpiar(titulo),
        "articleSection": articulo["category_slug"],
        "dateModified": articulo["updated_at"] or None,
        "mainEntityOfPage": canonico,
    }
    jsonld = {k: v for k, v in jsonld.items() if v}
    alternados = alternados_articulo(base_url, slug)
    scripts = [(f"js/en/{slug}.js", ingles["translation_status"])] if espanol else None
    return envoltura(base_url, ui, titulo, resumen or articulo["summary"] or "",
                     canonico, alternados, "Article", ui["html_lang"], contenido,
                     donations_url(config), jsonld, scripts)


def revisado_ok(ingles):
    return bool(ingles.get("reviewed"))


def donations_url(config):
    url = str(config.get("donations_url") or "")
    if "<" in url or ">" in url or not re.match(r"^https?://", url, re.I):
        return ""
    return url


def pagina_indice(articulos, categorias, base_url, config, ingleses, espanol=True, rel=None):
    ui = UI["es" if espanol else "en"]
    rel = rel or ("index.html" if espanol else "en/index.html")
    canonico = url_absoluta(base_url, rel)
    titulo = ("Braviestale Wiki — Guía del mundo y sus personajes" if espanol
              else "Braviestale Wiki — Guide to the world and its characters")
    descripcion = ("Personajes, lugares, sistemas y canon de Braviestale" if espanol
                   else "Characters, places, systems and canon of Braviestale")
    pendientes = [a for a in articulos if not revisado_ok(ingleses[a["slug"]])]
    items = "".join(
        '<li><a href="%s">%s</a></li>' % (
            esc(("wiki/" if espanol else "en/wiki/") + a["slug"] + "/"),
            esc(ingleses[a["slug"]]["title"]
                if not espanol and revisado_ok(ingleses[a["slug"]]) else a["title"]))
        for a in articulos
    )
    cats = "".join(
        '<li><a href="%s">%s</a></li>' % (esc(f"category/{c['slug']}/"), esc(c["name"]))
        for c in categorias
    )
    aviso = aviso_traduccion(ui) if not espanol and pendientes else ""
    contenido = f"""    <section class="space-y-5">
      <h1 class="wiki-title text-2xl font-bold">{esc(titulo)}</h1>
      <p>{esc(descripcion)}</p>
      {aviso}
      <h2 id="categorias" class="wiki-title text-xl">{esc(ui['categories'])}</h2>
      <ul>{cats}</ul>
      <h2 class="wiki-title text-xl">{esc(ui['articles'])}</h2>
      <ul>{items}</ul>
    </section>"""
    return envoltura(base_url, ui, titulo, descripcion, canonico,
                     alternados_genericos(base_url, rel), "WebPage", ui["html_lang"],
                     contenido, donations_url(config))


def pagina_categoria(categoria, articulos, base_url, config, ingleses):
    ui = UI["es"]
    slug = categoria["slug"]
    rel = f"category/{slug}/"
    canonico = url_absoluta(base_url, rel)
    titulo = categoria["name"]
    descripcion = categoria["description"] or titulo
    items = "".join(
        '<li><a href="%s">%s</a></li>' % (esc(f"wiki/{a['slug']}/"), esc(a["title"]))
        for a in articulos
    )
    banner = (banner_historia(ui, "wiki/guia-indice/", "es")
              if slug == "historia" else "")
    contenido = f"""    <section class="space-y-5">
      <h1 class="wiki-title text-2xl font-bold">{esc(titulo)}</h1>
      <p>{esc(descripcion)}</p>
      {banner}
      <h2 class="wiki-title text-lg">{esc(UI['es']['by_category'])}</h2>
      <ul>{items}</ul>
    </section>"""
    return envoltura(base_url, ui, titulo, descripcion, canonico,
                     alternados_genericos(base_url, rel), "CollectionPage", "es",
                     contenido, donations_url(config))


def pagina_404(base_url, config):
    ui = UI["es"]
    rel = "404.html"
    canonico = url_absoluta(base_url, rel)
    contenido = f"""    <section class="space-y-4">
      <h1 class="wiki-title text-2xl font-bold">{esc(ui['not_found'])}</h1>
      <p>{esc(ui['not_found_detail'])}</p>
      <p><a href="index.html">{esc(ui['home'])}</a></p>
    </section>"""
    return envoltura(base_url, ui, ui["not_found"], ui["not_found_detail"], canonico,
                     alternados_genericos(base_url, rel), "WebPage", "es",
                     contenido, donations_url(config))


def sitemap_xml(base_url, rels):
    urls = "".join(
        "<url><loc>%s</loc></url>" % xml_escape(url_absoluta(base_url, r), ATRIBUTOS_XML)
        for r in sorted(set(rels))
    )
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + urls +
            "</urlset>\n")


def robots_txt(base_url):
    return ("User-agent: *\nAllow: /\nDisallow: /data/\n\nSitemap: %s\n"
            % url_absoluta(base_url, "sitemap.xml"))


def headers_txt():
    return "/*\n  Content-Security-Policy: %s\n  X-Content-Type-Options: nosniff\n" % CSP


def conectar_ro(db):
    return sqlite3.connect(f"file:{quote(str(db))}?mode=ro", uri=True, timeout=10)


def leer_base(db):
    con = conectar_ro(db)
    try:
        con.row_factory = sqlite3.Row
        columnas = ("slug", "title", "subtitle", "category_slug", "summary",
                    "title_en", "summary_en", "translation_status", "content_markdown",
                    "infobox_json", "sources", "status", "updated_at")
        articulos = [dict(f) for f in con.execute(
            "SELECT %s FROM articles ORDER BY slug" % ",".join(columnas))]
        categorias = [dict(f) for f in con.execute(
            "SELECT slug,name,description,icon,display_order FROM categories "
            "ORDER BY display_order,slug")]
        tablas = {r[0] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        enlaces = (set(con.execute("SELECT from_slug,to_slug FROM links")) if "links" in tablas
                   else set())
        redirecciones = (set(con.execute("SELECT old_slug,new_slug FROM redirects"))
                         if "redirects" in tablas else set())
    finally:
        con.close()
    return articulos, categorias, enlaces, redirecciones


def leer_ingleses(articulos, content):
    """Lee los pares EN sin escribirlos; la CSP prohíbe fetch en el navegador."""
    resultado = {}
    for a in articulos:
        slug = a["slug"]
        par = load_english_article_from(slug, content) or {}
        reviewed = (a.get("translation_status") == "reviewed"
                    and par.get("translation_status") == "reviewed")
        body = par.get("body") if reviewed else a["content_markdown"]
        resultado[slug] = {
            "slug": slug,
            "title": limpiar(par.get("title") if reviewed else a["title"]) or a["title"],
            "summary": limpiar(par.get("summary") if reviewed else a["summary"]) or "",
            "body": limpiar(body or ""),
            "translation_status": "reviewed" if reviewed else "pending",
            "reviewed": reviewed,
        }
    return resultado


def preparar_salida(out_dir):
    out = Path(out_dir).expanduser().resolve()
    if out == ROOT or ROOT in out.parents and (ROOT / "data" in out.parents or ROOT / "content" in out.parents):
        raise ValueError(f"refuso a exportar dentro de una ruta del repositorio: {out}")
    if out.is_dir() and any(out.iterdir()) and not (out / MARKER).is_file():
        raise ValueError(f"{out} no está vacío y no es una exportación; elige otro --out")
    if out.is_dir():
        for hijo in out.iterdir():
            if hijo.is_dir():
                shutil.rmtree(hijo)
            else:
                hijo.unlink()
    out.mkdir(parents=True, exist_ok=True)
    return out


def copiar_assets(out):
    """Copia solo public/: nunca data/, content/, backups ni tokens."""
    copiados = []
    for archivo in sorted(PUBLIC.rglob("*")):
        if not archivo.is_file():
            continue
        rel = archivo.relative_to(PUBLIC).as_posix()
        if rel == "index.html" or rel.startswith((".", "__pycache__/")):
            continue
        destino = out / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(archivo.read_bytes())
        copiados.append(rel)
    return copiados


def escribir(out, rel, contenido):
    partes = Path(rel).parts
    if Path(rel).is_absolute() or not partes or any(p in ("..", ".") for p in partes):
        raise ValueError(f"ruta relativa de exportación no válida: {rel!r}")
    ruta = out.joinpath(*partes)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(contenido, encoding="utf-8")
    return rel


def validar_slug(slug, origen):
    """Los slugs de la DB se convierten en rutas: nunca pueden contener '..'."""
    if not isinstance(slug, str) or not SLUG_RE.fullmatch(slug):
        raise ValueError(f"slug inválido en {origen}: {slug!r}")
    return slug


def export_site(db_path: str, out_dir: str, config_path: str) -> list[str]:
    """Genera el sitio estático y devuelve la lista de ficheros relativos."""
    db = Path(db_path).expanduser().resolve()
    config = load_site_config(str(config_path))
    base_url = config["wiki_url"]
    content = Path(os.environ.get("WIKI_CONTENT_PATH") or ROOT / "content").expanduser().resolve()
    articulos, categorias, _enlaces, _redirecciones = leer_base(db)
    for articulo in articulos:
        validar_slug(articulo["slug"], "articles.slug")
        validar_slug(articulo.get("category_slug"), "articles.category_slug")
    for categoria in categorias:
        validar_slug(categoria["slug"], "categories.slug")
    ingleses = leer_ingleses(articulos, content)
    for slug, par in ingleses.items():
        validar_slug(par.get("slug"), f"i18n[{slug}]")
    out = preparar_salida(out_dir)

    files = [escribir(out, MARKER, "Generado por scripts/export_static.py\n")]
    files.extend(copiar_assets(out))
    files.append(escribir(out, "css/wiki-static.css", STATIC_CSS))
    files.append(escribir(out, "js/static-page.js", STATIC_PAGE_JS))

    rels = ["index.html", "en/index.html", "wiki/index.html"]
    files.append(escribir(out, "index.html",
                          pagina_indice(articulos, categorias, base_url, config, ingleses)))
    files.append(escribir(out, "en/index.html",
                          pagina_indice(articulos, categorias, base_url, config, ingleses,
                                        espanol=False)))
    files.append(escribir(out, "wiki/index.html",
                          pagina_indice(articulos, categorias, base_url, config, ingleses,
                                        rel="wiki/index.html")))

    por_categoria = {}
    for a in articulos:
        por_categoria.setdefault(a["category_slug"], []).append(a)
    for cat in categorias:
        rel = f"category/{cat['slug']}/index.html"
        rels.append(rel)
        files.append(escribir(
            out, rel,
            pagina_categoria(cat, por_categoria.get(cat["slug"], []), base_url, config, ingleses)))

    for a in articulos:
        slug = a["slug"]
        rel_es = f"wiki/{slug}/index.html"
        rel_en = f"en/wiki/{slug}/index.html"
        rels.extend((rel_es, rel_en))
        files.append(escribir(
            out, rel_es, pagina_articulo(a, base_url, config, ingleses[slug], espanol=True)))
        files.append(escribir(
            out, rel_en, pagina_articulo(a, base_url, config, ingleses[slug], espanol=False)))
        datos_js = {k: ingleses[slug][k] for k in
                    ("slug", "title", "summary", "body", "translation_status")}
        datos_js["slug"] = validar_slug(slug, "js/en")
        datos_js["body_html"] = markdown_html(datos_js["body"], base_url, en=True)
        files.append(escribir(
            out, f"js/en/{slug}.js",
            "window.WIKI_EN_ARTICLE = %s;\n" % json_js(limpiar(datos_js))))

    files.append(escribir(out, "sitemap.xml", sitemap_xml(base_url, rels)))
    files.append(escribir(out, "robots.txt", robots_txt(base_url)))
    files.append(escribir(out, "_headers", headers_txt()))
    files.append(escribir(out, "404.html", pagina_404(base_url, config)))
    files.append(escribir(out, ".nojekyll", ""))
    return sorted(set(files))


def arbol(out):
    return {p.relative_to(out).as_posix(): p.read_bytes()
            for p in Path(out).rglob("*") if p.is_file()}


def check_export(db_path: str, out_dir: str, config_path: str,
                 *, out_explicito: bool = False) -> int:
    """Compara el árbol generado con ``out_dir`` sin escribir en él."""
    out = Path(out_dir).expanduser().resolve()
    with tempfile.TemporaryDirectory(prefix="wiki-export-check-") as tmp:
        primera = Path(tmp) / "primera"
        segunda = Path(tmp) / "segunda"
        export_site(db_path, str(primera), config_path)
        esperado = arbol(primera)
        export_site(db_path, str(segunda), config_path)
        if arbol(segunda) != esperado:
            print("export_static.py --check: FALLO (la generación no es determinista)")
            return 1
    if not out.is_dir():
        if out_explicito:
            print(f"export_static.py --check: FALLO; no hay {out}", file=sys.stderr)
            return 1
        print(f"export_static.py --check: no hay {out}; se validó la generación determinista")
        return 0
    real = arbol(out)
    faltan = sorted(set(esperado) - set(real))
    sobran = sorted(set(real) - set(esperado))
    distintos = sorted(k for k in set(esperado) & set(real) if esperado[k] != real[k])
    if faltan or sobran or distintos:
        print(f"export_static.py --check: FALLO ({len(faltan)} faltan, "
              f"{len(sobran)} sobran, {len(distintos)} distintos)")
        for etiqueta, lista in (("falta", faltan), ("sobra", sobran), ("distinto", distintos)):
            for rel in lista[:25]:
                print(f"  - {etiqueta}: {rel}")
        return 1
    print(f"export_static.py --check: OK ({len(esperado)} ficheros)")
    return 0


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--db", type=Path, default=None,
                   help="base generada (por defecto WIKI_DB_PATH o data/braviestale_wiki.db)")
    p.add_argument("--out", type=Path, default=None,
                   help="directorio de salida (por defecto site/)")
    p.add_argument("--config", type=Path, default=None,
                   help="site-config.json (por defecto el de la raíz)")
    p.add_argument("--check", action="store_true",
                   help="no escribe en --out: compara el árbol generado con él")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        db = args.db or Path(os.environ.get("WIKI_DB_PATH") or DEFAULT_DB)
        out = args.out or DEFAULT_OUT
        config = args.config or DEFAULT_CONFIG
        if args.check:
            return check_export(str(db), str(out), str(config),
                                out_explicito=args.out is not None)
        files = export_site(str(db), str(out), str(config))
        print(f"export_static.py: {len(files)} ficheros en {Path(out).resolve()}")
        return 0
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"export_static.py: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
