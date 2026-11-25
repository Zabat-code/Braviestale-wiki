import os
import re
import json
import sqlite3
import shutil

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
AVATARS_DIR = os.path.join(BASE_DIR, "public", "assets", "avatars")

BRAVIESTALE_ROOT = "/media/gerardo/1C02208A02206ACA2/Braviestale"
CANON_DIR = os.path.join(BRAVIESTALE_ROOT, "01-proyecto", "btm-completo", "jh", "docs", "arte", "canon_personajes")
LORE_FILE = os.path.join(BRAVIESTALE_ROOT, "jh_worldbuilding_lore_enemigos.md")
REGIONS_FILE = os.path.join(BRAVIESTALE_ROOT, "01-proyecto", "btm-completo", "jh", "docs", "arte", "BRAVIESTALE_IDENTIDAD_VISUAL_REGIONAL_v1.md")

PORTRAITS_DIR = os.path.join(BRAVIESTALE_ROOT, "01-proyecto", "btm-completo", "jh", "game", "images", "gui", "retratos_grupo")
SPRITES_DIR = os.path.join(BRAVIESTALE_ROOT, "01-proyecto", "btm-completo", "jh", "game", "images", "sprites")

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
os.makedirs(AVATARS_DIR, exist_ok=True)

def init_db(con):
    cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS articles")
    cur.execute("DROP TABLE IF EXISTS categories")
    cur.execute("DROP TABLE IF EXISTS characters")
    cur.execute("DROP TABLE IF EXISTS articles_fts")
    
    cur.execute("""
    CREATE TABLE categories (
        slug TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        description TEXT,
        icon TEXT,
        display_order INTEGER DEFAULT 0
    )
    """)
    
    cur.execute("""
    CREATE TABLE articles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        slug TEXT UNIQUE NOT NULL,
        title TEXT NOT NULL,
        subtitle TEXT,
        category_slug TEXT NOT NULL,
        summary TEXT,
        content_markdown TEXT NOT NULL,
        infobox_json TEXT,
        image_path TEXT,
        tags TEXT,
        views INTEGER DEFAULT 0,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (category_slug) REFERENCES categories (slug)
    )
    """)
    
    cur.execute("""
    CREATE VIRTUAL TABLE articles_fts USING fts5(
        slug UNINDEXED,
        title,
        subtitle,
        summary,
        content_markdown,
        tags,
        tokenize='porter unicode61'
    )
    """)
    
    categories = [
        ("personajes-principales", "Compañeros Principales", "El grupo protagonista y aliados directos de Kael", "users", 1),
        ("personajes-secundarios", "Secundarios y Habitantes", "Mentores, familiares, artesanos y figuras clave de las regiones", "user-check", 2),
        ("facciones-reinos", "Regiones y Reinos", "Las tierras de Aldenbrock, Lumensia, Quazelia y más", "map", 3),
        ("bestiario-enemigos", "Bestiario y Amenazas", "Criaturas del Miasma, bestias regionales y jefes", "skull", 4),
        ("lore-mundo", "Mundo y Sistemas", "Cosmovisión, afinidades, el Miasma y la historia antigua", "book-open", 5)
    ]
    cur.executemany("INSERT INTO categories VALUES (?, ?, ?, ?, ?)", categories)
    con.commit()

def slugify(text):
    text = text.lower()
    text = re.sub(r'[áàäâ]', 'a', text)
    text = re.sub(r'[éèëê]', 'e', text)
    text = re.sub(r'[íìïî]', 'i', text)
    text = re.sub(r'[óòöô]', 'o', text)
    text = re.sub(r'[úùüû]', 'u', text)
    text = re.sub(r'[ñ]', 'n', text)
    text = re.sub(r'[^a-z0-9]+', '-', text)
    return text.strip('-')

