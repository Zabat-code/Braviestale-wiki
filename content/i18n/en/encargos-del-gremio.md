---
slug: encargos-del-gremio
title: "Guild Commissions"
summary: "Table of the contracts defined in ENCARGOS_GREMIO: three linked initial ones, four from the mine arc and three special ones for an experienced group."
translation_status: reviewed
---
Guild Commissions is a game system of Braviestale: Table of the contracts defined in ENCARGOS_GREMIO: three linked initial ones, four from the mine arc and three special ones for an experienced group.

| Contract | Title | Gold | Items | Previous |
|---|---|---|---|---|
| `goblins` | Clear the goblin path | 20 | Potion ×1 | — |
| `escolta` | Escort the merchant | 25 | — | `goblins` |
| `objeto` | Recover the stolen register | 30 | Potion ×1 | `escolta` |
| `mina_herramientas` | Tools for the mine | 35 | Potion ×1 | `objeto` (and mine resettled) |
| `mina_caceria` | Hunt in the cave | 40 | Ether ×1 | `mina_herramientas` |
| `mina_san_jorsten` | Saint Jorsten's Day | 30 | Potion ×1 | `mina_caceria` |
| `mina_regreso_dragon` | The dragon's return | 80 | Potion ×2 | `mina_san_jorsten` |
| `manticora` | Alpha Manticore | 80 | Manticore stinger ×2 | — (special) |
| `ciclope` | Armored Cyclops | 100 | Miasma ore ×1 | — (special) |
| `sirena` | Matriarch Siren | 90 | Sea crystal ×2 | — (special) |

## Design notes

- **Mine chain:** `mina_herramientas` → `mina_caceria` → `mina_san_jorsten` → `mina_regreso_dragon`. Requires the mine to be resettled after the fall of the fault dragon.
- **Specials:** the three "experienced group" commissions resolve minibosses with their own combat rules.
- **Silvan** is the client for the escort commission; his account reveals that he also takes hatchlings from the nest, and Irene notes it down for future requests.

> Source: `game/32_irene_gremio.rpy` (ENCARGOS_GREMIO, RELATOS_ENCARGOS_GREMIO),
> `game/33_gremio_minijefes.rpy`.
