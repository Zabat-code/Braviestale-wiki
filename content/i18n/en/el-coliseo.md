---
slug: el-coliseo
title: "El Coliseo"
summary: "Combat area in Ciudadela where Sable and Greg have duels with their own rules; arena battles use specific enemies and elemental runes apply statuses."
translation_status: reviewed
---

El Coliseo is a game system in Braviestale: Combat area in Ciudadela where Sable and Greg have duels with their own rules; arena battles use specific enemies and elemental runes apply statuses.

## Featured duels

- **Sable:** fixed duel equivalent to level 8, with AI profile `sable_coliseo`, high evasion (duel base doubled with a potion) and rotating selection of **elemental runes**. (`59_sable_coliseo.rpy`)
- **Greg:** optional duel after recruiting Sable; level 12, **Shadow** affinity, **Impact** attack, with **MP drain** on hit. (`83_greg_coliseo.rpy`)

## Elemental runes

In Sable's duel, each rune applies a different status (`RUNAS_SABLE`):

| Element | Status |
|---|---|
| Fire | Burn |
| Water | Wet |
| Earth | Heavy |
| Air | Disoriented |
| Light | Blindness |
| Shadow | Curse |

## Arena enemies

The enemy catalog includes Coliseo-specific variants: **Aspirante del Coliseo**, **Guardián de Arena**, **Veterano del Coliseo** and **Guerrero del Coliseo**, as well as **Guardia del Coliseo**, **Viajera** and **Showman**.

> Sources: `game/59_sable_coliseo.rpy`, `game/83_greg_coliseo.rpy`,
> `game/34_misiones_arcos_ciudadela.rpy`, `game/data/enemigos.json`.