def find_avatar(char_id, char_name):
    char_id_clean = char_id.lower().replace("`", "").strip()
    name_clean = char_name.lower().strip()
    
    # 1. Check retratos_grupo
    if os.path.exists(PORTRAITS_DIR):
        for f in os.listdir(PORTRAITS_DIR):
            f_lower = f.lower()
            if (char_id_clean and char_id_clean in f_lower) or (name_clean and name_clean in f_lower):
                src = os.path.join(PORTRAITS_DIR, f)
                dst = os.path.join(AVATARS_DIR, f)
                shutil.copy2(src, dst)
                return f"/assets/avatars/{f}"
                
        # Prota / Kael special mapping
        if "kael" in name_clean or char_id_clean in ["p", "prota", "player_name"]:
            src = os.path.join(PORTRAITS_DIR, "prota.png")
            if os.path.exists(src):
                dst = os.path.join(AVATARS_DIR, "kael.png")
                shutil.copy2(src, dst)
                return "/assets/avatars/kael.png"

    # 2. Check sprites dir
    if os.path.exists(SPRITES_DIR):
        for f in os.listdir(SPRITES_DIR):
            f_lower = f.lower()
            if not f_lower.endswith(".png"): continue
            base_f = f_lower.replace(".png", "").replace("1", "").replace("2", "").replace("-v1", "")
            if name_clean in base_f or (char_id_clean and char_id_clean in base_f):
                src = os.path.join(SPRITES_DIR, f)
                dst = os.path.join(AVATARS_DIR, f)
                shutil.copy2(src, dst)
                return f"/assets/avatars/{f}"

    # 3. Check desktop artisans
    desktop = "/home/gerardo/Desktop"
    if "artisan" in name_clean or "artesana" in name_clean:
        art_src = os.path.join(desktop, "artisan_red_1.png")
        if os.path.exists(art_src):
            dst = os.path.join(AVATARS_DIR, "artisan_red_1.png")
            shutil.copy2(art_src, dst)
            return "/assets/avatars/artisan_red_1.png"

    return None

def extract_canon_characters(con):
    cur = con.cursor()
    if not os.path.exists(CANON_DIR):
        print(f"Directory not found: {CANON_DIR}")
        return

    main_party_names = ["kael", "mira", "theron", "sable", "wren", "ysolda", "dorian", "elyra"]

    for fname in sorted(os.listdir(CANON_DIR)):
        if not fname.endswith(".md") or fname.startswith("00_"):
            continue
            
        filepath = os.path.join(CANON_DIR, fname)
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        lines = content.splitlines()
        if not lines:
            continue
            
        title_line = lines[0].replace("#", "").strip()
        title_parts = [p.strip() for p in title_line.split("/")]
        primary_name = title_parts[0].capitalize()
        subtitle = " / ".join(title_parts[1:]) if len(title_parts) > 1 else ""
        
        metadata = {}
        in_metadata = True
        body_lines = []
        
        for line in lines[1:]:
            line_s = line.strip()
            if not line_s:
                if not in_metadata: body_lines.append("")
                continue
            if in_metadata and line_s.startswith("**") and ":**" in line_s:
                parts = line_s.split(":**", 1)
                k = parts[0].replace("**", "").strip()
                v = parts[1].replace("`", "").strip()
                metadata[k] = v
            elif line_s.startswith("##"):
                in_metadata = False
                body_lines.append(line)
            else:
                body_lines.append(line)
                
        body_text = "\n".join(body_lines).strip()
        
        # Determine category
        name_lower = primary_name.lower()
        is_main = name_lower in main_party_names or "compañer" in metadata.get("Estatus", "").lower() or "protagonista" in metadata.get("Estatus", "").lower()
        category_slug = "personajes-principales" if is_main else "personajes-secundarios"
        
        # Build Infobox JSON
        infobox = {
            "title": primary_name,
            "subtitle": subtitle or metadata.get("Estatus", "Personaje de Braviestale"),
            "attributes": [
                {"label": "Estatus", "value": metadata.get("Estatus", "Canon")},
                {"label": "Origen", "value": metadata.get("Origen", metadata.get("Origen / vínculo geográfico", "Desconocido"))},
                {"label": "Edad", "value": metadata.get("Edad", "Desconocida")},
                {"label": "Afinidad / Don", "value": metadata.get("Don", metadata.get("Afinidad", "Ninguna / No manifestada"))},
                {"label": "Arma / Combate", "value": metadata.get("Arma", metadata.get("Arma / estilo", "No combate"))},
                {"label": "ID en Código", "value": metadata.get("ID narrativo", metadata.get("ID de código", metadata.get("ID de combate", "")))},
            ]
        }
        
        # Avatar image
        avatar_path = find_avatar(metadata.get("ID de código", metadata.get("ID narrativo", name_lower)), name_lower)
        if avatar_path:
            infobox["image"] = avatar_path
            
        # Summary paragraph
        m = re.search(r'##\s*Función narrativa\s*\n+([^#\n][^\n]+)', body_text)
        summary = m.group(1).strip() if m else f"Ficha canónica y trasfondo de {primary_name} en el mundo de Braviestale."
        
        tags = [category_slug, primary_name.lower()]
        if "Don" in metadata: tags.append(metadata["Don"].lower())
        if "Origen" in metadata: tags.append(metadata["Origen"].lower())
        
        slug = slugify(primary_name)
        
        cur.execute("""
        INSERT OR REPLACE INTO articles 
        (slug, title, subtitle, category_slug, summary, content_markdown, infobox_json, image_path, tags)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            slug,
            primary_name,
            subtitle or metadata.get("Estatus", ""),
            category_slug,
            summary,
            content,
            json.dumps(infobox, ensure_ascii=False),
            avatar_path,
            ",".join(tags)
        ))
        
        # FTS
        cur.execute("""
        INSERT INTO articles_fts (slug, title, subtitle, summary, content_markdown, tags)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (slug, primary_name, subtitle, summary, content, ",".join(tags)))
        
        print(f"Extracted Character: {primary_name} ({category_slug}) -> image: {avatar_path}")
        
    con.commit()

