---
slug: armas-impacto
title: "Impact Weapons (Axe)"
summary: "Impact family: STR +6, VIT +2. 10 levels × 3 variants (30 entries in the system)."
translation_status: reviewed
---
Impact Weapons (Axe) is a game system in Braviestale: Impact family: STR +6, VIT +2. 10 levels × 3 variants (30 entries in the system).
**Base stats:** STR +6, VIT +2  
**Variants per level:** 3 (Axe, War Axe, Double Axe)

## Description

Heavy weapons of concentrated striking force: maximum strength and vitality.

## Weapons by Level

| Level | Price | Variant 1 | Variant 2 | Variant 3 |
|---|---|---|---|---|
| 1 | 20 | hacha_hierro | Hacha de Guerra de Hierro | Hacha Doble de Hierro |
| 2 | 35 | hacha_hierro | Hacha de Guerra de la Caída | Hacha Doble de la Caída |
| 3 | 50 | hacha_hierro | Hacha de Guerra de la Tormenta | Hacha Doble de la Tormenta |
| 4 | 75 | Hacha del Berserker | Hacha de Guerra del Berserker | Hacha Doble del Berserker |
| 5 | 110 | Hacha de la Montaña | Hacha de Guerra de la Montaña | Hacha Doble de la Montaña |
| 6 | 160 | Hacha de la Aniquilación | Hacha de Guerra de la Aniquilación | Hacha Doble de la Aniquilación |
| 7 | 230 | Hacha Rompe Mundos | Hacha de Guerra Rompe Mundos | Hacha Doble Rompe Mundos |
| 8 | 320 | Hacha del Destino | Hacha de Guerra del Destino | Hacha Doble del Destino |
| 9 | 450 | Hacha del Juicio | Hacha de Guerra del Juicio | Hacha Doble del Juicio |
| 10 | 650 | Rompe Mundos | Hacha del Fin | Hacha Doble del Fin |

## Stat Progression

Each level multiplies the base stats by `1 + (nivel − 1) × 0.12` (`79_armas_accesibles.rpy`). Combat values per level are in `niveles_stats`.

| Level | Combat stats |
|---|---|
| 1 | 7 |
| 2 | 14 |
| 3 | 22 |
| 4 | 32 |
| 5 | 44 |
| 6 | 58 |
| 7 | 74 |
| 8 | 92 |
| 9 | 112 |
| 10 | 135 |

Format of `niveles_stats`: single value per level.

> Sources: `game/data/armas_sistema.json`, `game/79_armas_accesibles.rpy`.
