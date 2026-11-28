#!/usr/bin/env python3
"""Segunda pasada de detalles citables (2026-11-27).

Añade:
  * convivencia diaria y atuendos de descanso confirmados por el autor;
  * el coste de dos cuerpos al intentar controlar el Miasma (Destigio);
  * la ficha `cumpleanos-19-y-reunion`, ausente en la wiki.

Toda sección lleva su autoridad y su fuente. No reescribe contenido previo.
Idempotente mediante marcadores; respalda y reconstruye FTS.
"""

import json
import os
import shutil
import sqlite3

BASE = "/home/gerardo/Desktop/braviestale-wiki"
DB = os.path.join(BASE, "data", "braviestale_wiki.db")
BACKUP = os.path.join(BASE, "data", "backups",
                      "braviestale_wiki.db.pre-convivencia-cumpleanos-20261127")
MARK = "<!-- CONVIVENCIA-20261127 -->"
MARK_DESTIGIO = "<!-- DESTIGIO-MIASMA-20261127 -->"
R = "docs/wiki_lore/analisis/registro_autoral_20261031.md"
E = "docs/destigio_referencias_20261011/EVOLUCION_AUTOR.txt"
C = "docs/wiki_lore/CANON_CONFIRMADO.md"
B = "docs/wiki_lore/misiones/cumpleanos_19_y_reunion.md"

DETALLES = {
    "mira": [
        "Mira y Wren aparecen juntas con medicina en las rutinas de convivencia; Dorian comparte espacio con Mira.",
        "Atuendo de descanso: pijama sencillo, sin sustituir el vestuario de combate.",
    ],
    "wren": [
        "Wren y Theron aparecen leyendo juntos; Wren también comparte escena de medicina con Mira.",
        "Atuendo de descanso: prendas base quitando las capas exteriores; se conservan rostro, proporciones y expresiones.",
    ],
    "theron": [
        "Theron aparece aprendiendo y leyendo con Wren en las rutinas de convivencia.",
        "Atuendo de descanso: camisa o franela sencilla y pantalón ligero, sin armadura.",
    ],
    "dorian": [
        "Dorian comparte espacio con Mira en las rutinas de convivencia; los detalles nuevos son redacción revisable, no canon autoral.",
        "Atuendo de descanso: camisa o franela sencilla y pantalón ligero, sin armadura.",
    ],
    "kael": [
        "Atuendo de descanso: camisa o franela sencilla y pantalón ligero, sin armadura.",
        "Las escenas de descanso son con ambiente seguro; no implican un cambio indiscriminado de vestuario durante viaje o combate.",
    ],
    "sable": [
        "Atuendo de descanso: camisón con daga accesible; conserva su identidad y no se vuelve otro personaje por la ropa.",
        "La convivencia diaria no autoriza romances nuevos forzados ni reduce a los personajes a un adjetivo.",
    ],
    "elyra": [
        "Atuendo de descanso de Elyra adulta: ropa interior cotidiana, manteniéndose época, identidad y proporciones.",
        "En las rutinas aparece con Sable o disfrutando otros espacios; la redacción concreta es revisable.",
    ],
}

NUEVO = {
    "slug": "cumpleanos-19-y-reunion",
    "title": "Cumpleaños 19 y reunión del buen final",
    "subtitle": "Aniversario · completitud de arcos",
    "category": "sistemas-juego",
    "summary": "El juego empieza el cumpleaños de Kael; el aniversario diseñado es el de los 19 años y la fiesta es recompensa por completitud.",
    "content": "\n".join([
        "# Cumpleaños 19 y reunión del buen final",
        "",
        "El videojuego comienza en el cumpleaños del protagonista. El aniversario",
        "diseñado es cuando cumple **19 años**, tras **365 días del mundo del juego**",
        "(no días reales de uso de la aplicación).",
        "",
        MARK,
        "",
        "## Decisiones expresas del autor",
        "",
        f"Fuente: `{B}:9-18`; `{C}:7`; `{R}:82-85`.",
        "",
        "- Familia y compañeros disponibles pueden felicitarlo; el autor menciona a Mira, Dorian y su padre como ejemplos, condicionados a disponibilidad y vida. Esto no autoriza una muerte nueva para Bram.",
        "- En el buen final, la reunión de la cabaña del sur es la celebración de ese cumpleaños: no es una reunión sin motivo ni un año añadido tras vencer al jefe.",
        "- Primero se muestran los desenlaces individuales y después la reunión para la fiesta. Theron recoge al grupo en avión en la versión en que está disponible; la narración es principalmente visual (CG e ilustraciones), no largos diálogos.",
        "- La composición se adapta a la partida: pareja, presencia y relaciones reales, sin traer de vuelta a muertos ni añadir personajes nunca reclutados.",
        "- **La fiesta es recompensa/epílogo de completitud de arcos**, no un desbloqueo por esperar días. La puerta de arcos no depende de Ysolda viva. Aniversarios posteriores reconocen la edad real (por ejemplo, día 731 = 20 años); los 19 describen el primer aniversario, no todos los cierres.",
        "",
        "## Pendiente de concretar",
        "",
        "- Cuándo se presenta la fiesta tras completar requisitos y cómo se sincroniza con el cumpleaños.",
        "- Si Theron no está disponible, no resucitarlo para la recogida; el canon ya permite a Kael pilotar.",
        "- Precisar el disparador sin equiparar sin comprobar `dia == 365` con el aniversario si el día inicial ya es 1; persistir su realización para evitar repeticiones.",
        "- Los mensajes confusos sobre felicitaciones desde otros lugares no fijan un sistema de cartas o viajes adicionales.",
        "- Ejecución: definición documentada; el prototipo P03 no acredita implementación de esta aclaración, CG terminadas ni recorrido activo probado.",
        "",
    ]),
}


