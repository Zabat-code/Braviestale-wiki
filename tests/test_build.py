"""DAT-02: la base se reconstruye desde content/*.md de forma idempotente."""

from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from _helpers import ROOT, construir_base, copiar_contenido, ejecutar, volcado_hash


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.db = self.base / "wiki.db"
        self.contenido = copiar_contenido(self.base / "content")

    def tearDown(self):
        self.tmp.cleanup()

    def check(self):
        return ejecutar("build.py", "--check", "--db", self.db,
                        env={"WIKI_CONTENT_PATH": str(self.contenido)})

    def test_build_genera_base_y_check(self):
        resultado = construir_base(self.db, self.contenido)
        self.assertEqual(resultado.returncode, 0, resultado.stderr or resultado.stdout)
        con = sqlite3.connect(self.db)
        try:
            total = con.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
            fts = con.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
            cats = con.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
            redir = con.execute("SELECT COUNT(*) FROM redirects").fetchone()[0]
            enlaces = con.execute("SELECT COUNT(*) FROM links").fetchone()[0]
            self.assertEqual((total, fts, cats, redir, enlaces), (433, 433, 7, 244, 76))
            self.assertEqual(list(con.execute("PRAGMA foreign_key_check")), [])
            self.assertEqual(
                con.execute("SELECT version FROM schema_migrations ORDER BY version").fetchall(),
                [("0001_auditoria",), ("0002_metadata",), ("0003_character_fields",)],
            )
        finally:
            con.close()
        resultado = self.check()
        self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)
        self.assertIn("--check: OK", resultado.stdout)

    def test_build_es_idempotente(self):
        construir_base(self.db, self.contenido)
        primero = volcado_hash(self.db)
        segundo_build = construir_base(self.db, self.contenido)
        self.assertEqual(segundo_build.returncode, 0, segundo_build.stderr)
        self.assertEqual(volcado_hash(self.db), primero)

    def test_check_detecta_desviacion(self):
        construir_base(self.db, self.contenido)
        con = sqlite3.connect(self.db)
        con.execute("UPDATE articles SET title='Título falso' WHERE slug='mira'")
        con.commit()
        con.close()
        resultado = self.check()
        self.assertEqual(resultado.returncode, 1)
        self.assertIn("mira.title", resultado.stdout)
        self.assertEqual(construir_base(self.db, self.contenido).returncode, 0)
        self.assertEqual(self.check().returncode, 0)

    def test_edicion_manual_sobrevive_al_rebuild(self):
        construir_base(self.db, self.contenido)
        archivo = self.contenido / "personajes-principales" / "mira.md"
        texto = archivo.read_text(encoding="utf-8")
        texto = texto.replace('title: "Mira"', 'title: "Mira (edición manual)"', 1)
        archivo.write_text(texto, encoding="utf-8")
        self.assertEqual(construir_base(self.db, self.contenido).returncode, 0)
        con = sqlite3.connect(self.db)
        try:
            titulo = con.execute("SELECT title FROM articles WHERE slug='mira'").fetchone()[0]
        finally:
            con.close()
        self.assertEqual(titulo, "Mira (edición manual)")
        self.assertEqual(self.check().returncode, 0)

    def test_build_falla_con_frontmatter_roto(self):
        archivo = self.contenido / "personajes-principales" / "mira.md"
        archivo.write_text("sin frontmatter\n", encoding="utf-8")
        resultado = construir_base(self.db, self.contenido)
        self.assertEqual(resultado.returncode, 2)
        self.assertIn("frontmatter", resultado.stderr)
        self.assertIn("mira.md", resultado.stderr)


class CharacterFieldsBuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.db = self.base / "wiki.db"
        self.contenido = copiar_contenido(self.base / "content")

    def tearDown(self):
        self.tmp.cleanup()

    def test_perfiles_son_consultables_y_no_tienen_valores_vacios(self):
        self.assertEqual(construir_base(self.db, self.contenido).returncode, 0)
        con = sqlite3.connect(self.db)
        try:
            perfiles = con.execute("SELECT COUNT(*) FROM character_profiles").fetchone()[0]
            campos = con.execute("SELECT COUNT(*) FROM character_fields").fetchone()[0]
            vacios = con.execute(
                "SELECT COUNT(*) FROM character_fields WHERE TRIM(value)=''").fetchone()[0]
            self.assertEqual((perfiles, vacios), (256, 0))
            self.assertGreater(campos, 1500)

            familia_mira = con.execute(
                "SELECT value,source_label FROM character_fields "
                "WHERE slug='mira' AND field_key='family'").fetchone()
            familia_ysolda = con.execute(
                "SELECT value,source_label FROM character_fields "
                "WHERE slug='ysolda' AND field_key='family'").fetchone()
            self.assertIn("Aldric", familia_mira[0])
            self.assertEqual(familia_mira[1], "Padres")
            self.assertIn("Sin padres", familia_ysolda[0])
            self.assertEqual(familia_ysolda[1], "Familiares")
            self.assertEqual(
                con.execute("SELECT COUNT(DISTINCT field_key) FROM character_fields").fetchone()[0],
                19,
            )
        finally:
            con.close()

    def test_spoiler_es_declarado_no_inferido_por_palabras(self):
        self.assertEqual(construir_base(self.db, self.contenido).returncode, 0)
        con = sqlite3.connect(self.db)
        try:
            # «al final» ya no convierte la biografía de Ysolda en spoiler.
            fts = con.execute(
                "SELECT content_markdown FROM articles_fts WHERE slug='ysolda'").fetchone()[0]
            self.assertIn("Lumensia", fts)
            self.assertIn("al final", fts)
            # Las secciones marcadas con <!-- spoiler --> siguen fuera del FTS.
            fts_secta = con.execute(
                "SELECT content_markdown FROM articles_fts WHERE slug='la-secta-de-destigio'"
            ).fetchone()[0]
            self.assertNotIn("La muerte del lider", fts_secta)
        finally:
            con.close()


if __name__ == "__main__":
    unittest.main()
