#!/usr/bin/env python3
"""
Braviestale Wiki - Entradas de mundo y sistemas derivadas del codigo actual.

Fuentes usadas (todas del proyecto Braviestale):
- game/32_irene_gremio.rpy        -> ENCARGOS_GREMIO (10 contratos reales)
- game/33_gremio_minijefes.rpy    -> minijefes de contrato
- game/59_sable_coliseo.rpy       -> duelo de Sable, RUNAS_SABLE (estados)
- game/83_greg_coliseo.rpy        -> duelo opcional de Greg
- game/70_postgame_veltes.rpy     -> Quazelia, búnker Veltes, criogenizados
- game/84_encargos_enanos_cueva.rpy -> arco de la mina (Grogf, Maura, Brummel, Torkeyn)
- game/60_secta_morwena.rpy       -> Karmilla, Morwena y el Forastero
- game/13_bestiario.rpy           -> flavor de bestiario
- game/18_enemigos_economia.rpy   -> items y formaciones

Solo anade contenido citado; no reescribe lo existente salvo ampliacion acotada.
"""

import os
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
CATEGORY = "lore-mundo"


def art(slug, title, subtitle, summary, md, attrs, color="#d97706"):
    return {
        "slug": slug, "title": title, "subtitle": subtitle,
        "category_slug": CATEGORY, "summary": summary,
        "content_markdown": md, "color": color, "attrs": attrs,
    }


ENTRADAS = []

# ──────────────────────────── EL GREMIO ────────────────────────────
ENTRADAS.append(art(
    "el-gremio-de-encargos",
    "El Gremio de Encargos",
    "Centro de contratos de Ciudadela: Irene registra, Greg aconseja",
    "Irene centraliza la aceptación, seguimiento y pago de los contratos; Greg ofrece "
    "consejo según el encargo activo. Los avisoscombinan caza, escolta, recuperación e "
    "investigación.",
    """# El Gremio de Encargos

**El Gremio de Encargos** es el centro de contratos de Ciudadela. **Irene** «lleva el registro de encargos y me asegura de que nadie se vaya sin cobrar lo que le corresponde» (`32_irene_gremio.rpy`), y **Greg** atiende a los aventureros con consejo según el encargo aceptado (`31_ciudadela_dialogos.rpy`).

## Función en el mundo

El gremio opera como vehículo de lore: cada contrato trae contexto local (quién pidió ayuda, por qué apareció la amenaza, qué se cree). No es solo una lista de misiones: los encargos encadenan entre sí y cambian el estado del mundo (por ejemplo, la mina solo se reabre después de la caída del dragón).

## Cómo funciona

- **Aceptación y pago:** centralizados en Irene.
- **Encadenado:** varios encargos tienen requisito previo (`previo`); los de la mina forman una cadena lineal.
- **Recompensas:** oro y objetos (poción, éter, componentes especiales).
- **Minijefes:** los encargos especiales (mantícora, cíclope, sirena) derivan a peleas con reglas propias en `33_gremio_minijefes.rpy`.
- **Relatos:** cada encargo define contexto, condiciones, objetivo, cierre e respuesta de Irene.

## Personajes del gremio

| Personaje | Papel |
|---|---|
| Irene | Registra, acepta, paga y hace follow-up de los contratos. |
| Greg | Aventurero veterano que da consejo táctico por encargo activo. |
| Silvan | Comerciante que solicita escolta (no es del gremio). |

> Fuentes: `game/32_irene_gremio.rpy`, `game/33_gremio_minijefes.rpy`,
> `game/31_ciudadela_dialogos.rpy`, `game/77_gremio_ladrones.rpy`.
""",
    [
        {"label": "Tipo", "value": "Organización / sistema de misiones"},
        {"label": "Sede", "value": "Ciudadela"},
        {"label": "Encargada", "value": "Irene"},
        {"label": "Consejero", "value": "Greg"},
        {"label": "Contratos base", "value": "10 (ver Encargos del gremio)"},
    ],
))

