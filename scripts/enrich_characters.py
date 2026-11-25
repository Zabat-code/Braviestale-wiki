import os
import re
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
VERIFIED_DIR = "/media/gerardo/1C02208A02206ACA2/Braviestale/07-archivo/versiones/Braviestale-unificado/wiki/verificada/personajes"

def enrich():
    if not os.path.exists(VERIFIED_DIR):
        print("Verified dir not found:", VERIFIED_DIR)
        return

    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    files = [f for f in os.listdir(VERIFIED_DIR) if f.endswith(".md")]
    print(f"Found {len(files)} verified character files to inspect.")

    updated_count = 0

    for fname in files:
        char_slug = fname[:-3].lower() # e.g. "mira", "theron", "sable"
        filepath = os.path.join(VERIFIED_DIR, fname)
        
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

        # 1. Color extraction
        color_m = re.search(r'color=[\"\x27](#[a-fA-F0-9]{3,6})[\"\x27]', text)
        theme_color = color_m.group(1) if color_m else None

        # 2. Quotes extraction
        quotes = []
        for m in re.finditer(r"###\s*([^\n]+)\n+.*?```renpy\n(\w+)\s*[\"\x27]([^\"]+)[\"\x27]", text, re.DOTALL):
            label = m.group(1).strip()
            char = m.group(2).strip()
            quote = m.group(3).strip()
            if len(quote) > 12 and not quote.startswith("$") and not quote.startswith("{"):
                quotes.append((label, quote))

        # Check if article exists in DB (try exact slug or partial match)
        row = cur.execute("SELECT id, slug, title, content_markdown, infobox_json FROM articles WHERE slug = ? OR slug LIKE ?", 
                          (char_slug, f"%{char_slug}%")).fetchone()
        
        if not row:
            continue

        art_id, current_slug, title, current_md, current_infobox_json = row

        # Parse current infobox
        infobox = json.loads(current_infobox_json) if current_infobox_json else {"title": title, "attributes": []}
        if theme_color:
            infobox["color"] = theme_color
            # check if color attribute exists
            labels = [a["label"] for a in infobox.get("attributes", [])]
            if "Color de Diálogo" not in labels:
                infobox["attributes"].append({"label": "Color de Diálogo", "value": f"<span style='color:{theme_color};font-weight:bold;'>{theme_color} ■</span>"})

        # Build Quotes Markdown Section if we have quotes and not already in text
        new_md = current_md
        if quotes and "## Citas y Diálogos Notables" not in current_md:
            # pick up to 6 distinct quotes
            sample_quotes = quotes[:6]
            quotes_md = "\n\n## Citas y Diálogos Notables\n\n"
            for label, q in sample_quotes:
                clean_label = label.replace('_', ' ').capitalize()
                quotes_md += f"> **«{q}»**  \n> — *Escena: {clean_label}*\n\n"
            new_md += quotes_md

        # Update article
        cur.execute("""
            UPDATE articles
            SET infobox_json = ?,
                content_markdown = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (json.dumps(infobox, ensure_ascii=False), new_md, art_id))

        # Update FTS
        cur.execute("DELETE FROM articles_fts WHERE slug = ?", (current_slug,))
        cur.execute("""
            INSERT INTO articles_fts (slug, title, subtitle, summary, content_markdown, tags)
            SELECT slug, title, subtitle, summary, content_markdown, tags FROM articles WHERE id = ?
        """, (art_id,))

        updated_count += 1
        print(f"Enriched: {title} ({current_slug}) -> color: {theme_color}, quotes: {len(quotes)}")

    con.commit()
    con.close()
    print(f"\nDone! Enriched {updated_count} characters with in-game quotes and dialogue colors.")

if __name__ == "__main__":
    enrich()
