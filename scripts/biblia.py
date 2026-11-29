#!/usr/bin/env python3
"""Biblia única de Braviestale: ingesta, búsqueda y exportación sanitizada.

La biblia vive en las tablas `bible_*` de data/braviestale_wiki.db.
Toda ruta privada, correo o credencial se sustituye antes de almacenarse.
Las rutas de entrada se configuran con variables de entorno; este archivo no
contiene rutas locales.

Uso:
  python3 scripts/biblia.py ingest
  python3 scripts/biblia.py stats
  python3 scripts/biblia.py search "deidad de la luz"
  python3 scripts/biblia.py get 123
  python3 scripts/biblia.py export --out data/biblia-publica.sqlite
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import unicodedata
import zlib
from pathlib import Path
from typing import Any, Iterable, Iterator

REPO = Path(__file__).resolve().parent.parent
DB_PATH = REPO / "data" / "braviestale-biblia.sqlite"
WIKI_DB_PATH = Path(os.environ.get("WIKI_DB_PATH") or (REPO / "data" / "braviestale_wiki.db"))

# Rutas relativas dentro del árbol maestro indicado por BRAVIESTALE_ROOT.
REL = {
    "lore": "01-proyecto/btm-completo/jh/docs/wiki_lore",
    "agents": "01-proyecto/btm-completo/jh/AGENTS.md",
    "game": "01-proyecto/btm-completo/jh/game",
    "verificada": "07-archivo/versiones/Braviestale-unificado/wiki/verificada",
    "assets": "ACTIVOS-GAME-ASSETS-LICENCIAS.md",
    "story": "05-herramientas/hermes-story/db/story.sqlite",
    "indice": "05-herramientas/Braviestale-herramientas/Braviestale-fuentes-locales/indice.sqlite3",
}

STATUS = {
    "CONFIRMADO", "DOCUMENTADO", "HISTÓRICO", "PROPUESTA", "PENDIENTE", "NO CANON"
}

TEXT_EXTS = {".md", ".txt", ".json", ".rpy", ".py", ".csv", ".html", ".yaml", ".yml"}

UNIX_PATH_RE = re.compile(r"(?<![\w])(?:/(?:home|media|mnt|tmp|root|Users|var|opt|srv|Desktop)/[^\s<>\"'`]+)")
WIN_PATH_RE = re.compile(r"\b[A-Za-z]:[\\/][^\s<>\"'`]+")
TILDE_PATH_RE = re.compile(r"(?<![\w])~/(?:[^\s<>\"'`]+)")
EMAIL_RE = re.compile(r"\b[\w.+'-]+@[\w.-]+\.[A-Za-z]{2,}\b")
SECRET_ASSIGN_RE = re.compile(
    r"\b(token|api[_-]?key|secret|password|passwd|authorization|bearer)\b\s*[:=]\s*(?!\[)[^\s,;}\)]+",
    re.IGNORECASE,
)
KNOWN_TOKEN_RE = re.compile(
    r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{16,}|hf_[A-Za-z0-9]{16,}|AIza[A-Za-z0-9_-]{20,})\b"
)
URL_SECRET_RE = re.compile(r"([?&](?:token|key|api_key|access_token|secret)=)(?!\[)[^&\s]+", re.IGNORECASE)


def enquote(text: str, max_chars: int = 1400) -> str:
    """Colapsa saltos y recorta, conservando el principio informativo."""
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) > max_chars:
        return text[:max_chars] + "\n… [texto completo disponible con `get`]"
    return text


def sanitize(text: str) -> str:
    """Elimina datos privados antes de tocar la base o el export."""
    if not text:
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = UNIX_PATH_RE.sub("[ruta-local]", text)
    text = WIN_PATH_RE.sub("[ruta-local]", text)
    text = TILDE_PATH_RE.sub("[ruta-local]", text)
    text = URL_SECRET_RE.sub(r"\1[redactado]", text)
    text = KNOWN_TOKEN_RE.sub("[credencial-redactada]", text)
    text = SECRET_ASSIGN_RE.sub(r"\1=[redactado]", text)
    text = EMAIL_RE.sub("[correo-redactado]", text)
    return text


def secret_hits(text: str) -> list[str]:
    hits: list[str] = []
    for name, rx in (
        ("ruta", UNIX_PATH_RE), ("ruta", WIN_PATH_RE), ("ruta", TILDE_PATH_RE),
        ("credencial", KNOWN_TOKEN_RE), ("credencial", SECRET_ASSIGN_RE),
        ("correo", EMAIL_RE), ("secreto-url", URL_SECRET_RE),
    ):
        if rx.search(text):
            hits.append(name)
    return sorted(set(hits))


def norm(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)
    ).lower()


def detect_status(text: str, default: str) -> str:
    """Estado dominante: cuenta etiquetas y da prioridad a la cabecera."""
    body = norm(text[:30000])
    head = norm(text[:400])
    rules = (
        ("NO CANON", ("no canon", "no es canon", "no equivale a canon")),
        ("HISTÓRICO", ("historico", "archivo historico")),
        ("CONFIRMADO", ("confirmado", "canon aprobado", "canon 28-11", "decision autor")),
        ("PENDIENTE", ("pendiente", "sin resolver", "tarea abierta")),
        ("PROPUESTA", ("propuesta", "borrador", "hipotesis a probar")),
        ("DOCUMENTADO", ("documentado", "documentacion")),
    )
    priority = {"CONFIRMADO": 6, "DOCUMENTADO": 5, "HISTÓRICO": 4,
                "PENDIENTE": 3, "PROPUESTA": 2, "NO CANON": 1}
    scores: dict[str, int] = {}
    for status, needles in rules:
        score = sum(body.count(n) for n in needles)
        if any(n in head for n in needles):
            score += 10
        scores[status] = score
    best = max(scores, key=lambda s: (scores[s], priority[s]))
    return best if scores[best] else default


def make_title(text: str, fallback: str) -> str:
    for line in text.splitlines()[:25]:
        s = line.strip()
        if s.startswith("#"):
            s = s.lstrip("#").strip()
            if s:
                return s[:200]
    return fallback[:200] or "Sin título"


def slugish(text: str) -> str:
    s = norm(text)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:120] or "item"


SCHEMA = """
CREATE TABLE IF NOT EXISTS bible_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  kind TEXT NOT NULL,
  title TEXT NOT NULL,
  status TEXT NOT NULL,
  authority TEXT NOT NULL,
  content_hash TEXT NOT NULL UNIQUE,
  content_zlib BLOB NOT NULL,
  char_count INTEGER NOT NULL,
  source_count INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS bible_sources (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id INTEGER NOT NULL REFERENCES bible_items(id),
  source_uri TEXT NOT NULL,
  authority TEXT NOT NULL,
  status TEXT NOT NULL,
  detail TEXT
);
CREATE INDEX IF NOT EXISTS bible_sources_item ON bible_sources(item_id);
CREATE INDEX IF NOT EXISTS bible_sources_uri ON bible_sources(source_uri);
CREATE TABLE IF NOT EXISTS bible_meta (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
"""


def create_fts(con: sqlite3.Connection) -> None:
    con.execute("DROP TABLE IF EXISTS bible_fts")
    con.execute(
        "CREATE VIRTUAL TABLE bible_fts USING fts5("
        "title, status, authority, source_uri, cuerpo, "
        "content='', detail=column, tokenize='unicode61 remove_diacritics 2')"
    )


def create_schema(con: sqlite3.Connection, with_fts: bool = True) -> None:
    con.executescript(SCHEMA)
    if with_fts:
        create_fts(con)


def fts_insert(con: sqlite3.Connection, item_id: int, title: str, status: str,
               authority: str, source_uri: str, body: str) -> None:
    con.execute(
        "INSERT INTO bible_fts(rowid, title, status, authority, source_uri, cuerpo) VALUES (?,?,?,?,?,?)",
        (item_id, title, status, authority, source_uri, body),
    )


def read_text(path: Path, max_bytes: int = 12_000_000) -> str | None:
    try:
        if path.stat().st_size > max_bytes:
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def iter_files(base: Path, exts: set[str], limit: int | None = None) -> Iterator[Path]:
    if not base.exists():
        return
    n = 0
    for path in sorted(base.rglob("*")):
        if path.is_file() and path.suffix.lower() in exts:
            yield path
            n += 1
            if limit and n >= limit:
                return


def rel_uri(path: Path, root: Path | None, prefix: str) -> str:
    """Procedencia legible sin rutas locales."""
    if root:
        try:
            rel = path.resolve().relative_to(root.resolve()).as_posix()
            rel = re.sub(r"^01-proyecto/btm-completo/", "", rel)
            rel = re.sub(r"^07-archivo/versiones/Braviestale-unificado/", "archivo/", rel)
            return rel
        except ValueError:
            pass
    return f"{prefix}/{slugish(path.stem)}"


def record(title: str, body: str, kind: str, authority: str, status_default: str,
           source_uri: str, detail: str = "") -> dict[str, Any] | None:
    body = sanitize(body)
    body = enquote(body, max_chars=400_000)
    if len(body.strip()) < 40:
        return None
    title = sanitize(title).strip() or "Sin título"
    source_uri = sanitize(source_uri).strip()
    hits = secret_hits(body + "\n" + source_uri + "\n" + title)
    if hits:
        raise ValueError(f"Fuga de datos en {source_uri}: {', '.join(hits)}")
    return {
        "kind": kind,
        "title": title,
        "status": detect_status(body, status_default),
        "authority": authority,
        "body": body,
        "source_uri": source_uri,
        "detail": sanitize(detail)[:300],
    }


def iter_root_files(root: Path) -> Iterator[dict[str, Any]]:
    for key, default_status, authority, exts, prefix in (
        ("lore", "DOCUMENTADO", "Documentación JH", TEXT_EXTS, "jh/docs/wiki_lore"),
        ("game", "DOCUMENTADO", "Código del juego", TEXT_EXTS, "jh/game"),
        ("verificada", "HISTÓRICO", "Archivo verificado", TEXT_EXTS, "archivo/wiki-verificada"),
    ):
        base = root / REL[key]
        for path in iter_files(base, exts):
            body = read_text(path)
            if body is None:
                continue
            rec = record(
                path.stem, body, "documento", authority, default_status,
                rel_uri(path, root, prefix),
            )
            if rec:
                yield rec

    agents = root / REL["agents"]
    if agents.is_file():
        body = read_text(agents)
        if body:
            rec = record("AGENTS.md · especificación maestra", body, "especificacion",
                         "Especificación maestra", "DOCUMENTADO", "jh/AGENTS.md")
            if rec:
                yield rec

    assets = root / REL["assets"]
    if assets.is_file():
        body = read_text(assets)
        if body:
            rec = record("Activos, licencias y procedencia", body, "procedencia",
                         "Registro de licencias", "DOCUMENTADO", "proyecto/ACTIVOS-GAME-ASSETS-LICENCIAS.md")
            if rec:
                yield rec


def iter_story(root: Path) -> Iterator[dict[str, Any]]:
    path = root / REL["story"]
    if not path.is_file():
        return
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        for row in con.execute("SELECT id, tema, decision, archivo, linea FROM canon"):
            body = f"Decisión canónica: {row['decision']}\nTema: {row['tema']}"
            rec = record(f"Canon · {row['tema']}", body, "canon", "Base narrativa",
                         "CONFIRMADO", f"narrativa/story.sqlite/canon#{row['id']}",
                         f"archivo={row['archivo']} linea={row['linea']}")
            if rec:
                yield rec
        for row in con.execute("SELECT id, tema, detalle, archivo, linea FROM pendientes"):
            body = f"Pendiente: {row['detalle']}\nTema: {row['tema']}"
            rec = record(f"Pendiente · {row['tema']}", body, "pendiente", "Base narrativa",
                         "PENDIENTE", f"narrativa/story.sqlite/pendientes#{row['id']}",
                         f"archivo={row['archivo']} linea={row['linea']}")
            if rec:
                yield rec
        for row in con.execute("SELECT id, doc_id, titulo, categoria, heading, cuerpo, estado, claves FROM chunks"):
            body = f"#{row['heading'] or row['titulo']}\n{row['cuerpo']}\nClaves: {row['claves']}"
            status_map = {"canon": "CONFIRMADO", "pendiente": "PENDIENTE", "historico": "HISTÓRICO"}
            status = status_map.get(norm(row["estado"] or ""), "DOCUMENTADO")
            rec = record(row["heading"] or row["titulo"] or "Fragmento", body, "fragmento",
                         "Base narrativa", status,
                         f"narrativa/story.sqlite/docs/{slugish(str(row['doc_id'] or ''))}#{row['id']}",
                         f"categoria={row['categoria']}")
            if rec:
                yield rec
        for row in con.execute("SELECT id, slug, nombre, rol, don, arma, personalidad, estado FROM personajes"):
            body = "\n".join(
                f"{k}: {row[k]}" for k in ("nombre", "rol", "don", "arma", "personalidad", "estado")
                if row[k]
            )
            rec = record(row["nombre"] or row["slug"], body, "personaje", "Base narrativa",
                         "DOCUMENTADO", f"narrativa/story.sqlite/personajes#{row['id']}",
                         f"slug={row['slug']}")
            if rec:
                yield rec
    finally:
        con.close()


def iter_indice(root: Path) -> Iterator[dict[str, Any]]:
    path = root / REL["indice"]
    if not path.is_file():
        return
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        for row in con.execute(
            "SELECT id, fuente, tipo, id_origen, fecha, rol, titulo, contenido, ruta, hash FROM hermes_items"
        ):
            body = row["contenido"] or ""
            rec = record(
                row["titulo"] or f"{row['tipo']} {row['id']}", body,
                slugish(row["tipo"] or "registro"), "Registro de agente", "DOCUMENTADO",
                f"indice/hermes_items#{row['id']}",
                f"fuente={row['fuente']} rol={row['rol']} fecha={row['fecha']} id_origen={row['id_origen']}",
            )
            if rec:
                yield rec
        for row in con.execute("SELECT path, line, body FROM chunks"):
            rec = record(
                f"Fragmento índice · {row['line']}", row["body"] or "", "fragmento",
                "Índice de agente", "DOCUMENTADO", f"indice/chunks#{row['line']}",
            )
            if rec:
                yield rec
    finally:
        con.close()


def iter_extra_dir(env_key: str, prefix: str, authority: str, status: str,
                   only_braviestale: bool = False) -> Iterator[dict[str, Any]]:
    raw = os.environ.get(env_key, "")
    if not raw:
        return
    base = Path(raw).expanduser()
    if not base.is_dir():
        return
    for path in iter_files(base, TEXT_EXTS, limit=600 if only_braviestale else None):
        body = read_text(path)
        if body is None:
            continue
        if only_braviestale and "braviestale" not in norm(body[:8000]):
            continue
        rec = record(path.stem, body, "documento", authority, status,
                     f"{prefix}/{slugish(path.name)}")
        if rec:
            yield rec


def iter_wiki_articles(existing_con: sqlite3.Connection | None = None) -> Iterator[dict[str, Any]]:
    if not WIKI_DB_PATH.is_file() and existing_con is None:
        return
    own_con = existing_con is None
    con = sqlite3.connect(f"file:{WIKI_DB_PATH}?mode=ro", uri=True) if own_con else existing_con
    con.row_factory = sqlite3.Row
    try:
        for row in con.execute(
            "SELECT slug, title, subtitle, summary, content_markdown, tags, updated_at FROM articles"
        ):
            body = "\n".join(
                part for part in (row["summary"], row["content_markdown"], row["tags"]) if part
            )
            rec = record(
                row["title"], body, "articulo", "Wiki publicada", "CONFIRMADO",
                f"wiki/articulos/{row['slug']}",
                f"subtitulo={row['subtitle']} actualizado={row['updated_at']}",
            )
            if rec:
                yield rec
    finally:
        if own_con:
            con.close()


def all_records(wiki_con: sqlite3.Connection | None = None) -> Iterator[dict[str, Any]]:
    root_raw = os.environ.get("BRAVIESTALE_ROOT", "")
    root = Path(root_raw).expanduser() if root_raw else None
    if root and root.is_dir():
        yield from iter_root_files(root)
        yield from iter_story(root)
        yield from iter_indice(root)
    else:
        print("Aviso: BRAVIESTALE_ROOT no apunta a un directorio; se omiten fuentes del disco.", file=sys.stderr)
    yield from iter_extra_dir("BRAVIESTALE_SESIONES", "sesiones", "Borrador de sesión", "PROPUESTA")
    yield from iter_extra_dir("BRAVIESTALE_SKILLS", "skills", "Referencia de skill", "DOCUMENTADO",
                              only_braviestale=True)
    yield from iter_wiki_articles(wiki_con)


NOTA_CONFLICTO_MIASMA = (
    "CONFLICTO CANÓNICO 29-11-2026: texto de la wiki publicada el 25-11 que describe seis principios "
    "con Miasma como Don. El registro autoral 28-11-2026 confirma cinco Dones —Luz, Fuego, Agua, "
    "Tierra y Viento— y que Miasma no es un Don recibible. Se conserva como HISTÓRICO; no se usa "
    "para redefinir canon. Ver registro_autoral_20261128_deidades_ciclo_y_fases.md y mundo/cosmologia.md."
)
NOTA_CONFLICTO_SOMBRA = (
    "CONFLICTO CANÓNICO 29-11-2026: la doctrina 'Seis Dones: Fuego, Agua, Tierra, Aire, Luz y Sombra' "
    "procede del diálogo de juego y de registros de agente. El canon 27-11 confirma que Sombra no "
    "tiene deidad ni añade sexta afinidad, y el canon 28-11 confirma cinco deidades. Se conserva como "
    "PENDIENTE; no se usa para redefinir canon. Ver registro_autoral_20261127_ysolda_sombra.md y "
    "registro_autoral_20261128_deidades_ciclo_y_fases.md."
)
SEIS_DONES_RE = re.compile(
    r"Seis Dones:\s*Fuego,\s*Agua,\s*Tierra,\s*Aire,\s*Luz y Sombra", re.I)
NOTA_URI = "nota:conflicto-dones-20261129"


def annotate_conflictos(con: sqlite3.Connection) -> int:
    """Marca las fuentes de la doctrina obsoleta sin borrarlas ni reescribir canon."""
    anotados = 0
    objetivos: list[tuple[int, str, str, str]] = []
    viejo = con.execute(
        "SELECT id,status FROM bible_items WHERE title='Los Dones y Afinidades Elementales'").fetchone()
    if viejo:
        objetivos.append((viejo[0], "HISTÓRICO", NOTA_CONFLICTO_MIASMA, viejo[1]))
    for item_id, estado, blob in con.execute(
            "SELECT id,status,content_zlib FROM bible_items WHERE status='CONFIRMADO'"):
        cuerpo = zlib.decompress(blob).decode("utf-8", "replace")
        if SEIS_DONES_RE.search(cuerpo):
            objetivos.append((item_id, "PENDIENTE", NOTA_CONFLICTO_SOMBRA, estado))
    for item_id, estado, nota, anterior in objetivos:
        con.execute("UPDATE bible_items SET status=? WHERE id=?", (estado, item_id))
        existe = con.execute(
            "SELECT 1 FROM bible_sources WHERE item_id=? AND source_uri=?",
            (item_id, NOTA_URI)).fetchone()
        if not existe:
            con.execute(
                "INSERT INTO bible_sources(item_id,source_uri,authority,status,detail) "
                "VALUES (?,?,'Auditoría 29-11-2026','PENDIENTE',?)",
                (item_id, NOTA_URI, nota))
        anotados += 1
    # Se reconstruye el FTS: en la copia pública el índice se creó con
    # source_uri vacío, así que borrar filas sueltas no es fiable.
    create_fts(con)
    for item_id, titulo, estado, autoridad, blob, uri in con.execute(
            "SELECT i.id,i.title,i.status,i.authority,i.content_zlib,"
            "COALESCE((SELECT s.source_uri FROM bible_sources s WHERE s.item_id=i.id ORDER BY s.id LIMIT 1),'') "
            "FROM bible_items i ORDER BY i.id"):
        fts_insert(con, item_id, titulo, estado, autoridad, uri,
                   zlib.decompress(blob).decode("utf-8", "replace"))
    total = con.execute(
        "SELECT COUNT(DISTINCT item_id) FROM bible_sources WHERE source_uri=?", (NOTA_URI,)).fetchone()[0]
    con.execute(
        "INSERT OR REPLACE INTO bible_meta(key,value) VALUES ('canon_conflict_20261129',?)",
        (json.dumps({
            "conflicto": "Doctrina de seis Dones (Miasma/Sombra) frente al registro autoral 28-11",
            "canon_vigente": "Cinco Dones: Luz, Fuego, Agua, Tierra y Viento",
            "items_anotados": total,
            "reglas": "HISTÓRICO/PENDIENTE; conservado como procedencia, no como canon",
            "fuentes": [
                "docs/wiki_lore/registro_autoral_20261128_deidades_ciclo_y_fases.md:11-13",
                "docs/wiki_lore/mundo/cosmologia.md:56-64",
                "docs/wiki_lore/registro_autoral_20261127_ysolda_sombra.md:32-47",
                "game/29_examen_aldric.rpy:5,101,105",
            ],
        }, ensure_ascii=False),))
    con.execute(
        "INSERT OR REPLACE INTO bible_meta(key,value) VALUES ('decisiones_autor_20261129',?)",
        (json.dumps({
            "fuente": "Decisión del autor (Gerardo), 29-11-2026",
            "alcance": "Precisiones sobre P03, P06, P07, P08, P11, P12 y P13",
            "decisiones": [
                "P03: Destigio es una entidad singular colectiva; «destigios» fue error de escritura",
                "P06: Doran es el nombre anterior de Dorian; no es el protagonista ni transfiere su Don a Kael",
                "P07: Elyra tiene Viento; Sable es ex-Sombra y no tiene actualmente ese Don",
                "P08: Héctor está vivo; Dorian lo encuentra en un bar de Extenia",
                "P11: las apuestas solo tienen interés en Aldenbrock; en la Ciudadela se conservan en el código",
                "P12: tras Extenia Destigio va al Continente Olvidado; no hay regreso a la Ciudadela para pelear",
                "P13: Lumensia y Quazelia son continentes bastante pequeños; grafía Lumensia",
            ],
            "regla": "Se registran como CONFIRMADO en content/; no se usa esta biblia para redefinir canon",
        }, ensure_ascii=False),))
    return anotados


def cmd_annotate(args: argparse.Namespace) -> int:
    con = sqlite3.connect(DB_PATH, isolation_level=None)
    try:
        con.execute("BEGIN")
        n = annotate_conflictos(con)
        con.commit()
        print(json.dumps({"items_anotados": n}, ensure_ascii=False))
    finally:
        con.close()
    return 0


def cmd_ingest(args: argparse.Namespace) -> int:
    con = sqlite3.connect(DB_PATH, isolation_level=None)
    wiki_con = sqlite3.connect(f"file:{WIKI_DB_PATH}?mode=ro", uri=True)
    wiki_con.row_factory = sqlite3.Row
    try:
        create_schema(con)
        con.execute("BEGIN")
        con.execute("DELETE FROM bible_sources")
        con.execute("DELETE FROM bible_items")
        con.execute("DELETE FROM bible_meta")
        con.execute("DELETE FROM sqlite_sequence WHERE name IN ('bible_items','bible_sources')")

        seen: dict[str, int] = {}
        n_items = n_sources = n_dupes = 0
        for rec in all_records(wiki_con):
            digest = hashlib.sha256(rec["body"].encode("utf-8")).hexdigest()
            if digest in seen:
                item_id = seen[digest]
                n_dupes += 1
            else:
                cur = con.execute(
                    "INSERT INTO bible_items(kind,title,status,authority,content_hash,content_zlib,char_count,source_count) "
                    "VALUES (?,?,?,?,?,?,?,1)",
                    (rec["kind"], rec["title"], rec["status"], rec["authority"], digest,
                     zlib.compress(rec["body"].encode("utf-8"), 6), len(rec["body"])),
                )
                item_id = int(cur.lastrowid)
                seen[digest] = item_id
                fts_insert(con, item_id, rec["title"], rec["status"], rec["authority"],
                           rec["source_uri"], rec["body"])
                n_items += 1
            con.execute(
                "INSERT INTO bible_sources(item_id,source_uri,authority,status,detail) VALUES (?,?,?,?,?)",
                (item_id, rec["source_uri"], rec["authority"], rec["status"], rec["detail"]),
            )
            n_sources += 1
            if n_sources % 3000 == 0:
                con.commit()
                con.execute("BEGIN")
        # Ajusta source_count exacto (el contador anterior salta cuando hay duplicados).
        con.execute(
            "UPDATE bible_items SET source_count = (SELECT COUNT(*) FROM bible_sources s WHERE s.item_id = bible_items.id)"
        )
        meta = {
            "version": "1.0",
            "items": str(n_items),
            "sources": str(n_sources),
            "duplicates_merged": str(n_dupes),
            "ingest_note": "Datos privados redactados; procedencia registrada como URI relativa.",
        }
        for k, v in meta.items():
            con.execute("INSERT INTO bible_meta(key,value) VALUES (?,?)", (k, v))
        meta["conflictos_anotados"] = str(annotate_conflictos(con))
        con.commit()
        con.execute("VACUUM")
        print(json.dumps(meta, ensure_ascii=False, indent=2))
    except Exception:
        con.rollback()
        raise
    finally:
        wiki_con.close()
        con.close()
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    try:
        out: dict[str, Any] = {}
        for label, sql in (
            ("por_estado", "SELECT status, COUNT(*) FROM bible_items GROUP BY status ORDER BY 2 DESC"),
            ("por_tipo", "SELECT kind, COUNT(*) FROM bible_items GROUP BY kind ORDER BY 2 DESC"),
            ("por_autoridad", "SELECT authority, COUNT(*) FROM bible_items GROUP BY authority ORDER BY 2 DESC"),
            ("por_fuente", "SELECT source_uri, COUNT(*) FROM bible_sources GROUP BY source_uri ORDER BY 2 DESC LIMIT 15"),
        ):
            out[label] = [list(r) for r in con.execute(sql)]
        out["totales"] = {
            "items": con.execute("SELECT COUNT(*) FROM bible_items").fetchone()[0],
            "fuentes": con.execute("SELECT COUNT(*) FROM bible_sources").fetchone()[0],
            "caracteres": con.execute("SELECT SUM(char_count) FROM bible_items").fetchone()[0],
            "bytes_comprimidos": con.execute("SELECT SUM(LENGTH(content_zlib)) FROM bible_items").fetchone()[0],
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
    finally:
        con.close()
    return 0


def fts_query(q: str) -> str:
    words = re.findall(r"\w+", q, re.UNICODE)
    if not words:
        return ""
    return " AND ".join(f"{w}*" for w in words[:8])


def snippet(body: str, q: str, width: int = 220) -> str:
    words = [norm(w) for w in re.findall(r"\w+", q, re.UNICODE) if len(w) > 2]
    if not words:
        return body[:width]
    flat = norm(body)
    pos = min((flat.find(w) for w in words if flat.find(w) >= 0), default=-1)
    if pos < 0:
        return body[:width]
    start = max(0, pos - width // 3)
    end = min(len(body), start + width)
    return ("…" if start else "") + body[start:end].replace("\n", " ") + ("…" if end < len(body) else "")


def search_rows(con: sqlite3.Connection, q: str, limit: int, status: str | None) -> list[dict[str, Any]]:
    query = fts_query(q)
    if not query:
        return []
    sql = """
        SELECT b.id, b.title, b.kind, b.status, b.authority, b.content_hash,
               s.source_uri, snippet(b.content_zlib, ?) AS frag, rank
        FROM bible_fts f
        JOIN bible_items b ON b.id = f.rowid
        JOIN bible_sources s ON s.item_id = b.id
        WHERE bible_fts MATCH ?
    """
    params: list[Any] = [q, query]
    if status:
        sql += " AND b.status = ?"
        params.append(status.upper())
    sql += " ORDER BY rank LIMIT ?"
    params.append(limit * 4)
    con.create_function("snippet", 2, lambda blob, query: snippet(zlib.decompress(blob).decode("utf-8", "replace"), query))
    rows: list[dict[str, Any]] = []
    seen: set[int] = set()
    for r in con.execute(sql, params):
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        rows.append(dict(r))
        if len(rows) >= limit:
            break
    return rows


def cmd_search(args: argparse.Namespace) -> int:
    con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        rows = search_rows(con, args.query, args.limit, args.status)
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
        else:
            for r in rows:
                print(f"[{r['id']}] {r['status']} · {r['title']}")
                print(f"    {r['authority']} · {r['source_uri']}")
                print(f"    {r['frag']}")
    finally:
        con.close()
    return 0


def cmd_get(args: argparse.Namespace) -> int:
    con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        row = con.execute("SELECT * FROM bible_items WHERE id = ?", (args.id,)).fetchone()
        if not row:
            print("No existe ese id", file=sys.stderr)
            return 1
        sources = [r[0] for r in con.execute(
            "SELECT source_uri FROM bible_sources WHERE item_id = ? ORDER BY source_uri", (args.id,)
        )]
        print(f"# {row['title']}\n")
        print(f"estado: {row['status']} | tipo: {row['kind']} | autoridad: {row['authority']}")
        print("fuentes: " + ", ".join(sources) + "\n")
        print(zlib.decompress(row["content_zlib"]).decode("utf-8", "replace"))
    finally:
        con.close()
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    src = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    dst = sqlite3.connect(out)
    try:
        create_schema(dst)
        dst.execute("BEGIN")
        # La exportación se regenera: no puede acumular filas de una versión previa.
        dst.execute("DELETE FROM bible_sources")
        dst.execute("DELETE FROM bible_items")
        dst.execute("DELETE FROM bible_meta")
        dst.execute("DELETE FROM sqlite_sequence WHERE name IN ('bible_items','bible_sources')")
        for row in src.execute("SELECT * FROM bible_items ORDER BY id"):
            dst.execute(
                "INSERT INTO bible_items(id,kind,title,status,authority,content_hash,content_zlib,char_count,source_count,created_at) "
                "VALUES (?,?,?,?,?,?,?,?,?,?)", row,
            )
            body = zlib.decompress(row[6]).decode("utf-8", "replace")
            uri = src.execute(
                "SELECT source_uri FROM bible_sources WHERE item_id=? ORDER BY id LIMIT 1",
                (row[0],)).fetchone()
            fts_insert(dst, row[0], row[2], row[3], row[4], uri[0] if uri else "", body)
        for row in src.execute("SELECT * FROM bible_sources ORDER BY id"):
            dst.execute(
                "INSERT INTO bible_sources(id,item_id,source_uri,authority,status,detail) VALUES (?,?,?,?,?,?)", row,
            )
        for row in src.execute("SELECT key,value FROM bible_meta"):
            dst.execute("INSERT OR REPLACE INTO bible_meta(key,value) VALUES (?,?)", row)
        dst.execute("INSERT OR REPLACE INTO bible_meta(key,value) VALUES ('exported_at', CURRENT_TIMESTAMP)")
        dst.commit()

        # Verificación final: ninguna fila exportada puede contener datos privados.
        leaks: list[str] = []
        for (blob,) in dst.execute("SELECT content_zlib FROM bible_items"):
            text = zlib.decompress(blob).decode("utf-8", "replace")
            if secret_hits(text):
                leaks.append("contenido")
                break
        for (uri,) in dst.execute("SELECT source_uri FROM bible_sources"):
            if secret_hits(uri or ""):
                leaks.append("procedencia")
                break
        if leaks:
            out.unlink(missing_ok=True)
            print(f"Exportación abortada: quedan datos privados en {leaks}", file=sys.stderr)
            return 2
        size = out.stat().st_size
        print(json.dumps({"export": str(out.relative_to(REPO)) if out.is_relative_to(REPO) else str(out),
                          "bytes": size, "items": dst.execute("SELECT COUNT(*) FROM bible_items").fetchone()[0]},
                         ensure_ascii=False, indent=2))
    finally:
        src.close()
        dst.close()
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Biblia única de Braviestale")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("ingest", help="reconstruye la biblia desde las fuentes")
    sub.add_parser("annotate", help="anota el conflicto de los Dones sin reingestar")
    sub.add_parser("stats", help="resumen de la biblia")
    s = sub.add_parser("search", help="busca en toda la biblia")
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=10)
    s.add_argument("--status", choices=sorted(STATUS))
    s.add_argument("--json", action="store_true")
    g = sub.add_parser("get", help="lee el texto íntegro de un item")
    g.add_argument("id", type=int)
    e = sub.add_parser("export", help="exporta una copia pública sanitizada")
    e.add_argument("--out", default="data/biblia-publica.sqlite")

    args = p.parse_args()
    return {
        "ingest": cmd_ingest, "annotate": cmd_annotate, "stats": cmd_stats, "search": cmd_search,
        "get": cmd_get, "export": cmd_export,
    }[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
