"""Task 4a: infraestructura bilingüe ES/EN (andamio, sin traducir cuerpos)."""

from __future__ import annotations

import contextlib
import io
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _helpers import ROOT, construir_base, copiar_contenido, ejecutar  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
from build import CATEGORY_DEFAULTS, recoger_contenido  # noqa: E402
from i18n import (  # noqa: E402
    list_english_slugs, load_english_article, status_report, translate_field,
)


def test_cobertura_ingles_1_a_1():
    slugs = recoger_contenido(ROOT / "content")["articulos"]
    missing = [s for s in slugs if load_english_article(s) is None]
    assert missing == []


def test_fallback_sin_traduccion_no_altera_canon():
    assert translate_field({"es": "PENDIENTE", "en": None}, "en") == "PENDIENTE"


def test_recoger_contenido_ignora_content_i18n():
    estado = recoger_contenido(ROOT / "content")
    assert len(estado["articulos"]) == 453
    assert len(estado["categorias"]) == len(CATEGORY_DEFAULTS) == 9
    with tempfile.TemporaryDirectory() as tmp:
        contenido = copiar_contenido(Path(tmp) / "content")
        (contenido / "i18n" / "en").mkdir(parents=True, exist_ok=True)
        (contenido / "i18n" / "en" / "falso.md").write_text("sin frontmatter\n", encoding="utf-8")
        assert len(recoger_contenido(contenido)["articulos"]) == 453


def test_translate_field_no_altera_etiquetas_canon():
    assert translate_field({"es": "PENDIENTE", "en": "PENDING"}, "en") == "PENDIENTE"
    assert translate_field({"es": "NO CANON", "en": "NON-CANON"}, "en") == "NO CANON"
    assert translate_field({"es": "Mira", "en": "Mira"}, "en") == "Mira"
    assert translate_field({"es": "Mira", "en": None}, "es") == "Mira"


def test_andamio_generado_es_pending_y_no_sobrescribe():
    with tempfile.TemporaryDirectory() as tmp:
        contenido = copiar_contenido(Path(tmp) / "content")
        shutil_rmtree = contenido / "i18n"
        if shutil_rmtree.exists():
            import shutil

            shutil.rmtree(shutil_rmtree)
        generar = ejecutar("i18n.py", "--generate", "--content", str(contenido))
        assert generar.returncode == 0, generar.stderr or generar.stdout
        archivos = sorted((contenido / "i18n" / "en").glob("*.md"))
        assert len(archivos) == 453
        assert all("translation_status: pending" in f.read_text(encoding="utf-8")
                   for f in archivos)

        destino = contenido / "i18n" / "en" / "mira.md"
        texto = destino.read_text(encoding="utf-8")
        texto_modificado = texto.replace("pending", "reviewed", 1)
        destino.write_text(texto_modificado, encoding="utf-8")
        repetir = ejecutar("i18n.py", "--generate", "--content", str(contenido))
        assert repetir.returncode == 0, repetir.stderr or repetir.stdout
        assert destino.read_text(encoding="utf-8") == texto_modificado
        assert "omitidos 453" in repetir.stdout


def test_status_report_cuenta_pending_y_reviewed():
    with tempfile.TemporaryDirectory() as tmp:
        contenido = copiar_contenido(Path(tmp) / "content")
        antes = status_report(contenido)
        assert antes["total"] == 453
        assert antes["pending"] + antes["reviewed"] == 453

        destino = contenido / "i18n" / "en" / "mira.md"
        texto = destino.read_text(encoding="utf-8")
        ya_revisado = "translation_status: reviewed" in texto
        destino.write_text(re.sub(r"translation_status: [^\n]+",
                                  "translation_status: reviewed", texto),
                           encoding="utf-8")
        esperado = status_report(contenido)
        incremento = 0 if ya_revisado else 1
        assert esperado["reviewed"] == antes["reviewed"] + incremento
        assert esperado["pending"] == antes["pending"] - incremento
        assert esperado["total"] == antes["total"]

        informe = ejecutar("i18n.py", "--status", "--content", str(contenido))
        assert informe.returncode == 0, informe.stderr or informe.stdout
        assert f"pending: {esperado['pending']}" in informe.stdout
        assert f"reviewed: {esperado['reviewed']}" in informe.stdout

        # Un valor mal escrito se advierte, no se silencia.
        destino.write_text(destino.read_text(encoding="utf-8").replace(
            "translation_status: reviewed", "translation_status: Reviewed"), encoding="utf-8")
        avisos = io.StringIO()
        with contextlib.redirect_stderr(avisos):
            despues = status_report(contenido)
        assert "translation_status desconocido" in avisos.getvalue()
        assert despues["reviewed"] == esperado["reviewed"] - 1
        assert despues["pending"] == esperado["pending"] + 1


