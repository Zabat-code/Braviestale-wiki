#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
load_weapons_items.py
Carga armas e ítems de Braviestale en la wiki DB.
Datos extraídos de:
  - 08_armas.rpy (fórmulas, stats base por familia)
  - armas_sistema.json (nombres por familia/nivel/variante + precios)
  - 79_armas_accesibles.rpy (tiendas, materiales, consumibles)
  - 86_objetos_botica_sable_destigio.rpy (ítems especiales, runas dobles)
  - 01_config.rpy (ARMAS_PERSONAJE)
"""

import sqlite3, json, re, sys
from pathlib import Path

DB_PATH = Path("/home/gerardo/Desktop/braviestale-wiki/data/braviestale_wiki.db")

# ── Personaje → (don, familia_arma) ──────────────────────────────────────────
ARMAS_PERSONAJE = {
    "Dorian":  ("tierra",  "impacto"),
    "Mira":    ("agua",    "proyectil"),
    "Theron":  ("fuego",   "mazas"),
    "Wren":    ("luz",     "punzante"),
    "Elyra":   ("aire",    "proyectil"),
    "Sable":   (None,      "corte"),        # perdió su Don; domina todas
    "Protagonista": (None, "cualquiera"),   # el jugador elige
}

FAMILIA_DISPLAY = {
    "corte":     "Espada / Corte",
    "punzante":  "Lanza / Punzante",
    "mazas":     "Maza / Contundente",
    "impacto":   "Hacha / Impacto",
    "proyectil": "Arco / Proyectil",
    "manolimpia":"Mano Limpia / Puñetazos",
}

# Bonos de stats por familia de arma (de ARMAS_STAT_BONOS en 08_armas.rpy)
FAMILIA_STAT_BONOS = {
    "corte":     {"FUE": 4, "AGI": 2},
    "punzante":  {"FUE": 2, "PER": 4},
    "mazas":     {"FUE": 5, "DEF": 2},
    "impacto":   {"FUE": 6, "VIT": 2},
    "proyectil": {"PER": 5, "AGI": 3, "SUE": 2},
    "manolimpia":{"AGI": 4, "PER": 2, "DEF": 2},
}

# Daño base por familia y nivel (de 08_armas.rpy ARMAS_DB)
DAMAGE_BY_FAMILY_LEVEL = {
    "corte":     {1:5,2:10,3:15,4:22,5:30,6:40,7:52,8:66,9:82,10:100},
    "punzante":  {1:4,2:8, 3:13,4:19,5:26,6:35,7:46,8:59,9:74,10:90},
    "mazas":     {1:6,2:12,3:18,4:26,5:36,6:48,7:62,8:78,9:96,10:115},
    "impacto":   {1:7,2:14,3:22,4:32,5:44,6:58,7:74,8:92,9:112,10:135},
    "proyectil": {1:5,2:10,3:16,4:24,5:34,6:46,7:60,8:76,9:94,10:115},
    "manolimpia":{1:4,2:8, 3:13,4:19,5:26,6:35,7:46,8:59,9:74,10:90},
}

# Precios por nivel (de armas_sistema.json)
PRECIOS_NIVEL = {1:20,2:35,3:50,4:75,5:110,6:160,7:230,8:320,9:450,10:650}

# Personajes compatibles por familia
COMPATIBLES = {
    "corte":     ["Sable", "Protagonista"],
    "punzante":  ["Wren", "Protagonista"],
    "mazas":     ["Theron", "Protagonista"],
    "impacto":   ["Dorian", "Protagonista"],
    "proyectil": ["Mira", "Elyra", "Protagonista"],
    "manolimpia":["Protagonista", "Sable"],  # Sable domina todas
}

# Tiendas por región (de ARSENAL_TIENDAS en 79_armas_accesibles.rpy)
TIENDAS = {
    "ALD":        "Forja de Aldenbrock (Bram) — niveles 1-3",
    "CID":        "Herrería de la Ciudadela (Thrain) — niveles 4+",
    "BAL":        "Baloria",
    "ROV":        "Rovina",
    "WYN":        "Wynfort",
    "LUM":        "Lumeria",
    "SLV":        "Silvana",
    "EXT":        "Extenia",
    "QAZ":        "Quazelia — armas de nivel 10",
}

# Colores temáticos por familia
COLORES_FAMILIA = {
    "corte":     "#c0a060",  # oro/acero
    "punzante":  "#6080c0",  # azul marino
    "mazas":     "#804040",  # rojo oscuro
    "impacto":   "#806020",  # marrón oscuro
    "proyectil": "#408060",  # verde cazador
    "manolimpia":"#604080",  # púrpura
}

# ── Armas canónicas por familia (representante de cada nivel, variante 0) ─────
# Extraído del JSON armas_sistema.json
ARMAS_CANONICAS = {
    "corte": {
        1: "Espada de Bandido", 2: "Hoja Guerrera", 3: "Espada Militar",
        4: "Espada Reforzada", 5: "Espada del Centinela", 6: "Espada Real",
        7: "Espada del Anciano", 8: "Espada del Destino", 9: "Espada Santa",
        10: "Holy Blade",
    },
    "punzante": {
        1: "Lanza Costera", 2: "Aguijón Costera", 3: "Aguijón Pesada",
        4: "Lanza del Tritón", 5: "Lanza de la Alianza", 6: "Lanza del Guardián",
        7: "Lanza del Vacío", 8: "Lanza del Destino", 9: "Lanza Absoluta",
        10: "Silencio Absoluto",
    },
    "mazas": {
        1: "Maza de Hierro", 2: "Martillo Cavernaria", 3: "Martillo Acorazada",
        4: "Maza del Cíclope", 5: "Maza de la Montaña", 6: "Maza del Juicio",
        7: "Maza Cataclismo", 8: "Maza del Destino", 9: "Maza Final",
        10: "Cataclismo",
    },
    "impacto": {
        1: "Hacha de Hierro", 2: "Hacha de Guerra de la Caída", 3: "Hacha de Guerra de la Tormenta",
        4: "Hacha del Berserker", 5: "Hacha de la Montaña", 6: "Hacha de la Aniquilación",
        7: "Hacha Rompe Mundos", 8: "Hacha del Destino", 9: "Hacha del Juicio",
        10: "Rompe Mundos",
    },
    "proyectil": {
        1: "Arco Curvo", 2: "Ballesta de la Centauro", 3: "Ballesta Élfica",
        4: "Arco Venenoso", 5: "Arco de la Sirena", 6: "Arco del Cazador",
        7: "Arco del Viento", 8: "Arco del Destino", 9: "Arco del Fin",
        10: "Rifle del Fin",
    },
    "manolimpia": {
        1: "Guantes de Cuero", 2: "Guanteletes de la Orca", 3: "Guanteletes de Acero",
        4: "Guantes del Vacío", 5: "Guantes del Monje", 6: "Guantes del Viento",
        7: "Guantes del Destino", 8: "Guantes del Juicio", 9: "Guantes del Fin",
        10: "Puño del Destino",
    },
}

# ── Ítems / Consumibles ───────────────────────────────────────────────────────
ITEMS_DATA = [
    {
        "id": "pocion",
        "nombre": "Poción",
        "efecto": "Restaura PV (30% del máximo de HP del objetivo)",
        "precio": 18,
        "donde": "Boticaria de Aldenbrock (Ysolda), Boticaria de la Ciudadela, recompensas de misiones",
        "descripcion": "El remedio estándar de cualquier aventurero. Una poción de hierbas que restaura una cantidad moderada de Puntos de Vida. No reanima personajes caídos.",
        "tags": "consumible,curativo,boticaria",
    },
    {
        "id": "dupocion",
        "nombre": "Dupoción",
        "efecto": "Restaura el doble de PV que una Poción normal (60% del HP máximo)",
        "precio": 36,  # precio_con_carisma(18)*2
        "donde": "Boticarias exclusivamente (no se fabrica ni se encuentra en botín)",
        "descripcion": "Una poción concentrada que cura el doble que la versión corriente. Solo se comercializa en boticarias. No reanima personajes caídos.",
        "tags": "consumible,curativo,boticaria,especial",
    },
    {
        "id": "antidoto",
        "nombre": "Antídoto",
        "efecto": "Elimina el estado de veneno de un aliado",
        "precio": 28,
        "donde": "Boticaria de Aldenbrock, Boticaria de la Ciudadela, recompensas de misiones",
        "descripcion": "Contrarresta cualquier veneno activo. Imprescindible en zonas con bestias ponzoñosas o enemigos que aplican el estado Envenenado.",
        "tags": "consumible,curativo,boticaria",
    },
    {
        "id": "estimulante",
        "nombre": "Estimulante",
        "efecto": "Aplica el estado Fuerza (+30% ATQ físico) durante varios turnos",
        "precio": 70,
        "donde": "Boticaria de Aldenbrock, Boticaria de la Ciudadela",
        "descripcion": "Un preparado que potencia temporalmente la fuerza del usuario. Muy útil antes de enfrentamientos difíciles.",
        "tags": "consumible,potenciador,boticaria",
    },
    {
        "id": "runa_doble_ataque",
        "nombre": "Runa de Ataque Doble",
        "efecto": "Duplica el ataque físico y mágico durante 3 turnos en batalla",
        "precio": 70,
        "donde": "Boticarias y Forjas (venta directa, sin crafteo)",
        "descripcion": "Una runa de poder concentrado. Al usarla en combate, el personaje objetivo duplica su potencia de ataque físico y mágico durante tres turnos completos.",
        "tags": "consumible,runa,boticaria,forja,potenciador",
    },
    {
        "id": "runa_doble_defensa",
        "nombre": "Runa de Defensa Doble",
        "efecto": "Duplica la defensa física y mágica durante 3 turnos en batalla",
        "precio": 70,
        "donde": "Boticarias y Forjas (venta directa, sin crafteo)",
        "descripcion": "Una runa defensiva que envuelve al aliado en un escudo mágico temporal, duplicando su capacidad de resistir ataques físicos y mágicos.",
        "tags": "consumible,runa,boticaria,forja,defensivo",
    },
    {
        "id": "runa_doble_velocidad",
        "nombre": "Runa de Velocidad Doble",
        "efecto": "Duplica la velocidad (AGI) durante 3 turnos en batalla",
        "precio": 70,
        "donde": "Boticarias y Forjas (venta directa, sin crafteo)",
        "descripcion": "Al activar esta runa, el personaje actúa con una agilidad sobrenatural, duplicando su velocidad en el sistema de turnos durante tres rondas.",
        "tags": "consumible,runa,boticaria,forja,velocidad",
    },
    {
        "id": "elixir_menor",
        "nombre": "Elixir Menor",
        "efecto": "Restaura PV y MP de un aliado (cantidad moderada)",
        "precio": 50,
        "donde": "Boticaria de la Ciudadela y zonas avanzadas",
        "descripcion": "Un preparado alquímico que combina propiedades curativas con regeneración de maná. Útil cuando se necesita recuperar tanto salud como energía mágica.",
        "tags": "consumible,curativo,boticaria",
    },
    {
        "id": "elixir_mayor",
        "nombre": "Elixir Mayor",
        "efecto": "Restaura grandes cantidades de PV y MP",
        "precio": 120,
        "donde": "Boticarias de zonas avanzadas (Extenia, Quazelia)",
        "descripcion": "El elixir más potente disponible en el mercado. Restaura una cantidad significativa de salud y puntos de maná. Costoso pero invaluable en situaciones críticas.",
        "tags": "consumible,curativo,boticaria,avanzado",
    },
    {
        "id": "balsamo",
        "nombre": "Bálsamo",
        "efecto": "Cura PV gradualmente durante varios turnos",
        "precio": 20,
        "donde": "Boticarias generales",
        "descripcion": "Un ungüento regenerativo de acción lenta. Aplica curación sostenida a lo largo de varios turnos de combate.",
        "tags": "consumible,curativo,boticaria,regeneracion",
    },
    {
        "id": "tonico",
        "nombre": "Tónico",
        "efecto": "Restaura MP de un aliado",
        "precio": 30,
        "donde": "Boticarias generales (también llamado Éter en algunos diálogos)",
        "descripcion": "Un preparado de cristales mágicos disueltos que repone los Puntos de Maná. Esencial para magos y sanadores en combates prolongados.",
        "tags": "consumible,magico,boticaria",
    },
    {
        "id": "pocion_hierbas",
        "nombre": "Poción de Hierbas",
        "efecto": "Restaura una pequeña cantidad de PV (versión económica de la Poción)",
        "precio": 18,
        "donde": "Boticarias de Aldenbrock y pueblos pequeños",
        "descripcion": "Un remedio casero elaborado con hierbas silvestres. Menos potente que la poción estándar pero más accesible en las primeras etapas del juego.",
        "tags": "consumible,curativo,boticaria,basico",
    },
    {
        "id": "pocion_mayor",
        "nombre": "Poción Mayor",
        "efecto": "Restaura una gran cantidad de PV",
        "precio": 60,
        "donde": "Boticarias de zonas avanzadas",
        "descripcion": "Una versión mejorada de la poción estándar con mayor concentración de principios activos. Restaura significativamente más Puntos de Vida.",
        "tags": "consumible,curativo,boticaria,avanzado",
    },
]

# ── Helpers ───────────────────────────────────────────────────────────────────
def slugify(nombre):
    s = nombre.lower()
    for src, dst in [(" ","_"),("/","_"),("á","a"),("é","e"),("í","i"),("ó","o"),("ú","u"),("ñ","n"),("ü","u")]:
        s = s.replace(src, dst)
    s = re.sub(r"[^a-z0-9_]", "", s)
    return s

def stat_bonos_txt(familia):
    bonos = FAMILIA_STAT_BONOS.get(familia, {})
    return ", ".join(f"{k} +{v}" for k, v in bonos.items()) if bonos else "—"

def compatibles_txt(familia):
    return ", ".join(COMPATIBLES.get(familia, []))

def don_txt(familia):
    dones = []
    for personaje, (don, fam) in ARMAS_PERSONAJE.items():
        if fam == familia and don:
            dones.append(f"{personaje} (Don de {don.capitalize()})")
    return ", ".join(dones) if dones else "Ninguno específico"

# ── Generación de artículos ───────────────────────────────────────────────────
def generar_armas():
    armas = []
    for familia, niveles in ARMAS_CANONICAS.items():
        for nivel, nombre in niveles.items():
            dano = DAMAGE_BY_FAMILY_LEVEL[familia][nivel]
            precio = PRECIOS_NIVEL[nivel]
            bonos = stat_bonos_txt(familia)
            compatibles = compatibles_txt(familia)
            don_req = don_txt(familia)
            tipo_display = FAMILIA_DISPLAY[familia]
            color = COLORES_FAMILIA[familia]

            # Tiendas donde se puede encontrar
            if nivel <= 3:
                tienda = "Forja de Aldenbrock — niveles 1-3"
            elif nivel <= 9:
                tienda = "Herrería de la Ciudadela y regiones intermedias"
            else:
                tienda = "Quazelia (nivel máximo) · Raras"

            slug = f"arma-{slugify(nombre)}"
            summary = f"{tipo_display} de nivel {nivel}. Daño base: {dano}. {bonos}."

            infobox = json.dumps({
                "title": nombre,
                "subtitle": tipo_display,
                "color": color,
                "attributes": [
                    {"label": "Tipo", "value": tipo_display},
                    {"label": "Nivel", "value": str(nivel)},
                    {"label": "Daño base", "value": str(dano)},
                    {"label": "Bonos de stats", "value": bonos},
                    {"label": "Precio", "value": f"{precio} monedas"},
                    {"label": "Personajes compatibles", "value": compatibles},
                    {"label": "Don requerido", "value": don_req},
                    {"label": "Dónde conseguir", "value": tienda},
                ]
            }, ensure_ascii=False)

            # Content Markdown
            content = f"""## {nombre}

