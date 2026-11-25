#!/usr/bin/env python3
"""
Braviestale Wiki — enriquecer las fichas de los ocho compañeros principales.

Agrega a cada artículo (infobox + sección «Detalles de la ficha») los datos
pedidos para Mira y aplicados con el mismo patrón al resto del grupo:

- Tema / arquetipo: tomado de «Función narrativa» de la ficha canónica.
- Arco de desarrollo: tomado de «Arco» / «Arco / función a largo plazo».
- Padres: solo los explícitamente marcados como padre/madre/padres en
  «Relaciones clave». Si no aparecen, el campo se omite (no se inventa).
- Arma / estilo: campo de la ficha canónica.
- Atributos que más suben de nivel 1 a 100: diferencia entre la primera y
  la última fila de `curvas.<perfil>` en game/data/progresion_ff4_jh.json.

No hay signo del zodiaco en las fuentes revisadas: se documenta el tema
(Don y función narrativa) y se explicita la ausencia, sin inventar un signo.

Idempotente: reemplaza la sección si ya existe y actualiza etiquetas sin
duplicarlas. Guarda un respaldo antes de tocar la base y reconstruye FTS.
"""

import json
import os
import re
import shutil
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
BACKUP_DIR = os.path.join(BASE_DIR, "data", "backups")
BACKUP = os.path.join(BACKUP_DIR, "braviestale_wiki.db.pre-fichas-20261125")

CANON = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh/docs/arte/canon_personajes"
PROGRESION = "/home/gerardo/Desktop/btm/jh/game/data/progresion_ff4_jh.json"

# (slug del artículo, ficha canónica, perfil en curvas o None)
PERSONAJES = [
    ("kael", "KAEL__Protagonista.md", "prota"),
    ("mira", "MIRA__Mira.md", "mira"),
    ("dorian", "DORIAN__Dorian.md", "dorian"),
    ("elyra", "ELYRA__Elyra.md", "elyra"),
    ("sable", "SABLE__Sable.md", "sable"),
    ("theron", "THERON__Theron.md", "theron"),
    ("wren", "WREN__Wren.md", "wren"),
    ("ysolda", "YSOLDA__Ysolda.md", None),
]

SECCION = "## Detalles de la ficha"
ATRIBUTOS = ["fue", "agi", "vit", "int", "sab", "def", "per", "vol", "sue", "car"]


def respaldar():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copy2(DB_PATH, BACKUP)
        print("  + respaldo:", os.path.relpath(BACKUP, BASE_DIR))
    else:
        print("  = respaldo ya existente:", os.path.relpath(BACKUP, BASE_DIR))