def respaldar():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copy2(DB, BACKUP)


def rebuild(cur, slug):
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags
                   FROM articles WHERE slug=?""", (slug,))


def main():
    print("Convivencia, atuendos y cumpleaños — 2026-11-27")
    respaldar()
    con = sqlite3.connect(DB)
    cur = con.cursor()
    tocados = 0
    creados = 0

    for slug, bullets in DETALLES.items():
        fila = cur.execute("SELECT content_markdown FROM articles WHERE slug=?", (slug,)).fetchone()
        if not fila:
            print("! sin artículo:", slug)
            continue
        md = fila[0] or ""
        if MARK in md:
            continue
        partes = [MARK, "", "## Convivencia y atuendos de descanso (2026-11-27)", "",
                  f"Fuente: `{R}:90-98` y `{R}:117-127`.", ""]
        partes += ["- " + b for b in bullets]
        partes.append("")
        md = md.rstrip() + "\n\n" + "\n".join(partes)
        cur.execute("UPDATE articles SET content_markdown=?, updated_at=CURRENT_TIMESTAMP WHERE slug=?",
                    (md, slug))
        rebuild(cur, slug)
        tocados += 1
        print("+", slug)

    fila = cur.execute("SELECT content_markdown FROM articles WHERE slug='destigio'").fetchone()
    if fila and MARK_DESTIGIO not in (fila[0] or ""):
        md = fila[0].rstrip() + "\n\n" + "\n".join([
            MARK_DESTIGIO,
            "",
            "## Coste del Miasma (2026-11-27)",
            "",
            f"Fuente: `{E}:10-11`.",
            "",
            "- Al controlar al científico del reino obtiene acceso a prisioneros para experimentar y alimentarse; la institución proporciona recursos, no una nueva finalidad de conquista.",
            "- En el Continente Perdido intenta controlar el Miasma: el fracaso le cuesta dos cuerpos disponibles. Descubre que su conocimiento y su control del huésped no bastan para dominar lo que necesita.",
            "- No se inventa un tercer cuerpo ni una meta de adoración a partir de ese fracaso.",
            "",
        ])
        cur.execute("UPDATE articles SET content_markdown=?, updated_at=CURRENT_TIMESTAMP WHERE slug='destigio'",
                    (md,))
        rebuild(cur, "destigio")
        tocados += 1
        print("+ destigio (Miasma)")

    s = NUEVO["slug"]
    if not cur.execute("SELECT 1 FROM articles WHERE slug=?", (s,)).fetchone():
        cur.execute("""INSERT INTO articles
            (slug,title,subtitle,category_slug,summary,content_markdown,infobox_json,image_path,tags,views,updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,0,CURRENT_TIMESTAMP)""",
            (s, NUEVO["title"], NUEVO["subtitle"], NUEVO["category"], NUEVO["summary"],
             NUEVO["content"],
             json.dumps({"title": NUEVO["title"], "subtitle": NUEVO["subtitle"]}, ensure_ascii=False),
             None, "sistema,cumpleanos,final,canon-confirmado"))
        rebuild(cur, s)
        creados += 1
        print("+ NUEVO", s)

    con.commit()
    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    dup = cur.execute("SELECT COUNT(*) FROM (SELECT slug FROM articles GROUP BY slug HAVING COUNT(*)>1)").fetchone()[0]
    marcados = cur.execute("SELECT COUNT(*) FROM articles WHERE content_markdown LIKE ?", (f"%{MARK}%",)).fetchone()[0]
    print(f"actualizados={tocados} · creados={creados}")
    print(f"verificación: artículos={total} fts={fts} dup={dup} marcados={marcados}")
    con.close()


if __name__ == "__main__":
    main()
