---
slug: armas-mazas
title: "Mace Weapons (Mace · Hammer · Club)"
summary: "Mace family: STR +5, DEF +2. 10 levels × 3 variants (30 entries in the system)."
translation_status: reviewed
---

Mace Weapons (Mace · Hammer · Club) is a game system in Braviestale: Mace family: STR +5, DEF +2. 10 levels × 3 variants (30 entries in the system).
**Base stats:** STR +5, DEF +2  
**Variants per level:** 3 (Mace, Hammer, Club)

## Description

Slow, safe blunt weapons: strength and defense.

## Weapons by Level

| Level | Price | Variant 1 | Variant 2 | Variant 3 |
|---|---|---|---|---|
| 1 | 20 | maza_hierro | Martillo de Hierro | Mazo de Hierro |
| 2 | 35 | maza_hierro | Martillo Cavernaria | Mazo Cavernaria |
| 3 | 50 | maza_hierro | Martillo Acorazada | Mazo Acorazada |
| 4 | 75 | Maza del Cíclope | Martillo del Cíclope | Mazo del Cíclope |
| 5 | 110 | Maza de la Montaña | Martillo de la Montaña | Mazo de la Montaña |
| 6 | 160 | Maza del Juicio | Martillo del Juicio | Mazo del Juicio |
| 7 | 230 | Maza Cataclismo | Martillo Cataclismo | Mazo Cataclismo |
| 8 | 320 | Maza del Destino | Martillo del Destino | Mazo del Destino |
| 9 | 450 | Maza Final | Martillo Final | Mazo Final |
| 10 | 650 | Cataclismo | Juicio Final | Mazo del Fin |

## Stat Progression

Each level multiplies the base stats by `1 + (nivel − 1) × 0.12` (`79_armas_accesibles.rpy`). The combat values per level are in `niveles_stats`.

| Level | Combat stats |
|---|---|
| 1 | 6 |
| 2 | 12 |
| 3 | 18 |
| 4 | 26 |
| 5 | 36 |
| 6 | 48 |
| 7 | 62 |
| 8 | 78 |
| 9 | 96 |
| 10 | 115 |

Format of `niveles_stats`: a single value per level.

> Sources: `game/data/armas_sistema.json`, `game/79_armas_accesibles.rpy`.
