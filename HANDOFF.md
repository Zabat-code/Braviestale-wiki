# HANDOFF — Braviestale Wiki

> Documento de retoma: estado, fuentes y decisiones. No depende de ninguna
> conversación previa. Si algo contradice este archivo, manda el código y el
> canon ratificado. Guía de edición: [STYLE.md](STYLE.md) y
> [CONTRIBUTING.md](CONTRIBUTING.md).

## 0. Estado actual

- Proyecto local de wiki estilo Fandom para **Braviestale** (`btm/jh`).
- Artículos: <!-- COUNT:articulos --> **453** · Categorías:
  <!-- COUNT:categorias --> **9** · Imágenes distintas:
  <!-- COUNT:imagenes --> **205** (cifras generadas por `scripts/update_docs_counts.py`).
- Base viva: `data/braviestale_wiki.db` (SQLite + FTS5, artefacto generado).
  La biblia `data/braviestale-biblia.sqlite` es un artefacto **separado**.
- Arrancar: `python3 server.py` → `http://127.0.0.1:8080` (solo lectura).
  Edición: `WIKI_EDIT=1 WIKI_WRITE_TOKEN=… python3 server.py` + `X-Wiki-Token`.
- Auditoría de partida: [informe](../AUDITORIA_BRAVIESTALE_WIKI.md);
  [defaults aplicados](docs/superpowers/specs/2026-11-28-auditoria-claude-design.md).

## 1. Fuente de verdad y comandos

`content/<categoria>/<slug>.md` manda; la DB se reconstruye con:

```bash
python3 scripts/build.py                  # aplica migrations/0001 a 0004 si faltan
python3 scripts/build.py --check          # comprueba DB vs content, sin escribir
python3 scripts/check_wiki.py             # métricas; código 1 si hay fallos
python3 -m unittest discover -s tests     # puerto efímero + DB temporal
python3 scripts/update_docs_counts.py --check
python3 scripts/export_static.py --out site
python3 scripts/export_static.py --check --out site
```

El build respeta `redirects` (244), `links` (152), categorías, etiquetas y
reconstruye FTS de forma determinista. Es idempotente: dos ejecuciones dan el
mismo volcado. El editor de la interfaz escribe `content/` y la DB; una edición
manual en Markdown sobrevive a un rebuild. `WIKI_DB_PATH` y
`WIKI_CONTENT_PATH` permiten trabajar sobre copias sin tocar los originales.

### Plantilla única de personajes (FICH-01)

`scripts/character_schema.py` es la única definición de campos de personaje.
`build.py` lee las 32 variantes históricas de etiquetas del infobox y las
normaliza a 19 campos canónicos en `character_profiles` y `character_fields`;
la SPA renderiza esa tabla, nunca las etiquetas sueltas. Los campos de la
plantilla que no tienen dato muestran «Información aún no disponible» y los
contextuales se omiten. No hay que editar fichas una por una: se edita el
Markdown o el esquema y se reconstruye la base.

Los spoilers ya no se infieren por palabras como «falleció» o «final»: solo se
oculta una sección si va precedida de `<!-- spoiler -->` en el Markdown. Por eso
la familia de Mira y la biografía de Ysolda son visibles, mientras que las
secciones declaradas siguen plegadas y fuera del FTS.

Estructura: `public/` (SPA + assets WebP/PNG), `scripts/` (build, check,
migraciones, biblia, exportador y scripts históricos), `server.py` (HTTP/API),
`tests/`, `.github/workflows/wiki-ci.yml` y `.github/workflows/pages.yml`,
`data/` (DB publicada, biblia, backups), `site/` (export estático generado,
ignorado por Git).

### Publicación estática y bilingüismo (Task 4/5)

`content/i18n/en/<slug>.md` es el par EN de cada artículo; solo se considera
revisado cuando `translation_status: reviewed` coincide con la columna de la
DB. El exportador lee esos archivos sin escribirlos: el HTML de cada artículo
ES referencia `js/en/<slug>.js`, que define `window.WIKI_EN_ARTICLE` sin
`fetch` (la CSP pública tiene `connect-src 'none'`). Las páginas EN se
prerenderizan; mientras la revisión esté pendiente se muestra un aviso neutro
y no se presenta texto traducido como confirmado. El placeholder de PayPal no
se publica nunca: si `site-config.json` sigue con `<HANDLE_PENDIENTE>`, el pie
muestra «Enlace de donaciones pendiente de publicación».

La exportación no copia `data/**`, backups, correos ni rutas de `/home/`:
solo `public/` y páginas generadas. `pages.yml` publica desde Actions; la
edición local sigue cerrada salvo `WIKI_EDIT=1` + `X-Wiki-Token`.

## 2. Fuentes canónicas del juego (solo lectura)

