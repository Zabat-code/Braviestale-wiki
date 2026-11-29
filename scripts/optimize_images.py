#!/usr/bin/env python3
"""IMG-01..04: sanea imágenes sin inventar retratos ni regenerar sprites.

Reglas:
  * Los placeholders con texto "PERSONAJE PROVISIONAL" se retiran a
    data/backups/imagenes-descartadas/ y el artículo queda sin imagen.
  * kael.png no se reutiliza en sargento-kael: se documenta la desambiguación.
  * Los PNG en uso se convierten a WebP q85 conservando el canal alfa real.
  * Los huérfanos se retiran a backups (nunca se sirven desde /assets/).
  * Se generan miniaturas de 256 px para las tarjetas.

content/*.md sigue siendo la fuente de verdad: cada cambio se escribe primero
en el frontmatter y después se refleja en la base. Es idempotente.
"""
import hashlib
import json
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

from PIL import Image, UnidentifiedImageError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from limpieza_auditoria import frontmatter, parse_frontmatter  # noqa: E402

DB = ROOT / "data" / "braviestale_wiki.db"
PUBLIC = ROOT / "public"
ASSETS = PUBLIC / "assets"
CONTENT = ROOT / "content"
BACKUP = ROOT / "data" / "backups" / "imagenes-descartadas"
MANIFEST = ROOT / "data" / "image-manifest.json"

# Sprites compartidos deliberadamente por game/data/enemigos.json. No son un
# error de la wiki: el juego usa el mismo sprite para esas variantes.
COMPARTIDAS_APROBADAS = {
    "/assets/avatars/enemies/goblin1.webp",
    "/assets/avatars/enemies/sirena_errante1.webp",
    "/assets/avatars/enemies/manticora_costera1.webp",
    "/assets/avatars/enemies/alraune1.webp",
    "/assets/avatars/enemies/ciclope_mutado1.webp",
}

NOTA_PLACEHOLDER = "Ilustración provisional retirada: sin retrato verificable; se prefiere 'Sin ilustración'."
NOTA_SARGENTO = "Imagen retirada: kael.png retrata a Kael, no al Sargento Kael; no se reutiliza."
NOTA_ILEGIBLE = "Ilustración retirada: el archivo no es una imagen válida; se prefiere 'Sin ilustración'."


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for bloque in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def load_manifest():
    if MANIFEST.is_file():
        datos = json.loads(MANIFEST.read_text(encoding="utf-8"))
    else:
        datos = {}
    datos.setdefault("descartadas", {})
    datos.setdefault("convertidas", {})
    datos.setdefault("verificadas", [])
    datos.setdefault("compartidas_aprobadas", sorted(COMPARTIDAS_APROBADAS))
    datos.setdefault("politica", "WebP q85 con alpha real; miniaturas 256px; sin placeholders visibles")
    return datos


def guardar_manifest(manifest):
    """Escribe el manifiesto tras cada cambio para poder reanudar sin repetir OCR."""
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    temporal = MANIFEST.with_suffix(".json.tmp")
    temporal.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                        encoding="utf-8")
    temporal.replace(MANIFEST)


def iter_assets():
    return sorted(p for p in ASSETS.rglob("*")
                  if p.is_file() and p.suffix.lower() in (".png", ".webp"))


def rel_de(path):
    return "/" + str(path.relative_to(PUBLIC)).replace("\\", "/")


def es_placeholder(path):
    try:
        out = subprocess.run(["tesseract", str(path), "stdout"],
                             capture_output=True, text=True, timeout=30).stdout.upper()
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False
    return "PROVISIONAL" in out or "PERSONAJE PROVISIONAL" in out


def anadir_nota(actual, nota):
    actual = actual or ""
    if nota.strip() in actual:
        return actual
    return (actual.rstrip() + " " + nota).strip()


def escribir_meta(ruta, meta, cuerpo, cat=""):
    """Reescribe un content/*.md conservando el cuerpo y el resto de metadatos."""
    meta = dict(meta)
    info = meta.get("infobox")
    if isinstance(info, dict) and isinstance(info.get("image"), str):
        info["image"] = meta.get("image", "")
    payload = {
        "title": meta.get("title", ""), "subtitle": meta.get("subtitle", ""),
        "category_slug": meta.get("category") or cat, "summary": meta.get("summary", ""),
        "tags": meta.get("tags", ""), "image_path": meta.get("image", ""),
        "status": meta.get("status", ""), "sources": meta.get("sources", ""),
        "internal_id": meta.get("internal_id", ""), "review_note": meta.get("review_note", ""),
        "infobox": meta.get("infobox", {}), "content_markdown": cuerpo,
    }
    ruta.write_text(frontmatter(payload), encoding="utf-8")


