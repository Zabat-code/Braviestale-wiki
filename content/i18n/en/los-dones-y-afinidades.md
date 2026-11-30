---
slug: los-dones-y-afinidades
title: "Gifts and Elemental Affinities"
summary: "The six magical and spiritual principles that govern magic and the worldview."
translation_status: reviewed
---
Gifts and Elemental Affinities is a game system of Braviestale: The six magical and spiritual principles that govern magic and the worldview.

## The Gifts

Each Gift represents a fundamental aspect of the universe:

- **Light** — Truth, clarity, pure life.
- **Fire** — Heat, creation, transformation.
- **Water** — Life, purification, fluidity.
- **Wind** — Movement, freedom, knowledge.
- **Earth** — Stability, memory, foundation.
- **Miasma** — Corruption, the end, dark transformation.

## Elemental affinities

Each Gift has affinities with other spheres. For example, Light attunes to Water, and Fire attunes to Wind. These affinities allow several forces to be channeled at once.

## Relationship with the Miasma

The Miasma is the Gift opposed to everything else. If Fire ignites, the Miasma will consume it. If Earth supports, the Miasma will corrupt it.

## Legacy

The Gifts are a source of cultural identity. Braviestale's traditions, arts and philosophy are tied to the Gifts. The temples and rituals of the Ancients keep society's connection with the Gifts alive.

## Elemental states in combat

Elemental affinities apply specific states in combat. Sable's duel uses this rune table (`59_sable_coliseo.rpy`):

| Element | State |
|---|---|
| Fire | Burn |
| Water | Wet |
| Earth | Heavy |
| Air | Disoriented |
| Light | Blindness |
| Shadow | Curse |

In the bestiary, the elemental relation follows the scale: `normal` (20% chance of state), `resiste` (10%), `debil` (60%), `nulo` (0%) and `absorbe` (0% + absorption) (`13_bestiario.rpy`, `AFIN_BESTIARIO`).

> Source: `game/59_sable_coliseo.rpy`, `game/13_bestiario.rpy`.

## Protagonist's Gift bonuses

The six Gifts grant a specific bonus when received (`docs/ajustes_objetos_dones_20261013/CAMBIOS.md`):

| Gift | Bonus |
|---|---|
| Fire | +5 percentage points of critical hit chance |
| Light | +5% magical attack |
| Shadow | +5% physical attack |
| Water | +5% magical defense |
| Earth | +5% physical defense |
| Air | +5% luck, charisma and perception |

The journal records the bonus when the Gift is received, and the percentages are rounded to the nearest integer in combat stats.

> Source: `docs/ajustes_objetos_dones_20261013/CAMBIOS.md`.

## The six playable Gifts

In the game, the selectable Gifts are **Fire, Water, Earth, Air, Light and Shadow** (`game/73_rituales_elementales.rpy`, `docs/ajustes_objetos_dones_20261013/CAMBIOS.md`). The mythological names «Wind» and «Miasma» from the earlier sections belong to the narrative world: the Miasma is the force opposed to the Gifts, not a Gift the protagonist can receive.
