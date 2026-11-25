#!/usr/bin/env python3
"""
load_enemies.py — Extrae datos de enemigos del juego Braviestale
e inserta/actualiza artículos en braviestale_wiki.db.
"""

import json
import sqlite3
import os
import re

DB_PATH = "/home/gerardo/Desktop/braviestale-wiki/data/braviestale_wiki.db"
SPRITES_DIR = "/home/gerardo/Desktop/braviestale-wiki/public/assets/avatars/enemies/"

# ─── Datos de flavor / lore (13_bestiario.rpy) ───────────────────────────────
BESTIARIO_FLAVOR = {
    "cuervo_del_bosque": "Cuervos que atacan en oleadas entre los árboles. Sus picados y graznidos impiden detenerse en el camino.",
    "goblin_ratero":        "Rapaz de las averías. Entra por donde nadie mira y se va con lo que le queda a mano.",
    "goblin_merodeador":    "Acecha entre los huertos. Más coraje que criterio: roba y huye antes que pelee.",
    "lobo_ceniza":          "Depredador de caminos. Caza en manada y ataca por flanqueo.",
    "jabalí_acorazado":     "Furioso por la cresta que le crece sobre el lomo. Embiste y no se detiene.",
    "ent_joven":            "Raíz que sí camina. Todavía no ha aprendido a mentir sobre su edad.",
    "troll_bosque":         "Gigante de los árboles viejos. Lento, macizo y terriblemente difícil de mover.",
    "triton_costero":       "Guardián de los arrecifes. Su lanza define hasta dónde se puede nadar.",
    "cangrejo_colosal":     "Caparazón como un escudo de madera. Avanza sin prisa y no retrocede.",
    "harpia_salina":        "Vigila la costa desde arriba y marca en picado a quien se aparte del camino.",
    "sirena_errante":       "Canta desde la orilla. Lo que promete la marea no siempre lo entrega.",
    "bandido_costero":      "Desafia en el camino con más de lo que trae. Se le puede negociar y se le puede vencer.",
    "ladron_muelle":        "Vive de los barcos. Conoce cada hueco del muelle y cada hora sin vigilancia.",
    "sectario_sombra":      "Carga un emblema que no le pertenece. Sonríe poco y obedece mucho.",
    "arpia_negra":          "El viento la sostiene y ella lo guía. Busca altura antes de atacar.",
    "orco_pescador":        "Paciencia de pescador, fuerza de bruto. Espera sentado y golpea de pie.",
    "manticora_costera":     "Cola envenenada que deja el mar infusionado. Prefiere observar antes de lanzarse.",
    "tiburon_arena_menor":  "Nada en la arena como si fuera agua. El impacto deja cráter.",
    "alraune_joven":        "Flor que se arrastra y muerde. Esconde néctar para quien lo necesite.",
    "centauro_bosque":      "Vive entre los árboles y conoce cada sendero. Rara vez baja al suelo.",
    "satiro_errante":       "Ridículo hasta que deja de serlo. Canta para distraer y pica para terminar.",
    "espiritu_raiz":        "Cuidador de lo que crece. Viene del bosque y guarda su memoria.",
    "soldado_extenia":      "Infantería de la corona. Disciplinado, fiable y sin acceso a las decisiones grandes.",
    "caballero_extenia":    "Caballería acorazada del reino. Su escudo es casi opaco y su carga se sufre.",
    "mago_corte":           "De la escuela palaciega. Estudia el fuego hasta que deja de distinguirlo de una herramienta.",
    "dragontino_militar":   "Cruce de investigación y guerra. No respalda, pero no se le ve el cansancio.",
    "quimera_miasma":       "Varias cosas en un cuerpo. Cambia de arriba para abajo según le convenga.",
    "basilisco_ceniza":     "Su mirada deja ceniza. Mantiene la distancia y castiga el acercamiento.",
    "ciclope_mutado":       "Gigante de un solo ojo, hinchado por el Miasma. Golpea donde no mira.",
    "sombra_humana":        "Toma la silueta de quien recuerda y la usa como abrigo.",
    "dron_quazelia":        "Sonda de exploración. No entiende por qué le llevan un arma contra él.",
    "automata_guardia":     "Centinela de área. Cumplimiento literal de la última orden que recibió.",
    "torreta_veltes":       "Defensa fija de área. Todo lo que entra en su radio, lo reduce a pieza.",
    "karmilla":             "Alma oscura que se prende de los que llegan. Ayuda y luego persigue.",
    "karmilla_arpia":       "Forma mayor de Karmilla. Sus alas ya responden solas.",
    "morwena":              "Predicadora de los límites. Ataca desde arriba y rompe los límites del grupo.",
    "destigio":             "El hombre detrás de la secta. Cambia de brujería con cada ronda.",
    "destigio_ascendido":   "La segunda forma de Destigio. Ya no disimula.",
    "gorrak":               "Campeón del coliseo. Carga una fuerza que se prepara un turno antes de golpear.",
    "echidna":              "Capturadora. Lo que atrapa no vuelve a la aldea por su cuenta.",
    "lothar":               "La quimera del laboratorio. Tiene fragmentos de varias criaturas y ataca al grupo entero.",
    "quimera_laboratorio":  "Experimento inacabado. Mezcla instinto y tecnología sin criterio.",
    "dolor":                "Lo que queda cuando se arranca la yema de un recuerdo. Duele por condición, no por elección.",
    "tristeza":             "Carga común, forma propia. Pesa lo suficiente para que nadie la levante.",
    "robot_guardia":        "Unidad Veltes de patrulla. No negocia, no duda, no se detiene.",
    "robot_centinela":      "Unidad Veltes de vigilancia. Prioriza el objetivo más débil.",
    "robot_jefe":           "Unidad principal del búnker. Coordina a las demás y da la orden final.",
    "monstruo_marino":      "Lo que vive bajo la bahía. Sube cuando el barco se llena de confianza.",
    "tiburon_arena":        "El mismo Tiburón del mar, pero mayor y con menos paciencia.",
    "lobo_lider_huerto":    "El grande de la manada. Es el que entra al huerto.",
    "cuervo_karmilla":      "Ave de guarda de Karmilla. Vuelve siempre con el mismo mensaje.",
    "manticora_alfa":       "Matriarca de la especie. Conduce y deja actuar a las demás.",
    "ciclope_acorazado":    "Variante de élite del cíclope mutado. Placas coronal y muy poca paciencia.",
    "sirena_matriarca":     "La voz que organiza a las sirenas. Canta con más autoridad y más peligro.",
    "ysolda_poseida":       "La sacerdotisa con la Sombra encima. Habla, pero ya no del todo ella.",
    "sable":                "Combatiente humana extremadamente rápida. Perdió su Don de Sombra y sigue peleando igual.",
}

