#!/usr/bin/env python3
"""Comprobación de integridad de la wiki (Apéndice A de la auditoría).

Solo lectura. Imprime métricas y termina con código 1 si hay fallos.
"""
import json
import re
import sqlite3
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "braviestale_wiki.db"
PUBLIC = ROOT / "public"
CONTENT = ROOT / "content"

FUGAS = {
    "revisión de Gerardo": r"Nuevo enlace para revisión de Gerardo",
    "ID interno": r"ID interno|ID de catálogo|ID de código",
    "Datos de código": r"Datos de código",
    "ficha generada": r"Ficha generada desde los datos reales",
    "lote JH": r"\[DOCUMENTADO EN JH\]",
    "ruta dataweb": r"dataweb\.db::",
    "doble punto": r"(?<!\.)\.\.(?!\.)",
    "catalogo sin tilde": r"catalogo",
    "no registra": r"No registra botín",
}
NOLINK = {"mira", "dolor", "soldado", "viajera", "minero", "troll", "nico", "único", "canónico"}
SPOILER_RE = re.compile(r"(muerte|fallec|final|desenlace|secta|postgame|traici|asesin|desapar|derrot)", re.I)


def norm(txt):
    txt = unicodedata.normalize("NFKD", txt or "")
    return "".join(c for c in txt if not unicodedata.combining(c)).lower().strip()


