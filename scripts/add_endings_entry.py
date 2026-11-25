#!/usr/bin/env python3
"""
Braviestale Wiki - Finales y epilogos.

Fuentes:
- game/69_campana_final.rpy          -> campana_combate_final, campana_despedida,
                                         campana_reunion_final, campana_creditos
- game/71_epilogos.rpy               -> etiquetas de epilogo por personaje
- game/99_cierre_epilogos_20261101.rpy -> cierre_epilogo_personaje, fiesta de
                                         completitud, brotes del continente
"""

import os
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
CATEGORY = "lore-mundo"

MD = """# Finales y epílogos

El desenlace se compone de varias piezas encadenadas en el código: el **combate final**, la
**despedida**, la **reunión final**, los **créditos** y, después, los **epílogos por personaje**
y una **fiesta de completitud** (`game/69_campana_final.rpy`, `game/71_epilogos.rpy`,
`game/99_cierre_epilogos_20261101.rpy`).

## Secuencia del final

| Pieza | Label | Función |
|---|---|---|
| Combate final | `campana_combate_final` | Resuelve el clímax de la campaña. |
| Despedida | `campana_despedida` | Cierra la travesía antes del epílogo. |
| Reunión final | `campana_reunion_final` | Encuentro posterior al final. |
| Créditos | `campana_creditos` | Cierre de la partida. |

Tras la etapa `continente_final`, si el avión está habilitado el grupo viaja a `fin_llegada`
(`game/69_campana_compat.rpy`).

## Epílogos por personaje

Cada compañero tiene su propio epílogo, y los apoyos (Bram, Ysolda) tienen el suyo:

- `epilogo_dorian` · `epilogo_mira` · `epilogo_theron` · `epilogo_wren` ·
  `epilogo_elyra` · `epilogo_sable` · `epilogo_bram`

Los epílogos se muestran una sola vez (se marcan como vistos) y dependen del estado del arco,
del romance y de quién sobrevive. Existe además un **epílogo conjunto de Dorian y Sable**
cuando el protagonista termina con Mira, ambos siguen vivos y los dos arcos están completados
(`dorian_sable_epilogo_conjunto`).

## La fiesta de completitud

Si todos los arcos están terminados, se celebra una fiesta de cumpleaños que reúne a quien
puede estar presente:

> **«Theron revisa el avión y acuerda las recogidas antes de ir a buscar a nadie. Cada uno
> conserva una vida a la que volver después de la fiesta.»**

> **«Las invitaciones pasan entre quienes pueden encontrarse. No habrá una recogida en avión;
> los lugares de quienes faltan se conservan sin hacerlos aparecer.»**

El diario registra: *«Fiesta de completitud: arcos terminados; N años cumplidos. Se reunieron
quienes podían estar. El calendario no cambió por celebrarlo.»*

## El continente después

Al liberar las almas, el Continente Olvidado empieza a recuperarse, pero no se cura solo:

> **«Entre la tierra removida asoman unos brotes. Son pequeños; no han cubierto las ruinas ni
> reparado lo que ocurrió aquí.»**

> **«La liberación de las almas dejó que la vida empezara a volver al continente. No ha curado
> por sí sola a los aldeanos transformados.»**

Si Ysolda cayó, el detalle final cambia:

> **«En el lugar donde Ysolda cayó, un brote se abre entre las piedras. [player_name!q] se
> detiene un momento antes de seguir al grupo.»**

> Fuentes: `game/69_campana_final.rpy`, `game/69_campana_compat.rpy`,
> `game/71_epilogos.rpy`, `game/99_cierre_epilogos_20261101.rpy`.
"""


def main():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    resumen = ("Combate final, despedida, reunión y créditos; epílogos por personaje, "
               "fiesta de completitud y el estado del continente tras liberar las almas.")
    attrs = [
        {"label": "Tipo", "value": "Estructura del desenlace"},
        {"label": "Epílogos", "value": "7 personajes + apoyos"},
        {"label": "Piezas", "value": "combate, despedida, reunión, créditos"},
    ]
    cur.execute("""
        INSERT OR REPLACE INTO articles
            (slug, title, subtitle, category_slug, summary, content_markdown,
             infobox_json, image_path, tags, updated_at)
        VALUES ('finales-y-epilogos', 'Finales y epílogos',
                'Desenlace, epílogos por personaje y fiesta de completitud',
                ?, ?, ?, ?, NULL, 'lore-mundo,finales,epilogos,campana', CURRENT_TIMESTAMP)
    """, (CATEGORY, resumen, MD,
          json.dumps({"title": "Finales y epílogos",
                      "subtitle": "Desenlace y epílogos", "color": "#d97706",
                      "attributes": attrs}, ensure_ascii=False)))
    rowid = cur.execute("SELECT id FROM articles WHERE slug='finales-y-epilogos'").fetchone()[0]
    cur.execute("DELETE FROM articles_fts WHERE slug='finales-y-epilogos'")
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                (rowid,))
    con.commit()
    print("  + finales-y-epilogos")
    print("Total articulos:", cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0])


if __name__ == "__main__":
    main()
