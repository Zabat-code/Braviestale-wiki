"""DAT-03: scripts/check_wiki.py se ejecuta sobre una base generada."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import sqlite3
import tempfile
import unittest
from pathlib import Path

from _helpers import ROOT, construir_base, copiar_contenido


def cargar_check_wiki(db, contenido):
    spec = importlib.util.spec_from_file_location("check_wiki_bajo_prueba", ROOT / "scripts" / "check_wiki.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    modulo.DB = Path(db)
    modulo.CONTENT = Path(contenido)
    return modulo


class CheckWikiTest(unittest.TestCase):
    def test_check_wiki_pasa_con_base_generada(self):
        with tempfile.TemporaryDirectory() as temporal:
            base = Path(temporal)
            db = base / "wiki.db"
            contenido = copiar_contenido(base / "content")
            self.assertEqual(construir_base(db, contenido).returncode, 0)
            modulo = cargar_check_wiki(db, contenido)
            salida = io.StringIO()
            with contextlib.redirect_stdout(salida):
                codigo = modulo.main()
            texto = salida.getvalue()
            self.assertEqual(codigo, 0, texto)
            self.assertIn("RESULTADO: OK", texto)
            self.assertIn("artículos == filas FTS", texto)
            self.assertIn("foreign_key_check", texto)

    def test_check_wiki_falla_con_fts_desincronizado(self):
        with tempfile.TemporaryDirectory() as temporal:
            base = Path(temporal)
            db = base / "wiki.db"
            contenido = copiar_contenido(base / "content")
            self.assertEqual(construir_base(db, contenido).returncode, 0)
            con = sqlite3.connect(db)
            con.execute("DELETE FROM articles_fts WHERE slug='mira'")
            con.commit()
            con.close()
            modulo = cargar_check_wiki(db, contenido)
            with contextlib.redirect_stdout(io.StringIO()):
                codigo = modulo.main()
            self.assertEqual(codigo, 1)


if __name__ == "__main__":
    unittest.main()