def actualizar_articulo(con, registro, imagen, nota=None):
    """Actualiza DB y content/*.md a la vez; imagen=None significa sin imagen."""
    slug, cat, aid = registro["slug"], registro["category_slug"], registro["id"]
    ruta = CONTENT / cat / f"{slug}.md"
    previo = parse_frontmatter(ruta)
    if previo:
        meta, cuerpo = previo
        meta["image"] = imagen or ""
        if nota:
            meta["review_note"] = anadir_nota(meta.get("review_note"), nota)
        escribir_meta(ruta, meta, cuerpo, cat)
    info_db = None
    try:
        info_db = json.loads(registro["infobox_json"] or "{}")
    except (ValueError, TypeError):
        info_db = {}
    if isinstance(info_db, dict) and isinstance(info_db.get("image"), str):
        info_db["image"] = imagen or ""
    review = registro["review_note"]
    if nota:
        review = anadir_nota(review, nota)
    con.execute(
        "UPDATE articles SET image_path=?, review_note=?, infobox_json=? WHERE id=?",
        (imagen, review, json.dumps(info_db, ensure_ascii=False) if info_db else None, aid),
    )


def retirar(con, path, motivo, nota):
    rel = rel_de(path)
    dest = BACKUP / path.relative_to(PUBLIC)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():
        shutil.move(str(path), str(dest))
    filas = con.execute(
        "SELECT id,slug,category_slug,image_path,review_note,infobox_json "
        "FROM articles WHERE image_path=?", (rel,)).fetchall()
    for fila in filas:
        actualizar_articulo(con, fila, None, nota)
    return rel, len(filas), sha256(dest) if dest.is_file() else None


def actualizar_refs(con, vieja, nueva, nota=None):
    """Sustituye una ruta de imagen por otra en DB y en content/*.md."""
    filas = con.execute(
        "SELECT id,slug,category_slug,image_path,review_note,infobox_json "
        "FROM articles WHERE image_path=?", (vieja,)).fetchall()
    for fila in filas:
        actualizar_articulo(con, fila, nueva, nota)
    # La fuente de verdad puede tener la ruta vieja aunque la DB ya esté al día.
    for ruta in CONTENT.rglob("*.md"):
        previo = parse_frontmatter(ruta)
        if not previo:
            continue
        meta, cuerpo = previo
        if meta.get("image") != vieja:
            continue
        meta["image"] = nueva or ""
        if nota:
            meta["review_note"] = anadir_nota(meta.get("review_note"), nota)
        escribir_meta(ruta, meta, cuerpo, meta.get("category", ""))
    return len(filas)


def recuperar_estado(manifest, con):
    """Reanuda una ejecución interrumpida sin repetir OCR ni perder procedencia.

    Caso crítico: el WebP ya existe y el PNG original está en backups, pero la
    DB/content siguen apuntando al PNG. Esa es la firma de una conversión
    interrumpida; hay que reescribir las referencias antes de seguir.
    """
    if BACKUP.is_dir():
        for ruta in sorted(BACKUP.rglob("*")):
            if not ruta.is_file() or ruta.suffix.lower() not in (".png", ".webp"):
                continue
            rel = "/" + str(ruta.relative_to(BACKUP)).replace("\\", "/")
            motivo = "placeholder" if ruta.suffix.lower() == ".webp" else "huérfana"
            if ruta.suffix.lower() == ".png":
                webp = PUBLIC / (rel.lstrip("/")[:-4] + ".webp")
                if webp.is_file():
                    nuevo = rel_de(webp)
                    manifest["convertidas"][rel] = nuevo
                    motivo = "convertida"
                    actualizar_refs(con, rel, nuevo)
            if rel not in manifest["descartadas"]:
                manifest["descartadas"][rel] = {"sha256": sha256(ruta), "motivo": motivo}

    # PNG convertido pero no movido a backups por una interrupción.
    for ruta in iter_assets():
        if ruta.suffix.lower() != ".png":
            continue
        webp = ruta.with_suffix(".webp")
        if not webp.is_file():
            continue
        rel, nuevo = rel_de(ruta), rel_de(webp)
        destino = BACKUP / ruta.relative_to(PUBLIC)
        destino.parent.mkdir(parents=True, exist_ok=True)
        if ruta.is_file():
            shutil.move(str(ruta), str(destino))
        manifest["descartadas"][rel] = {"sha256": sha256(destino), "motivo": "convertida"}
        manifest["convertidas"][rel] = nuevo
        actualizar_refs(con, rel, nuevo)

    # Un WebP convertido ya pasó el OCR en su PNG original: no repetirlo.
    manifest["verificadas"] = sorted(set(manifest["verificadas"]) |
                                     set(manifest["convertidas"].values()))
    guardar_manifest(manifest)


