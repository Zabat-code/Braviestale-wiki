---
title: "Armas de mazas (Maza · Martillo · Mazo)"
subtitle: "Familia de arma · mazas"
category: "sistemas-juego"
summary: "Familia mazas: FUE +5, DEF +2. 10 niveles × 3 variantes (30 entradas en el sistema)."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/data/armas_sistema.json", "game/79_armas_accesibles.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "Armas de mazas (Maza · Martillo · Mazo)", "subtitle": "Familia de arma · mazas", "color": "#d97706", "attributes": [{"label": "Familia", "value": "Mazas"}, {"label": "Stats base", "value": "FUE +5, DEF +2"}, {"label": "Niveles", "value": "1–10"}, {"label": "Variantes por nivel", "value": "3"}, {"label": "Precio por nivel", "value": "20–650"}]}
---
Armas de mazas (Maza · Martillo · Mazo) es un sistema de juego de Braviestale: Familia mazas: FUE +5, DEF +2. 10 niveles × 3 variantes (30 entradas en el sistema).
**Stats base:** FUE +5, DEF +2  
**Variantes por nivel:** 3 (Maza, Martillo, Mazo)

## Descripción

Armas contundentes lentas y seguras: fuerza y defensa.

## Armas por nivel

| Nivel | Precio | Variante 1 | Variante 2 | Variante 3 |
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

## Progresión de estadísticas

Cada nivel multiplica los stats base por `1 + (nivel − 1) × 0.12` (`79_armas_accesibles.rpy`). Los valores de combate por nivel están en `niveles_stats`.

| Nivel | Stats de combate |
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

Formato de `niveles_stats`: valor único por nivel.

> Fuentes: `game/data/armas_sistema.json`, `game/79_armas_accesibles.rpy`.