{nombre} es un arma de tipo **{tipo_display}** de nivel **{nivel}** en Braviestale.

## Stats de Combate

| Atributo | Valor |
|---|---|
| Tipo de arma | {tipo_display} |
| Nivel | {nivel} / 10 |
| Daño base | {dano} |
| Bonos de stats | {bonos} |
| Precio en tienda | {precio} monedas |

## Personajes Compatibles

{compatibles}

> Las armas de tipo **{familia}** otorgan bonificaciones especiales a: {bonos}.

## Dónde Conseguir

{tienda}

> El sistema de armas de Braviestale ofrece **10 niveles** por familia, con 3 variantes de nombre por nivel. Las armas de nivel 1-3 están disponibles en Aldenbrock; las de nivel 4+ se desbloquean progresivamente según el nivel del jugador.

## Variantes

Cada nivel de esta familia dispone de **3 variantes de nombre** con stats idénticos (ej. Espada / Hoja / Filo). Solo el nombre visible cambia; el rendimiento en combate es el mismo.

## Notas

- Las armas se compran directamente en las forjas sin necesidad de crafteo.
- Se pueden vender al **75%** de su precio base en la forja o boticaria.
- Cambiar de arma no cambia el Don del personaje; ciertas técnicas requieren una familia específica.
"""
            armas.append({
                "slug": slug,
                "title": nombre,
                "subtitle": tipo_display,
                "category_slug": "armas-equipo",
                "summary": summary,
                "content_markdown": content,
                "infobox": infobox,
                "tags": f"arma,{familia},nivel-{nivel}",
            })
    return armas


def generar_items():
    items = []
    for it in ITEMS_DATA:
        slug = f"item-{slugify(it['nombre'])}"
        summary = f"{it['efecto']}. Precio: {it['precio']} monedas."

        infobox = json.dumps({
            "title": it["nombre"],
            "subtitle": "Ítem consumible",
            "color": "#2a6040",
            "attributes": [
                {"label": "Efecto", "value": it["efecto"]},
                {"label": "Precio", "value": f"{it['precio']} monedas"},
                {"label": "Dónde conseguir", "value": it["donde"]},
            ]
        }, ensure_ascii=False)

        content = f"""## {it['nombre']}