ZONA_NOMBRES = {
    "aldenbrock":          "Aldenbrock y el Bosque Gris",
    "caleta_rovena":       "Caleta Rovena",
    "puerto_ballenar":     "Puerto Ballenar",
    "bahia_wyndmere":      "Bahía Wyndmere",
    "lumenia":             "Lumensia",
    "slevferia":           "Slevferia",
    "extenia":             "Extenia",
    "continente_olvidado": "Continente Olvidado",
    "quazelia":            "Quazelia y las ruinas de Veltes",
    "ciudadela":           "Ciudadela",
    "coliseo":             "Coliseo",
    "gremio":              "Gremio de Aventureros",
}

JOB_NOMBRES = {
    "tanque":     "Tanque",
    "guerrero":   "Guerrero",
    "berserker":  "Berserker",
    "ladron":     "Ladrón",
    "arquero":    "Arquero",
    "mago":       "Mago",
    "curandero":  "Curandero",
    "saboteador": "Saboteador",
    "monje":      "Monje",
    "bestia":     "Bestia",
    "maquinista": "Maquinista",
    "oscuro":     "Oscuro",
}

ELEMENTO_COLOR = {
    "fuego":  "#ef4444",
    "agua":   "#3b82f6",
    "tierra": "#a16207",
    "aire":   "#6366f1",
    "luz":    "#fbbf24",
    "sombra": "#7c3aed",
    None:     "#64748b",
}

JEFES = {
    "karmilla", "karmilla_arpia", "morwena", "destigio", "destigio_ascendido",
    "gorrak", "echidna", "lothar", "quimera_laboratorio", "dolor", "tristeza",
    "robot_jefe", "monstruo_marino", "tiburon_arena", "ysolda_poseida",
    "manticora_alfa", "ciclope_acorazado", "sirena_matriarca",
}

