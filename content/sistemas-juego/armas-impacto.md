---
title: "Armas de impacto (Hacha)"
subtitle: "Familia de arma · impacto"
category: "sistemas-juego"
summary: "Familia impacto: FUE +6, VIT +2. 10 niveles × 3 variantes (30 entradas en el sistema)."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/data/armas_sistema.json", "game/79_armas_accesibles.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "Armas de impacto (Hacha)", "subtitle": "Familia de arma · impacto", "color": "#d97706", "attributes": [{"label": "Familia", "value": "Impacto"}, {"label": "Stats base", "value": "FUE +6, VIT +2"}, {"label": "Niveles", "value": "1–10"}, {"label": "Variantes por nivel", "value": "3"}, {"label": "Precio por nivel", "value": "20–650"}]}
---
Armas de impacto (Hacha) es un sistema de juego de Braviestale: Familia impacto: FUE +6, VIT +2. 10 niveles × 3 variantes (30 entradas en el sistema).
**Stats base:** FUE +6, VIT +2  
**Variantes por nivel:** 3 (Hacha, Hacha de Guerra, Hacha Doble)

## Descripción

Armas pesadas de golpe concentrado: máxima fuerza y vitalidad.

## Armas por nivel

| Nivel | Precio | Variante 1 | Variante 2 | Variante 3 |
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

## Progresión de estadísticas

Cada nivel multiplica los stats base por `1 + (nivel − 1) × 0.12` (`79_armas_accesibles.rpy`). Los valores de combate por nivel están en `niveles_stats`.

| Nivel | Stats de combate |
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

Formato de `niveles_stats`: valor único por nivel.

> Fuentes: `game/data/armas_sistema.json`, `game/79_armas_accesibles.rpy`.
