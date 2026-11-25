# 🗡️ Braviestale Fandom Wiki (Local)

Enciclopedia interactiva local inspirada en el formato y experiencia de usuario de **Fandom.com** / **Wikipedia**, creada para organizar, leer y analizar en profundidad cada personaje, región, facción y bestiario del videojuego **Braviestale**.

---

## 🚀 Inicio Rápido

Para iniciar la Wiki en cualquier momento:

```bash
cd /home/gerardo/Desktop/braviestale-wiki
./start.sh
```

O bien directamente con Python (sin dependencias externas ni `npm`, usa la librería estándar):

```bash
cd /home/gerardo/Desktop/braviestale-wiki
python3 server.py
```

Abre tu navegador en: **`http://localhost:8080`**

En el Escritorio también tienes el acceso directo:
- **`Iniciar_Wiki_Braviestale.sh`**

---

## 📂 Estructura del Proyecto

```text
/home/gerardo/Desktop/braviestale-wiki/
├── data/
│   ├── braviestale_wiki.db          # Base de datos SQLite principal con 431 artículos y FTS5
│   └── backups/                     # Respaldos antes de reordenar la base
│   └── extracted_regions_lore.json  # Backup estructurado en JSON de regiones y facciones
├── public/                          # Frontend servido por el servidor local
│   ├── index.html                   # Interfaz Fandom (Tailwind CSS, Lucide Icons, Marked)
│   ├── css/
│   │   └── wiki.css                 # Estilos: infobox lateral, acordeones, tablas y tipografía
│   ├── js/
│   │   └── app.js                   # SPA router, acordeones de ficha, buscador y editor
│   └── assets/
│       └── avatars/                 # Retratos oficiales y sprites de personajes extraídos del juego
├── scripts/
│   ├── extract_braviestale.py       # Extractor inicial de fichas canónicas y bestiario
│   ├── enrich_characters.py         # Enriquecedor de citas y colores de diálogo Ren'Py
│   ├── load_regions.py              # Ingestor de las 10 regiones y 9 facciones del lore
│   ├── add_missing_characters.py    # Alta de NPCs ambientales verificados (citas + SHA)
│   ├── merge_canon_characters.py    # Fusiona secciones canónicas en artículos existentes
│   ├── add_game_enemies.py          # Fichas del enemigos.json real (stats, drops, zona)
│   ├── fix_enemy_subtitles.py       # Normaliza capitalización y títulos de enemigos
│   ├── add_lore_entries.py          # Entradas de mundo/sistemas verificadas en código
│   ├── add_relations_index.py       # Índice de relaciones desde las fichas canónicas
│   ├── add_postdemo_enemies.py      # Enemigos del catálogo postdemo (41)
│   ├── add_postdemo_characters.py   # 166 habitantes de las historias postdemo
│   ├── add_armas_familias.py        # 6 familias × 10 niveles × 3 variantes (180 armas)
│   ├── add_system_entries.py        # Campaña, estados de combate y objetos (72)
│   ├── add_magic_entries.py          # Magias por personaje y técnicas combinadas
│   ├── add_endings_entry.py          # Finales, epílogos y fiesta de completitud
│   ├── enrich_postdemo.py            # Sprites postdemo + escenas y compañeros reales
│   ├── link_images.py                # Vincula sprites del juego a fichas sin retrato
│   ├── descripciones_imgs.py         # Descripciones por criatura para prompts
│   ├── gen_image_prompts.py          # Construye prompts (estilo Biblia de arte)
│   ├── gen_pollinations.py           # Genera imagenes gratis (Pollinations) + cupo/retry
│   ├── postproceso_imagenes.py       # Fondo transparente (flood fill) y limpieza de marcas
│   ├── limpiar_final.py              # Pasada final de bordes y halos
│   ├── reintentar_imgs.py            # Reintento anti-cupo de pendientes
│   ├── assign_generated_images.py    # Monta las imagenes y marca "generado por IA"
│   ├── organizar_wiki_20261124.py    # Organiza categorías y agrega progresión/música
│   ├── enriquecer_fichas_20261125.py # Tema, arco, padres, arma y crecimiento de los 8 compañeros
│   └── anadir_guia_companeros_20261125.py # Guía de desbloqueo, afinidad y arcos de los 6 reclutables
├── server.py                        # Servidor HTTP y API REST en Python estándar (puerto 8080)
├── start.sh                         # Script de arranque automático y apertura de navegador
└── README.md                        # Documentación técnica completa para ti y futuras IAs
```

El cuerpo de cada artículo usa acordeones `<details>` en lugar de pestañas:
**Biografía e historia** empieza cerrada (spoilers), **Personalidad** y
**Detalles relevantes** abiertas, y **Curiosidades** aparece solo si hay contenido.
El infobox ya no repite el nombre sobre la imagen (título y subtítulo están arriba);
el color del personaje queda como filete superior de la ficha.