# ──────────────────────────── ENCARGOS ────────────────────────────
ENTRADAS.append(art(
    "encargos-del-gremio",
    "Encargos del gremio",
    "Los diez contratos reales del catálogo, con recompensas y cadenas",
    "Tabla de los contratos definidos en ENCARGOS_GREMIO: tres iniciales encadenados, "
    "cuatro del arco de la mina y tres especiales de grupo experimentado.",
    """# Encargos del gremio

Contratos definidos en `ENCARGOS_GREMIO` (`game/32_irene_gremio.rpy`). Los tres primeros son los iniciales (`ENCARGOS_INICIALES`).

| Contrato | Título | Oro | Objetos | Previo |
|---|---|---|---|---|
| `goblins` | Limpiar el sendero de goblins | 20 | Poción ×1 | — |
| `escolta` | Escoltar al comerciante | 25 | — | `goblins` |
| `objeto` | Recuperar el registro robado | 30 | Poción ×1 | `escolta` |
| `mina_herramientas` | Herramientas para la mina | 35 | Poción ×1 | `objeto` (y mina rehabitada) |
| `mina_caceria` | Cacería en la cueva | 40 | Éter ×1 | `mina_herramientas` |
| `mina_san_jorsten` | El Día de San Jorsten | 30 | Poción ×1 | `mina_caceria` |
| `mina_regreso_dragon` | El regreso del dragón | 80 | Poción ×2 | `mina_san_jorsten` |
| `manticora` | Mantícora Alfa | 80 | Aguijón de mantícora ×2 | — (especial) |
| `ciclope` | Cíclope Acorazado | 100 | Mineral de miasma ×1 | — (especial) |
| `sirena` | Sirena Matriarca | 90 | Cristal marino ×2 | — (especial) |

## Notas de diseño

- **Cadena de la mina:** `mina_herramientas` → `mina_caceria` → `mina_san_jorsten` → `mina_regreso_dragon`. Requiere que la mina esté rehabitada tras la caída del dragón de la falla.
- **Especiales:** los tres encargos de «grupo experimentado» resuelven minijefes con combate propio.
- **Silvan** es el cliente del encargo de escolta; el relato descubre que también extrae crías del nido, y Irene lo deja anotado para futuras solicitudes.

> Fuente: `game/32_irene_gremio.rpy` (ENCARGOS_GREMIO, RELATOS_ENCARGOS_GREMIO),
> `game/33_gremio_minijefes.rpy`.
""",
    [
        {"label": "Tipo", "value": "Índice de misiones"},
        {"label": "Cantidad", "value": "10 contratos"},
        {"label": "Iniciales", "value": "goblins, escolta, objeto"},
        {"label": "Fuente", "value": "ENCARGOS_GREMIO"},
    ],
))

# ──────────────────────────── COLISEO ────────────────────────────
ENTRADAS.append(art(
    "el-coliseo",
    "El Coliseo",
    "Arena de Ciudadela: duelos, runas elementales y apuestas",
    "Espacio de combate de Ciudadela donde Sable y Greg tienen duelos con reglas "
    "propias; los combates de arena usan enemigos específicos y las runas elementales "
    "aplican estados.",
    """# El Coliseo

**El Coliseo** es el recinto de combates de Ciudadela. En el código aparece como escenario de duelos conhatificadores propios (`59_sable_coliseo.rpy`, `83_greg_coliseo.rpy`, `34_misiones_arcos_ciudadela.rpy`) y como marco de enemigos de arena (véase la categoría *Bestiario y Amenazas*).

## Duelos destacados

- **Sable:** duelo fijo equivalente a nivel 8, con perfil de IA `sable_coliseo`, evasión alta (base del duelo duplicada con poción) y selección rotativa de **runas elementales**. (`59_sable_coliseo.rpy`)
- **Greg:** duelo opcional tras reclutar a Sable; nivel 12, afinidad **Sombra**, ataque de **Impacto**, con **drenaje de MP** al golpear. (`83_greg_coliseo.rpy`)

## Runas elementales

En el duelo de Sable, cada runa aplica un estado distinto (`RUNAS_SABLE`):

| Elemento | Estado |
|---|---|
| Fuego | Quemadura |
| Agua | Mojado |
| Tierra | Pesado |
| Aire | Desorientado |
| Luz | Ceguera |
| Sombra | Maldición |

## Enemigos de arena

El catálogo de enemigos incluye variantes específicas del Coliseo: **Aspirante del Coliseo**, **Guardián de Arena**, **Veterano del Coliseo** y **Guerrero del Coliseo**, además de **Guardia del Coliseo**, **Viajera** y **Showman**.

> Fuentes: `game/59_sable_coliseo.rpy`, `game/83_greg_coliseo.rpy`,
> `game/34_misiones_arcos_ciudadela.rpy`, `game/data/enemigos.json`.
""",
    [
        {"label": "Tipo", "value": "Ubicación / sistema de combate"},
        {"label": "Ciudad", "value": "Ciudadela"},
        {"label": "Duelos propios", "value": "Sable, Greg"},
        {"label": "Mecánica", "value": "Runas elementales y estados"},
    ],
))