def extract_bestiary_and_lore(con):
    cur = con.cursor()
    if not os.path.exists(LORE_FILE):
        print(f"Lore file not found: {LORE_FILE}")
        return
        
    with open(LORE_FILE, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    # Parse bestiary sections (tables)
    sections = re.split(r'###\s*3\.\d+\s*', content)
    for sec in sections[1:]:
        lines = sec.splitlines()
        reg_title = lines[0].split("(")[0].strip()
        reg_slug = slugify(reg_title)
        
        table_lines = [l for l in lines if l.strip().startswith("|")]
        if len(table_lines) > 2:
            headers = [h.strip() for h in table_lines[0].split("|")[1:-1]]
            for row in table_lines[2:]:
                cols = [c.strip() for c in row.split("|")[1:-1]]
                if len(cols) >= 3:
                    monster_name = cols[0].replace("**", "").strip()
                    combat_role = cols[1] if len(cols) > 1 else ""
                    lore_bg = cols[2] if len(cols) > 2 else ""
                    how_to_show = cols[3] if len(cols) > 3 else ""
                    
                    m_slug = slugify(f"enemigo-{monster_name}")
                    m_summary = lore_bg if lore_bg else f"Criatura hostil localizada en {reg_title}."
                    
                    infobox = {
                        "title": monster_name,
                        "subtitle": f"Enemigo de {reg_title}",
                        "attributes": [
                            {"label": "Región / Hábitat", "value": reg_title},
                            {"label": "Rol en Combate", "value": combat_role},
                            {"label": "Naturaleza", "value": "Criatura / Miasma / Bestia"},
                            {"label": "Aparición", "value": how_to_show}
                        ]
                    }
                    
                    md_text = f"""# {monster_name}

**Categoría:** Bestiario y Amenazas  
**Hábitat:** {reg_title}  
**Rol de combate:** {combat_role}  

## Trasfondo y Ecología
{lore_bg}

## Comportamiento y Combate
{combat_role}

## Distribución de Lore y Escena
{how_to_show}
"""
                    cur.execute("""
                    INSERT OR REPLACE INTO articles
                    (slug, title, subtitle, category_slug, summary, content_markdown, infobox_json, image_path, tags)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        m_slug,
                        monster_name,
                        f"Bestia de {reg_title}",
                        "bestiario-enemigos",
                        m_summary,
                        md_text,
                        json.dumps(infobox, ensure_ascii=False),
                        None,
                        f"bestiario,enemigo,{reg_slug},{slugify(monster_name)}"
                    ))
                    
                    cur.execute("""
                    INSERT INTO articles_fts (slug, title, subtitle, summary, content_markdown, tags)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """, (m_slug, monster_name, f"Bestia de {reg_title}", m_summary, md_text, f"bestiario,enemigo,{reg_slug}"))
                    
                    print(f"Extracted Bestiary Entry: {monster_name} ({reg_title})")

    # Lore Articles: Miasma, Cosmovisión, etc.
    lore_entries = [
        ("el-miasma", "El Miasma y la Corrupción", "La energía residual corrupta que deforma el ciclo espiritual de Braviestale",
         "lore-mundo", """# El Miasma y la Corrupción

El **Miasma** es la fuerza corrosiva y espiritual que altera la naturaleza, deforma las voluntades y bloquea el descanso de las almas.

## Principios y Comportamiento
- **Corrupción espiritual:** No es simplemente veneno físico; altera recuerdos, vínculos y el ciclo natural.
- **Manifestaciones:** Genera criaturas carroñeras (Ghouls, Slimes negros), cristalizaciones en cavernas y aberraciones no-muertas.
- **Afrontamiento regional:**
  - En *Lumensia*, se combate mediante ritos de Luz y memoria sagrada.
  - En el *Continente Olvidado*, cubre ruinas enteras donde las almas quedan atadas al ciclo roto.
  - En *Quazelia/Alba*, se investiga bajo prudencia o tabú de forja.
"""),
        ("los-dones-y-afinidades", "Los Dones y Afinidades Elementales", "Los seis principios mágicos y espirituales que rigen la magia y cosmovisión",
         "lore-mundo", """# Los Dones y Afinidades

En Braviestale, los **Dones** no son solo hechizos ofensivos, sino cosmovisiones prácticas y filosofías de vida:

- **Fuego:** Forja, impulso, pasión, riesgo e industria.
- **Agua:** Sanación, calma, empatía, fluidez y adaptación (Don de Mira).
- **Tierra:** Hogar, resistencia, cosecha, memoria de la piedra y lealtad.
- **Aire / Viento:** Viaje, libertad, comercio, mensajería y palabra.
- **Luz:** Memoria, deber, revelación de la verdad y purificación espiritual.
- **Sombra:** Duelo, secreto, discreción y supervivencia en la oscuridad.
"""),
        ("aldenbrock", "Aldenbrock", "Pueblo natal de Kael, Mira y Dorian; marcado por la tragedia del asalto inicial",
         "facciones-reinos", """# Aldenbrock

Aldenbrock es la región inicial de Braviestale, una comunidad trabajadora rodeada de naturaleza y tradiciones forjadas en la piedra y el esfuerzo común.

## Lugares Relevantes
- **Taller de Bram:** Espacio de forja y carpintería de Bram y Kael.
- **Casa de Mira y Consultorio:** Punto de cuidado de heridos y sanación botánica.
- **Casa de Dorian:** Hogar de la familia de Dorian, vinculada a antiguas guardias.
- **El Templo:** Centro de recogimiento espiritual antes de la caída.
""")
    ]

    for slug, title, sub, cat, text in lore_entries:
        infobox = {
            "title": title,
            "subtitle": sub,
            "attributes": [
                {"label": "Tipo", "value": "Lore Fundamental"},
                {"label": "Categoría", "value": cat}
            ]
        }
        cur.execute("""
        INSERT OR REPLACE INTO articles
        (slug, title, subtitle, category_slug, summary, content_markdown, infobox_json, image_path, tags)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (slug, title, sub, cat, sub, text, json.dumps(infobox, ensure_ascii=False), None, f"{cat},{slug}"))
        
        cur.execute("""
        INSERT INTO articles_fts (slug, title, subtitle, summary, content_markdown, tags)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (slug, title, sub, sub, text, f"{cat},{slug}"))
        
        print(f"Extracted Lore Page: {title}")

    con.commit()

def main():
    print("Connecting to SQLite database:", DB_PATH)
    con = sqlite3.connect(DB_PATH)
    init_db(con)
    extract_canon_characters(con)
    extract_bestiary_and_lore(con)
    
    cur = con.cursor()
    total_articles = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    print(f"\nExtraction complete! Total wiki articles loaded: {total_articles}")
    con.close()

if __name__ == "__main__":
    main()