def main():
    if not DB.is_file():
        raise SystemExit(f"No existe {DB}")
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    filas = [dict(r) for r in con.execute("SELECT * FROM articles")]
    fallos = []

    def check(nombre, ok, detalle=""):
        estado = "OK" if ok else "FAIL"
        print(f"{nombre:.<46} {estado} {detalle}")
        if not ok:
            fallos.append(nombre)

    n_fts = con.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    check("artículos == filas FTS", n_fts == len(filas), f"({len(filas)}/{n_fts})")
    check("integrity_check", con.execute("PRAGMA integrity_check").fetchone()[0] == "ok")
    check("foreign_key_check", not list(con.execute("PRAGMA foreign_key_check")))

    rotos = [r["slug"] for r in filas if r["image_path"] and not (PUBLIC / r["image_path"].lstrip("/")).is_file()]
    check("image_path rotos", not rotos, str(len(rotos)))

    cats = {r["slug"] for r in con.execute("SELECT slug FROM categories")}
    inc = [r["slug"] for r in filas if r["category_slug"] not in cats]
    check("categorías inexistentes", not inc, str(len(inc)))

    internos = [r["slug"] for r in filas if re.match(r"^(?:vec|bal)-\w+-\w+$", r["slug"])]
    check("slugs tipo ID interno", not internos, str(len(internos)))
    tildes = [r["slug"] for r in filas if re.search(r"(guardi-n|pangol-n|bruja-n)", r["slug"])]
    check("slugs con tilde mal convertida", not tildes, str(len(tildes)))

    reddir = list(con.execute("SELECT old_slug,new_slug FROM redirects"))
    slugs = {r["slug"] for r in filas}
    redir_rotas = [r["old_slug"] for r in reddir if r["new_slug"] not in slugs]
    check("redirecciones rotas", not redir_rotas, str(len(redir_rotas)))

    enlaces_rotos = [r["to_slug"] for r in con.execute("SELECT to_slug FROM links") if r["to_slug"] not in slugs]
    check("enlaces rotos", not enlaces_rotos, str(len(enlaces_rotos)))

    for nombre, patron in FUGAS.items():
        n = sum(1 for r in filas if re.search(patron, r["content_markdown"] or "", re.I))
        print(f"fuga: {nombre:.<40} {n}")
        if n:
            fallos.append(f"fuga {nombre}")

    dup_par = dup_head = 0
    for r in filas:
        md = r["content_markdown"] or ""
        ps = [norm(x) for x in re.split(r"\n\s*\n", md) if x.strip()]
        hs = [norm(x) for x in re.findall(r"^##\s+(.+)$", md, re.M)]
        dup_par += len(ps) != len(set(ps))
        dup_head += len(hs) != len(set(hs))
    check("párrafos repetidos", dup_par == 0, str(dup_par))
    check("encabezados repetidos", dup_head == 0, str(dup_head))

    frases = Counter()
    for r in filas:
        for frase in re.findall(r"^> \*\*[^\n]{20,200}", r["content_markdown"] or "", re.M):
            frases[norm(frase)] += 1
    plantilla = sum(1 for _, n in frases.items() if n >= 20)
    check("frases de plantilla (>=20 art.)", plantilla == 0, str(plantilla))

    # FE-01: comprobamos los enlaces forzados, no las menciones en prosa.
    # El enlazador del cliente usa delimitadores Unicode y exige mayúscula en
    # los títulos de una palabra, así que "canónico"/"mira" (verbo) no enlazan.
    positivos = 0
    for r in filas:
        md = r["content_markdown"] or ""
        auto = re.findall(r"#/wiki/([a-z0-9-]+)", md)
        positivos += sum(1 for destino in auto if destino == r["slug"])
        for excluida in NOLINK:
            positivos += len(re.findall(rf"\[\[{re.escape(excluida)}(?:\||\]\])", md, re.I))
    check("autoenlaces forzados", positivos == 0, str(positivos))

    tags = Counter()
    for r in filas:
        tags.update(t.strip() for t in (r["tags"] or "").split(",") if t.strip())
    uso_unico = sum(1 for _, n in tags.items() if n == 1) / max(1, len(tags))
    check("tags de uso único < 30 %", uso_unico < 0.30, f"{uso_unico:.0%}")

    por_imagen = Counter(r["image_path"] for r in filas if r["image_path"])
    compartidas = {k: v for k, v in por_imagen.items() if v > 1}
    print(f"imágenes compartidas .............. {len(compartidas)}")
    if compartidas:
        print("  " + ", ".join(f"{k} ({v})" for k, v in list(compartidas.items())[:8]))

    sin_img = Counter()
    sin_fuente = Counter()
    for cat in ("regiones", "facciones", "lore-mundo", "sistemas-juego"):
        grupo = [r for r in filas if r["category_slug"] == cat]
        sin_img[cat] = sum(1 for r in grupo if not r["image_path"])
        sin_fuente[cat] = sum(1 for r in grupo if r["sources"] in ("[]", "", None))
    print("sin imagen:", dict(sin_img))
    print("sin fuente:", dict(sin_fuente))

    enemigos = [r for r in filas if r["category_slug"] == "bestiario-enemigos"]
    con_stats = sin_datos = 0
    spoilers_info = []
    for r in enemigos:
        try:
            attrs = json.loads(r["infobox_json"] or "{}").get("attributes", [])
        except (ValueError, AttributeError):
            attrs = []
        es_ia = any("Generado por IA" in str(a.get("value", "")) for a in attrs)
        if es_ia or r["status"] == "NO CANON":
            sin_datos += 1
        elif any(re.search(r"nivel|clase|elemento|zona", a.get("label", ""), re.I) for a in attrs):
            con_stats += 1
        if any(SPOILER_RE.search(a.get("value", "")) for a in attrs):
            spoilers_info.append(r["slug"])
    canonicos = len(enemigos) - sin_datos
    check("enemigos canónicos con stats >= 90 %",
          con_stats / max(1, canonicos) >= 0.9, f"{con_stats}/{canonicos}")
    print(f"criaturas visuales no canónicas ... {sin_datos}")
    print(f"posibles spoilers en infobox ...... {len(spoilers_info)}")

    check("estado presente en todos los artículos", all(r["status"] for r in filas))
    faltan_md = [r["slug"] for r in filas if not (CONTENT / r["category_slug"] / f"{r['slug']}.md").is_file()]
    check("content/*.md por artículo", not faltan_md, str(len(faltan_md)))

    secretos = re.compile(r"(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]+PRIVATE KEY-----|/home/gerardo/)")
    fugas_secretos = [r["slug"] for r in filas if secretos.search(r["content_markdown"] or "")]
    check("sin secretos ni rutas privadas", not fugas_secretos, str(len(fugas_secretos)))

    con.close()
    print("\nRESULTADO:", "OK" if not fallos else f"{len(fallos)} comprobaciones fallidas")
    return 0 if not fallos else 1


if __name__ == "__main__":
    raise SystemExit(main())