def test_api_listado_y_carga_de_articulo_ingles():
    slugs = list_english_slugs()
    assert len(slugs) == 453
    informe = status_report(ROOT / "content")
    # Válido tanto antes de 4b (todo pending) como después (todo reviewed).
    assert informe["total"] == 453
    assert informe["pending"] + informe["reviewed"] == 453
    assert all(valor == 0 for clave, valor in informe.items()
               if clave not in ("pending", "reviewed", "total"))
    for slug in slugs:
        articulo = load_english_article(slug)
        assert articulo is not None, slug
        assert articulo["slug"] == slug
        assert articulo["translation_status"] in {"pending", "reviewed"}
        assert articulo["title"] and articulo["body"]
    assert load_english_article("slug-que-no-existe") is None


def test_build_expone_campos_i18n_en_la_base():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        db = base / "wiki.db"
        contenido = copiar_contenido(base / "content")
        assert construir_base(db, contenido).returncode == 0
        con = sqlite3.connect(db)
        try:
            columnas = {r[1] for r in con.execute("PRAGMA table_info(articles)")}
            assert {"title_en", "summary_en", "translation_status"} <= columnas
            fila = con.execute(
                "SELECT title,title_en,summary_en,translation_status FROM articles WHERE slug='mira'"
            ).fetchone()
            titulo, titulo_en, resumen_en, estado = fila
            assert titulo_en and resumen_en  # fallback ES o texto ya traducido
            assert estado in {"pending", "reviewed"}
            assert titulo  # el artículo ES sigue siendo la fuente de verdad
        finally:
            con.close()
        assert ejecutar("build.py", "--check", "--db", str(db),
                        env={"WIKI_CONTENT_PATH": str(contenido)}).returncode == 0


def test_cliente_i18n_sin_red_y_toggle_en_el_html():
    js = (ROOT / "public" / "js" / "i18n.js").read_text(encoding="utf-8")
    html = (ROOT / "public" / "index.html").read_text(encoding="utf-8")
    assert "fetch(" not in js
    for clave in ("Guía", "Historia", "CONFIRMADO", "PENDIENTE", "NO CANON",
                  "Mostrar spoilers", "Traducción pendiente"):
        assert clave in js, clave
    assert "applyArticleTranslations" in js
    assert 'id="language-toggle"' in html
    assert 'hreflang="en"' in html
    assert html.index("js/i18n.js") < html.index("js/app.js")


def test_cliente_i18n_comportamiento_node():
    """El arnés Node ejerce tr(), la precedencia de ?lang y el no-op sin EN."""
    script = ROOT / "tests" / "node_i18n_test.js"
    resultado = subprocess.run(["node", str(script)], cwd=ROOT,
                               capture_output=True, text=True, timeout=60)
    assert resultado.returncode == 0, resultado.stderr or resultado.stdout
    assert "OK" in resultado.stdout


class I18nTest(unittest.TestCase):
    """Envoltorio para que `unittest` descubra las comprobaciones anteriores."""

    def test_cobertura_ingles_1_a_1(self):
        test_cobertura_ingles_1_a_1()

    def test_fallback_sin_traduccion_no_altera_canon(self):
        test_fallback_sin_traduccion_no_altera_canon()

    def test_recoger_contenido_ignora_content_i18n(self):
        test_recoger_contenido_ignora_content_i18n()

    def test_translate_field_no_altera_etiquetas_canon(self):
        test_translate_field_no_altera_etiquetas_canon()

    def test_andamio_generado_es_pending_y_no_sobrescribe(self):
        test_andamio_generado_es_pending_y_no_sobrescribe()

    def test_status_report_cuenta_pending_y_reviewed(self):
        test_status_report_cuenta_pending_y_reviewed()

    def test_api_listado_y_carga_de_articulo_ingles(self):
        test_api_listado_y_carga_de_articulo_ingles()

    def test_build_expone_campos_i18n_en_la_base(self):
        test_build_expone_campos_i18n_en_la_base()

    def test_cliente_i18n_sin_red_y_toggle_en_el_html(self):
        test_cliente_i18n_sin_red_y_toggle_en_el_html()

    def test_cliente_i18n_comportamiento_node(self):
        test_cliente_i18n_comportamiento_node()


if __name__ == "__main__":
    unittest.main()
