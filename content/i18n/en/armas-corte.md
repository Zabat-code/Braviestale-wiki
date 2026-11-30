---
slug: armas-corte
title: "Cutting Weapons (Sword · Blade · Edge)"
summary: "Cutting family: STR +4, AGI +2. 10 levels × 3 variants (30 entries in the system)."
translation_status: reviewed
---
Cutting Weapons (Sword · Blade · Edge) is a game system in Braviestale: Cutting family: STR +4, AGI +2. 10 levels × 3 variants (30 entries in the system).
**Base stats:** STR +4, AGI +2  
**Variants per level:** 3 (Sword, Blade, Edge)

## Description

Melee edged weapons: balanced, fast, and direct.

## Weapons by level

| Level | Price | Variant 1 | Variant 2 | Variant 3 |
|---|---|---|---|---|
| 1 | 20 | espada_bandido | Hoja del Bandido | Filo del Bandido |
| 2 | 35 | espada_bandido | Hoja Guerrera | Filo Guerrera |
| 3 | 50 | espada_militar | Hoja del Militar | Filo del Militar |
| 4 | 75 | Espada Reforzada | Hoja Reforzada | Filo Reforzada |
| 5 | 110 | Espada del Centinela | Hoja del Centinela | Filo del Centinela |
| 6 | 160 | Espada Real | Hoja Real | Filo Real |
| 7 | 230 | Espada del Anciano | Hoja del Anciano | Filo del Anciano |
| 8 | 320 | Espada del Destino | Hoja del Destino | Filo del Destino |
| 9 | 450 | Espada Santa | Hoja Santa | Filo Santa |
| 10 | 650 | Holy Blade | Apocalipsis | Filo del Fin |

## Stat progression

Each level multiplies the base stats by `1 + (level − 1) × 0.12` (`79_armas_accesibles.rpy`). The combat values per level are in `niveles_stats`.

| Level | Combat stats |
|---|---|
| 1 | 5 |
| 2 | 10 |
| 3 | 15 |
| 4 | 22 |
| 5 | 30 |
| 6 | 40 |
| 7 | 52 |
| 8 | 66 |
| 9 | 82 |
| 10 | 100 |

`niveles_stats` format: single value per level.

> Sources: `game/data/armas_sistema.json`, `game/79_armas_accesibles.rpy`.
