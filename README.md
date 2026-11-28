# 🗡️ Braviestale Fandom Wiki (Local)

Enciclopedia interactiva local inspirada en el formato y experiencia de usuario de **Fandom.com** / **Wikipedia**, creada para organizar, leer y analizar en profundidad cada personaje, región, facción y bestiario del videojuego **Braviestale**.

---

## 🚀 Inicio Rápido

Para iniciar la Wiki en cualquier momento:

```bash
cd .
./start.sh
```

O bien directamente con Python (sin dependencias externas ni `npm`, usa la librería estándar):

```bash
cd .
python3 server.py
```

Abre tu navegador en: **`http://localhost:8080`**

El servidor escucha solo en `127.0.0.1` por defecto (`WIKI_HOST` y `WIKI_PORT`
permiten cambiarlo). Si se define `WIKI_WRITE_TOKEN`, las escrituras por
`POST /api/articles` exigen la cabecera `X-Wiki-Token`.

En el Escritorio también tienes el acceso directo:
- **`Iniciar_Wiki_Braviestale.sh`**

---

## 📂 Estructura del Proyecto

```text

├── data/
│   ├── braviestale_wiki.db          # Base SQLite con 430 artículos y FTS5 (2026-11-27)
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
│   ├── gen_pollinations.py           # DESACTIVADO: Pollinations rechazado por baja calidad
│   ├── postproceso_imagenes.py       # Fondo transparente (flood fill) y limpieza de marcas
│   ├── limpiar_final.py              # Pasada final de bordes y halos
│   ├── reintentar_imgs.py            # Reintento anti-cupo de pendientes
│   ├── assign_generated_images.py    # Monta las imagenes y marca "generado por IA"
│   ├── organizar_wiki_20261124.py    # Organiza categorías y agrega progresión/música
│   ├── enriquecer_fichas_20261125.py # Tema, arco, padres, arma y crecimiento de los 8 compañeros
│   ├── anadir_guia_companeros_20261125.py # Guía de desbloqueo, afinidad y arcos de los 6 reclutables
│   ├── enriquecer_biografias_arcos_20261127.py # Biografías, gustos y arcos de las 259 fichas de personaje
│   ├── anadir_personajes_wiki_lore_20261127.py  # Alta desde wiki_lore/personajes (idempotente)
│   ├── fusionar_duplicados_wiki_lore_20261127.py # Consolida 29 slugs duplicados y enlaces
│   ├── anadir_canon_confirmado_20261127.py      # Canon/propuesta/histórico citados + 4 fichas
│   ├── anadir_convivencia_cumpleanos_20261127.py # Convivencia, atuendos y cumpleaños 19
│   └── anadir_vecinos_arte_autoridad_20261127.py # Vecinos, arte y charla: CONFIRMADO/PROPUESTA/HISTÓRICO/NO CANON citados (90 fichas)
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
   `repositorio-btm/jh/docs/arte/canon_personajes/`
   *(50+ documentos `.md` con personalidad, armas, dones, relaciones y subtexto).*
2. **Wiki Verificada y Citas de Ren'Py:**
   `wiki-verificada/personajes/`
   *(84 fichas con diálogos textuales del juego y colores hex de cada personaje).*
3. **Worldbuilding, Bestiario y Mitología:**
   `proyecto-Braviestale/jh_worldbuilding_lore_enemigos.md`
4. **Identidad Visual y Regional (Heráldica y Banderas):**
   `repositorio-btm/jh/docs/arte/BRAVIESTALE_IDENTIDAD_VISUAL_REGIONAL_v1.md`
5. **Retratos y Sprites del Juego:**
   `repositorio-btm/jh/game/images/gui/retratos_grupo/` y `game/images/sprites/`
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
   `~/.hermes/data/dataweb.db`

---

## 🤖 Guía para la Siguiente IA (Handoff)

> **Documento de retoma autocontenido:** [`HANDOFF.md`](HANDOFF.md) — estado, fuentes,
> convención de contenido, scripts, pendientes y trampas. Léelo primero.

Si estás retomando este trabajo:
1. **Verificar estado:** Comprueba el número de artículos ejecutando `python3 -c "import sqlite3; con=sqlite3.connect('data/braviestale_wiki.db'); print(con.execute('SELECT count(*) FROM articles').fetchone())"` (430 tras la fusión de duplicados, el canon confirmado y el cumpleaños, 2026-11-27).
2. **Re-ejecutar extractores:** Si se añaden nuevos archivos en `proyecto-Braviestale/`, puedes ejecutar en orden:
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
   - `python3 scripts/gen_pollinations.py`         # DESACTIVADO: Pollinations rechazado por baja calidad
   - `python3 scripts/reintentar_imgs.py`          # reintenta fallos de cupo
   - `python3 scripts/assign_generated_images.py`  # monta y marca "generado por IA"
   - `python3 scripts/enriquecer_biografias_arcos_20261127.py`  # biografías citadas
   - `python3 scripts/anadir_personajes_wiki_lore_20261127.py`  # alta desde wiki_lore
   - `python3 scripts/fusionar_duplicados_wiki_lore_20261127.py` # consolida duplicados
   - `python3 scripts/anadir_canon_confirmado_20261127.py`      # canon/propuesto/histórico
   - `python3 scripts/anadir_convivencia_cumpleanos_20261127.py` # convivencia y cumpleaños
   - `python3 scripts/anadir_vecinos_arte_autoridad_20261127.py` # vecinos/arte/charla con autoridades separadas
   - `python3 scripts/deduplicar_biografias_vecinos_20261127.py` # quita bloques de biografía triplicados (166 fichas)

   Todos son idempotentes (INSERT OR REPLACE + reconstrucción de FTS) salvo `extract_braviestale.py`, que recrea la base.
3. **Solapamientos resueltos (2026-11-27):** `aldous` → `sabio-aldous`,
   `el-miasma-y-la-corrupcion` → `el-miasma`, y 29 slugs de personaje fusionados
   (`adela` → `vecina-cueva`, `capitana-ree` → `ree`, etc.). Todo queda registrado en
   `data/borrados-manifiesto.json`; los enlaces `#/wiki/<slug>` se reescribieron.
