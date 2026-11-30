"""Task 5: exportador estático para GitHub Pages, SEO y CSP.

Las pruebas de integración usan la base real; las pruebas de comportamiento
usan una base y un ``content/`` temporales para no depender del estado de los
14 trabajadores de traducción ni escribir nunca en ``content/**``.
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from export_static import CSP, check_export, export_site, main  # noqa: E402

CONFIG = {
    "demo_url": "https://zabat-code.github.io/Braviestale-demo/",
    "wiki_url": "https://zabat-code.github.io/Braviestale-wiki/",
    "manual_url": "https://zabat-code.github.io/Braviestale-demo/manual.html",
    "guia_url": "https://zabat-code.github.io/Braviestale-demo/guia.html",
    "donations_url": "https://www.paypal.me/<HANDLE_PENDIENTE>",
}

ES_BODY = "Mira es la sanadora de Aldenbrock y su Don es Agua."
EN_BODY = "Mira is the healer of Aldenbrock and her Gift is Water."

ESQUEMA = """
CREATE TABLE categories (
  slug TEXT PRIMARY KEY, name TEXT NOT NULL, description TEXT,
  icon TEXT, display_order INTEGER DEFAULT 0);
CREATE TABLE articles (
  slug TEXT UNIQUE NOT NULL, title TEXT NOT NULL, subtitle TEXT,
  category_slug TEXT NOT NULL, summary TEXT, title_en TEXT, summary_en TEXT,
  translation_status TEXT DEFAULT 'pending', content_markdown TEXT NOT NULL,
  infobox_json TEXT, image_path TEXT, tags TEXT, status TEXT, sources TEXT,
  internal_id TEXT, review_note TEXT, updated_at DATETIME DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE redirects (old_slug TEXT PRIMARY KEY, new_slug TEXT NOT NULL, reason TEXT);
CREATE TABLE links (from_slug TEXT NOT NULL, to_slug TEXT NOT NULL);
"""


def escribir_config(tmp, donations_url=None):
    datos = dict(CONFIG)
    if donations_url is not None:
        datos["donations_url"] = donations_url
    ruta = Path(tmp) / "site-config.json"
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    return str(ruta)


def crear_db(tmp, articulos, categorias=None):
    """Base mínima con el mismo contrato que la base generada por build.py."""
    db = Path(tmp) / "wiki.db"
    con = sqlite3.connect(db)
    try:
        con.executescript(ESQUEMA)
        for fila in (categorias or [("personajes-principales", "Compañeros", "Resumen", "users", 1)]):
            con.execute("INSERT INTO categories VALUES (?,?,?,?,?)", fila)
        for a in articulos:
            con.execute(
                "INSERT INTO articles(slug,title,subtitle,category_slug,summary,title_en,"
                "summary_en,translation_status,content_markdown,infobox_json,image_path,"
                "tags,status,sources,internal_id,review_note) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    a["slug"], a["title"], a.get("subtitle", ""), a["category_slug"],
                    a.get("summary", ""), a.get("title_en", a["title"]),
                    a.get("summary_en", a.get("summary", "")),
                    a.get("translation_status", "pending"), a.get("content_markdown", ""),
                    json.dumps(a.get("infobox_json", {}), ensure_ascii=False),
                    a.get("image_path"), a.get("tags", ""), a.get("status", "documentado"),
                    json.dumps(a.get("sources", []), ensure_ascii=False),
                    a.get("internal_id"), a.get("review_note"),
                ),
            )
        con.commit()
    finally:
        con.close()
    return str(db)


def crear_contenido(tmp, estado="reviewed", body=EN_BODY, titulo="Mira"):
    """Escribe solo en un directorio temporal; nunca en content/i18n/en."""
    raiz = Path(tmp) / "content"
    destino = raiz / "i18n" / "en"
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "mira.md").write_text(
        "---\nslug: mira\ntitle: \"%s\"\nsummary: \"English summary\"\n"
        "translation_status: %s\n---\n\n%s\n" % (titulo, estado, body),
        encoding="utf-8",
    )
    return str(raiz)


def exportar_temporal(tmp, articulos, estado_en="reviewed", body_en=EN_BODY,
                      donations_url=None, titulo_en="Mira"):
    db = crear_db(tmp, articulos)
    contenido = crear_contenido(tmp, estado_en, body_en, titulo_en)
    cfg = escribir_config(tmp, donations_url)
    out = Path(tmp) / "site"
    with patch.dict(os.environ, {"WIKI_CONTENT_PATH": contenido}):
        files = export_site(db, str(out), cfg)
    return out, files


# --- Comprobaciones del brief (sobre la base real) -------------------------

def test_export_genera_rutas_y_sitemap(tmp_path):
    files = export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    assert "index.html" in files
    assert "wiki/mira/index.html" in files
    assert "category/historia/index.html" in files
    assert "en/wiki/mira/index.html" in files
    assert "sitemap.xml" in files and "robots.txt" in files


def test_export_sin_secretos_ni_rutas_privadas(tmp_path):
    export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    ruta_privada = re.compile(
        r"(?:/(?:home|media|mnt|Users)/[^\s/]+/"
        r"|[A-Za-z]:[\\/]{1,2}Users[\\/])",
        re.I,
    )
    for path in tmp_path.rglob("*"):
        if not path.is_file():
            continue
        try:
            texto = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        assert "/home/gerardo/" not in texto, path
        hallazgo = ruta_privada.search(texto)
        assert hallazgo is None, (path, hallazgo.group(0))
        assert "file:///C:/Users" not in texto, path
        assert "client_secret" not in texto, path
        assert "<HANDLE_PENDIENTE>" not in texto, path


def test_export_historia_incluye_banner(tmp_path):
    export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    html = (tmp_path / "category/historia/index.html").read_text()
    assert 'class="wiki-spoiler-banner"' in html


def test_export_no_presenta_estado_como_confirmado(tmp_path):
    export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    html = (tmp_path / "wiki/romances/index.html").read_text() if (tmp_path / "wiki/romances/index.html").exists() else ""
    assert "PENDIENTE" in html or html == ""


def test_local_server_sigue_edit_gated():
    server = Path("server.py").read_text()
    assert "WIKI_EDIT" in server and "X-Wiki-Token" in server


def test_export_ingles_revisado_y_csp(tmp_path):
    export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    es = (tmp_path / "wiki/mira/index.html").read_text()
    en = (tmp_path / "en/wiki/mira/index.html").read_text()
    assert "window.WIKI_EN_ARTICLE" in es
    assert "translation_status" in es
    assert en != es
    for path in tmp_path.rglob("*.html"):
        assert CSP in path.read_text()


def cuerpo_articulo(html):
    """Aísla el cuerpo del artículo, sin navegación ni cabeceras."""
    return html.split("data-article-body>", 1)[1].split("</div>", 1)[0]


def test_enlaces_internos_respetan_el_idioma(tmp_path):
    export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    es = cuerpo_articulo((tmp_path / "wiki/mira/index.html").read_text())
    en = cuerpo_articulo((tmp_path / "en/wiki/mira/index.html").read_text())
    assert 'href="wiki/guia-companeros-afinidad/"' in es
    assert 'href="en/wiki/guia-companeros-afinidad/"' not in es
    assert 'href="en/wiki/guia-companeros-afinidad/"' in en
    assert 'href="wiki/guia-companeros-afinidad/"' not in en
    payload = (tmp_path / "js/en/mira.js").read_text()
    datos = json.loads(payload.split("=", 1)[1].strip().rstrip(";"))
    assert 'href="en/wiki/guia-companeros-afinidad/"' in datos["body_html"]
    assert 'href="wiki/guia-companeros-afinidad/"' not in datos["body_html"]


def test_enlaces_generados_sin_subida_ni_rutas_privadas(tmp_path):
    export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    privada = re.compile(
        r"(?:/(?:home|media|mnt|Users)/[^\s/\"'<>()`]+"
        r"|[A-Za-z]:[\\/]{1,2}Users[\\/])",
        re.I,
    )
    for path in tmp_path.rglob("*"):
        if not path.is_file() or path.suffix not in (".html", ".js"):
            continue
        texto = path.read_text()
        for destino in re.findall(r'href="([^"]*)"', texto):
            assert "../" not in destino, (path, destino)
            assert privada.search(destino) is None, (path, destino)
        if texto.startswith("window.WIKI_EN_ARTICLE ="):
            datos = json.loads(texto.split("=", 1)[1].strip().rstrip(";"))
            for destino in re.findall(r'href=\\"([^"\\]*)\\"',
                                      datos.get("body_html", "")):
                assert "../" not in destino, (path, destino)
                assert privada.search(destino) is None, (path, destino)


# --- Comportamiento: traducción incrustada sin fetch -----------------------

class Articulo:
    def __init__(self, slug, title, body, **extra):
        self.slug = slug
        self.title = title
        self.category_slug = extra.pop("category_slug", "personajes-principales")
        self.content_markdown = body
        self.extra = extra

    def como_fila(self, estado="reviewed", **cambios):
        base = {
            "slug": self.slug, "title": self.title, "subtitle": "Subtítulo",
            "category_slug": self.category_slug,
            "summary": "Resumen en español", "title_en": "Mira",
            "summary_en": "English summary", "translation_status": estado,
            "content_markdown": self.content_markdown,
            "infobox_json": {}, "image_path": None, "tags": "mira, sanadora",
            "status": "documentado", "sources": [],
        }
        base.update(self.extra)
        base.update(cambios)
        return base


class ExportStaticTest(unittest.TestCase):
    """Envuelve las funciones sueltas para que unittest las descubra."""

    def test_export_genera_rutas_y_sitemap(self):
        with tempfile.TemporaryDirectory() as tmp:
            test_export_genera_rutas_y_sitemap(Path(tmp))

    def test_export_sin_secretos_ni_rutas_privadas(self):
        with tempfile.TemporaryDirectory() as tmp:
            test_export_sin_secretos_ni_rutas_privadas(Path(tmp))

    def test_export_historia_incluye_banner(self):
        with tempfile.TemporaryDirectory() as tmp:
            test_export_historia_incluye_banner(Path(tmp))

    def test_export_no_presenta_estado_como_confirmado(self):
        with tempfile.TemporaryDirectory() as tmp:
            test_export_no_presenta_estado_como_confirmado(Path(tmp))

    def test_export_ingles_revisado_y_csp(self):
        with tempfile.TemporaryDirectory() as tmp:
            test_export_ingles_revisado_y_csp(Path(tmp))

    def test_enlaces_internos_respetan_el_idioma(self):
        with tempfile.TemporaryDirectory() as tmp:
            test_enlaces_internos_respetan_el_idioma(Path(tmp))

    def test_enlaces_generados_sin_subida_ni_rutas_privadas(self):
        with tempfile.TemporaryDirectory() as tmp:
            test_enlaces_generados_sin_subida_ni_rutas_privadas(Path(tmp))

    def test_indices_usan_rutas_y_titulos_del_idioma(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Articulo("mira", "Mira ES", ES_BODY).como_fila()
            out, _ = exportar_temporal(tmp, [fila], titulo_en="Mira EN")
            es = (out / "index.html").read_text()
            es_wiki = (out / "wiki/index.html").read_text()
            en = (out / "en/index.html").read_text()
            for html in (es, es_wiki):
                self.assertIn('href="wiki/mira/"', html)
                self.assertIn(">Mira ES</a>", html)
                self.assertNotIn('href="en/wiki/mira/"', html)
                self.assertNotIn("Mira EN", html)
            self.assertIn('href="en/wiki/mira/"', en)
            self.assertIn(">Mira EN</a>", en)
            self.assertNotIn('href="wiki/mira/"', en)
            self.assertNotIn("Mira ES", en)

    def test_json_ld_no_puede_cerrar_el_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            titulo = 'Mira </script><script>alert(1)</script> & "x"'
            out, _ = exportar_temporal(
                tmp, [Articulo("mira", titulo, ES_BODY).como_fila()], titulo_en=titulo)
            html = (out / "wiki/mira/index.html").read_text()
            self.assertNotIn("</script><script>alert(1)</script>", html)
            self.assertIn(r"\u003c/script\u003e", html)
            self.assertIn(r"\u0026", html)

    def test_atributos_escapan_comillas_en_canonical_y_hreflang(self):
        with tempfile.TemporaryDirectory() as tmp:
            datos = dict(CONFIG)
            datos["wiki_url"] = 'https://example.test/wiki/" onload="alert(1)'
            cfg = Path(tmp) / "site-config.json"
            cfg.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
            db = crear_db(tmp, [Articulo("mira", "Mira", ES_BODY).como_fila()])
            contenido = crear_contenido(tmp)
            out = Path(tmp) / "site"
            with patch.dict(os.environ, {"WIKI_CONTENT_PATH": contenido}):
                export_site(db, str(out), str(cfg))
            html = (out / "wiki/mira/index.html").read_text()
            self.assertNotIn('" onload="alert(1)', html)
            self.assertIn(
                'href="https://example.test/wiki/&quot; onload=&quot;alert(1)/wiki/mira/"',
                html,
            )
            self.assertIn('hreflang="es" href="https://example.test/wiki/&quot;', html)

    def test_slug_articulo_malicioso_se_rechaza_sin_escribir_fuera(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            db = crear_db(raiz, [Articulo("../escaped", "Mira", ES_BODY).como_fila()])
            cfg = escribir_config(raiz)
            contenido = crear_contenido(raiz)
            out = raiz / "site"
            with patch.dict(os.environ, {"WIKI_CONTENT_PATH": contenido}):
                with self.assertRaises(ValueError):
                    export_site(db, str(out), cfg)
            self.assertFalse((raiz / "escaped").exists())
            self.assertFalse(out.exists())

    def test_slug_categoria_malicioso_se_rechaza_sin_escribir_fuera(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            categorias = [("../escaped-cat", "Maliciosa", "Desc", "users", 1)]
            db = crear_db(raiz, [Articulo("mira", "Mira", ES_BODY).como_fila()], categorias)
            cfg = escribir_config(raiz)
            contenido = crear_contenido(raiz)
            out = raiz / "site"
            with patch.dict(os.environ, {"WIKI_CONTENT_PATH": contenido}):
                with self.assertRaises(ValueError):
                    export_site(db, str(out), cfg)
            self.assertFalse((out / "escaped-cat").exists())
            self.assertFalse(out.exists())

    def test_local_server_sigue_edit_gated(self):
        test_local_server_sigue_edit_gated()

    def test_articulo_revisado_se_incrusta_y_se_prerenderiza(self):
        with tempfile.TemporaryDirectory() as tmp:
            articulo = Articulo("mira", "Mira", "\n" + ES_BODY + "\n")
            out, files = exportar_temporal(tmp, [articulo.como_fila()])
            es = (out / "wiki/mira/index.html").read_text()
            en = (out / "en/wiki/mira/index.html").read_text()
            self.assertIn('data-i18n-global="window.WIKI_EN_ARTICLE"', es)
            self.assertIn('src="js/en/mira.js"', es)
            self.assertNotIn("fetch(", es)
            self.assertNotIn("fetch(", en)
            datos = json.loads(
                (out / "js/en/mira.js").read_text().split("=", 1)[1].strip().rstrip(";"))
            self.assertEqual(datos["translation_status"], "reviewed")
            self.assertEqual(datos["title"], "Mira")
            self.assertIn(EN_BODY, datos["body"])
            self.assertNotIn(ES_BODY, datos["body"])
            self.assertIn(EN_BODY, en)
            self.assertNotIn(ES_BODY, en)
            self.assertIn('<html lang="en"', en)
            self.assertIn("js/en/mira.js", files)

    def test_traduccion_pendiente_no_se_presenta_como_revisada(self):
        with tempfile.TemporaryDirectory() as tmp:
            articulo = Articulo("mira", "Mira", "\n" + ES_BODY + "\n")
            out, _ = exportar_temporal(
                tmp, [articulo.como_fila(estado="pending")], estado_en="pending")
            es = (out / "wiki/mira/index.html").read_text()
            en = (out / "en/wiki/mira/index.html").read_text()
            self.assertIn('"translation_status": "pending"',
                          (out / "js/en/mira.js").read_text())
            self.assertIn("Traducción pendiente", es)
            self.assertIn("Translation pending", en)
            self.assertNotIn(EN_BODY, en)

    def test_markdown_sanitizado_y_enlaces_estaticos(self):
        markdown = (
            "\n<script>alert('x')</script>\n\n" + ES_BODY +
            "\n\n[Ver Mira](#/wiki/mira) · [mala](javascript:alert(1))\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = exportar_temporal(
                tmp, [Articulo("mira", "Mira", markdown).como_fila()])
            html = (out / "wiki/mira/index.html").read_text()
            self.assertNotIn("<script>alert", html)
            self.assertIn("&lt;script&gt;", html)
            self.assertIn('href="wiki/mira/"', html)
            self.assertNotIn("javascript:", html)

    def test_enlaces_wiki_y_categoria_segun_idioma(self):
        markdown = (
            "\nVisita [Mira](#/wiki/mira) y [[mira|Mira]]. "
            "Ver [categoría](#/category/personajes-principales).\n"
        )
        fila = Articulo("mira", "Mira", markdown).como_fila(infobox_json={
            "title": "Mira", "attributes": [
                {"label": "Ficha", "value": "[Mira](#/wiki/mira)"}]})
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = exportar_temporal(tmp, [fila], body_en=markdown)
            es = (out / "wiki/mira/index.html").read_text()
            en = (out / "en/wiki/mira/index.html").read_text()
            self.assertEqual(es.count('href="wiki/mira/"'), 3)
            self.assertEqual(en.count('href="en/wiki/mira/"'), 3)
            self.assertNotIn('href="en/wiki/mira/"', es)
            self.assertNotIn('href="wiki/mira/"', en)
            # No se genera en/category/<slug>/; los enlaces de categoría siguen
            # apuntando a la ruta ES que sí existe (ver task-5-report.md).
            for html in (es, en):
                self.assertIn('href="category/personajes-principales/"', html)
            self.assertNotIn('href="en/category/', en)
            datos = json.loads(
                (out / "js/en/mira.js").read_text().split("=", 1)[1].strip().rstrip(";"))
            self.assertEqual(datos["body_html"].count('href="en/wiki/mira/"'), 2)
            self.assertIn('href="category/personajes-principales/"',
                          datos["body_html"])

    def test_rutas_privadas_absolutas_se_redactan(self):
        markdown = (
            "\n" + ES_BODY + "\n\n"
            "Ruta: `/home/gerardo/Private/proyecto/x.md` y "
            "/media/gerardo/1C02208A02206ACA2/Braviestale/jh/foo.rpy.\n\n"
            "También /mnt/otro/proyecto/secreto.txt, /Users/gerardo/Library/x.txt "
            r"y C:\Users\gerardo\Braviestale\x.rpy, "
            "file:///C:/Users/gerardo/secreto.txt."
        )
        fila = Articulo("mira", "Mira", markdown).como_fila(
            infobox_json={"title": "Mira", "attributes": [
                {"label": "Ruta", "value": "/home/gerardo/secreto.txt"}]},
            sources=["/media/gerardo/proyecto/fuente.txt"],
        )
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = exportar_temporal(tmp, [fila])
            patron = re.compile(
                r"(?:/(?:home|media|mnt|Users)/[^\s/]+/"
                r"|[A-Za-z]:[\\/]{1,2}Users[\\/])",
                re.I,
            )
            for rel in ("wiki/mira/index.html", "en/wiki/mira/index.html",
                        "js/en/mira.js"):
                texto = (out / rel).read_text()
                self.assertIsNone(patron.search(texto), rel)
                self.assertNotIn("file:///C:/Users", texto)
            es = (out / "wiki/mira/index.html").read_text()
            self.assertIn("[ruta privada redactada]", es)
            self.assertIn(ES_BODY, es)

    def test_donaciones_placeholder_se_sustituye_por_aviso_neutro(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = exportar_temporal(
                tmp, [Articulo("mira", "Mira", ES_BODY).como_fila()])
            html = (out / "wiki/mira/index.html").read_text()
            self.assertNotIn("<HANDLE_PENDIENTE>", html)
            self.assertNotIn("paypal.me", html)
            self.assertIn("Enlace de donaciones pendiente de publicación", html)
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = exportar_temporal(
                tmp, [Articulo("mira", "Mira", ES_BODY).como_fila()],
                donations_url="https://www.paypal.me/braviestale")
            html = (out / "wiki/mira/index.html").read_text()
            self.assertIn('href="https://www.paypal.me/braviestale"', html)

    def test_seo_csp_y_recursos_publicos(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, files = exportar_temporal(
                tmp, [Articulo("mira", "Mira", ES_BODY).como_fila()])
            html = (out / "wiki/mira/index.html").read_text()
            base = CONFIG["wiki_url"]
            self.assertIn('<link rel="canonical" href="%swiki/mira/">' % base, html)
            self.assertIn('hreflang="en"', html)
            self.assertIn('property="og:title"', html)
            self.assertIn("application/ld+json", html)
            self.assertIn('"@type": "Article"', html)
            self.assertIn(CSP, html)
            self.assertIn(CSP, (out / "_headers").read_text())
            self.assertIn(CSP, (out / "404.html").read_text())
            self.assertTrue((out / ".nojekyll").is_file())
            sitemap = (out / "sitemap.xml").read_text()
            self.assertIn(base + "wiki/mira/", sitemap)
            self.assertIn(base + "en/wiki/mira/", sitemap)
            self.assertIn(base + "sitemap.xml", (out / "robots.txt").read_text())
            self.assertIn("css/wiki.css", files)
            self.assertIn("wiki/index.html", files)
            self.assertTrue((out / "wiki/index.html").is_file())
            self.assertIn('href="wiki/index.html"', html)
            self.assertNotIn("data/braviestale_wiki.db", files)
            self.assertTrue(all(not f.startswith(("data/", "content/", "../")) for f in files))
            self.assertTrue(all(".." not in Path(f).parts for f in files))

    def test_check_detecta_deriva_sin_escribir(self):
        with tempfile.TemporaryDirectory() as tmp:
            articulo = Articulo("mira", "Mira", ES_BODY)
            db = crear_db(tmp, [articulo.como_fila()])
            contenido = crear_contenido(tmp)
            cfg = escribir_config(tmp)
            out = Path(tmp) / "site"
            with patch.dict(os.environ, {"WIKI_CONTENT_PATH": contenido}):
                export_site(db, str(out), cfg)
                self.assertEqual(check_export(db, str(out), cfg), 0)
                antes = (out / "wiki/mira/index.html").read_text()
                (out / "wiki/mira/index.html").write_text(antes + "\n\nDRIFT")
                self.assertEqual(check_export(db, str(out), cfg), 1)
                self.assertEqual((out / "wiki/mira/index.html").read_text(), antes + "\n\nDRIFT")
                (out / "wiki/mira/index.html").write_text(antes)
                self.assertEqual(check_export(db, str(out), cfg), 0)

    def test_check_falla_si_out_explicito_no_existe(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = crear_db(tmp, [Articulo("mira", "Mira", ES_BODY).como_fila()])
            cfg = escribir_config(tmp)
            contenido = crear_contenido(tmp)
            ausente = Path(tmp) / "site-inexistente"
            with patch.dict(os.environ, {"WIKI_CONTENT_PATH": contenido}):
                codigo = main(["--db", db, "--config", cfg,
                               "--out", str(ausente), "--check"])
            self.assertEqual(codigo, 1)
            self.assertFalse(ausente.exists())

    def test_ficha_real_mira_publica_fuentes_anidadas(self):
        with tempfile.TemporaryDirectory() as tmp:
            export_site("data/braviestale_wiki.db", str(tmp), "site-config.json")
            html = (Path(tmp) / "wiki/mira/index.html").read_text()
            self.assertIn('class="wiki-accordion wiki-technical-details"', html)
            self.assertIn("game/12_encargos_equipo.rpy", html)

    def test_acordeon_unico_al_final_sin_datos_privados(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Articulo("mira", "Mira", ES_BODY).como_fila(
                sources=[["game/12_encargos_equipo.rpy", "", None,
                          ["/home/gerardo/Privado/fuente.txt"]]],
                internal_id="ID-INTERNO-SECRETO",
                review_note="NOTA-REVISION-SECRETA",
            )
            out, _ = exportar_temporal(tmp, [fila])
            html = (out / "wiki/mira/index.html").read_text()
            self.assertEqual(html.count('class="wiki-accordion wiki-technical-details"'), 1)
            articulo = html.split("<article", 1)[1].split("</article>", 1)[0]
            self.assertLess(articulo.index('data-article-body'),
                            articulo.index("wiki-technical-details"))
            self.assertTrue(articulo.rstrip().endswith("</details>"))
            acordeon = html.split(
                '<details class="wiki-accordion wiki-technical-details">', 1)[1].split(
                "</details>", 1)[0]
            for marcador in ("internal_id", "review_note", "ID-INTERNO-SECRETO",
                             "NOTA-REVISION-SECRETA", "<HANDLE_PENDIENTE>",
                             "/home/gerardo/"):
                self.assertNotIn(marcador, acordeon)
            self.assertIn("[ruta privada redactada]", acordeon)
            self.assertEqual(acordeon.count("<li>"), 2)

    def test_acordeon_tecnico_usa_el_idioma_de_la_pagina(self):
        with tempfile.TemporaryDirectory() as tmp:
            fila = Articulo("mira", "Mira", ES_BODY).como_fila(
                sources=[["game/12_encargos_equipo.rpy", "", None, []]])
            out, _ = exportar_temporal(tmp, [fila])
            es = (out / "wiki/mira/index.html").read_text()
            en = (out / "en/wiki/mira/index.html").read_text()
            self.assertIn("<summary>Procedencia y fuentes públicas</summary>", es)
            self.assertIn("<summary>Public sources and provenance</summary>", en)
            self.assertNotIn("<summary>Procedencia y fuentes públicas</summary>", en)

    def test_ficha_sin_fuentes_no_crea_acordeon(self):
        with tempfile.TemporaryDirectory() as tmp:
            out, _ = exportar_temporal(
                tmp, [Articulo("mira", "Mira", ES_BODY).como_fila(sources=[])])
            html = (out / "wiki/mira/index.html").read_text()
            self.assertNotIn("wiki-technical-details", html)


if __name__ == "__main__":
    unittest.main()