def rebuild_fts(cur, slug):
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags
                   FROM articles WHERE slug=?""", (slug,))


def campo(texto, *prefijos):
    for m in re.finditer(r"^\*\*([^*]+?):\*\*\s*(.+?)\s*$", texto, re.M):
        clave = m.group(1).strip().lower()
        if any(clave.startswith(p) for p in prefijos):
            return m.group(2).strip()
    return ""


def seccion(texto, *prefijos):
    for m in re.finditer(r"^##\s+([^\n]+)\n(.*?)(?=^##\s|\Z)", texto, re.M | re.S):
        titulo = m.group(1).strip().lower()
        if any(titulo.startswith(p) for p in prefijos):
            return m.group(2).strip()
    return ""


def tema_de(funcion):
    if not funcion:
        return ""
    primera = re.split(r"[.\n]", funcion, 1)[0].strip()
    primera = re.sub(r"^(?:Kael|Mira|Dorian|Elyra|Sable|Theron|Wren|Ysolda)\s+es\s+(?:el|la)\s+", "", primera, flags=re.I)
    primera = primera.replace(";", " ·").strip(" ·") or primera
    return primera[:1].upper() + primera[1:]


def padres_de(relaciones):
    encontrados = []
    seen = set()
    for fragmento in re.split(r"[.;]\s+|\n+", relaciones):
        fragmento = fragmento.strip().lstrip("- ").replace("**", "").strip()
        m = re.match(r"^([^:]+?):\s*(padre|madre|padres)\b([^,.;]*)", fragmento, re.I)
        if not m:
            continue
        nombre = m.group(1).strip()
        tipo = m.group(2).lower()
        matiz = m.group(3).strip().lower()
        valor = f"{nombre} ({tipo}{(' · ' + matiz) if matiz else ''})"
        if valor not in seen:
            seen.add(valor)
            encontrados.append(valor)
    return "; ".join(encontrados)


def crecimiento(curva):
    if not curva:
        return ""
    inicio, final = curva[0], curva[-1]
    diffs = sorted(((a, final[a] - inicio[a]) for a in ATRIBUTOS), key=lambda x: -x[1])
    return " · ".join(f"{a.upper()} +{d}" for a, d in diffs[:3] if d > 0)


def reemplazar_seccion(markdown, bloque):
    lineas = markdown.split("\n")
    salida = []
    reemplazado = False
    i = 0
    while i < len(lineas):
        if lineas[i].strip() == SECCION:
            salida.append(bloque)
            reemplazado = True
            i += 1
            while i < len(lineas) and not lineas[i].startswith("## "):
                i += 1
            continue
        salida.append(lineas[i])
        i += 1
    if not reemplazado:
        salida.append(bloque)
    return "\n".join(salida).rstrip() + "\n"


def actualizar_atributos(info, pares):
    attrs = [dict(a) for a in info.get("attributes", []) if isinstance(a, dict)]
    for etiqueta, valor in pares:
        if not valor:
            continue
        for attr in attrs:
            if attr.get("label", "").strip().lower() == etiqueta.lower():
                attr["value"] = valor
                break
        else:
            attrs.append({"label": etiqueta, "value": valor})
    info["attributes"] = attrs
    return info


def main():
    print("Braviestale Wiki — enriquecer fichas de compañeros principales")
    respaldar()
    progresion = json.load(open(PROGRESION, encoding="utf-8"))
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    for slug, ficha, perfil in PERSONAJES:
        ruta = os.path.join(CANON, ficha)
        texto = open(ruta, encoding="utf-8").read()
        funcion = seccion(texto, "función narrativa")
        arco = seccion(texto, "arco")
        relaciones = seccion(texto, "relaciones clave")
        tema = tema_de(funcion)
        padres = padres_de(relaciones)
        arma = campo(texto, "arma")
        growth = crecimiento(progresion["curvas"].get(perfil)) if perfil else ""

        fila = cur.execute("SELECT infobox_json, content_markdown FROM articles WHERE slug=?", (slug,)).fetchone()
        if not fila:
            print("  ! no existe el artículo:", slug)
            continue

        fuente_canon = f"docs/arte/canon_personajes/{ficha}"
        filas = [
            ("Tema / arquetipo", tema, f"`{fuente_canon}` · Función narrativa"),
            ("Arco de desarrollo", arco, f"`{fuente_canon}` · Arco"),
            ("Padres", padres, f"`{fuente_canon}` · Relaciones clave") if padres else None,
            ("Arma / estilo", arma, f"`{fuente_canon}` · Arma") if arma else None,
        ]
        if growth:
            filas.append(("Atributos que más suben (1–100)", growth,
                          f"`game/data/progresion_ff4_jh.json` · `curvas.{perfil}`"))
        filas = [f for f in filas if f]

        lineas = [
            SECCION,
            "",
            "| Dato | Valor | Fuente |",
            "|---|---|---|",
        ]
        for dato, valor, fuente in filas:
            lineas.append(f"| {dato} | {valor} | {fuente} |")
        lineas += [
            "",
            "No se documenta un signo del zodiaco en la wiki ni en `docs/arte/canon_personajes/`; "
            "el tema de la ficha sigue el Don y la función narrativa registrados en el juego, "
            "sin asignar un signo inventado. (Revisión de fuentes: 2026-11-25.)",
            "",
        ]
        bloque = "\n".join(lineas).rstrip()

        info = json.loads(fila["infobox_json"] or "{}")
        pares = [(dato, valor) for dato, valor, _ in filas]
        pares.append(("Fuentes", "Ficha canónica del juego + curvas de progresión"))
        info = actualizar_atributos(info, pares)

        cur.execute("""UPDATE articles SET infobox_json=?, content_markdown=?, updated_at=CURRENT_TIMESTAMP
                       WHERE slug=?""",
                    (json.dumps(info, ensure_ascii=False),
                     reemplazar_seccion(fila["content_markdown"], bloque), slug))
        rebuild_fts(cur, slug)
        print(f"  ~ {slug}: tema={tema[:42]!r} arma={arma!r} crecimiento={growth!r}")

    con.commit()

    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    print(f"\nVerificación: artículos={total} fts={fts}")
    con.close()


if __name__ == "__main__":
    main()