{it['descripcion']}

## Efecto

{it['efecto']}

## Dónde Conseguir

{it['donde']}

## Precio

**{it['precio']} monedas** (antes del descuento por Carisma).

> El precio puede reducirse hasta un **30%** si el protagonista tiene un alto stat de Carisma.
"""
        items.append({
            "slug": slug,
            "title": it["nombre"],
            "subtitle": "Ítem consumible",
            "category_slug": "objetos-consumibles",
            "summary": summary,
            "content_markdown": content,
            "infobox": infobox,
            "tags": it["tags"],
        })
    return items


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Paso 2: Categorías
    cur.executescript("""
        INSERT OR IGNORE INTO categories (slug, name, description, icon, sort_order) VALUES
          ('armas-equipo', 'Armas y Equipo', 'Armas, armaduras y equipo disponible en Braviestale', 'sword', 5);
        INSERT OR IGNORE INTO categories (slug, name, description, icon, sort_order) VALUES
          ('objetos-consumibles', 'Objetos e Ítems', 'Consumibles, ingredientes y objetos del mundo de Braviestale', 'package', 6);
    """)
    conn.commit()
    print("✓ Categorías insertadas/verificadas.")

    # Generar datos
    armas = generar_armas()
    items = generar_items()

    armas_ok = 0
    items_ok = 0

    for art in armas + items:
        try:
            cur.execute("""
                INSERT INTO articles
                  (slug, title, subtitle, category_slug, summary, content_markdown, infobox, tags)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(slug) DO UPDATE SET
                  title=excluded.title,
                  subtitle=excluded.subtitle,
                  category_slug=excluded.category_slug,
                  summary=excluded.summary,
                  content_markdown=excluded.content_markdown,
                  infobox=excluded.infobox,
                  tags=excluded.tags,
                  updated_at=CURRENT_TIMESTAMP
            """, (
                art["slug"], art["title"], art["subtitle"],
                art["category_slug"], art["summary"],
                art["content_markdown"], art["infobox"], art["tags"]
            ))
            if art["category_slug"] == "armas-equipo":
                armas_ok += 1
            else:
                items_ok += 1
        except Exception as e:
            print(f"  ✗ Error en '{art['title']}': {e}", file=sys.stderr)

    conn.commit()
    conn.close()

    print(f"✓ Armas insertadas/actualizadas: {armas_ok}")
    print(f"✓ Ítems insertados/actualizados: {items_ok}")
    print(f"✓ TOTAL: {armas_ok + items_ok} artículos")
    return armas_ok, items_ok


if __name__ == "__main__":
    main()
