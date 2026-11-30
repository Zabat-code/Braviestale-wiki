"""SEG-01..SEG-08: servidor en puerto efímero con base y contenido temporales."""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from _helpers import ROOT, base_temporal

TOKEN = "token-de-prueba"


def puerto_libre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def pedir(puerto, ruta, metodo="GET", payload=None, cabeceras=None, cuerpo=None, timeout=6):
    datos = cuerpo
    headers = dict(cabeceras or {})
    if payload is not None:
        datos = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(
        f"http://127.0.0.1:{puerto}{ruta}", data=datos, method=metodo, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers), exc.read()


class ServidorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        base = Path(cls.tmp.name)
        cls.db = base / "wiki.db"
        cls.contenido = base / "content"
        base_temporal(cls.db, cls.contenido)
        # El editor escribe contenido: nunca debe tocar el content/ real.
        (cls.contenido / "lore-mundo").mkdir(parents=True, exist_ok=True)
        cls.servidores = {}
        for modo, edit in (("lectura", False), ("edicion", True)):
            cls.servidores[modo] = cls.arrancar(edit)

    @classmethod
    def arrancar(cls, edit):
        puerto = puerto_libre()
        entorno = {
            **os.environ,
            "WIKI_PORT": str(puerto),
            "WIKI_HOST": "127.0.0.1",
            "WIKI_DB_PATH": str(cls.db),
            "WIKI_CONTENT_PATH": str(cls.contenido),
            "WIKI_BIBLIA_PATH": str(cls.db.parent / "biblia-inexistente.sqlite"),
            "WIKI_EDIT": "1" if edit else "0",
            "WIKI_WRITE_TOKEN": TOKEN,
        }
        proc = subprocess.Popen(
            [sys.executable, str(ROOT / "server.py")], cwd=ROOT, env=entorno,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        for _ in range(60):
            if proc.poll() is not None:
                raise RuntimeError(f"server.py terminó: {proc.communicate()[1].decode(errors='replace')}")
            try:
                estado, _, _ = pedir(puerto, "/api/stats", timeout=1)
                if estado == 200:
                    return proc, puerto
            except (OSError, urllib.error.URLError):
                pass
            time.sleep(0.05)
        proc.terminate()
        raise RuntimeError("El servidor no respondió en 3 s")

    @classmethod
    def tearDownClass(cls):
        for proc, _ in cls.servidores.values():
            proc.terminate()
            try:
                proc.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.communicate()
        cls.tmp.cleanup()

    def puerto(self, modo="lectura"):
        return self.servidores[modo][1]

    def post(self, modulo, payload=None, **kwargs):
        cabeceras = {"X-Wiki-Token": TOKEN, **kwargs.pop("cabeceras", {})}
        return pedir(self.puerto(modulo), "/api/articles", "POST", payload, cabeceras, **kwargs)

    def fila(self, slug):
        import sqlite3
        con = sqlite3.connect(self.db)
        try:
            return con.execute("SELECT * FROM articles WHERE slug=?", (slug,)).fetchone()
        finally:
            con.close()

    # ---------- SEG-01: CSRF, token y modo edición ----------
    def test_seg01_lectura_no_escribe_ni_con_token(self):
        estado, cabeceras, cuerpo = self.post("lectura", {"slug": "zz-csrf-ro", "title": "x"})
        self.assertEqual(estado, 403)
        self.assertEqual(json.loads(cuerpo)["code"], 403)
        self.assertIsNone(self.fila("zz-csrf-ro"))
        self.assertNotIn("Access-Control-Allow-Origin", {k.lower(): v for k, v in cabeceras.items()})

    def test_seg01_content_type_y_origen(self):
        estado, _, cuerpo = self.post("edicion", payload=None,
                                      cuerpo=b'{"slug":"zz-texto","title":"x"}',
                                      cabeceras={"Content-Type": "text/plain"})
        self.assertEqual(estado, 415, cuerpo)
        self.assertIsNone(self.fila("zz-texto"))
        estado, _, _ = pedir(self.puerto("edicion"), "/api/articles", "POST",
                             {"slug": "zz-origen", "title": "x"},
                             {"X-Wiki-Token": TOKEN, "Origin": "https://ejemplo.invalid"})
        self.assertEqual(estado, 403)
        self.assertIsNone(self.fila("zz-origen"))

    def test_seg01_sin_token_y_con_token(self):
        estado, _, cuerpo = pedir(self.puerto("edicion"), "/api/articles", "POST",
                                  {"slug": "zz-token", "title": "Prueba token"})
        self.assertEqual(estado, 403, cuerpo)
        self.assertIsNone(self.fila("zz-token"))
        estado, _, cuerpo = self.post("edicion", {
            "slug": "zz-token", "title": "Prueba token", "category_slug": "lore-mundo",
            "summary": " Artículo de prueba.", "content_markdown": "Contenido de prueba.",
        }, cabeceras={"Origin": f"http://127.0.0.1:{self.puerto('edicion')}"})
        self.assertEqual(estado, 200, cuerpo)
        self.assertIsNotNone(self.fila("zz-token"))
        archivo = self.contenido / "lore-mundo" / "zz-token.md"
        self.assertTrue(archivo.is_file())
        self.assertIn('title: "Prueba token"', archivo.read_text(encoding="utf-8"))

    # ---------- SEG-02: XSS ----------
    def test_seg02_respuestas_json_y_sanitizador_frontend(self):
        payload = {
            "slug": "zz-xss",
            "title": "<img src=x onerror=window.__pwn_title=1>XSS",
            "subtitle": "<img src=x onerror=window.__pwn_sub=1>",
            "category_slug": "lore-mundo",
            "summary": "<img src=x onerror=window.__pwn_sum=1>resumen",
            "tags": "<img src=x onerror=window.__pwn_tag=1>",
            "content_markdown": "texto <img src=x onerror=window.__pwn_body=1>",
        }
        estado, _, _ = self.post("edicion", payload)
        self.assertEqual(estado, 200)
        estado, cabeceras, cuerpo = pedir(self.puerto("lectura"), "/api/articles/zz-xss")
        self.assertEqual(estado, 200)
        self.assertTrue(cabeceras["Content-Type"].startswith("application/json"))
        self.assertNotIn("__pwn_title=1><", cuerpo.decode("utf-8", "replace"))
        datos = json.loads(cuerpo)
        self.assertIsInstance(datos["title"], str)
        app = (ROOT / "public" / "js" / "app.js").read_text(encoding="utf-8")
        self.assertIn("DOMPurify.sanitize", app)
        self.assertIn("escapeHtml", app)
        self.assertNotIn('onclick="', app)
        self.assertTrue((ROOT / "public" / "vendor" / "purify.min.js").is_file())

    # ---------- FICH-01: plantilla gobernada por la base ----------
    def test_fich01_la_api_entrega_el_perfil_canónico(self):
        for slug in ("mira", "ysolda"):
            estado, _, cuerpo = pedir(self.puerto("lectura"), f"/api/articles/{slug}")
            self.assertEqual(estado, 200, cuerpo)
            datos = json.loads(cuerpo)
            perfil = datos["character_profile"]
            self.assertIsNotNone(perfil)
            self.assertEqual(perfil["schema"], "character-fields/v1")
            campos = {f["key"] for g in perfil["groups"] for f in g["fields"]}
            self.assertIn("family", campos)
            self.assertIn("role", campos)
            self.assertIn("record_status", campos)
            self.assertTrue(all(f["value"].strip() for g in perfil["groups"] for f in g["fields"]))

    def test_fich01_la_edicion_regenera_la_plantilla(self):
        base = {
            "slug": "zz-ficha", "title": "Ficha de prueba",
            "subtitle": "Sanadora de prueba", "category_slug": "personajes-secundarios",
            "content_markdown": "Texto de prueba.",
        }
        origen = {"Origin": f"http://127.0.0.1:{self.puerto('edicion')}"}
        estado, _, cuerpo = self.post("edicion", {
            **base, "infobox": {"attributes": [
                {"label": "Padres", "value": "Aldric y Miranda"},
            ]},
        }, cabeceras=origen)
        self.assertEqual(estado, 200, cuerpo)
        estado, _, cuerpo = pedir(self.puerto("lectura"), "/api/articles/zz-ficha")
        self.assertEqual(estado, 200, cuerpo)
        perfil = json.loads(cuerpo)["character_profile"]
        familia = next(f for g in perfil["groups"] for f in g["fields"] if f["key"] == "family")
        self.assertEqual(familia["value"], "Aldric y Miranda")
        self.assertEqual(familia["source_label"], "Padres")

        # La edición posterior cambia la etiqueta, no el campo canónico.
        estado, _, cuerpo = self.post("edicion", {
            **base, "infobox": {"attributes": [
                {"label": "Familiares", "value": "Sin familia registrada"},
            ]},
        }, cabeceras=origen)
        self.assertEqual(estado, 200, cuerpo)
        estado, _, cuerpo = pedir(self.puerto("lectura"), "/api/articles/zz-ficha")
        perfil = json.loads(cuerpo)["character_profile"]
        familia = next(f for g in perfil["groups"] for f in g["fields"] if f["key"] == "family")
        self.assertEqual(familia["value"], "Sin familia registrada")
        self.assertEqual(familia["source_label"], "Familiares")

    # ---------- SEG-03: servidor multiproceso y límites ----------
    def test_seg03_una_conexion_colgada_no_bloquea(self):
        with socket.create_connection(("127.0.0.1", self.puerto("lectura")), timeout=3) as lenta:
            lenta.sendall(b"GET /api/stats HTTP/1.1\r\nHost: 127.0.0.1\r\n")
            inicio = time.monotonic()
            estado, _, _ = pedir(self.puerto("lectura"), "/api/stats", timeout=3)
            elapsed = time.monotonic() - inicio
            self.assertEqual(estado, 200)
            self.assertLess(elapsed, 2.0, f"El servidor bloqueó {elapsed:.2f} s")

    def test_seg03_cuerpo_demasiado_grande(self):
        with socket.create_connection(("127.0.0.1", self.puerto("edicion")), timeout=3) as s:
            s.sendall(
                b"POST /api/articles HTTP/1.1\r\nHost: 127.0.0.1\r\n"
                b"Content-Type: application/json\r\nX-Wiki-Token: " + TOKEN.encode() +
                b"\r\nContent-Length: 2000000\r\n\r\n")
            respuesta = s.recv(4096).decode("utf-8", "replace")
            self.assertIn("413", respuesta.splitlines()[0])

    # ---------- SEG-04: validación y revisiones ----------
    def test_seg04_valida_slug_categoria_e_imagen(self):
        for slug in ("a/b c", "../malo", "Mayusculas"):
            estado, _, cuerpo = self.post("edicion", {"slug": slug, "title": "x"})
            self.assertEqual(estado, 400, cuerpo)
        estado, _, _ = self.post("edicion", {"slug": "zz-cat", "title": "x",
                                             "category_slug": "inexistente"})
        self.assertEqual(estado, 400)
        estado, _, _ = self.post("edicion", {"slug": "zz-img", "title": "x",
                                             "image_path": "/assets/no-existe.png"})
        self.assertEqual(estado, 400)
        self.assertIsNone(self.fila("a/b c"))
        self.assertIsNone(self.fila("zz-cat"))
        self.assertIsNone(self.fila("zz-img"))

    def test_seg04_revision_guarda_version_anterior(self):
        base = {"slug": "zz-rev", "title": "Versión uno", "category_slug": "lore-mundo",
                "content_markdown": "Texto uno"}
        self.assertEqual(self.post("edicion", base)[0], 200)
        self.assertEqual(self.post("edicion", {**base, "title": "Versión dos"})[0], 200)
        import sqlite3
        con = sqlite3.connect(self.db)
        try:
            revision = con.execute(
                "SELECT title, content_markdown FROM revisions WHERE slug='zz-rev' ORDER BY id LIMIT 1"
            ).fetchone()
        finally:
            con.close()
        self.assertEqual(revision, ("Versión uno", "Texto uno"))

    # ---------- SEG-05: errores JSON y cotas ----------
    def test_seg05_errores_son_json_y_limit_acotado(self):
        estado, cabeceras, cuerpo = pedir(self.puerto("lectura"), "/api/articles?limit=abc")
        self.assertEqual(estado, 400)
        self.assertTrue(cabeceras["Content-Type"].startswith("application/json"))
        datos = json.loads(cuerpo)
        self.assertEqual(datos["code"], 400)
        self.assertIn("error", datos)
        estado, _, cuerpo = pedir(self.puerto("lectura"), "/api/articles?limit=-1")
        self.assertEqual(estado, 200)
        self.assertLessEqual(len(json.loads(cuerpo)), 1)
        estado, _, cuerpo = self.post("edicion", cuerpo=b"{json roto",
                                      cabeceras={"Content-Type": "application/json"})
        self.assertEqual(estado, 400)
        self.assertIn("JSON inválido", json.loads(cuerpo)["error"])
        estado, _, cuerpo = pedir(self.puerto("lectura"), "/api/no-existe")
        self.assertEqual(estado, 404)
        self.assertEqual(json.loads(cuerpo)["code"], 404)
        self.assertNotIn("Traceback", cuerpo.decode("utf-8", "replace"))
        self.assertNotIn("Internal Error", cuerpo.decode("utf-8", "replace"))

    # ---------- SEG-06: 404 reales y fallback ----------
    def test_seg06_estaticos_y_fallback(self):
        estado, _, _ = pedir(self.puerto("lectura"), "/js/no-existe.js")
        self.assertEqual(estado, 404)
        estado, _, _ = pedir(self.puerto("lectura"), "/assets/")
        self.assertEqual(estado, 404)
        estado, _, _ = pedir(self.puerto("lectura"), "/wiki/mira")
        self.assertEqual(estado, 200)
        estado, cabeceras, _ = pedir(self.puerto("lectura"), "/")
        self.assertEqual(estado, 200)
        self.assertIn("text/html", cabeceras["Content-Type"])

    # ---------- SEG-07: cabeceras ----------
    def test_seg07_cabeceras_de_seguridad(self):
        _, cabeceras, _ = pedir(self.puerto("lectura"), "/")
        normales = {k.lower(): v for k, v in cabeceras.items()}
        self.assertEqual(normales.get("x-content-type-options"), "nosniff")
        self.assertEqual(normales.get("referrer-policy"), "no-referrer")
        self.assertIn("frame-ancestors 'none'", normales.get("content-security-policy", ""))
        self.assertNotIn("access-control-allow-origin", normales)

    # ---------- SEG-08: SQLite ----------
    def test_seg08_sqlite_wal_fk_e_indice(self):
        import sqlite3
        con = sqlite3.connect(self.db)
        try:
            self.assertEqual(con.execute("PRAGMA journal_mode").fetchone()[0].lower(), "wal")
            self.assertEqual(list(con.execute("PRAGMA foreign_key_check")), [])
            indices = {r[1] for r in con.execute("PRAGMA index_list(articles)")}
            self.assertIn("articles_category", indices)
            self.assertIn("articles_title", indices)
        finally:
            con.close()


if __name__ == "__main__":
    unittest.main()
