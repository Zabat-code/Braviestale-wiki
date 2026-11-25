#!/usr/bin/env python3
"""Corrige capitalizacion, tildes y titulos duplicados en las fichas de enemigos."""
import sqlite3, json

DB = "/home/gerardo/Desktop/braviestale-wiki/data/braviestale_wiki.db"

TILDES = {"ladron": "Ladrón", "guerrero": "Guerrero", "berserker": "Berserker",
          "arquero": "Arquero", "mago": "Mago", "curandero": "Curandero",
          "saboteador": "Saboteador", "monje": "Monje", "bestia": "Bestia",
          "maquinista": "Maquinista", "oscuro": "Oscuro", "tanque": "Tanque"}
CONECTORES = {"y", "de", "del", "la", "el", "los", "las", "en"}


def titulo(z):
    if not z:
        return z
    p = str(z).replace("_", " ").split()
    out = []
    for i, w in enumerate(p):
        lw = w.lower()
        if i > 0 and lw in CONECTORES:
            out.append(lw)
        else:
            out.append(w[:1].upper() + w[1:])
    return " ".join(out)


def main():
    con = sqlite3.connect(DB)
    cur = con.cursor()
    n = 0
    rows = cur.execute(
        "SELECT slug, subtitle, summary, infobox_json FROM articles WHERE slug LIKE 'enemigo-%'"
    ).fetchall()

    for slug, sub, summ, inf in rows:
        infj = json.loads(inf) if inf else {}
        attrs = infj.get("attributes", [])
        for a in attrs:
            if a["label"] == "Zona habitual":
                a["value"] = titulo(a["value"])
            if a["label"] == "Clase de combate":
                a["value"] = TILDES.get(a["value"].lower(), a["value"])

        zona = next((a["value"] for a in attrs if a["label"] == "Zona habitual"), None)
        if zona:
            infj["subtitle"] = zona

        nivel = next((a["value"] for a in attrs if a["label"] == "Nivel base"), None)
        job = next((a["value"] for a in attrs if a["label"] == "Clase de combate"), None)
        jefa = any(a["label"] == "Jefe" for a in attrs)

        partes = ["Jefe" if jefa else "Enemigo"]
        if zona:
            partes.append(zona)
        if nivel:
            partes.append("nivel " + nivel)
        if job:
            partes.append(job)
        nuevo = " · ".join(partes) + ". Datos reales del catalogo de enemigos del juego."

        cur.execute(
            "UPDATE articles SET subtitle=?, summary=?, infobox_json=? WHERE slug=?",
            (nuevo, nuevo, json.dumps(infj, ensure_ascii=False), slug),
        )
        # reconstruir FTS
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
        cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                       SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE slug=?""",
                    (slug,))
        n += 1

    con.commit()
    print("fichas de enemigo corregidas:", n)
    for r in cur.execute("SELECT slug,subtitle FROM articles WHERE slug IN "
                         "('enemigo-goblin-ratero','enemigo-mant-cora-costera',"
                         "'enemigo-karmilla-arp-a')"):
        print(" ", r[0], "|", r[1])


if __name__ == "__main__":
    main()