4. **Convención de contenido:** cada dato lleva su fuente (`game/…`, `docs/…` o
   `dataweb.db`) y su autoridad: **CONFIRMADO POR EL AUTOR**, **PROPUESTA**,
   **HISTÓRICO** o **NO CANON**. Lo implementado no se convierte automáticamente en
   canon. «Mira/dulces», «Sable/sushi» y «Wren/fantasmas» son ejemplos declarados
   explícitamente no canon. No rellenar huecos con invención.
   Desde el 27-11-2026 las fichas de vecinos llevan además
   `<!-- VECINOS-AUTORIDAD-20261127 -->`: cuatro apartados separados
   (CONFIRMADO / PROPUESTA / HISTÓRICO / NO CANON), sin mezclar arte provisional,
   charla implementada y canon ratificado. Desde el 28-11-2026 la procedencia
   se cita con **nombre de documento legible**, nunca con `archivo:línea` ni
   nombres de imagen en el cuerpo; el script
   `scripts/normalizar_estructura_20261128.py` migra todo el corpus y quita de
   los infoboxes `ID en Código`, `Fuentes` y `Arco de desarrollo`.
5. **Nuevas mejoras sugeridas:**
   - **Música/Audio:** Los archivos `.mid` de batalla y composición en `proyecto-Braviestale/` pueden añadirse a una sección de "Banda Sonora / Temas".
   - **Grafo visual de relaciones:** El índice `relaciones-entre-personajes` ya es parseable; un grafo D3/vis.js sobre esas tablas sería el siguiente paso.
   - **Sistema de Combate e Ítems:** Ya cubierto por `add_game_enemies.py` (botín, jobs, afinidades); faltaría un índice de objetos de `game/data/enemigos.json → items`.
   - **Modo sin internet:** Tailwind, Lucide y Marked se cargan hoy desde CDN; vendorizarlos en `public/vendor/` dejaría la wiki totalmente funcional sin red. El HTML generado se sanea con una lista blanca antes de insertarse.

## 📚 Biblia única (consolidación y publicación)

La biblia es un conjunto de tablas `bible_*` dentro de `data/braviestale_wiki.db`. No sustituye a los 432 artículos: indexa también el lore de JH, `AGENTS.md`, el código del juego, los archivos verificados, `story.sqlite`, el índice histórico de Hermes, los borradores de sesión y las referencias de skills. No introduce canon nuevo: conserva el estado de cada fuente (`CONFIRMADO`, `DOCUMENTADO`, `HISTÓRICO`, `PROPUESTA`, `PENDIENTE`, `NO CANON`) y su procedencia como URI relativa. Antes de guardar, se redactan rutas locales, correos y credenciales; el contenido se guarda comprimido y el índice FTS permite una sola búsqueda.

**Ingesta.** Las rutas de entrada no están escritas en el código; se pasan por entorno:

```bash
BRAVIESTALE_ROOT="/ruta/al/arbol/maestro" \
BRAVIESTALE_SESIONES="/ruta/a/borradores/publicos" \
BRAVIESTALE_SKILLS="/ruta/a/referencias/skills" \
python3 scripts/biblia.py ingest
```

Cualquiera de las tres variables puede omitirse; solo se indexan las fuentes disponibles. La ingesta reconstruye las tablas, fusiona duplicados por hash y hace `VACUUM` al terminar.

**Consulta:**

```bash
python3 scripts/biblia.py stats
python3 scripts/biblia.py search "deidad de la luz" --status CONFIRMADO
python3 scripts/biblia.py get 2
```

En la interfaz, la pestaña **Biblia** (`#/biblia`) ofrece la misma búsqueda con filtro de estado. La API expone `/api/biblia/stats`, `/api/biblia/search?q=…&status=…` y `/api/biblia/item?id=…`. Las lecturas de la biblia no incrementan el contador `views` de los artículos.

**Publicación.** `python3 scripts/biblia.py export --out data/biblia-publica.sqlite` genera una copia íntegra y sanitizada; aborta si detecta datos privados. El archivo está ignorado por Git: publícase como artefacto o descarga, no como archivo versionado. Tras cualquier cambio, vuelve a ejecutarse el escáner de secretos antes de `git push`.