# ──────────────────────────── QUAZELIA / VELTES ────────────────────────────
ENTRADAS.append(art(
    "quazelia-y-el-bunker-veltes",
    "Quazelia y el búnker Veltes",
    "La isla tecnológica y el postgame de las ruinas de Veltes",
    "Quazelia es la isla tecnológica del postgame; la Capitana Ree guía al grupo al "
    "búnker Veltes, sellado, donde esperan criogenizados y materiales valiosos.",
    """# Quazelia y el búnker Veltes

**Quazelia** es la isla tecnológica y escenario del postgame. La **Capitana Ree** busca al grupo porque «el búnker Veltes sigue cerrado. Hay algo adentro. Algo que necesita salir.» (`70_postgame_veltes.rpy`).

## El búnker Veltes

- Acceso restringido: el búnker permanece cerrado hasta que Ree lo solicita.
- **Apertura coordinada:** Theron ingresa el código, Mira presiona el segundo botón, Wren conecta el cable y el protagonista gira la llave; la puerta se cierra detrás del grupo. (`70_postgame_veltes.rpy`)
- En su interior: **criogenizados** por encontrar (`criogenizados_encontrados`) y **materiales Veltes** (`materiales_veltes`), además de defensas automatizadas.
- Progreso: contadores de `robots_derrotados`, `criogenizados_encontrados` y `materiales_veltes`.

## Defensas de Veltes

Las ruinas están vigiladas por autómatas con nombre propio en el bestiario: **Torreta Veltes** («Defensa fija de área. Todo lo que entra en su radio, lo reduce a pieza.»), **Robot Guardia** («Unidad Veltes de patrulla. No negocia, no duda, no se detiene.») y **Robot Centinela** («Unidad Veltes de vigilancia. Prioriza el objetivo más débil.»).

## Relación con el resto del mundo

La zona de **Quazelia y las ruinas de Veltes** forma parte del mapa de zonas del juego, junto a Caleta Rovena y Puerto Ballenar. Theron es quien interactúa con la tecnología del búnker, reforzando su papel de investigador de runas y mecanismos.

> Fuentes: `game/70_postgame_veltes.rpy`, `game/13_bestiario.rpy`,
> `game/data/enemigos.json`, `game/18_enemigos_economia.rpy`.
""",
    [
        {"label": "Tipo", "value": "Región / arco postgame"},
        {"label": "Guía", "value": "Capitana Ree"},
        {"label": "Elemento clave", "value": "Búnker Veltes"},
        {"label": "Defensas", "value": "Autómatas Veltes"},
    ],
))