BESTIARIO_EXTRA = {
    "karmilla": "Karmilla",
    "karmilla_arpia": "Karmilla Arpía",
    "morwena": "Morwena — Grifo",
    "destigio": "Destigio",
    "destigio_ascendido": "Destigio Ascendido",
    "gorrak": "Gorrak",
    "echidna": "Echidna",
    "lothar": "Lothar Quimera",
    "quimera_laboratorio": "Quimera del Laboratorio",
    "dolor": "Dolor",
    "tristeza": "Tristeza",
    "robot_guardia": "Robot Guardia",
    "robot_centinela": "Robot Centinela",
    "robot_jefe": "Robot Jefe",
    "monstruo_marino": "Monstruo Marino",
    "tiburon_arena": "Tiburón de Arena",
    "ysolda_poseida": "Ysolda Poseída",
    "lobo_lider_huerto": "Lobo Líder del Huerto",
    "cuervo_karmilla": "Cuervo de Karmilla",
    "manticora_alfa": "Mantícora Alfa",
    "ciclope_acorazado": "Cíclope Acorazado",
    "sirena_matriarca": "Sirena Matriarca",
    "sable": "Sable",
}

# ─── Mapeo sprite → archivo PNG disponible ────────────────────────────────────
# Se construye dinámicamente desde los archivos copiados al wiki.
def listar_sprites_disponibles():
    sprites = {}
    if not os.path.isdir(SPRITES_DIR):
        return sprites
    for fname in os.listdir(SPRITES_DIR):
        if fname.endswith(".png"):
            base = fname[:-4]  # sin .png
            sprites[base] = fname
    return sprites

def encontrar_sprite(eid, sprite_key, sprites_disponibles):
    """Devuelve el nombre de archivo del sprite, o None."""
    candidatos = []
    if sprite_key:
        candidatos.append(sprite_key)
    candidatos.append(eid + "1")
    candidatos.append(eid)
    # aliases del juego
    aliases = {
        "goblin_ratero": "goblin1",
        "goblin_merodeador": "goblin1",
        "lobo_ceniza": "lobo_salvaje1",
        "troll_bosque": "troll1",
        "alraune_joven": "alraune1",
        "lobo_lider_huerto": "lobo_salvaje1",
        "sable": "sable1",
        "morwena": "morwena1",
        "destigio_ascendido": "destigio1",
        "karmilla_arpia": "karmilla_alterada",
        "cuervo_del_bosque": "cuervo-bosque-v1",
    }
    if eid in aliases:
        candidatos.append(aliases[eid])
    for c in candidatos:
        if c in sprites_disponibles:
            return sprites_disponibles[c]
    return None

def nombre_item(item_id, items_map):
    return items_map.get(item_id, item_id.replace("_", " ").capitalize())

def afinidades_texto(afin):
    if not afin:
        return "Sin afinidades elementales especiales."
    partes = []
    traducciones = {"debil": "Vulnerable", "resiste": "Resiste", "nulo": "Inmune", "absorbe": "Absorbe"}
    for elem in ("fuego", "agua", "tierra", "aire", "luz", "sombra"):
        nivel = afin.get(elem)
        if nivel and nivel != "normal":
            partes.append(f"{traducciones.get(nivel, nivel)} {elem.capitalize()}")
    return " · ".join(partes) if partes else "Sin debilidades ni resistencias claras."

def drops_texto(drops, items_map):
    if not drops:
        return "Ninguno conocido"
    partes = []
    for d in drops[:3]:
        nombre = nombre_item(d["item"], items_map)
        pct = int(round(d["probabilidad"] * 100))
        partes.append(f"{nombre} ({pct}%)")
    return ", ".join(partes)

def tipo_criatura(eid, job, es_jefe):
    if es_jefe or eid in JEFES:
        return "Jefe"
    return JOB_NOMBRES.get(job, job.capitalize() if job else "Desconocido")

