#!/usr/bin/env python3
"""Braviestale Wiki - Servidor HTTP y REST API con SQLite.

Seguridad: solo lectura por defecto; la edición exige WIKI_EDIT=1 y token,
Content-Type JSON y Origin local. Sin CORS abierto. Respuestas JSON ante errores.
"""

import json
import mimetypes
import os
import re
import secrets
import sqlite3
import sys
import unicodedata
import zlib
from http.server import HTTPServer, ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

PORT = int(os.environ.get("WIKI_PORT", "8080"))
HOST = os.environ.get("WIKI_HOST", "127.0.0.1")
EDIT_MODE = os.environ.get("WIKI_EDIT", "0") == "1"
WRITE_TOKEN = os.environ.get("WIKI_WRITE_TOKEN", "")
MAX_BODY = 1_000_000
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR / "scripts"))
from build import texto_fts  # noqa: E402  (misma regla de spoilers que build.py)
from character_schema import CATEGORIAS_PERSONAJE, registrar_perfil  # noqa: E402

DATA_DIR = BASE_DIR / "data"
PUBLIC_DIR = BASE_DIR / "public"
CONTENT_DIR = Path(os.environ.get("WIKI_CONTENT_PATH") or (BASE_DIR / "content"))
DB_PATH = Path(os.environ.get("WIKI_DB_PATH") or (DATA_DIR / "braviestale_wiki.db"))
BIBLIA_PATH = Path(os.environ.get("WIKI_BIBLIA_PATH") or (DATA_DIR / "braviestale-biblia.sqlite"))
TOKEN_PATH = DATA_DIR / ".token"

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ALLOWED_CATEGORIES = {
    "personajes-principales", "personajes-secundarios", "bestiario-enemigos",
    "regiones", "facciones", "sistemas-juego", "lore-mundo",
    "guia", "historia",
}

if not WRITE_TOKEN and EDIT_MODE:
    if TOKEN_PATH.is_file():
        WRITE_TOKEN = TOKEN_PATH.read_text(encoding="utf-8").strip()
    else:
        WRITE_TOKEN = secrets.token_urlsafe(24)
        TOKEN_PATH.write_text(WRITE_TOKEN, encoding="utf-8")
        os.chmod(TOKEN_PATH, 0o600)


def get_db():
    con = sqlite3.connect(DB_PATH, timeout=5)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA busy_timeout=5000")
    con.execute("PRAGMA foreign_keys=ON")
    if BIBLIA_PATH.is_file():
        con.execute("ATTACH DATABASE ? AS biblia", (str(BIBLIA_PATH),))
    return con