# ──────────────────────────── ALRAUNE / BOTICA ────────────────────────────
ENTRADAS.append(art(
    "las-alraune-y-la-botica",
    "Las alraunes y la botica",
    "Planta medicinal del arco de Wren: néctar, pétalos y botícin",
    "Las alraunes son criaturas flor del arco de Wren; su planta se cultiva "
    "(planta_alraune) y sus pétalos se usan como ingrediente en la botica.",
    """# Las alraunes y la botica

Las **alraunes** son criaturas con forma de flor que aparecen ligadas al tratamiento de **Ralf** en el arco de **Wren**.

## En el bestiario

| Entrada | Descripción (BESTIARIO_FLAVOR) |
|---|---|
| Alraune Joven | «Flor que se arrastra y muerde. Esconde néctar para quien lo necesite.» |
| Alraune Medicinal | Variante vinculada al uso boticario; su hábitat registrado es Puerto Ballenar. |

Su entrada de campo advierte que «se confunde con la vegetación hasta que empieza a moverse» (`13_diario_campo.rpy`).

## Cultivo y objetos

- **Planta alraune** (`planta_alraune`): el jugador puede cultivarla; es una vía de acceso estable a sus derivados.
- **Pétalo de alraune** (`petalo_alraune`): ingrediente de botica.
- **Misión alraune** (`mision_alraune`): encargo secundario ligado a Wren y al tratamiento.
- Las boticarias venden además la **dupoción** («cura el doble que una poción corriente; solo se vende en boticarias; no reanima») y admiten vender ingredientes recolectados. (`86_objetos_botica_sable_destigio.rpy`)

> Fuentes: `game/13_bestiario.rpy`, `game/13_diario_campo.rpy`,
> `game/18_enemigos_economia.rpy`, `game/86_objetos_botica_sable_destigio.rpy`,
> `game/34_misiones_arcos_ciudadela.rpy`, `game/52_arcos_wren.rpy`.
""",
    [
        {"label": "Tipo", "value": "Especie / recurso de botica"},
        {"label": "Vínculo narrativo", "value": "Wren y Ralf"},
        {"label": "Objeto clave", "value": "Pétalo de alraune"},
        {"label": "Sistema", "value": "Cultivo (planta_alraune)"},
    ],
))

# ──────────────────────────── LA MINA ────────────────────────────
ENTRADAS.append(art(
    "la-mina-de-los-enanos",
    "La mina de los enanos",
    "Arco de Grogf: San Jorsten, el dragón de la falla y la roca viva",
    "La mina se reabre tras la caída del dragón de la falla; los enanos la trabajan y "
    "la defienden de las bestias de la roca viva.",
    """# La mina de los enanos

La **mina** es un arco post-dragón en el que los enanos vuelven a trabajar la roca y el gremio abre una cadena de encargos propia (`game/32_irene_gremio.rpy`, `game/84_encargos_enanos_cueva.rpy`).

## Personajes

| Personaje | Notas |
|---|---|
| Grogf | Capataz; habla de «trabajo honesto: pesado, sucio y sin canciones épicas». |
| Maura, Brummel, Torkeyn | Cuadrilla minera con arte propio (Brummel es el joven de la bufanda; Torkeyn, el de la barba trenzada y el farol). |
| Borin | Artesano enano de Ciudadela: «Reparo cerraduras. Thrain hace hojas que cortan; yo consigo que las puertas vuelvan a abrir.» |

## La cadena de encargos

`mina_herramientas` (Thrain entrega picos y herramientas) → `mina_caceria` (bestias de la roca viva frenan el trabajo) → `mina_san_jorsten` (los mineros descansan por tradición) → `mina_regreso_dragon` (el **Dragón de la Falla** vuelve a la mina).

## La roca viva

La galería infestada aloja fauna cavernaria específica del arco: **armadillo ocre**, **murciélago eco**, **araña pedernal** y **escarabajo cuarzo** (objetivo de caza: 5 de cada uno). Dos guardias fijos —**Guardia de la entrada** y **Guardia de la galería**— resguardan el corredor.

## Reapertura

La mina se considera rehabitada cuando el dragón de la falla ha sido vencido (`mina_rehabitada()`), lo cual desbloquea los encargos de herramientas y los posteriores.

> Fuentes: `game/84_encargos_enanos_cueva.rpy`, `game/32_irene_gremio.rpy`,
> `game/36_ciudadela_vidas_y_misiones.rpy`, `game/31_ciudadela_dialogos.rpy`.
""",
    [
        {"label": "Tipo", "value": "Región / arco de misiones"},
        {"label": "Capataz", "value": "Grogf"},
        {"label": "Amenaza", "value": "Fauna de la roca viva y el Dragón de la Falla"},
        {"label": "Encargos", "value": "4 (cadena de la mina)"},
    ],
))


