# Braviestale Wiki

An encyclopedia of the world, characters and bestiary of **Braviestale**. It
is written for players who need to find a fact without reading the game code
and for contributors who keep that information traceable. The local interface
runs at `http://127.0.0.1:8080` on a Python server with no external
dependencies. Article text lives in `content/**`; the SQLite database is a
generated artifact.

[Versión en español](README.md) · [Playable demo](https://zabat-code.github.io/Braviestale-demo/) ·
[About the project](ABOUT.en.md) · [Repository audit](docs/auditoria-repo-2026-11-30.md)

## What it provides

- Browsing through 9 categories, full-text search with FTS5, an article index,
  redirects and internal links between entries.
- Character sheets driven by one template in `scripts/character_schema.py`:
  fields without a value show «Información aún no disponible» and contextual
  fields are omitted.
- A separate bible for lore, art and documentation, available in the interface
  and from the command line.
- Spanish and English interface with one reviewed English counterpart per
  article; the public version is static and needs no server.

## Published figures

- Articles: 453
- Categories: 9
- Distinct linked images: 205

`scripts/update_docs_counts.py` derives these figures from the database and
keeps the markers in the Spanish README and `HANDOFF.md` up to date.

## Getting started

```bash
python3 server.py                 # read-only by default
# or: ./start.sh
```

Useful environment variables: `WIKI_HOST`, `WIKI_PORT`, `WIKI_DB_PATH`,
`WIKI_CONTENT_PATH`, `WIKI_BIBLIA_PATH`. Editing is disabled unless requested
explicitly:

```bash
WIKI_EDIT=1 WIKI_WRITE_TOKEN='your-token' python3 server.py
```

The editor sends the `X-Wiki-Token: your-token` header. If
`WIKI_WRITE_TOKEN` is not set with `WIKI_EDIT=1`, the server generates one and
stores it in `data/.token` (ignored by Git). Writes require JSON, the token and
a local origin; every other request is read-only.

API: `/api/stats`, `/api/categories`, `/api/articles?category=&limit=`,
`/api/articles/<slug>`, `/api/search?q=`, `/api/revisions`, `/api/config` and
`POST /api/articles`. Interface routes: `#/`, `#/wiki/<slug>`,
`#/category/<slug>`, `#/indice`, `#/biblia`.

## Content model and canon

`content/<category>/<slug>.md` is the source of truth; the English counterpart
is `content/i18n/en/<slug>.md`. `scripts/build.py` rebuilds the SQLite
database deterministically, including redirects, links, categories, tags and
FTS: two runs produce the same dump. Manual Markdown edits survive a rebuild.
`scripts/character_schema.py` is the only definition of character fields;
`build.py` normalizes historical infobox labels into canonical fields and the
interface renders that table rather than the loose labels.

A section is hidden only when the Markdown places `<!-- spoiler -->` before
it; spoilers are never inferred from words. Marked sections stay collapsed and
outside the search index.

Every fact declares its level of authority in `status` or in the provenance
note, as defined in [STYLE.md](STYLE.md): `CONFIRMADO`, `DOCUMENTADO`,
`HISTÓRICO`, `PROPUESTA`, `PENDIENTE` and `NO CANON`. All of them remain
visible on the public sheet. Implementation in the game does not by itself
make something canon.

- **CONFIRMADO by Gerardo (28-11-2026)**: five deities and their Gifts (Light,
  Fire, Water, Earth and Wind), the cycle of souls and the three-phase order
  of the final battle (Destigio → Lucifer → Miasma colossus). See
  `content/lore-mundo/cinco-deidades-y-ciclo-de-almas.md` and
  `content/lore-mundo/batalla-final.md`.
- Other published states: `DOCUMENTADO`, `HISTÓRICO`, `PROPUESTA`,
  `PENDIENTE` and `NO CANON` (for example «Mira/dulces», «Sable/sushi» and
  «Wren/fantasmas»). No new canon is invented and the 28-11 decisions are not
  redefined; doubts are marked and cited.
- Game sources (`game/…`, `docs/…`) remain read-only.

## Workflow and verification

```bash
python3 scripts/build.py                  # DB from content/*.md (idempotent)
python3 scripts/build.py --check          # compare DB with content, no writes
python3 scripts/check_wiki.py             # integrity; exits 1 on failure
python3 -m unittest discover -s tests     # server, build, FTS and check_wiki
python3 scripts/update_docs_counts.py     # update COUNT markers
python3 scripts/update_docs_counts.py --check
python3 scripts/export_static.py          # generate site/ (static HTML)
python3 scripts/export_static.py --check  # compare the generated tree with site/
```

CI (`.github/workflows/wiki-ci.yml`) runs `build.py --check`,
`check_wiki.py`, the figure check, the static export and the tests on Python
3.12 for each push and pull request.

## Static publication (GitHub Pages)

`scripts/export_static.py` turns the database into a serverless site: `site/`
contains `wiki/<slug>/`, `category/<slug>/`, `en/wiki/<slug>/`, `sitemap.xml`,
`robots.txt`, `404.html`, `.nojekyll` and `_headers`. Every page carries the
exact CSP
`default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'`,
canonical, OG, JSON-LD `Article` and `hreflang`. Nothing from `data/**`,
`content/**`, backups or tokens is copied; the pending donations handle is
replaced by a neutral notice instead of publishing the marker.

Each Spanish article references its reviewed English article in
`js/en/<slug>.js` as `window.WIKI_EN_ARTICLE` (an external script: the CSP
allows neither `fetch` nor inline scripts). Pages under `/en/wiki/<slug>/` are
pre-rendered in English; while a review is pending the page shows a neutral
notice and no translated text is presented as confirmed.

`.github/workflows/pages.yml` generates `site/`, verifies the export and
uploads the artifact to GitHub Pages (publishing from Actions). `site/` is
ignored by Git: it is a generated artifact. The local server still requires
`WIKI_EDIT=1` and the `X-Wiki-Token` header for every write.

The playable demo is at
[Braviestale-demo](https://zabat-code.github.io/Braviestale-demo/), with a
[manual](https://zabat-code.github.io/Braviestale-demo/manual.html) and an
optional [spoiler walkthrough](https://zabat-code.github.io/Braviestale-demo/guia.html).

## Donations and credits

The support button stays neutral until the PayPal.Me link is published; the
development marker is never included in the site. Donating is optional and
does not change access to the wiki or the demo.

The wiki and its canon belong to Gerardo; the demo is created by Zabat-code.
All rights are reserved: no redistribution or commercial use without express
authorization, including the translations. See [`LICENSE.md`](LICENSE.md),
[HANDOFF.md](HANDOFF.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

## The bible is a separate artifact

`data/biblia-publica.sqlite`/`data/braviestale-biblia.sqlite` and
`scripts/biblia.py` index lore, art and documentation with their states; they
do not replace the 453 wiki articles and are not mixed with the wiki database.
The bible is available at `#/biblia` or through
`python3 scripts/biblia.py search "…"`.

## Documentation

- [Lore style guide](STYLE.md) — states, provenance, images.
- [Contributing](CONTRIBUTING.md) — editing flow and hard rules.
- [State and decisions (HANDOFF)](HANDOFF.md) — canon, sources and pending work.
- [Design and robustness audit](../AUDITORIA_BRAVIESTALE_WIKI.md) and
  [application design](docs/superpowers/specs/2026-11-28-auditoria-claude-design.md).
- [Repository audit, 2026-11-30](docs/auditoria-repo-2026-11-30.md).
