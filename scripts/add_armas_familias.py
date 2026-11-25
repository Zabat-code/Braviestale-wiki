#!/usr/bin/env python3
"""
Braviestale Wiki - Las seis familias de armas y sus 180 armas.

Fuente: game/data/armas_sistema.json (armas, niveles_stats, precios_nivel, familias)
+ game/79_armas_accesibles.rpy (estructura 10 niveles x 6 familias x 3 variantes,
  escalado de stats +12% por nivel, venta directa).
"""

import os
import ast
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
JH = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh"
JSON_ARMAS = os.path.join(JH, "game", "data", "armas_sistema.json")

CATEGORY = "lore-mundo"

DESCRIPCIONES = {
    "corte": "Armas de filo cuerpo a cuerpo: equilibradas, rápidas y directas.",
    "punzante": "Armas de alcance y precisión: premian leer al enemigo.",
    "mazas": "Armas contundentes lentas y seguras: fuerza y defensa.",
    "impacto": "Armas pesadas de golpe concentrado: máxima fuerza y vitalidad.",
    "proyectil": "Armas a distancia: priorizan percepción y agilidad.",
    "manolimpia": "Combate sin arma: guantes y garras; agilidad, percepción y defensa.",
}

TITULOS = {
    "corte": "Armas de corte (Espada · Hoja · Filo)",
    "punzante": "Armas punzantes (Lanza · Aguijón · Pica)",
    "mazas": "Armas de mazas (Maza · Martillo · Mazo)",
    "impacto": "Armas de impacto (Hacha)",
    "proyectil": "Armas de proyectil (Arco · Ballesta · Estilinga)",
    "manolimpia": "Mano limpia (Guantes · Guanteletes · Garras)",
}


def main():
    d = json.load(open(JSON_ARMAS, encoding="utf-8"))
    armas = d["armas"]
    niveles_stats = d["niveles_stats"]
    precios = {int(k): v for k, v in d["precios_nivel"].items()}
    familias = d["familias"]

    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    creados = 0
    for fam, levels in armas.items():
        fdata = familias.get(fam, {})
        stats_base = ast.literal_eval(fdata.get("stats", "{}")) if isinstance(fdata.get("stats"), str) else fdata.get("stats", {})
        nombres = ast.literal_eval(fdata.get("nombres", "[]")) if isinstance(fdata.get("nombres"), str) else fdata.get("nombres", [])

        slug = f"armas-{fam}"
        titulo = TITULOS.get(fam, f"Familia {fam}")
        stats_txt = ", ".join(f"{k.upper()} +{v}" for k, v in stats_base.items())

        md = [f"# {titulo}", ""]
        md.append(f"**Familia:** `{fam}`  ")
        md.append(f"**Stats base:** {stats_txt}  ")
        md.append(f"**Variantes por nivel:** {len(nombres)} ({', '.join(nombres)})  ")
        md.append("")
        md.append("## Descripción")
        md.append("")
        md.append(DESCRIPCIONES.get(fam, ""))
        md.append("")
        md.append("## Armas por nivel")
        md.append("")
        md.append("| Nivel | Precio | Variante 1 | Variante 2 | Variante 3 |")
        md.append("|---|---|---|---|---|")
        for n in range(1, 11):
            lista = levels.get(str(n), [])
            while len(lista) < 3:
                lista.append("—")
            md.append(f"| {n} | {precios.get(n, '—')} | {lista[0]} | {lista[1]} | {lista[2]} |")
        md.append("")
        md.append("## Progresión de estadísticas")
        md.append("")
        md.append("Cada nivel multiplica los stats base por `1 + (nivel − 1) × 0.12` "
                  "(`79_armas_accesibles.rpy`). Los valores de combate por nivel están en "
                  "`niveles_stats`.")
        md.append("")
        md.append("| Nivel | Stats de combate |")
        md.append("|---|---|")
        ns = niveles_stats.get(fam, {})
        for n in range(1, 11):
            vals = ns.get(str(n)) or ns.get(n)
            if isinstance(vals, dict):
                txt = ", ".join(f"{k.upper()} {v}" for k, v in vals.items())
                md.append(f"| {n} | {txt} |")
            else:
                md.append(f"| {n} | {vals if vals is not None else '—'} |")
        md.append("")
        tipo_stat = ("por stat" if any(isinstance(v, dict) for v in ns.values())
                     else "valor único por nivel")
        md.append(f"Formato de `niveles_stats`: {tipo_stat}.")
        md.append("")
        md.append("> Fuentes: `game/data/armas_sistema.json`, `game/79_armas_accesibles.rpy`.")
        md.append("")

        resumen = (f"Familia {fam}: {stats_txt}. 10 niveles × {len(nombres)} variantes "
                   f"({len(levels) * len(nombres)} entradas en el sistema).")

        attrs = [
            {"label": "Familia", "value": fam.capitalize()},
            {"label": "Stats base", "value": stats_txt},
            {"label": "Niveles", "value": "1–10"},
            {"label": "Variantes por nivel", "value": str(len(nombres))},
            {"label": "Precio por nivel", "value": f"{precios.get(1)}–{precios.get(10)}"},
        ]

        cur.execute("""
            INSERT OR REPLACE INTO articles
                (slug, title, subtitle, category_slug, summary, content_markdown,
                 infobox_json, image_path, tags, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, CURRENT_TIMESTAMP)
        """, (slug, titulo, f"Familia de arma · {fam}", CATEGORY, resumen,
              "\n".join(md),
              json.dumps({"title": titulo, "subtitle": f"Familia de arma · {fam}",
                          "color": "#d97706", "attributes": attrs}, ensure_ascii=False),
              f"lore-mundo,{slug},armas,sistema"))
        rowid = cur.execute("SELECT id FROM articles WHERE slug=?", (slug,)).fetchone()[0]
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
        cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                       SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                    (rowid,))
        creados += 1
        print(f"  + {slug:22s} {titulo}")

    con.commit()
    print(f"\nFamilias creadas: {creados} | Total articulos:",
          cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0])


if __name__ == "__main__":
    main()