def _norm_biblia(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower()


def _biblia_snippet(blob, query):
    text = zlib.decompress(blob).decode("utf-8", "replace")
    words = [_norm_biblia(w) for w in re.findall(r"\w+", query, re.UNICODE) if len(w) > 2]
    flat = _norm_biblia(text)
    pos = min((flat.find(w) for w in words if flat.find(w) >= 0), default=-1)
    if pos < 0:
        return text[:220]
    start = max(0, pos - 70)
    end = min(len(text), start + 220)
    return ("…" if start else "") + text[start:end].replace("\n", " ") + ("…" if end < len(text) else "")


def _biblia_fts_query(q):
    words = re.findall(r"\w+", q, re.UNICODE)
    return " AND ".join(f"{w}*" for w in words[:8])


def _frontmatter(payload):
    """Contenido Markdown con frontmatter: fuente de verdad legible (DAT-02)."""
    def scalar(v):
        return json.dumps(v or "", ensure_ascii=False)
    head = "\n".join([
        "---",
        f"title: {scalar(payload.get('title'))}",
        f"subtitle: {scalar(payload.get('subtitle'))}",
        f"category: {scalar(payload.get('category_slug'))}",
        f"summary: {scalar(payload.get('summary'))}",
        f"tags: {scalar(payload.get('tags'))}",
        f"image: {scalar(payload.get('image_path'))}",
        f"status: {scalar(payload.get('status') or 'documentado')}",
        f"sources: {json.dumps(payload.get('sources') or [], ensure_ascii=False)}",
        f"internal_id: {scalar(payload.get('internal_id'))}",
        f"review_note: {scalar(payload.get('review_note'))}",
        f"infobox: {json.dumps(payload.get('infobox') or {}, ensure_ascii=False)}",
        "---",
        "",
    ])
    return head + (payload.get("content_markdown") or "").rstrip() + "\n"


def read_content_meta(slug, category):
    """Lee metadatos existentes para que el editor no los pierda al guardar."""
    ruta = CONTENT_DIR / category / f"{slug}.md"
    if not ruta.is_file():
        return {}
    texto = ruta.read_text(encoding="utf-8")
    if not texto.startswith("---\n") or "\n---\n" not in texto:
        return {}
    fin = texto.find("\n---\n", 4)
    meta = {}
    for linea in texto[4:fin].split("\n"):
        if ":" not in linea:
            continue
        clave, valor = linea.split(":", 1)
        try:
            meta[clave.strip()] = json.loads(valor.strip())
        except ValueError:
            meta[clave.strip()] = valor.strip().strip('"')
    for clave in ("sources", "tags"):
        valor = meta.get(clave)
        if isinstance(valor, str):
            try:
                meta[clave] = json.loads(valor)
            except ValueError:
                meta[clave] = [valor] if valor else []
    return meta


def as_json_text(valor):
    if isinstance(valor, str):
        return valor
    return json.dumps(valor or [], ensure_ascii=False)


def write_content_file(payload):
    """Escribe/actualiza content/<categoria>/<slug>.md sin rutas arbitrarias."""
    slug = payload["slug"]
    category = payload["category_slug"]
    if not SLUG_RE.fullmatch(slug) or category not in ALLOWED_CATEGORIES:
        return False
    dest = CONTENT_DIR / category / f"{slug}.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    tmp.write_text(_frontmatter(payload), encoding="utf-8")
    tmp.replace(dest)
    return True


class WikiHandler(SimpleHTTPRequestHandler):
    server_version = "BraviestaleWiki/2.0"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PUBLIC_DIR), **kwargs)

    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'",
        )
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)
        if path.startswith("/api/"):
            self.handle_api_get(path, query)
            return
        # La raíz sirve la portada (las rutas de la app van en el hash).
        if path == "/":
            self.serve_file(PUBLIC_DIR / "index.html", "text/html")
            return
        # Estáticos: fallback a index.html solo para rutas sin extensión o /wiki/*
        local_path = PUBLIC_DIR / path.lstrip("/")
        if path.endswith("/") or any(part in {".", ".."} for part in path.split("/")):
            self.send_error(404, "Not found")
            return
        if local_path.is_file():
            self.serve_file(local_path, mimetypes.guess_type(str(local_path))[0] or "application/octet-stream")
            return
        if Path(path).suffix == "" or path.startswith("/wiki/"):
            self.serve_file(PUBLIC_DIR / "index.html", "text/html")
            return
        self.send_error(404, "Not found")

    def do_HEAD(self):
        self.do_GET()

    def do_OPTIONS(self):
        self.send_api_error(405, "OPTIONS no permitido")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if not path.startswith("/api/"):
            self.send_api_error(404, "Endpoint not found")
            return
        self.handle_api_post(path)

    # ---------- utilidades ----------
    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def send_api_error(self, code, message):
        self.send_json({"error": message, "code": code}, status=code)

    def serve_file(self, filepath, mime_type):
        try:
            content = Path(filepath).read_bytes()
        except OSError:
            self.send_error(404, "File not found")
            return
        self.send_response(200)
        self.send_header("Content-Type", f"{mime_type}; charset=utf-8" if mime_type.startswith("text") or mime_type in {"application/javascript", "application/json"} else mime_type)
        self.send_header("Content-Length", str(len(content)))
        if "/assets/" in self.path:
            self.send_header("Cache-Control", "public, max-age=604800")
        self.end_headers()
        try:
            self.wfile.write(content)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def authorize_write(self):
        if not EDIT_MODE:
            self.send_api_error(403, "Wiki en modo solo lectura")
            return False
        if not WRITE_TOKEN or self.headers.get("X-Wiki-Token") != WRITE_TOKEN:
            self.send_api_error(403, "Token de escritura no válido")
            return False
        ctype = self.headers.get("Content-Type", "")
        if not ctype.lower().startswith("application/json"):
            self.send_api_error(415, "Se requiere Content-Type: application/json")
            return False
        origin = self.headers.get("Origin")
        if origin:
            allowed = {f"http://{HOST}:{PORT}", f"http://localhost:{PORT}", f"http://127.0.0.1:{PORT}"}
            if origin not in allowed:
                self.send_api_error(403, "Origen no permitido")
                return False
        host = self.headers.get("Host", "").split(":")[0]
        if host not in {"localhost", "127.0.0.1"}:
            self.send_api_error(403, "Host no permitido")
            return False
        return True

    def read_json_body(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
        except (TypeError, ValueError):
            self.send_api_error(400, "Content-Length inválido")
            return None
        if length <= 0 or length > MAX_BODY:
            self.send_api_error(413, "Cuerpo demasiado grande o vacío")
            return None
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.send_api_error(400, "JSON inválido")
            return None
        if not isinstance(data, dict):
            self.send_api_error(400, "Se espera un objeto JSON")
            return None
        return data

    # ---------- GET ----------
    def handle_api_get(self, path, query):
        con = None
        try:
            con = get_db()
            cur = con.cursor()

            if path == "/api/config":
                self.send_json({"edit_enabled": EDIT_MODE})

            elif path == "/api/stats":
                self.send_json({
                    "total_articles": cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0],
                    "total_characters": cur.execute("SELECT COUNT(*) FROM articles WHERE category_slug LIKE 'personajes%'").fetchone()[0],
                    "total_enemies": cur.execute("SELECT COUNT(*) FROM articles WHERE category_slug = 'bestiario-enemigos'").fetchone()[0],
                    "total_lore": cur.execute("SELECT COUNT(*) FROM articles WHERE category_slug = 'lore-mundo'").fetchone()[0],
                })

            elif path == "/api/categories":
                rows = cur.execute("""
                    SELECT c.slug, c.name, c.description, c.icon, c.display_order,
                           COUNT(a.id) as article_count
                    FROM categories c LEFT JOIN articles a ON a.category_slug = c.slug
                    GROUP BY c.slug ORDER BY c.display_order ASC
                """).fetchall()
                self.send_json([dict(r) for r in rows])

            elif path == "/api/articles":
                try:
                    limit = int(query.get("limit", [50])[0])
                except (TypeError, ValueError):
                    self.send_api_error(400, "limit debe ser entero")
                    return
                limit = max(1, min(limit, 1000))
                category = query.get("category", [None])[0]
                cols = "slug, title, subtitle, category_slug, summary, image_path, tags, updated_at, infobox_json, status"
                if category:
                    rows = cur.execute(f"SELECT {cols} FROM articles WHERE category_slug = ? ORDER BY title ASC LIMIT ?", (category, limit)).fetchall()
                else:
                    rows = cur.execute(f"SELECT {cols} FROM articles ORDER BY category_slug ASC, title ASC LIMIT ?", (limit,)).fetchall()
                self.send_json([dict(r) for r in rows])

            elif path.startswith("/api/articles/"):
                slug = unquote(path[len("/api/articles/"):])
                row = cur.execute("""
                    SELECT a.*, c.name as category_name FROM articles a
                    JOIN categories c ON c.slug = a.category_slug WHERE a.slug = ?
                """, (slug,)).fetchone()
                if not row:
                    # Redirección registrada (DAT-05/DAT-06)
                    redir = cur.execute("SELECT new_slug FROM redirects WHERE old_slug = ?", (slug,)).fetchone()
                    if redir:
                        row = cur.execute("SELECT * FROM articles WHERE slug = ?", (redir["new_slug"],)).fetchone()
                if not row:
                    self.send_api_error(404, "Artículo no encontrado")
                    return
                data = dict(row)
                data["infobox"] = json.loads(data["infobox_json"]) if data.get("infobox_json") else None
                fila_perfil = cur.execute(
                    "SELECT profile_json FROM character_profiles WHERE slug = ?", (row["slug"],)
                ).fetchone()
                data["character_profile"] = (
                    json.loads(fila_perfil["profile_json"]) if fila_perfil else None
                )
                data["backlinks"] = [r[0] for r in cur.execute(
                    "SELECT from_slug FROM links WHERE to_slug = ? ORDER BY from_slug", (row["slug"],)
                )]
                self.send_json(data)

            elif path == "/api/search":
                q = query.get("q", [""])[0].strip()
                if not q:
                    self.send_json([])
                    return
                fts_query = f"{q}*"
                try:
                    rows = cur.execute("""
                        SELECT a.slug, a.title, a.subtitle, a.category_slug, a.summary, a.image_path,
                               snippet(articles_fts, 4, '<mark>', '</mark>', '...', 20) as snippet
                        FROM articles_fts JOIN articles a ON a.slug = articles_fts.slug
                        WHERE articles_fts MATCH ? ORDER BY rank LIMIT 15
                    """, (fts_query,)).fetchall()
                except sqlite3.Error:
                    rows = cur.execute("""
                        SELECT slug, title, subtitle, category_slug, summary, image_path, summary as snippet
                        FROM articles WHERE title LIKE ? OR summary LIKE ? OR tags LIKE ? LIMIT 15
                    """, (f"%{q}%", f"%{q}%", f"%{q}%")).fetchall()
                self.send_json([dict(r) for r in rows])

            elif path == "/api/biblia/stats":
                self.send_json({
                    "items": cur.execute("SELECT COUNT(*) FROM biblia.bible_items").fetchone()[0],
                    "sources": cur.execute("SELECT COUNT(*) FROM biblia.bible_sources").fetchone()[0],
                    "by_status": [dict(r) for r in cur.execute("SELECT status, COUNT(*) AS n FROM biblia.bible_items GROUP BY status ORDER BY n DESC")],
                    "by_authority": [dict(r) for r in cur.execute("SELECT authority, COUNT(*) AS n FROM biblia.bible_items GROUP BY authority ORDER BY n DESC")],
                    "meta": {r["key"]: r["value"] for r in cur.execute("SELECT key, value FROM biblia.bible_meta")},
                })

            elif path == "/api/biblia/search":
                q = query.get("q", [""])[0].strip()
                if not q:
                    self.send_json([])
                    return
                try:
                    limit = min(int(query.get("limit", [12])[0]), 50)
                except (TypeError, ValueError):
                    self.send_api_error(400, "limit debe ser entero")
                    return
                status = query.get("status", [None])[0]
                fts_query = _biblia_fts_query(q)
                if not fts_query:
                    self.send_json([])
                    return
                con.create_function("biblia_snippet", 2, _biblia_snippet)
                sql = """
                    SELECT b.id, b.title, b.kind, b.status, b.authority, b.content_hash,
                           s.source_uri, biblia_snippet(b.content_zlib, ?) AS snippet
                    FROM biblia.bible_fts f JOIN biblia.bible_items b ON b.id = f.rowid
                    JOIN biblia.bible_sources s ON s.item_id = b.id
                    WHERE bible_fts MATCH ?
                """
                params = [q, fts_query]
                if status:
                    sql += " AND b.status = ?"
                    params.append(status.upper())
                sql += " ORDER BY rank LIMIT ?"
                params.append(limit * 4)
                seen, results = set(), []
                for r in cur.execute(sql, params):
                    if r["id"] in seen:
                        continue
                    seen.add(r["id"])
                    results.append(dict(r))
                    if len(results) >= limit:
                        break
                self.send_json(results)

            elif path == "/api/biblia/item":
                try:
                    item_id = int(query.get("id", [0])[0])
                except (TypeError, ValueError):
                    self.send_api_error(400, "id debe ser entero")
                    return
                row = cur.execute("SELECT * FROM biblia.bible_items WHERE id = ?", (item_id,)).fetchone()
                if not row:
                    self.send_api_error(404, "Item de la biblia no encontrado")
                    return
                data = dict(row)
                data["content"] = zlib.decompress(row["content_zlib"]).decode("utf-8", "replace")
                data.pop("content_zlib", None)
                data["sources"] = [r[0] for r in cur.execute("SELECT source_uri FROM biblia.bible_sources WHERE item_id = ? ORDER BY source_uri", (item_id,))]
                self.send_json(data)

            elif path == "/api/revisions":
                slug = query.get("slug", [""])[0]
                rows = cur.execute("SELECT id, slug, edited_at, editor FROM revisions WHERE slug = ? ORDER BY id DESC LIMIT 50", (slug,)).fetchall()
                self.send_json([dict(r) for r in rows])

            else:
                self.send_api_error(404, "Endpoint not found")
        except Exception as exc:
            print(f"Error en {path}: {exc}", file=sys.stderr)
            self.send_api_error(500, "Error interno del servidor")
        finally:
            if con:
                con.close()

    # ---------- POST ----------
    def handle_api_post(self, path):
        if path.startswith("/api/revisions/") and path.endswith("/restore"):
            if not self.authorize_write():
                return
            try:
                rev_id = int(path[len("/api/revisions/"):-len("/restore")])
            except ValueError:
                self.send_api_error(400, "id de revisión inválido")
                return
            con = get_db()
            try:
                row = con.execute("SELECT * FROM revisions WHERE id = ?", (rev_id,)).fetchone()
                if not row:
                    self.send_api_error(404, "Revisión no encontrada")
                    return
                cur = con.execute("""
                    UPDATE articles SET title=?, subtitle=?, category_slug=?, summary=?,
                        content_markdown=?, infobox_json=?, image_path=?, tags=?, updated_at=CURRENT_TIMESTAMP,
                        sources=?, status=?, internal_id=?, review_note=?
                    WHERE slug=?
                """, (row["title"], row["subtitle"], row["category_slug"], row["summary"],
                      row["content_markdown"], row["infobox_json"], row["image_path"], row["tags"],
                      row["sources"], row["status"], row["internal_id"], row["review_note"], row["slug"]))
                if cur.rowcount == 0:
                    self.send_api_error(404, "Artículo no encontrado")
                    return
                con.execute("DELETE FROM articles_fts WHERE slug = ?", (row["slug"],))
                con.execute("INSERT INTO articles_fts(slug,title,subtitle,summary,content_markdown,tags) VALUES (?,?,?,?,?,?)",
                            (row["slug"], row["title"], row["subtitle"], row["summary"], row["content_markdown"], row["tags"]))
                con.commit()
                write_content_file({
                    "slug": row["slug"], "title": row["title"], "subtitle": row["subtitle"],
                    "category_slug": row["category_slug"], "summary": row["summary"],
                    "content_markdown": row["content_markdown"], "image_path": row["image_path"],
                    "tags": row["tags"], "sources": row["sources"], "status": row["status"],
                    "internal_id": row["internal_id"], "review_note": row["review_note"],
                    "infobox": json.loads(row["infobox_json"]) if row["infobox_json"] else None,
                })
                self.send_json({"success": True, "slug": row["slug"]})
            finally:
                con.close()
            return

        if path != "/api/articles":
            self.send_api_error(404, "Endpoint not found")
            return
        if not self.authorize_write():
            return
        data = self.read_json_body()
        if data is None:
            return
        slug = data.get("slug", "")
        title = data.get("title", "")
        if not SLUG_RE.fullmatch(slug or ""):
            self.send_api_error(400, "slug inválido")
            return
        if not isinstance(title, str) or not title.strip() or len(title) > 200:
            self.send_api_error(400, "título obligatorio (máx. 200 caracteres)")
            return
        category = data.get("category_slug", "lore-mundo")
        if category not in ALLOWED_CATEGORIES:
            self.send_api_error(400, "categoría inexistente")
            return
        image = data.get("image_path")
        if image:
            if not isinstance(image, str) or not image.startswith("/assets/") or ".." in image:
                self.send_api_error(400, "image_path debe estar bajo /assets/")
                return
            if not (PUBLIC_DIR / image.lstrip("/")).is_file():
                self.send_api_error(400, "image_path no existe")
                return
        previo = read_content_meta(slug, category)
        infobox = data.get("infobox") if "infobox" in data else previo.get("infobox")
        if isinstance(infobox, dict):
            atributos = infobox.get("attributes", [])
        elif isinstance(infobox, list):
            atributos = infobox
        else:
            atributos = []
        if not isinstance(atributos, list) or any(
            not isinstance(p, dict) or not isinstance(p.get("label"), str) or not isinstance(p.get("value"), str)
            for p in atributos
        ):
            self.send_api_error(400, "infobox inválido")
            return
        if isinstance(infobox, dict):
            infobox = {**infobox, "attributes": atributos}
        else:
            infobox = {"attributes": atributos} if atributos else None
        infobox_json = json.dumps(infobox, ensure_ascii=False) if infobox else None

        def lista(valor):
            if isinstance(valor, str):
                try:
                    valor = json.loads(valor)
                except ValueError:
                    valor = [valor]
            if not isinstance(valor, list):
                valor = [valor] if valor else []
            return [str(x) for x in valor]

        status = str(data.get("status") or previo.get("status") or "PROPUESTA").upper().replace(" ", "-")
        sources = lista(data.get("sources") if "sources" in data else previo.get("sources"))
        internal_id = data.get("internal_id") or previo.get("internal_id") or None
        review_note = data.get("review_note") or previo.get("review_note") or None

        con = get_db()
        try:
            old = con.execute("SELECT * FROM articles WHERE slug = ?", (slug,)).fetchone()
            if old:
                con.execute("""
                    INSERT INTO revisions(slug,title,subtitle,category_slug,summary,content_markdown,
                        infobox_json,image_path,tags,sources,status,internal_id,review_note,edited_at,editor)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP,?)
                """, (old["slug"], old["title"], old["subtitle"], old["category_slug"], old["summary"],
                      old["content_markdown"], old["infobox_json"], old["image_path"], old["tags"],
                      old["sources"], old["status"], old["internal_id"], old["review_note"], "api"))
            con.execute("""
                INSERT INTO articles (slug,title,subtitle,category_slug,summary,content_markdown,infobox_json,
                    image_path,tags,updated_at,status,sources,internal_id,review_note)
                VALUES (?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP,?,?,?,?)
                ON CONFLICT(slug) DO UPDATE SET
                    title=excluded.title, subtitle=excluded.subtitle, category_slug=excluded.category_slug,
                    summary=excluded.summary, content_markdown=excluded.content_markdown,
                    infobox_json=excluded.infobox_json, image_path=excluded.image_path,
                    tags=excluded.tags, updated_at=CURRENT_TIMESTAMP, status=excluded.status,
                    sources=excluded.sources, internal_id=excluded.internal_id, review_note=excluded.review_note
            """, (slug, title, data.get("subtitle", ""), category, data.get("summary", ""),
                  data.get("content_markdown", ""), infobox_json, image, data.get("tags", ""),
                  status, json.dumps(sources, ensure_ascii=False), internal_id, review_note))
            con.execute("DELETE FROM articles_fts WHERE slug = ?", (slug,))
            con.execute("INSERT INTO articles_fts(slug,title,subtitle,summary,content_markdown,tags) VALUES (?,?,?,?,?,?)",
                        (slug, title, data.get("subtitle", ""), data.get("summary", ""),
                         texto_fts(data.get("content_markdown", "")), data.get("tags", "")))
            if category in CATEGORIAS_PERSONAJE:
                registrar_perfil(con, slug, infobox, status, data.get("subtitle", ""))
            else:
                con.execute("DELETE FROM character_profiles WHERE slug = ?", (slug,))
                con.execute("DELETE FROM character_fields WHERE slug = ?", (slug,))
            con.commit()
        except sqlite3.Error:
            con.rollback()
            self.send_api_error(500, "Error al guardar")
            return
        finally:
            con.close()
        write_content_file({**data, "category_slug": category, "image_path": image,
                            "status": status, "sources": sources, "internal_id": internal_id,
                            "review_note": review_note, "infobox": infobox})
        self.send_json({"success": True, "slug": slug})


def run_server():
    class Reuse(ThreadingHTTPServer):
        daemon_threads = True
        allow_reuse_address = True

    httpd = Reuse((HOST, PORT), WikiHandler)
    httpd.timeout = 10
    print("=" * 60)
    print(f"🗡️  Braviestale Wiki Server en http://{HOST}:{PORT}")
    print(f"📂  Estáticos: {PUBLIC_DIR}")
    print(f"💾  Base: {DB_PATH}")
    print(f"✏️  Edición: {'ACTIVADA' if EDIT_MODE else 'desactivada (solo lectura)'}")
    if EDIT_MODE:
        print(f"🔑  Token de escritura: {WRITE_TOKEN}")
    print("=" * 60)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        httpd.server_close()


if __name__ == "__main__":
    run_server()
