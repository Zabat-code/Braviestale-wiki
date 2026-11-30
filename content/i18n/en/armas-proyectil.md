---
slug: armas-proyectil
title: "Projectile Weapons (Bow · Crossbow · Sling)"
summary: "Projectile family: PER +5, AGI +3, SUE +2. 10 levels × 3 variants (30 entries in the system)."
translation_status: reviewed
---

Projectile Weapons (Bow · Crossbow · Sling) is a game system in Braviestale: Projectile family: PER +5, AGI +3, SUE +2. 10 levels × 3 variants (30 entries in the system).
**Base stats:** PER +5, AGI +3, SUE +2  
**Variants per level:** 3 (Bow, Crossbow, Sling)

## Description

Ranged weapons: prioritize perception and agility.

## Weapons by level

| Level | Price | Variant 1 | Variant 2 | Variant 3 |
|---|---|---|---|---|
| 1 | 20 | arco_curvo | Ballesta Curvo | Estilinga Curvo |
| 2 | 35 | arco_curvo | Ballesta de la Centauro | Estilinga de la Centauro |
| 3 | 50 | arco_curvo | Ballesta Élfico | Estilinga Élfico |
| 4 | 75 | Arco Venenoso | Ballesta Venenoso | Estilinga Venenoso |
| 5 | 110 | Arco de la Sirena | Ballesta de la Sirena | Estilinga de la Sirena |
| 6 | 160 | Arco del Cazador | Ballesta del Cazador | Estilinga del Cazador |
| 7 | 230 | Arco del Viento | Ballesta del Viento | Estilinga del Viento |
| 8 | 320 | Arco del Destino | Ballesta del Destino | Estilinga del Destino |
| 9 | 450 | Arco del Fin | Ballesta del Fin | Estilinga del Fin |
| 10 | 650 | Arco del Destino | Rifle del Fin | Estilinga del Fin |

## Stat progression

Each level multiplies the base stats by `1 + (nivel − 1) × 0.12` (`79_armas_accesibles.rpy`). The combat values per level are in `niveles_stats`.

| Level | Combat stats |
|---|---|
| 1 | 5 |
| 2 | 10 |
| 3 | 16 |
| 4 | 24 |
| 5 | 34 |
| 6 | 46 |
| 7 | 60 |
| 8 | 76 |
| 9 | 94 |
| 10 | 115 |

Format of `niveles_stats`: a single value per level.

> Sources: `game/data/armas_sistema.json`, `game/79_armas_accesibles.rpy`.
