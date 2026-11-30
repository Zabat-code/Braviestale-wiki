#!/usr/bin/env python3
"""Infraestructura bilingüe ES/EN de la wiki, sin traducción automática.

Los artículos en inglés viven en ``content/i18n/en/<slug>.md`` y se crean como
andamio: mismo título, resumen y cuerpo que el artículo español, con
``translation_status: pending``. Ningún proceso de este módulo inventa una
traducción; los lotes de traducción sustituyen el contenido y marcan el estado
como ``reviewed`` cuando termina la revisión.

Uso::

    python3 scripts/i18n.py --generate          # crea solo los archivos que faltan
    python3 scripts/i18n.py --status            # recuento por translation_status
    python3 scripts/i18n.py --status --content /tmp/content
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONTENT = ROOT / "content"
EN_RELATIVE = Path("i18n") / "en"
SLUG_RE = re.compile(r"^[a-z0-9-]+$")

# Etiquetas de canon: se conservan literalmente en español aunque el campo
# inglés propuesto diga otra cosa. La UI pública usa las equivalentes fijas.
CANON_LABELS = frozenset({
    "CONFIRMADO", "DOCUMENTADO", "HISTÓRICO", "PROPUESTA", "PENDIENTE", "NO CANON",
})
VALID_STATUSES = ("pending", "reviewed")


def ruta_directorio(content=None):
    base = Path(content) if content is not None else DEFAULT_CONTENT
    return base / EN_RELATIVE


def ruta_ingles(slug, content=None):
    if not isinstance(slug, str) or not SLUG_RE.match(slug):
        return None
    return ruta_directorio(content) / f"{slug}.md"


def leer_frontmatter(ruta):
    """Lee el frontmatter sencillo de un artículo sin depender de build.py."""
    texto = ruta.read_text(encoding="utf-8")
    if not texto.startswith("---\n"):
        raise ValueError(f"{ruta}: empieza sin frontmatter '---'")
    fin = texto.find("\n---\n", 4)
    if fin < 0:
        raise ValueError(f"{ruta}: falta la segunda línea '---' del frontmatter")
    meta = {}
    for linea in texto[4:fin].split("\n"):
        if ":" not in linea:
            continue
        clave, crudo = linea.split(":", 1)
        crudo = crudo.strip()
        try:
            meta[clave.strip()] = json.loads(crudo)
        except (ValueError, TypeError):
            meta[clave.strip()] = crudo.strip('"')
    return meta, texto[fin + 5:]


def _leer(slug, content=None):
    ruta = ruta_ingles(slug, content)
    if ruta is None or not ruta.is_file():
        return None
    meta, cuerpo = leer_frontmatter(ruta)
    estado = meta.get("translation_status")
    if estado not in VALID_STATUSES:
        # No silenciamos un valor mal escrito por un trabajador de traducción:
        # "Reviewed", "reviewed " etc. deben verse en la salida del build.
        print(f"i18n.py: aviso: {ruta}: translation_status desconocido {estado!r}; "
              "se trata como 'pending'", file=sys.stderr)
        estado = "pending"
    return {
        "slug": slug,
        "title": str(meta.get("title") or ""),
        "summary": str(meta.get("summary") or ""),
        "translation_status": estado,
        "body": cuerpo,
    }


def load_english_article(slug: str) -> dict | None:
    """Devuelve frontmatter + ``body`` del artículo EN, o ``None`` si falta."""
    return _leer(slug, DEFAULT_CONTENT)


def load_english_article_from(slug: str, content) -> dict | None:
    """Variante con raíz de contenido explícita (la usan los builds temporales)."""
    return _leer(slug, content)


def translate_field(par: dict, lang: str) -> str:
    """Elige el campo del idioma pidiendo prestado el valor ES si no hay EN.

    Las etiquetas de canon nunca se reescriben: forman parte del vocabulario
    controlado de la wiki y se mantienen tal cual en ambos idiomas.
    """
    es = str((par or {}).get("es") or "")
    en = (par or {}).get("en")
    if es.strip() in CANON_LABELS or (isinstance(en, str) and en.strip() in CANON_LABELS):
        return es
    if lang == "en" and isinstance(en, str) and en.strip():
        return en
    return es


def list_english_slugs(content=None):
    directorio = ruta_directorio(content)
    if not directorio.is_dir():
        return []
    return sorted(archivo.stem for archivo in directorio.glob("*.md"))


def status_report(content=None):
    """Recuento de ``translation_status`` de los archivos EN existentes."""
    informe = {estado: 0 for estado in VALID_STATUSES}
    informe["total"] = 0
    for slug in list_english_slugs(content):
        articulo = _leer(slug, content)
        estado = articulo["translation_status"] if articulo else "pending"
        informe[estado] += 1
        informe["total"] += 1
    return informe


def _slugs_espanoles(content):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from build import recoger_contenido  # importación diferida: build.py importa i18n

    return recoger_contenido(Path(content))["articulos"]


def generate(content=None):
    """Crea un andamio EN por slug; nunca sobrescribe un archivo existente."""
    base = Path(content) if content is not None else DEFAULT_CONTENT
    articulos = _slugs_espanoles(base)
    directorio = ruta_directorio(base)
    directorio.mkdir(parents=True, exist_ok=True)
    creados = omitidos = 0
    for slug, articulo in sorted(articulos.items()):
        destino = directorio / f"{slug}.md"
        if destino.exists():
            omitidos += 1
            continue
        cuerpo = articulo["content_markdown"]
        if not cuerpo.startswith("\n"):
            cuerpo = "\n" + cuerpo
        texto = (
            "---\n"
            f"slug: {slug}\n"
            f"title: {json.dumps(articulo['title'], ensure_ascii=False)}\n"
            f"summary: {json.dumps(articulo['summary'], ensure_ascii=False)}\n"
            "translation_status: pending\n"
            "---\n" + cuerpo
        )
        destino.write_text(texto, encoding="utf-8")
        creados += 1
    print(f"i18n.py --generate: creados {creados}, omitidos {omitidos}")
    return 0


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--content", type=Path, default=None,
                   help="raíz de content/ (por defecto WIKI_CONTENT_PATH o content/)")
    p.add_argument("--generate", action="store_true",
                   help="crea los andamios EN que falten, sin sobrescribir los existentes")
    p.add_argument("--status", action="store_true",
                   help="imprime el recuento de artículos por translation_status")
    args = p.parse_args(argv)
    if args.generate == args.status:
        p.error("usa --generate o --status (no ambos, ni ninguno)")
    if args.content is None:
        args.content = Path(os.environ.get("WIKI_CONTENT_PATH") or DEFAULT_CONTENT)
    return args


def main(argv=None):
    args = parse_args(argv)
    try:
        if args.generate:
            return generate(args.content)
        informe = status_report(args.content)
        for estado in VALID_STATUSES:
            print(f"{estado}: {informe[estado]}")
        print(f"total: {informe['total']}")
        return 0
    except (OSError, ValueError) as exc:
        print(f"i18n.py: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
