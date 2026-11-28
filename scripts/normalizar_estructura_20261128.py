#!/usr/bin/env python3
"""Normalización estructural de la wiki: infobox, procedencia e índice.

Idempotente: crea un backup con marca de tiempo en cada ejecución, aplica todos
los cambios en una sola transacción y reescribe FTS solo para los artículos
modificados. No inventa canon: solo cambia la forma de las citas y la
presentación de la ficha.
"""
from __future__ import annotations

import json
import re
import shutil
import sqlite3
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "braviestale_wiki.db"
BACKUPS = ROOT / "data" / "backups"

# Citas internas legibles para el lector. La línea se elimina, el documento queda.
DOC_NAMES = {
    "CANON_CONFIRMADO": "Canon confirmado",
    "vecinos_arte_20261031": "Vecinos, arte y autoridad (31-10)",
    "guardias_y_arte_20261031": "Guardias y arte (31-10)",
    "registro_autoral_20261031": "Registro autoral del 31-10",
    "matriz_npc_y_dialogos_20261031": "Matriz de NPC y diálogos (31-10)",
    "encargos_culinarios": "Encargos culinarios",
    "EVOLUCION_AUTOR": "Evolución del autor",
    "RESOLUCIONES": "Resoluciones del autor",
    "ENTREGA": "Entrega de voces",
}

IMAGE_NAMES = {
    "soldado_ciudadela_rubio_alto.webp": "sprite del guardia rubio",
    "soldado_ciudadela_corpulento.webp": "sprite del guardia corpulento",
    "BG_CANONICO_CIUDADELA_PLAZA_DIA.png": "fondo canónico de la plaza de Ciudadela de día",
    "images/enemigos/lucyfer-fase3.webp": "recurso técnico de Lucyfer",
    "lucyfer-fase3.webp": "recurso técnico de Lucyfer",
}

FORBIDDEN_LABELS = {
    "id", "codigo", "fuente", "fuentes", "arco de desarrollo", "arcodedesarrollo",
}

PATH_RE = re.compile(
    r"(?<![\w/.-])(?:(?:docs|game|jh)/)?[\w.-]+(?:/[\w.-]+)*:\d+(?:-\d+)?(?![\w])"
)
IMAGE_RE = re.compile(r"[\w./-]+\.(?:webp|png|jpg)\b", re.I)


def sin_tildes(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )


def nombre_documento(ruta: str) -> str:
    limpio = ruta.replace("\\", "/")
    if limpio.endswith(".rpy"):
        return "Guion " + Path(limpio).stem
    for clave, nombre in DOC_NAMES.items():
        if clave in limpio:
            return nombre
    stem = Path(limpio).stem
    return stem.replace("_", " ").strip().title()


def normalizar_texto(texto: str, titulo: str) -> str:
    lineas = texto.split("\n")

    # Un único H1: el renderizador ya pone el título; el markdown sobra.
    if lineas and lineas[0].strip() == f"# {titulo.strip()}":
        lineas = lineas[1:]
        while lineas and not lineas[0].strip():
            lineas.pop(0)

    # El índice lo genera la app a partir de las cabeceras reales.
    lineas = [ln for ln in lineas if not ln.strip().startswith("**Índice:**")]

    texto = "\n".join(lineas)

    def reemplazar_cita(m: re.Match) -> str:
        return nombre_documento(m.group(0).rsplit(":", 1)[0])

    texto = PATH_RE.sub(reemplazar_cita, texto)

    def reemplazar_imagen(m: re.Match) -> str:
        completo = m.group(0)
        for clave, nombre in IMAGE_NAMES.items():
            if completo.endswith(clave):
                return nombre
        return "recurso gráfico"

    texto = IMAGE_RE.sub(reemplazar_imagen, texto)

    # Un solo aviso de spoilers, y al principio del cuerpo.
    aviso = [ln for ln in texto.split("\n") if ln.startswith("> **Aviso:")]
    if aviso:
        texto = "\n".join(ln for ln in texto.split("\n") if not ln.startswith("> **Aviso:"))
        texto = aviso[0] + "\n\n" + texto.lstrip("\n")

    return texto.strip() + "\n"


def normalizar_infobox(raw: str | None) -> tuple[str | None, bool]:
    if not raw:
        return raw, False
    try:
        info = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return raw, False
    attrs = info.get("attributes")
    if not isinstance(attrs, list):
        return raw, False
    nuevos = []
    for attr in attrs:
        label = str(attr.get("label", ""))
        normal = sin_tildes(label).strip().lower().replace("  ", " ")
        if normal in FORBIDDEN_LABELS:
            continue
        nuevos.append(attr)
    if len(nuevos) == len(attrs):
        return raw, False
    info["attributes"] = nuevos
    return json.dumps(info, ensure_ascii=False, indent=2), True


def main() -> int:
    if not DB.exists():
        print(f"No existe la base: {DB}", file=sys.stderr)
        return 1

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    BACKUPS.mkdir(parents=True, exist_ok=True)
    backup = BACKUPS / f"braviestale_wiki.db.pre-normalizacion-{stamp}"
    shutil.copy2(DB, backup)
    print(f"Backup: {backup}")

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("BEGIN")
        filas = conn.execute(
            "SELECT slug,title,content_markdown,infobox_json FROM articles"
        ).fetchall()
        cambios: list[str] = []
        quitar_atributos: list[str] = []
        citas = 0
        imagenes = 0

        for fila in filas:
            slug = fila["slug"]
            texto = fila["content_markdown"] or ""
            nuevo_texto = normalizar_texto(texto, fila["title"] or "")
            citas += len(PATH_RE.findall(texto))
            imagenes += len(IMAGE_RE.findall(texto))

            infobox, cambio_info = normalizar_infobox(fila["infobox_json"])
            if cambio_info:
                quitar_atributos.append(slug)

            if nuevo_texto != texto or cambio_info:
                conn.execute(
                    "UPDATE articles SET content_markdown=?, infobox_json=? WHERE slug=?",
                    (nuevo_texto, infobox, slug),
                )
                conn.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
                fila_actual = conn.execute(
                    "SELECT title,subtitle,summary,content_markdown,tags FROM articles WHERE slug=?",
                    (slug,),
                ).fetchone()
                conn.execute(
                    "INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags) "
                    "VALUES (?,?,?,?,?,?)",
                    (slug,) + tuple(fila_actual),
                )
                cambios.append(slug)

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    print(f"Artículos modificados: {len(cambios)}")
    print(f"Infoboxes limpios: {len(quitar_atributos)} -> {', '.join(quitar_atributos)}")
    print(f"Citas archivo:línea encontradas: {citas}")
    print(f"Nombres de imagen encontrados: {imagenes}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
