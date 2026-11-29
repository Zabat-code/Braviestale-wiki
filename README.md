# 🗡️ Braviestale Wiki

Enciclopedia local del mundo, personajes y bestiario de **Braviestale**. La
interfaz se sirve en `http://127.0.0.1:8080` mediante un servidor Python sin
dependencias externas. El texto de los artículos está en `content/*.md`: la
base SQLite es un artefacto generado.

## Cifras publicadas

- Artículos: <!-- COUNT:articulos --> **433**
- Categorías: <!-- COUNT:categorias --> **7**
- Imágenes distintas enlazadas: <!-- COUNT:imagenes --> **205**

Las cifras las escribe `scripts/update_docs_counts.py` desde la base.

## Documentación

- [Guía de estilo de lore](STYLE.md) — estados, procedencia, imágenes.
- [Cómo contribuir](CONTRIBUTING.md) — flujo de edición y normas duras.
- [Estado y decisiones (HANDOFF)](HANDOFF.md) — canon, fuentes y pendientes.
- [Auditoría de diseño y robustez](../AUDITORIA_BRAVIESTALE_WIKI.md) y
  [diseño de aplicación](docs/superpowers/specs/2026-11-28-auditoria-claude-design.md).

## Arrancar el servidor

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

## Flujo de trabajo

```bash
python3 scripts/build.py                  # DB desde content/*.md (idempotente)
python3 scripts/build.py --check          # compara DB con content, no escribe
python3 scripts/check_wiki.py             # integridad; falla con código 1
python3 -m unittest discover -s tests     # servidor, build, FTS y check_wiki
python3 scripts/update_docs_counts.py     # actualiza marcadores COUNT
```

CI (`.github/workflows/wiki-ci.yml`) ejecuta `build.py --check`,
`check_wiki.py` y los tests en Python 3.12 en cada push/PR.

## Estado del canon (28-11-2026)

- **CONFIRMADO por Gerardo**: cinco deidades y sus dones (Luz, Fuego, Agua,
  Tierra y Viento), el ciclo de las almas y el orden de tres fases de la
  batalla final (Destigio → Lucifer → coloso de Miasma). Véase
  `content/lore-mundo/cinco-deidades-y-ciclo-de-almas.md` y
  `content/lore-mundo/batalla-final.md`.
- Otros estados publicados: `DOCUMENTADO`, `HISTÓRICO`, `PROPUESTA`,
  `PENDIENTE` y `NO CANON` (por ejemplo «Mira/dulces», «Sable/sushi» y
  «Wren/fantasmas»). No se inventa canon ni se redefinen las decisiones del
  28-11; las dudas se marcan y se citan, véase [STYLE.md](STYLE.md).
- Las fuentes de juego (`game/…`, `docs/…`) siguen siendo de solo lectura.

## La biblia es un artefacto separado

`data/biblia-publica.sqlite`/`data/braviestale-biblia.sqlite` y
`scripts/biblia.py` indexan lore, arte y documentación con sus estados; no
sustituyen a los 433 artículos ni se mezclan con la base de la wiki. Se
consulta desde `#/biblia` o con `python3 scripts/biblia.py search "…"`.

## Licencia

Todos los derechos reservados a Gerardo; sin redistribución ni uso comercial
sin autorización expresa. Canon y traducciones incluidos:
[`LICENSE.md`](LICENSE.md).