---

## 💾 Base de Datos SQLite (`data/braviestale_wiki.db`)

### 1. Tabla `categories`
- `slug` (TEXT PRIMARY KEY): Identificador (`personajes-principales`, `personajes-secundarios`, `bestiario-enemigos`, `regiones`, `facciones`, `sistemas-juego`, `lore-mundo`). La antigua `facciones-reinos` se dividió en `regiones` y `facciones`; sus enlaces se redirigen en el frontend.
- `name` (TEXT): Nombre visible de la sección.
- `description` (TEXT): Breve resumen explicativo.
- `icon` (TEXT): Icono de Lucide (`users`, `user-check`, `map`, `skull`, `book-open`).
- `display_order` (INTEGER): Orden en el menú lateral.

### 2. Tabla `articles`
- `id` (INTEGER PRIMARY KEY AUTOINCREMENT)
- `slug` (TEXT UNIQUE): URL amigable (ej: `kael`, `mira`, `theron`, `aldenbrock`, `continente-olvidado`).
- `title` (TEXT): Nombre o título del artículo.
- `subtitle` (TEXT): Subtítulo o rol canónico (ej: `Sanadora de Agua`, `Metrópolis Portuaria`).
- `category_slug` (TEXT): Relación con la tabla `categories`.
- `summary` (TEXT): Resumen corto para tarjetas y vistas previas.
- `content_markdown` (TEXT): Texto íntegro del artículo en formato Markdown.
- `infobox_json` (TEXT): Objeto JSON con la ficha lateral estilo Fandom (`title`, `subtitle`, `color`, `image`, `attributes: [{label, value}]`).
- `image_path` (TEXT): Ruta relativa al avatar/retrato (`/assets/avatars/kael.png`).
- `tags` (TEXT): Etiquetas separadas por coma para filtrado.
- `views` (INTEGER): Contador de lecturas.
- `updated_at` (DATETIME): Fecha de última modificación.

### 3. Índice Virtual `articles_fts` (FTS5)
Tabla virtual de búsqueda de texto completo con soporte de autocompletado y snippets resaltados para el buscador superior.

---

## 🔌 API REST del Servidor (`server.py`)

| Método | Endpoint | Descripción |
| :--- | :--- | :--- |
| `GET` | `/api/stats` | Devuelve el recuento global de artículos, personajes, enemigos y lore. |
| `GET` | `/api/categories` | Lista las categorías con el conteo de artículos en cada una. |
| `GET` | `/api/articles?category={slug}&limit={n}` | Lista artículos con metadatos y filtros opcionales. |
| `GET` | `/api/articles/{slug}` | Obtiene el artículo completo, infobox parseado y suma 1 vista. |
| `GET` | `/api/search?q={termino}` | Búsqueda FTS5 en tiempo real con snippets resaltados. |
| `POST` | `/api/articles` | Crea o edita un artículo guardándolo directamente en SQLite. |

---

## 📖 Fuentes de Datos Originales

Si otra IA o desarrollador necesita sincronizar o extraer más datos del juego:

1. **Fichas Canónicas de Personajes:**
   `/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh/docs/arte/canon_personajes/`
   *(50+ documentos `.md` con personalidad, armas, dones, relaciones y subtexto).*
2. **Wiki Verificada y Citas de Ren'Py:**
   `/media/gerardo/1C02208A02206ACA2/Braviestale/07-archivo/versiones/Braviestale-unificado/wiki/verificada/personajes/`
   *(84 fichas con diálogos textuales del juego y colores hex de cada personaje).*
3. **Worldbuilding, Bestiario y Mitología:**
   `/media/gerardo/1C02208A02206ACA2/Braviestale/jh_worldbuilding_lore_enemigos.md`
4. **Identidad Visual y Regional (Heráldica y Banderas):**
   `/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh/docs/arte/BRAVIESTALE_IDENTIDAD_VISUAL_REGIONAL_v1.md`
5. **Retratos y Sprites del Juego:**
   `/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh/game/images/gui/retratos_grupo/` y `game/images/sprites/`
6. **Catálogo real de enemigos (stats, drops, zona):**
   `game/data/enemigos.json` (44) + `game/data/enemigos_postdemo.json` (41, con `arte[*].nota_kael`)
   + `game/13_bestiario.rpy` (`BESTIARIO_FLAVOR`, `ZONA_BESTIARIO`, `JOB_BESTIARIO`, `AFIN_BESTIARIO`)
