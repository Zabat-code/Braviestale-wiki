#!/usr/bin/env python3
"""
Braviestale Fandom Wiki - Local Server
Zero-dependency Python HTTP Server & REST API with SQLite
"""

import os
import sys
import json
import sqlite3
import mimetypes
from urllib.parse import urlparse, parse_qs, unquote
from http.server import HTTPServer, SimpleHTTPRequestHandler

PORT = int(os.environ.get("WIKI_PORT", "8080"))
# Por defecto solo local: el editor de la wiki no necesita exponerse a la red.
HOST = os.environ.get("WIKI_HOST", "127.0.0.1")
# Si se define, las escrituras exigen esta cabecera (X-Wiki-Token).
WRITE_TOKEN = os.environ.get("WIKI_WRITE_TOKEN", "")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
PUBLIC_DIR = os.path.join(BASE_DIR, "public")
DB_PATH = os.path.join(DATA_DIR, "braviestale_wiki.db")

def get_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

class WikiHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path.startswith("/api/"):
            self.handle_api_get(path, query)
        else:
            # File serving with fallback to index.html for wiki client routes
            local_path = os.path.join(PUBLIC_DIR, path.lstrip("/"))
            if os.path.isfile(local_path):
                super().do_GET()
            elif path.startswith("/wiki/") or path == "/" or not os.path.exists(local_path):
                # Serve index.html
                self.serve_file(os.path.join(PUBLIC_DIR, "index.html"), "text/html")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path.startswith("/api/"):
            self.handle_api_post(path)
        else:
            self.send_error(404, "Endpoint not found")

    def handle_api_get(self, path, query):
        try:
            con = get_db()
            cur = con.cursor()

            if path == "/api/stats":
                total_articles = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
                total_chars = cur.execute("SELECT COUNT(*) FROM articles WHERE category_slug LIKE 'personajes%'").fetchone()[0]
                total_enemies = cur.execute("SELECT COUNT(*) FROM articles WHERE category_slug = 'bestiario-enemigos'").fetchone()[0]
                total_lore = cur.execute("SELECT COUNT(*) FROM articles WHERE category_slug = 'lore-mundo'").fetchone()[0]
                self.send_json({
                    "total_articles": total_articles,
                    "total_characters": total_chars,
                    "total_enemies": total_enemies,
                    "total_lore": total_lore
                })

            elif path == "/api/categories":
                rows = cur.execute("""
                    SELECT c.slug, c.name, c.description, c.icon, c.display_order,
                           COUNT(a.id) as article_count
                    FROM categories c
                    LEFT JOIN articles a ON a.category_slug = c.slug
                    GROUP BY c.slug
                    ORDER BY c.display_order ASC
                """).fetchall()
                cats = [dict(r) for r in rows]
                self.send_json(cats)

            elif path == "/api/articles":
                category = query.get("category", [None])[0]
                limit = int(query.get("limit", [100])[0])
                if category:
                    rows = cur.execute("""
                        SELECT slug, title, subtitle, category_slug, summary, image_path, tags, updated_at
                        FROM articles
                        WHERE category_slug = ?
                        ORDER BY title ASC
                        LIMIT ?
                    """, (category, limit)).fetchall()
                else:
                    rows = cur.execute("""
                        SELECT slug, title, subtitle, category_slug, summary, image_path, tags, updated_at
                        FROM articles
                        ORDER BY category_slug ASC, title ASC
                        LIMIT ?
                    """, (limit,)).fetchall()
                articles = [dict(r) for r in rows]
                self.send_json(articles)

            elif path.startswith("/api/articles/"):
                slug = unquote(path[len("/api/articles/"):])
                row = cur.execute("""
                    SELECT a.*, c.name as category_name
                    FROM articles a
                    JOIN categories c ON c.slug = a.category_slug
                    WHERE a.slug = ?
                """, (slug,)).fetchone()
                if row:
                    data = dict(row)
                    if data.get("infobox_json"):
                        data["infobox"] = json.loads(data["infobox_json"])
                    else:
                        data["infobox"] = None
                    # Increment view count
                    cur.execute("UPDATE articles SET views = views + 1 WHERE slug = ?", (slug,))
                    con.commit()
                    self.send_json(data)
                else:
                    self.send_error(404, "Article not found")

            elif path == "/api/search":
                q = query.get("q", [""])[0].strip()
                if not q:
                    self.send_json([])
                    return
                # FTS query with fallback
                fts_query = f"{q}*"
                try:
                    rows = cur.execute("""
                        SELECT a.slug, a.title, a.subtitle, a.category_slug, a.summary, a.image_path,
                               snippet(articles_fts, 4, '<mark class=\"bg-amber-500/30 text-amber-200 px-1 rounded\">', '</mark>', '...', 20) as snippet
                        FROM articles_fts
                        JOIN articles a ON a.slug = articles_fts.slug
                        WHERE articles_fts MATCH ?
                        ORDER BY rank
                        LIMIT 15
                    """, (fts_query,)).fetchall()
                except Exception:
                    # Fallback to LIKE if FTS expression has syntax quirk
                    rows = cur.execute("""
                        SELECT slug, title, subtitle, category_slug, summary, image_path, summary as snippet
                        FROM articles
                        WHERE title LIKE ? OR summary LIKE ? OR tags LIKE ?
                        LIMIT 15
                    """, (f"%{q}%", f"%{q}%", f"%{q}%")).fetchall()
                
                results = [dict(r) for r in rows]
                self.send_json(results)

            else:
                self.send_error(404, "Endpoint not found")

            con.close()
        except Exception as e:
            self.send_error(500, f"Internal Error: {str(e)}")

    def handle_api_post(self, path):
        if WRITE_TOKEN and self.headers.get("X-Wiki-Token") != WRITE_TOKEN:
            self.send_error(403, "Token de escritura no válido")
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8")
            data = json.loads(body)

            if path == "/api/articles":
                slug = data.get("slug")
                title = data.get("title")
                category_slug = data.get("category_slug", "lore-mundo")
                content_markdown = data.get("content_markdown", "")
                subtitle = data.get("subtitle", "")
                summary = data.get("summary", "")
                infobox = data.get("infobox")
                infobox_json = json.dumps(infobox, ensure_ascii=False) if infobox else None
                image_path = data.get("image_path")
                tags = data.get("tags", "")

                if not slug or not title:
                    self.send_error(400, "Slug and Title are required")
                    return

                con = get_db()
                cur = con.cursor()
                cur.execute("""
                    INSERT INTO articles (slug, title, subtitle, category_slug, summary, content_markdown, infobox_json, image_path, tags, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(slug) DO UPDATE SET
                        title = excluded.title,
                        subtitle = excluded.subtitle,
                        category_slug = excluded.category_slug,
                        summary = excluded.summary,
                        content_markdown = excluded.content_markdown,
                        infobox_json = excluded.infobox_json,
                        image_path = excluded.image_path,
                        tags = excluded.tags,
                        updated_at = CURRENT_TIMESTAMP
                """, (slug, title, subtitle, category_slug, summary, content_markdown, infobox_json, image_path, tags))

                # Update FTS
                cur.execute("DELETE FROM articles_fts WHERE slug = ?", (slug,))
                cur.execute("""
                    INSERT INTO articles_fts (slug, title, subtitle, summary, content_markdown, tags)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (slug, title, subtitle, summary, content_markdown, tags))
                con.commit()
                con.close()

                self.send_json({"success": True, "slug": slug})
            else:
                self.send_error(404, "Endpoint not found")
        except Exception as e:
            self.send_error(500, f"Error saving article: {str(e)}")

    def send_json(self, data):
        response = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(response)

    def serve_file(self, filepath, mime_type):
        try:
            with open(filepath, "rb") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", f"{mime_type}; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            self.send_error(404, f"File not found: {str(e)}")

def run_server():
    server_address = (HOST, PORT)
    httpd = HTTPServer(server_address, WikiHandler)
    print("=" * 60)
    print(f"🗡️  Braviestale Wiki Server running on http://localhost:{PORT}")
    print(f"📂  Serving files from: {PUBLIC_DIR}")
    print(f"💾  Database path: {DB_PATH}")
    print("=" * 60)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.server_close()

if __name__ == "__main__":
    run_server()