def build_content_markdown(eid, datos, items_map):
    nombre = datos.get("nombre", eid)
    flavor = BESTIARIO_FLAVOR.get(eid, "Criatura sin registro detallado.")
    zona = datos.get("zona", "")
    zona_nombre = ZONA_NOMBRES.get(zona, zona.replace("_", " ").capitalize() if zona else "Desconocida")
    job = datos.get("job", "")
    job_nombre = JOB_NOMBRES.get(job, job.capitalize() if job else "Desconocido")
    nivel = datos.get("nivel")
    hp = datos.get("hp")
    mp = datos.get("mp")
    atk = datos.get("atk")
    df = datos.get("df")
    agi = datos.get("agi")
    mag = datos.get("mag")
    mdef = datos.get("mdef")
    elemento = datos.get("elemento") or "—"
    afin = datos.get("afin", {})
    drops = datos.get("drops", [])
    es_jefe = datos.get("jefe", False) or eid in JEFES
    oro_min = datos.get("oro_min")
    oro_max = datos.get("oro_max")

    md = f"""{flavor}

## Datos de Combate

| Atributo | Valor |
|---|---|
| **Nivel** | {nivel if nivel else "—"} |
| **Job** | {job_nombre} |
| **Elemento** | {elemento.capitalize()} |
| **¿Jefe?** | {"Sí" if es_jefe else "No"} |
"""
    if hp is not None:
        md += f"| **HP** | {hp} |\n"
    if mp is not None:
        md += f"| **PM** | {mp} |\n"
    if atk is not None:
        md += f"| **ATK** | {atk} |\n"
    if df is not None:
        md += f"| **DEF** | {df} |\n"
    if agi is not None:
        md += f"| **AGI** | {agi} |\n"
    if mag is not None:
        md += f"| **MAG** | {mag} |\n"
    if mdef is not None:
        md += f"| **MDEF** | {mdef} |\n"

    md += f"""
## Región

Aparece en: **{zona_nombre}**

## Afinidades Elementales

{afinidades_texto(afin)}

## Botín
"""
    if drops:
        for d in drops:
            nombre_item_str = nombre_item(d["item"], items_map)
            pct = int(round(d["probabilidad"] * 100))
            md += f"- **{nombre_item_str}** — {pct}% de probabilidad\n"
    else:
        md += "- Ningún botín registrado.\n"

    if oro_min is not None:
        md += f"\n**Oro:** {oro_min}–{oro_max} monedas\n"

    if job in JOB_NOMBRES:
        job_desc_map = {
            "tanque":     "Mucha vida y defensa, poca movilidad. Aguanta el primer golpe.",
            "guerrero":   "Daño y resistencia equilibrados. No tiene una debilidad clara.",
            "berserker":  "Daño muy alto, defensa baja. Si lo frenas, se desarma.",
            "ladron":     "Rapidísimo y frágil. Ataca al más débil.",
            "arquero":    "Velocidad y alcance. Prefiere golpear antes de exponerse.",
            "mago":       "Daño mágico alto, defensa baja. Busca aplicar estados elementales.",
            "curandero":  "Se cura a sí mismo cuando queda herido. Rara vez ataca.",
            "saboteador": "Aplica debilidades antes de golpear. Busca debilitar al grupo.",
            "monje":      "Agilidad equilibrada y buen control del ritmo de turno.",
            "bestia":     "Ataque directo y rápido, sin táctica pero con fuerza.",
            "maquinista": "Combina golpes mecánicos con efectos de área.",
            "oscuro":     "Poder de Sombra. Muy duro de matar y muy resistente a la Luz.",
        }
        desc = job_desc_map.get(job, "")
        if desc:
            md += f"\n## Táctica\n\n{desc}\n"

    return md.strip()

def slug_from_name(nombre):
    s = nombre.lower()
    s = s.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u")
    s = s.replace("ñ", "n").replace("ü", "u")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")

