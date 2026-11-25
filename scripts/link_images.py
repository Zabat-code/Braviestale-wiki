#!/usr/bin/env python3
"""
Braviestale Wiki - Vincula imagenes reales del juego a los articulos sin retrato.

Criterios estrictos (evita asignar arte equivocado):
- Enemigos: usa el campo `sprite` de game/data/enemigos.json y localiza el archivo
  real por stem exacto dentro de game/images/enemigos**.
- Personajes: busca en dev_placeholders/personajes y sprites un stem normalizado
  IDENTICO al slug/id del articulo. Sin coincidencias parciales.

Copia a public/assets/avatars/{personajes,enemies}/<slug>.webp y actualiza
image_path + infobox.image. Idempotente.
"""

import os
import re
import json
import shutil
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
JH = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh"

DIRS_ENEMY = [os.path.join(JH, "game/images/enemigos") + s
              for s in ["", "/catalogo120", "/historias"]]
DIR_PH = os.path.join(JH, "game/images/dev_placeholders/personajes")
DIR_SPRITES = os.path.join(JH, "game/images/sprites")
OUT_CHAR = os.path.join(BASE_DIR, "public/assets/avatars/personajes")
OUT_ENEMY = os.path.join(BASE_DIR, "public/assets/avatars/enemies")


def norm(s):
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-+", "-", s).strip("-")


def indice_stems(dirs):
    """clave = stem en minusculas (sin normalizar) -> ruta absoluta."""
    out = {}
    for d in dirs:
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            if not f.lower().endswith((".webp", ".png", ".jpg")):
                continue
            stem = re.sub(r"\.(webp|png|jpg)$", "", f, flags=re.I)
            out.setdefault(stem.lower(), os.path.join(d, f))
    return out


def variantes(token):
    """Prueba un token con guiones, con guiones bajos y sin ellos."""
    t = token.strip().lower()
    v = {t}
    if "-" in t:
        v.add(t.replace("-", "_"))
    if "_" in t:
        v.add(t.replace("_", "-"))
    v.add(re.sub(r"[-_]", "", t))
    return sorted(v, key=len, reverse=True)