def guardar(conn, art):
    cur = conn.cursor()
    cur.execute("""
        INSERT OR REPLACE INTO articles
            (slug, title, subtitle, category_slug, summary, content_markdown,
             infobox_json, image_path, tags, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, NULL, ?, CURRENT_TIMESTAMP)
    """, (
        art["slug"], art["title"], art["subtitle"], art["category_slug"],
        art["summary"], art["content_markdown"],
        json.dumps({"title": art["title"], "subtitle": art["subtitle"],
                    "color": art["color"], "attributes": art["attrs"]},
                   ensure_ascii=False),
        f"lore-mundo,{art['slug']},sistemas,mundo",
    ))
    rowid = cur.execute("SELECT id FROM articles WHERE slug=?", (art["slug"],)).fetchone()[0]
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (art["slug"],))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                (rowid,))
    return art["slug"]


def ampliar(conn, slug, seccion_md):
    """Anade una seccion al final si no existe ya."""
    cur = conn.cursor()
    fila = cur.execute("SELECT id, content_markdown FROM articles WHERE slug=?", (slug,)).fetchone()
    if not fila:
        print(f"  ! no existe para ampliar: {slug}")
        return False
    art_id, md = fila
    if seccion_md.splitlines()[0] in md:
        print(f"  = ya tiene seccion: {slug}")
        return False
    cur.execute("UPDATE articles SET content_markdown=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (md.rstrip() + "\n\n" + seccion_md, art_id))
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE id=?""",
                (art_id,))
    return True


def main():
    conn = sqlite3.connect(DB_PATH)
    print("=== Nuevas entradas de lore ===")
    for a in ENTRADAS:
        s = guardar(conn, a)
        print(f"  + {s}")

    print("\n=== Ampliaciones ===")
    ampliar(conn, "los-dones-y-afinidades", """## Estados elementales en combate

Las afinidades elementales aplican estados concretos al combatir. El duelo de Sable usa esta tabla de runas (`59_sable_coliseo.rpy`):

| Elemento | Estado |
|---|---|
| Fuego | Quemadura |
| Agua | Mojado |
| Tierra | Pesado |
| Aire | Desorientado |
| Luz | Ceguera |
| Sombra | Maldición |

En el bestiario, la relación elemental sigue la escala: `normal` (20% de probabilidad de estado), `resiste` (10%), `debil` (60%), `nulo` (0%) y `absorbe` (0% + absorción) (`13_bestiario.rpy`, `AFIN_BESTIARIO`).

> Fuente: `game/59_sable_coliseo.rpy`, `game/13_bestiario.rpy`.
""")

    ampliar(conn, "la-secta-de-destigio", """## Karmilla, Morwena y el Forastero

La secta continúa los experimentos del **Forastero** bajo la interpretación de **Morwena**: «Los fanáticos hablan de Morwena como maestra y continúan sus experimentos bajo su interpretación de las enseñanzas del Forastero.» Morwena dejó diarios en el templo de Ballenar donde cuenta que «Karmilla volvió a funcionar» y que busca entender lo que el Forastero entendía; también consigna que necesitan «sujetos, sanadores, registros y una ruta hacia el conocimiento élfico». (`60_secta_morwena.rpy`)

> Fuente: `game/60_secta_morwena.rpy`, `game/02_personajes.rpy`.

## La secta en las notas de worldbuilding

El documento de ideas del proyecto describe células activas «mientras la secta trabaje», con presión narrativa temporal, y recomienda mostrarla mediante actitudes de NPCs, encargos y encuentros, no en monólogos únicos (`jh_worldbuilding_lore_enemigos.md`). Esta parte es **propuesta de worldbuilding**, no canon ratificado.
""")

    conn.commit()
    tot = conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    print(f"\nTotal articulos: {tot}")


if __name__ == "__main__":
    main()