def main():
    # Cargar enemigos.json
    json_path = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh/game/data/enemigos.json"
    with open(json_path, encoding="utf-8") as f:
        catalogo = json.load(f)

    enemigos_db = catalogo["enemigos"]
    items_map = catalogo.get("items", {})

    sprites_disponibles = listar_sprites_disponibles()
    print(f"Sprites disponibles: {len(sprites_disponibles)}")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Asegurar que la categoría existe
    cur.execute("""
        INSERT OR IGNORE INTO categories (slug, name, description, icon, color)
        VALUES ('bestiario-enemigos', 'Bestiario — Enemigos', 'Criaturas y jefes del mundo de Braviestale', '⚔️', '#7c3aed')
    """)

    insertados = 0
    procesados = set()

    def insertar_enemigo(eid, datos):
        nonlocal insertados
        if eid in procesados:
            return
        procesados.add(eid)

        nombre = datos.get("nombre", eid)
        zona = datos.get("zona", "")
        job = datos.get("job", "")
        nivel = datos.get("nivel")
        hp = datos.get("hp")
        elemento = datos.get("elemento") or "—"
        es_jefe = datos.get("jefe", False) or eid in JEFES
        drops = datos.get("drops", [])

        zona_nombre = ZONA_NOMBRES.get(zona, zona.replace("_", " ").capitalize() if zona else "Desconocida")
        tipo = "Jefe" if es_jefe else JOB_NOMBRES.get(job, job.capitalize() if job else "Desconocido")
        flavor = BESTIARIO_FLAVOR.get(eid, "Criatura sin registro detallado.")

        # Sprite
        sprite_key = datos.get("sprite")
        sprite_file = encontrar_sprite(eid, sprite_key, sprites_disponibles)
        image_path = f"/assets/avatars/enemies/{sprite_file}" if sprite_file else None

        # Drops para infobox
        drops_str = drops_texto(drops, items_map)

        # Color según elemento
        color = ELEMENTO_COLOR.get(elemento if elemento != "—" else None, "#64748b")

        # Infobox
        infobox_attrs = [
            {"label": "Tipo", "value": tipo},
            {"label": "Región", "value": zona_nombre},
            {"label": "Elemento", "value": elemento.capitalize() if elemento != "—" else "Ninguno"},
        ]
        if nivel:
            infobox_attrs.insert(0, {"label": "Nivel", "value": str(nivel)})
        if hp is not None:
            infobox_attrs.insert(1 if nivel else 0, {"label": "HP", "value": str(hp)})
        infobox_attrs.append({"label": "Drops", "value": drops_str})

        infobox = {
            "title": nombre,
            "subtitle": tipo,
            "color": color,
            "attributes": infobox_attrs,
        }
        if image_path:
            infobox["image"] = image_path

        # Content markdown
        content_md = build_content_markdown(eid, datos, items_map)

        # Tags
        tags_list = [job, zona, elemento]
        if es_jefe:
            tags_list.append("jefe")
        tags = ",".join(t for t in tags_list if t and t != "—")

        slug = slug_from_name(nombre)

        cur.execute("""
            INSERT OR REPLACE INTO articles
                (slug, title, subtitle, category_slug, summary, content_markdown,
                 infobox, image_path, tags, updated_at)
            VALUES (?, ?, ?, 'bestiario-enemigos', ?, ?, ?, ?, ?,
                    CURRENT_TIMESTAMP)
        """, (
            slug,
            nombre,
            tipo,
            flavor,
            content_md,
            json.dumps(infobox, ensure_ascii=False),
            image_path,
            tags,
        ))
        insertados += 1
        print(f"  ✓ {nombre} (slug: {slug}, sprite: {sprite_file or 'ninguno'})")

    # Procesar todos los enemigos del catálogo
    print("\n=== Insertando enemigos del catálogo ===")
    for eid, datos in enemigos_db.items():
        insertar_enemigo(eid, datos)

    # Procesar enemigos extra (jefes de historia sin entrada en ENEMIGOS_DB real)
    print("\n=== Insertando enemigos de historia/extra ===")
    for eid, nombre_extra in BESTIARIO_EXTRA.items():
        if eid not in procesados:
            # Crear entrada mínima
            datos_extra = {
                "nombre": nombre_extra,
                "zona": "",
                "job": "oscuro" if eid in ("destigio", "destigio_ascendido", "karmilla", "karmilla_arpia") else "guerrero",
                "nivel": None,
                "jefe": eid in JEFES,
                "drops": [],
                "afin": {},
                "elemento": "sombra" if eid in ("destigio", "destigio_ascendido", "karmilla", "karmilla_arpia", "ysolda_poseida") else None,
            }
            insertar_enemigo(eid, datos_extra)

    conn.commit()
    conn.close()

    print(f"\n✅ Total enemigos insertados/actualizados: {insertados}")
    return insertados

if __name__ == "__main__":
    main()