def main():
    os.makedirs(OUT_CHAR, exist_ok=True)
    os.makedirs(OUT_ENEMY, exist_ok=True)

    idx_enemy = indice_stems(DIRS_ENEMY)
    idx_char = indice_stems([DIR_PH, DIR_SPRITES])

    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    # ── Enemigos del catalogo base ─────────────────────────────
    data = json.load(open(os.path.join(JH, "game/data/enemigos.json"), encoding="utf-8"))
    n_en = 0
    for eid, d in data["enemigos"].items():
        row = cur.execute(
            "SELECT id FROM articles WHERE (','||tags||',') LIKE ?", (f"%,{eid},%",)
        ).fetchone()
        if not row:
            continue
        art_id = row[0]
        img_actual = cur.execute("SELECT image_path FROM articles WHERE id=?", (art_id,)).fetchone()[0]
        if img_actual and os.path.exists(os.path.join(BASE_DIR, "public", img_actual.lstrip("/"))):
            continue  # ya tiene imagen util
        spr = str(d.get("sprite") or "").lower()
        if not spr:
            continue
        stem_real = None
        for v in variantes(spr):
            stem_real = idx_enemy.get(v) or idx_enemy.get(v + "1")
            if stem_real:
                break
        if not stem_real:
            base = re.sub(r"-?\d+$", "", spr)
            for v in variantes(base):
                stem_real = idx_enemy.get(v)
                if stem_real:
                    break
        if not stem_real:
            continue
        dest = os.path.join(OUT_ENEMY, f"{eid}.webp")
        shutil.copy2(stem_real, dest)
        rel = f"/assets/avatars/enemies/{eid}.webp"
        inf = cur.execute("SELECT infobox_json FROM articles WHERE id=?", (art_id,)).fetchone()[0]
        infj = json.loads(inf) if inf else {}
        infj["image"] = rel
        cur.execute("""UPDATE articles SET image_path=?, infobox_json=?, updated_at=CURRENT_TIMESTAMP
                       WHERE id=?""", (rel, json.dumps(infj, ensure_ascii=False), art_id))
        cur.execute("DELETE FROM articles_fts WHERE slug=(SELECT slug FROM articles WHERE id=?)", (art_id,))
        cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                       SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                    (art_id,))
        n_en += 1

    # ── Personajes ────────────────────────────────────────────
    filas = cur.execute(
        "SELECT id, slug, title, image_path FROM articles "
        "WHERE category_slug IN ('personajes-principales','personajes-secundarios')").fetchall()
    filas = [f for f in filas
             if not (f[3] and os.path.exists(os.path.join(BASE_DIR, "public", f[3].lstrip("/"))))]
    n_ch, pend = 0, []
    for art_id, slug, title, _img in filas:
        hallado = None
        for t in variantes(slug):
            if len(re.sub(r"[-_]", "", t)) < 3:
                continue
            for prefijo in ("dev_ph_", ""):
                for cand_key in (prefijo + t,):
                    if cand_key in idx_char:
                        hallado = idx_char[cand_key]
                        break
                if hallado:
                    break
            if hallado:
                break
        if not hallado:
            pend.append((slug, title))
            continue
        dest = os.path.join(OUT_CHAR, f"{slug}.webp")
        shutil.copy2(hallado, dest)
        rel = f"/assets/avatars/personajes/{slug}.webp"
        inf = cur.execute("SELECT infobox_json FROM articles WHERE id=?", (art_id,)).fetchone()[0]
        infj = json.loads(inf) if inf else {}
        infj["image"] = rel
        cur.execute("""UPDATE articles SET image_path=?, infobox_json=?, updated_at=CURRENT_TIMESTAMP
                       WHERE id=?""", (rel, json.dumps(infj, ensure_ascii=False), art_id))
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
        cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                       SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                    (art_id,))
        n_ch += 1

    # ── Enemigos sin imagen (genericos del worldbuilding) ─────
    resto = cur.execute(
        "SELECT id, slug, title FROM articles WHERE category_slug='bestiario-enemigos'").fetchall()
    n_extra = 0
    for art_id, slug, title in resto:
        img_actual = cur.execute("SELECT image_path FROM articles WHERE id=?", (art_id,)).fetchone()[0]
        if img_actual and os.path.exists(os.path.join(BASE_DIR, "public", img_actual.lstrip("/"))):
            continue
        hallado = None
        for tok in [slug.replace("enemigo-", ""), norm(title)]:
            for v in variantes(tok):
                for prefijo in ("", "dev_ph_"):
                    if prefijo + v in idx_enemy:
                        hallado = idx_enemy[prefijo + v]
                        break
                if hallado:
                    break
            if hallado:
                break
        if not hallado:
            continue
        dest = os.path.join(OUT_ENEMY, f"{slug}.webp")
        shutil.copy2(hallado, dest)
        rel = f"/assets/avatars/enemies/{slug}.webp"
        inf = cur.execute("SELECT infobox_json FROM articles WHERE id=?", (art_id,)).fetchone()[0]
        infj = json.loads(inf) if inf else {}
        infj["image"] = rel
        cur.execute("""UPDATE articles SET image_path=?, infobox_json=?, updated_at=CURRENT_TIMESTAMP
                       WHERE id=?""", (rel, json.dumps(infj, ensure_ascii=False), art_id))
        cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
        cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                       SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                    (art_id,))
        n_extra += 1

    con.commit()
    print(f"Enemigos con imagen: {n_en} | genericos resueltos: {n_extra}")
    print(f"Personajes con imagen: {n_ch} | sin candidato claro: {len(pend)}")
    for s, t in pend:
        print("   SIN ARTE:", s, "|", t)


if __name__ == "__main__":
    main()
