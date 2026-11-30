---
slug: armas-manolimpia
title: "Clean Hands (Gloves · Gauntlets · Claws)"
summary: "Manolimpia family: AGI +4, PER +2, DEF +2. 10 levels × 3 variants (30 entries in the system)."
translation_status: reviewed
---

Clean Hands (Gloves · Gauntlets · Claws) is a game system in Braviestale: Manolimpia family: AGI +4, PER +2, DEF +2. 10 levels × 3 variants (30 entries in the system).
**Base stats:** AGI +4, PER +2, DEF +2  
**Variants per level:** 3 (Gloves, Gauntlets, Claws)

## Description

Unarmed combat: gloves and claws; agility, perception and defense.

## Weapons by level

| Level | Price | Variant 1 | Variant 2 | Variant 3 |
|---|---|---|---|---|
| 1 | 20 | guante_orco | Guanteletes de Cuero | Garras de Cuero |
| 2 | 35 | guante_orco | Guanteletes de la Orca | Garras de la Orca |
| 3 | 50 | guante_orco | Guanteletes de Acero | Garras de Acero |
| 4 | 75 | Guantes del Vacío | Guanteletes del Vacío | Garras del Vacío |
| 5 | 110 | Guantes del Monje | Guanteletes del Monje | Garras del Monje |
| 6 | 160 | Guantes del Viento | Guanteletes del Viento | Garras del Viento |
| 7 | 230 | Guantes del Destino | Guanteletes del Destino | Garras del Destino |
| 8 | 320 | Guantes del Juicio | Guanteletes del Juicio | Garras del Juicio |
| 9 | 450 | Guantes del Fin | Guanteletes del Fin | Garras del Fin |
| 10 | 650 | Puño del Destino | Garra del Fin | Garras del Fin |

## Stat progression

Each level multiplies the base stats by `1 + (nivel − 1) × 0.12` (`79_armas_accesibles.rpy`). The combat values per level are in `niveles_stats`.

| Level | Combat stats |
|---|---|
| 1 | 4 |
| 2 | 8 |
| 3 | 13 |
| 4 | 19 |
| 5 | 26 |
| 6 | 35 |
| 7 | 46 |
| 8 | 59 |
| 9 | 74 |
| 10 | 90 |

Format of `niveles_stats`: a single value per level.

> Sources: `game/data/armas_sistema.json`, `game/79_armas_accesibles.rpy`.
