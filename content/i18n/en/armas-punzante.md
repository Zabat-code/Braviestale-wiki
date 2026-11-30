---
slug: armas-punzante
title: "Piercing Weapons (Spear · Stinger · Pike)"
summary: "Piercing family: FUE +2, PER +4. 10 levels × 3 variants (30 entries in the system)."
translation_status: reviewed
---
Piercing Weapons (Spear · Stinger · Pike) is a game system of Braviestale: Piercing family: FUE +2, PER +4. 10 levels × 3 variants (30 entries in the system).
**Base stats:** FUE +2, PER +4  
**Variants per level:** 3 (Spear, Stinger, Pike)

## Description

Weapons of reach and precision: they reward reading the enemy.

## Weapons by level

| Level | Price | Variant 1 | Variant 2 | Variant 3 |
|---|---|---|---|---|
| 1 | 20 | lanza_costera | Aguijón de la Sirena | Pica de la Sirena |
| 2 | 35 | lanza_costera | Aguijón Costera | Pica Costera |
| 3 | 50 | lanza_costera | Aguijón Pesada | Pica Pesada |
| 4 | 75 | Lanza del Tritón | Aguijón del Tritón | Pica del Tritón |
| 5 | 110 | Lanza de la Alianza | Aguijón de la Alianza | Pica de la Alianza |
| 6 | 160 | Lanza del Guardián | Aguijón del Guardián | Pica del Guardián |
| 7 | 230 | Lanza del Vacío | Aguijón del Vacío | Pica del Vacío |
| 8 | 320 | Lanza del Destino | Aguijón del Destino | Pica del Destino |
| 9 | 450 | Lanza Absoluta | Aguijón Absoluta | Pica Absoluta |
| 10 | 650 | Silencio Absoluto | Lanza del Destino | Pica del Fin |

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
