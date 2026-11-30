# Braviestale Wiki

Enciclopedia de consulta sobre el mundo, los personajes y el bestiario de
**Braviestale**. Va dirigida a jugadores que quieren localizar un dato sin
leer el código del juego y a colaboradores que mantienen esa información con
procedencia explícita. La interfaz local se sirve en `http://127.0.0.1:8080`
con un servidor Python sin dependencias externas. El texto de los artículos
está en `content/**`; la base SQLite es un artefacto generado.

[English version](README.en.md) · [Demo jugable](https://zabat-code.github.io/Braviestale-demo/) ·
[Sobre el proyecto](ABOUT.md) · [Auditoría del repositorio](docs/auditoria-repo-2026-11-30.md)

## Qué ofrece

- Navegación por 9 categorías, búsqueda de texto completo con FTS5, índice de
  artículos, redirecciones y enlaces internos entre fichas.
- Fichas de personajes con una plantilla única gobernada por
  `scripts/character_schema.py`: los campos sin dato muestran «Información aún
  no disponible» y los contextuales se omiten.
- Biblia independiente para lore, arte y documentación, consultable desde la
  interfaz y desde la línea de comandos.
- Interfaz en español e inglés con un par de artículo traducido y revisado por
  slug; la versión pública es estática y no necesita servidor.

## Cifras publicadas

- Artículos: <!-- COUNT:articulos --> **453**
- Categorías: <!-- COUNT:categorias --> **9**
- Imágenes distintas enlazadas: <!-- COUNT:imagenes --> **205**

Las cifras las escribe `scripts/update_docs_counts.py` desde la base.

## Arranque

```bash
python3 server.py                 # solo lectura por defecto
# o: ./start.sh
```

Variables de entorno útiles: `WIKI_HOST`, `WIKI_PORT`, `WIKI_DB_PATH`,
`WIKI_CONTENT_PATH`, `WIKI_BIBLIA_PATH`. La edición está desactivada salvo que
se pida explícitamente:

```bash
WIKI_EDIT=1 WIKI_WRITE_TOKEN='tu-token' python3 server.py
```

El editor envía la cabecera `X-Wiki-Token: tu-token`. Si no defines
`WIKI_WRITE_TOKEN` con `WIKI_EDIT=1`, el servidor genera uno y lo guarda en
`data/.token` (ignorado por Git). Las escrituras exigen JSON, token y origen
local; el resto de las peticiones son de solo lectura.

API: `/api/stats`, `/api/categories`, `/api/articles?category=&limit=`,
`/api/articles/<slug>`, `/api/search?q=`, `/api/revisions`, `/api/config` y
`POST /api/articles`. Rutas de la interfaz: `#/`, `#/wiki/<slug>`,
`#/category/<slug>`, `#/indice`, `#/biblia`.

## Modelo de contenido y canon

`content/<categoria>/<slug>.md` es la fuente de verdad y el par inglés vive en
`content/i18n/en/<slug>.md`. La base se reconstruye con `scripts/build.py` y
respeta redirecciones, enlaces, categorías, etiquetas y FTS de forma
determinista: dos ejecuciones dan el mismo volcado. La edición en Markdown
sobrevive a un rebuild. `scripts/character_schema.py` es la única definición
de campos de personaje; `build.py` normaliza las variantes históricas del
infobox a campos canónicos y la SPA renderiza esa tabla, no etiquetas sueltas.

Los spoilers solo se ocultan cuando el Markdown lleva `<!-- spoiler -->` antes
de una sección; no se infieren por palabras. Las secciones marcadas quedan
plegadas y fuera del índice de búsqueda.

Cada dato declara su nivel de autoridad en `status` o en la nota de
procedencia, según [STYLE.md](STYLE.md): `CONFIRMADO`, `DOCUMENTADO`,
`HISTÓRICO`, `PROPUESTA`, `PENDIENTE` y `NO CANON`, todos visibles en la ficha
pública. Lo implementado en el juego no se convierte automáticamente en canon.

- **CONFIRMADO por Gerardo (28-11-2026)**: cinco deidades y sus dones (Luz,
  Fuego, Agua, Tierra y Viento), el ciclo de las almas y el orden de tres fases
  de la batalla final (Destigio → Lucifer → coloso de Miasma). Véase
  `content/lore-mundo/cinco-deidades-y-ciclo-de-almas.md` y
  `content/lore-mundo/batalla-final.md`.
- Otros estados publicados: `DOCUMENTADO`, `HISTÓRICO`, `PROPUESTA`,
  `PENDIENTE` y `NO CANON` (por ejemplo «Mira/dulces», «Sable/sushi» y
  «Wren/fantasmas»). No se inventa canon ni se redefinen las decisiones del
  28-11; las dudas se marcan y se citan.
- Las fuentes de juego (`game/…`, `docs/…`) siguen siendo de solo lectura.

## Flujo de trabajo y verificación

```bash
python3 scripts/build.py                  # DB desde content/*.md (idempotente)
python3 scripts/build.py --check          # compara DB con content, no escribe
python3 scripts/check_wiki.py             # integridad; falla con código 1
python3 -m unittest discover -s tests     # servidor, build, FTS y check_wiki
python3 scripts/update_docs_counts.py     # actualiza marcadores COUNT
python3 scripts/update_docs_counts.py --check
python3 scripts/export_static.py          # genera site/ (HTML estático)
python3 scripts/export_static.py --check  # compara el árbol generado con site/
```

CI (`.github/workflows/wiki-ci.yml`) ejecuta `build.py --check`,
`check_wiki.py`, la comprobación de cifras, la exportación estática y los tests
en Python 3.12 en cada push/PR.

## Publicación estática (GitHub Pages)

`scripts/export_static.py` convierte la DB en un sitio sin servidor: `site/`
contiene `wiki/<slug>/`, `category/<slug>/`, `en/wiki/<slug>/`, `sitemap.xml`,
`robots.txt`, `404.html`, `.nojekyll` y `_headers`. Cada HTML lleva la CSP
exacta `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'`,
canonical, OG, JSON-LD `Article` y `hreflang`. No se copian `data/**`,
`content/**`, backups ni tokens; el handle de donaciones pendiente se sustituye
por un aviso neutro en lugar de publicar el marcador.

Cada artículo en español referencia su artículo inglés revisado en
`js/en/<slug>.js` como `window.WIKI_EN_ARTICLE` (script externo: la CSP no
admite `fetch` ni scripts en línea). Las páginas `/en/wiki/<slug>/` ya están
pre-renderizadas en inglés; si la revisión sigue pendiente se muestra el aviso
correspondiente y no se presenta texto traducido como confirmado.

`.github/workflows/pages.yml` genera `site/`, verifica la exportación y sube el
artefacto a GitHub Pages (publicación desde Actions). `site/` se ignora en Git:
es un artefacto generado. El servidor local sigue exigiendo `WIKI_EDIT=1` y la
cabecera `X-Wiki-Token` para cualquier escritura.

La demo jugable está en
[Braviestale-demo](https://zabat-code.github.io/Braviestale-demo/), con
[manual](https://zabat-code.github.io/Braviestale-demo/manual.html) y
[guía con spoilers](https://zabat-code.github.io/Braviestale-demo/guia.html).

## Donaciones y créditos

El botón de apoyo permanece con un aviso neutro hasta que se publique el enlace
de PayPal.Me; el marcador de desarrollo no se incluye en el sitio. Donar es
opcional y no cambia el acceso a la wiki ni a la demo.

La wiki y su canon son de Gerardo; la demo está creada por Zabat-code. Todos
los derechos están reservados: sin redistribución ni uso comercial sin
autorización expresa, incluidas las traducciones. Véase
[`LICENSE.md`](LICENSE.md), [HANDOFF.md](HANDOFF.md) y
[CONTRIBUTING.md](CONTRIBUTING.md).

## La biblia es un artefacto separado

`data/biblia-publica.sqlite`/`data/braviestale-biblia.sqlite` y
`scripts/biblia.py` indexan lore, arte y documentación con sus estados; no
sustituyen a los 453 artículos de la wiki ni se mezclan con su base. Se
consulta desde `#/biblia` o con `python3 scripts/biblia.py search "…"`.

## Documentación

- [Guía de estilo de lore](STYLE.md) — estados, procedencia, imágenes.
- [Cómo contribuir](CONTRIBUTING.md) — flujo de edición y normas duras.
- [Estado y decisiones (HANDOFF)](HANDOFF.md) — canon, fuentes y pendientes.
- [Auditoría de diseño y robustez](../AUDITORIA_BRAVIESTALE_WIKI.md) y
  [diseño de aplicación](docs/superpowers/specs/2026-11-28-auditoria-claude-design.md).
- [Auditoría del repositorio 2026-11-30](docs/auditoria-repo-2026-11-30.md).