def main():
    manifest = load_manifest()
    BACKUP.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    stats = {"descartadas": 0, "articulos_sin_imagen": 0, "convertidas": 0,
             "huérfanas": 0, "miniaturas": 0, "desambiguadas": 0}
    recuperar_estado(manifest, con)

    # 1. Placeholders detectados por OCR. La lista verificada evita repetir OCR.
    verificadas = set(manifest["verificadas"])
    for path in iter_assets():
        rel = rel_de(path)
        if rel in manifest["descartadas"] or rel in verificadas:
            continue
        if es_placeholder(path):
            _, n, digest = retirar(con, path, "placeholder", NOTA_PLACEHOLDER)
            manifest["descartadas"][rel] = {"sha256": digest, "motivo": "placeholder"}
            stats["descartadas"] += 1
            stats["articulos_sin_imagen"] += n
            con.commit()
        else:
            verificadas.add(rel)
        manifest["verificadas"] = sorted(verificadas)
        guardar_manifest(manifest)

    # 2. Desambiguación explícita: kael.png es de Kael, no del Sargento.
    sargento = con.execute(
        "SELECT id,slug,category_slug,image_path,review_note,infobox_json "
        "FROM articles WHERE slug='sargento-kael'").fetchone()
    if sargento and sargento["image_path"]:
        actualizar_articulo(con, sargento, None, NOTA_SARGENTO)
        stats["desambiguadas"] += 1
        stats["articulos_sin_imagen"] += 1
    con.commit()

    # 3. Convertir los PNG referenciados; retirar los huérfanos.
    usados = {r["image_path"] for r in con.execute(
        "SELECT image_path FROM articles WHERE image_path IS NOT NULL AND image_path<>''")}
    for path in iter_assets():
        if path.suffix.lower() != ".png":
            continue
        rel = rel_de(path)
        destino = path.with_suffix(".webp")
        if rel not in usados and not destino.is_file():
            _, _, digest = retirar(con, path, "huérfana", None)
            manifest["descartadas"][rel] = {"sha256": digest, "motivo": "huérfana"}
            stats["huérfanas"] += 1
            guardar_manifest(manifest)
            con.commit()
            continue
        if not destino.is_file():
            try:
                with Image.open(path) as imagen:
                    rgba = imagen.convert("RGBA")
                    rgba.save(destino, "WEBP", quality=85, method=6, exact=True)
            except (UnidentifiedImageError, OSError):
                _, n, digest = retirar(con, path, "ilegible", NOTA_ILEGIBLE)
                manifest["descartadas"][rel] = {"sha256": digest, "motivo": "ilegible"}
                stats["articulos_sin_imagen"] += n
                guardar_manifest(manifest)
                con.commit()
                continue
        nuevo = rel_de(destino)
        actualizar_refs(con, rel, nuevo)
        destino_backup = BACKUP / path.relative_to(PUBLIC)
        destino_backup.parent.mkdir(parents=True, exist_ok=True)
        if path.is_file():
            shutil.move(str(path), str(destino_backup))
        manifest["convertidas"][rel] = nuevo
        manifest["descartadas"][rel] = {
            "sha256": sha256(destino_backup), "motivo": "convertida"}
        verificadas.add(nuevo)
        stats["convertidas"] += 1
        manifest["verificadas"] = sorted(verificadas)
        guardar_manifest(manifest)
        con.commit()
    con.commit()

    # 4. Miniaturas 256 px para las tarjetas (la ficha usa la imagen completa).
    usados = {r["image_path"] for r in con.execute(
        "SELECT image_path FROM articles WHERE image_path IS NOT NULL AND image_path<>''")}
    for rel in sorted(usados):
        origen = PUBLIC / rel.lstrip("/")
        if not origen.is_file():
            continue
        destino = ASSETS / "thumbs" / Path(rel.lstrip("/")).relative_to("assets")
        destino = destino.with_suffix(".webp")
        if destino.is_file() and destino.stat().st_mtime >= origen.stat().st_mtime:
            continue
        destino.parent.mkdir(parents=True, exist_ok=True)
        try:
            with Image.open(origen) as imagen:
                thumb = imagen.convert("RGBA")
                thumb.thumbnail((256, 256), Image.Resampling.LANCZOS)
                thumb.save(destino, "WEBP", quality=80, method=6, exact=True)
        except (UnidentifiedImageError, OSError):
            # Un archivo de 0 bytes existe, pero no sirve: se retira y el
            # artículo cae al fallback «Sin ilustración».
            _, n, digest = retirar(con, origen, "ilegible", NOTA_ILEGIBLE)
            manifest["descartadas"][rel] = {"sha256": digest, "motivo": "ilegible"}
            stats["articulos_sin_imagen"] += n
            guardar_manifest(manifest)
            con.commit()
            continue
        stats["miniaturas"] += 1

    # 5. Compartidas: las aprobadas son sprites reales del juego; el resto falla.
    manifest["compartidas_aprobadas"] = sorted(COMPARTIDAS_APROBADAS)
    guardar_manifest(manifest)
    con.close()
    print(json.dumps(stats, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
