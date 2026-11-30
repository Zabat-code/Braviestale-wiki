# About the Braviestale Wiki

## History

The wiki began as a local encyclopedia for the Braviestale project (`btm/jh`)
and was first published as a SQLite database behind a read-only interface. The
bible was later added as a separate artifact, followed by the authorial canon
record of 28-11-2026, the single character template and the `Guía` and
`Historia` sections for players. The last step added one reviewed English
counterpart per article and a static export ready for GitHub Pages, with no
database or working paths exposed.

The initial audit decisions were applied without deleting content: lore with
no source or with conflicting sources was marked `PROPUESTA` or `PENDIENTE`,
illustrations without authority were labelled `NO CANON`, the identity of
`sargento-kael` was left pending and duplicates were recorded in a manifest.
The Git history was not rewritten.

## Scope

The wiki covers characters, regions, factions, the bestiary, game systems,
the walkthrough and the history of the world. Markdown in `content/**` is the
source of truth; the SQLite database and the `site/` tree are derived. The
bible (`data/braviestale-biblia.sqlite`) indexes lore, art and documentation
with their states, but it does not replace the 453 articles and is not mixed
with the wiki database.

The playable demo is a sibling project holding the binaries and usage
documentation. This wiki does not distribute game source code or new sprites;
game sources and art documents stay read-only.

## Canon decisions

The authorial record of 28-11-2026 fixes five deities and their Gifts (Light,
Fire, Water, Earth and Wind), the deity as the title of the cycle of souls
with Light as the exception, and a final battle in three phases: Destigio,
Lucifer and the Miasma colossus. The earlier version, with Lucifer in third
place, is kept as `HISTÓRICO`.

Published states are `CONFIRMADO`, `DOCUMENTADO`, `HISTÓRICO`, `PROPUESTA`,
`PENDIENTE` and `NO CANON`. Being implemented in the game does not make a fact
canon; when two sources conflict, the canonical sheet is kept and the
conflict is recorded instead of inventing a resolution. Spoilers are hidden
only where the Markdown declares the section with `<!-- spoiler -->`.

The audited database holds 397 `DOCUMENTADO` articles, 49 `NO CANON` and 7
`PENDIENTE`. Provenance questions, the Mira/Bran collision and the identity
of `sargento-kael` remain pending review by the author; see
[HANDOFF.md](HANDOFF.md).

## License

All rights reserved to Gerardo. Redistribution and commercial use require
express authorization; canon and translations are included. See
[`LICENSE.md`](LICENSE.md).

## Related documents

- [Style guide](STYLE.md) and [contributing rules](CONTRIBUTING.md).
- [Repository audit, 2026-11-30](docs/auditoria-repo-2026-11-30.md).
- [Publication specification](docs/superpowers/specs/2026-11-29-publicacion-wiki-juego-design.md).