| Fuente | Contenido |
|---|---|
| `jh/docs/arte/canon_personajes/*.md` | Fichas: personalidad, voz, relaciones, arco |
| `jh/game/.../wiki/verificada/personajes/*.md` | 84 fichas con citas textuales y SHA |
| `jh/game/data/enemigos.json` | 44 enemigos: stats, job, elemento, afin, drops, zona, oro |
| `jh/game/data/enemigos_postdemo.json` | 41 enemigos postdemo + `arte[*].nota_kael` |
| `jh/game/data/historias_postdemo.json` | 166 habitantes (oficio, frases, arcos, reparto) |
| `jh/game/data/armas_sistema.json` | 6 familias × 10 niveles × 3 variantes |
| `jh/game/data/estados_tooltips.json` | estados de combate |
| `jh/game/13_bestiario.rpy` | `BESTIARIO_FLAVOR`, zonas, jobs, afinidades |
| `jh/game/17_magia.rpy` · `15_tecnicas_combinadas.rpy` | magias y combos |
| `jh/game/64_campana_estado.rpy` | `CAMPANA_ORDEN` (18 etapas) |
| `jh/game/32_irene_gremio.rpy` · `70_postgame_veltes.rpy` · `84_encargos_enanos_cueva.rpy` · `60_secta_morwena.rpy` | lore y sistemas |
| `jh/docs/ajustes_objetos_dones_20261013/CAMBIOS.md` | botica, bonos de Don |
| `jh_worldbuilding_lore_enemigos.md` | worldbuilding: **propuesta, no canon ratificado** |

`docs/wiki_lore/PENDIENTES_CANON.md` recoge la procedencia pendiente de los
artículos sin fuente detectable. No se extrae nada de estas rutas sin citar.

## 3. Canon y decisiones

- Registro autoral **28-11-2026**: cinco deidades/dones (Luz, Fuego, Agua,
  Tierra y Viento), deidad como título del ciclo de almas con la Luz como
  excepción, y batalla final en tres fases (Destigio → Lucifer → coloso de
  Miasma). La versión antigua con Lucifer en tercera es `HISTÓRICO`.
- Separar autoridad: `CONFIRMADO` / `DOCUMENTADO` / `HISTÓRICO` / `PROPUESTA` /
  `PENDIENTE` / `NO CANON`. Lo implementado no se convierte en canon. Ejemplos
  de `NO CANON`: «Mira/dulces», «Sable/sushi», «Wren/fantasmas», salamandra de
  magma (solo inspiración visual).
- Defaults de la auditoría aplicados sin borrar contenido: lore sin fuente o
  incoherente se marca `PROPUESTA`/`PENDIENTE` con aviso; las 49 ilustraciones
  de IA son `NO CANON`; `sargento-kael` conserva imagen a `NULL` y la identidad
  queda pendiente del autor; los duplicados se consolidaron con
  `data/borrados-manifiesto.json`.
- No se reescribió el historial de Git; no se regeneraron sprites; no se usó
  Pollinations. No hacer commit/push ni publicar sin permiso explícito.
- Licencia: derechos reservados a Gerardo ([LICENSE.md](LICENSE.md)).

## 4. Trampas ya descubiertas

1. `os.path.exists('public' + p)` rompe rutas: usa `os.path.join('public', p.lstrip('/'))`.
2. Las coincidencias parciales de sprites asignan arte equivocado: solo stems exactos.
3. Normalizar `_`→`-` rompe claves `dev_ph_*` y `vec_*`.
4. El key por color falla: usa flood-fill para recortar fondos.
5. Comprueba que el `image_path` existe de verdad (algunos heredaban extensiones inexistentes).
6. El frontend aplanaba el canal alfa: usa WebP con alpha y miniaturas de 256 px.
7. `extract_braviestale.py` destruye la base: no ejecutarlo.

## 5. Biblia (artefacto separado)

```bash
BRAVIESTALE_ROOT=… BRAVIESTALE_SESIONES=… BRAVIESTALE_SKILLS=… \
  python3 scripts/biblia.py ingest
python3 scripts/biblia.py stats
python3 scripts/biblia.py search "deidad de la luz" --status CONFIRMADO
python3 scripts/biblia.py get 2
python3 scripts/biblia.py export --out data/biblia-publica.sqlite
```

Consulta en `#/biblia` y API `/api/biblia/stats|search|item`. La ingesta
reduce rutas locales, correos y credenciales; la exportación aborta si detecta
datos privados. El archivo exportado está ignorado por Git.

## 6. Verificación rápida

```bash
python3 - <<'PY'
import sqlite3
con = sqlite3.connect('data/braviestale_wiki.db')
print(con.execute('SELECT COUNT(*) FROM articles').fetchone()[0],
      con.execute('SELECT COUNT(*) FROM articles_fts').fetchone()[0],
      list(con.execute('PRAGMA foreign_key_check')))
PY
```

Objetivo: artículos == filas FTS, `foreign_key_check` vacío, 0 `image_path`
rotos y `check_wiki.py` sin fallos. Si `build.py --check` falla, reconstruye la
base con `python3 scripts/build.py` antes de culpar al contenido.

## 7. Pendientes

- Revisión humana de lore/regiones sin fuente (`PENDIENTES_CANON.md`) y de la
  colisión Mira/Bran entre los Antiguos y los compañeros jugables.
- Confirmar la identidad de `sargento-kael` antes de asignar retrato.
- Terminar la auditoría visual de ilustraciones dudosas: mejor `NULL` que una
  imagen equivocada. No reactivar generadores externos sin autorización.
- Mantener `STYLE.md` y las cifras de documentación al día con cada cambio.