7. **Armas:** `game/data/armas_sistema.json` + `game/79_armas_accesibles.rpy`
8. **Habitantes postdemo:** `game/data/historias_postdemo.json` (`personajes` 166, `arcos`, `reparto`)
9. **Sistemas y lore en código:** `game/64_campana_estado.rpy` (CAMPANA_ORDEN), `game/data/estados_tooltips.json`,
   `game/32_irene_gremio.rpy` (ENCARGOS_GREMIO), `game/59_sable_coliseo.rpy` (runas/estados),
   `game/70_postgame_veltes.rpy` (Quazelia/búnker Veltes), `game/84_encargos_enanos_cueva.rpy` (mina),
   `game/60_secta_morwena.rpy` (Karmilla/Morwena/Forastero), `docs/ajustes_objetos_dones_20261013/CAMBIOS.md`.
10. **Dataweb de Hermes (Referencia de Dominios):**
   `/home/gerardo/.hermes/data/dataweb.db`

---

## 🤖 Guía para la Siguiente IA (Handoff)

> **Documento de retoma autocontenido:** [`HANDOFF.md`](HANDOFF.md) — estado, fuentes,
> convención de contenido, scripts, pendientes y trampas. Léelo primero.

Si estás retomando este trabajo:
1. **Verificar estado:** Comprueba el número de artículos ejecutando `python3 -c "import sqlite3; con=sqlite3.connect('data/braviestale_wiki.db'); print(con.execute('SELECT count(*) FROM articles').fetchone())"` (431 tras la guía de compañeros de 2026-11-25).
2. **Re-ejecutar extractores:** Si se añaden nuevos archivos en `/media/gerardo/1C02208A02206ACA2/Braviestale/`, puedes ejecutar en orden:
   - `python3 scripts/extract_braviestale.py`
   - `python3 scripts/enrich_characters.py`
   - `python3 scripts/load_regions.py`
   - `python3 scripts/add_missing_characters.py`   # NPCs ambientales verificados
   - `python3 scripts/merge_canon_characters.py`   # secciones canónicas ausentes
   - `python3 scripts/add_game_enemies.py`         # enemigos.json real
   - `python3 scripts/fix_enemy_subtitles.py`      # normaliza títulos/zonas
   - `python3 scripts/add_postdemo_enemies.py`     # enemigos postdemo
   - `python3 scripts/add_lore_entries.py`         # lore/sistemas en código
   - `python3 scripts/add_relations_index.py`      # índice de relaciones
   - `python3 scripts/add_postdemo_characters.py`  # 166 habitantes postdemo
   - `python3 scripts/add_armas_familias.py`       # 6 familias de armas
   - `python3 scripts/add_system_entries.py`       # campaña, estados, objetos
   - `python3 scripts/add_magic_entries.py`        # magias y técnicas combinadas
   - `python3 scripts/add_endings_entry.py`        # finales y epílogos
   - `python3 scripts/enrich_postdemo.py`          # escenas, compañeros y sprites postdemo
   - `python3 scripts/link_images.py`              # sprites del juego en fichas sin retrato
   - `python3 scripts/gen_image_prompts.py`        # prompts (estilo de la Biblia de arte)
   - `python3 scripts/gen_pollinations.py`         # genera las pendientes (gratis, con retry)
   - `python3 scripts/reintentar_imgs.py`          # reintenta fallos de cupo
   - `python3 scripts/assign_generated_images.py`  # monta y marca "generado por IA"

   Todos son idempotentes (INSERT OR REPLACE + reconstrucción de FTS) salvo `extract_braviestale.py`, que recrea la base.
3. **Solapamientos pendientes de decisión (NO borrados sin confirmación):**
   - `sabio-aldous` y `aldous`: mismo personaje. Se recomienda conservar `sabio-aldous` y fusionarle las citas verificadas.
   - `el-miasma` y `el-miasma-y-la-corrupcion`: mismo tema; `el-miasma` es más completo.
4. **Convención de contenido:** los artículos generados desde datos reales llevan la fuente (`game/…`) y distinguen **canon confirmado en código** de **propuesta de worldbuilding**. No rellenar huecos con invención.
5. **Nuevas mejoras sugeridas:**
   - **Música/Audio:** Los archivos `.mid` de batalla y composición en `/media/gerardo/1C02208A02206ACA2/Braviestale/` pueden añadirse a una sección de "Banda Sonora / Temas".
   - **Grafo visual de relaciones:** El índice `relaciones-entre-personajes` ya es parseable; un grafo D3/vis.js sobre esas tablas sería el siguiente paso.
   - **Sistema de Combate e Ítems:** Ya cubierto por `add_game_enemies.py` (botín, jobs, afinidades); faltaría un índice de objetos de `game/data/enemigos.json → items`.
