"""Comprobaciones de los textos de presentación bilingües y de la auditoría."""

import re
import unittest
from pathlib import Path

WIKI = Path(__file__).resolve().parents[1]
DEMO = WIKI.parents[1] / "Braviestale-demo-clone"
DOCUMENTOS = ("README.md", "README.en.md", "ABOUT.md", "ABOUT.en.md")
CORREO = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SECRETOS = ("client_secret", "HANDLE_PENDIENTE", "/home/gerardo/")


class PresentacionTest(unittest.TestCase):
    def test_documentos_de_presentacion_en_ambos_repos(self):
        for repo in (WIKI, DEMO):
            for nombre in DOCUMENTOS:
                with self.subTest(repo=repo.name, documento=nombre):
                    self.assertTrue((repo / nombre).is_file())

    def test_documentos_sin_secretos_ni_fugas(self):
        for repo in (WIKI, DEMO):
            for nombre in DOCUMENTOS:
                with self.subTest(repo=repo.name, documento=nombre):
                    texto = (repo / nombre).read_text(encoding="utf-8")
                    for secreto in SECRETOS:
                        self.assertNotIn(secreto, texto)
                    self.assertIsNone(CORREO.search(texto))

    def test_pares_bilingues_son_sustanciales(self):
        # La wiki separa ES/EN en dos ficheros; la demo además mantiene un
        # README.md bilingüe en un solo fichero. No se exige paralelismo de
        # encabezados, solo que ninguno de los ocho documentos sea un esqueleto.
        for repo in (WIKI, DEMO):
            for base, minimo_secciones in (("README", 6), ("ABOUT", 4)):
                for sufijo in (".md", ".en.md"):
                    with self.subTest(repo=repo.name, documento=base + sufijo):
                        texto = (repo / (base + sufijo)).read_text(encoding="utf-8")
                        cabeceras = [l for l in texto.splitlines()
                                     if re.match(r"^#{1,6}\s+\S", l)]
                        self.assertGreaterEqual(len(cabeceras), minimo_secciones)
                        self.assertGreaterEqual(len(texto.split()), 350)

    def test_auditoria_con_secciones(self):
        informe = (WIKI / "docs" / "auditoria-repo-2026-11-30.md").read_text(
            encoding="utf-8"
        )
        for seccion in ("Seguridad", "Contenido", "Deuda"):
            with self.subTest(seccion=seccion):
                self.assertIn("## " + seccion, informe)


if __name__ == "__main__":
    unittest.main()
