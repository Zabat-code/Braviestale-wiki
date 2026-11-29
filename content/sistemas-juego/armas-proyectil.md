---
title: "Armas de proyectil (Arco · Ballesta · Estilinga)"
subtitle: "Familia de arma · proyectil"
category: "sistemas-juego"
summary: "Familia proyectil: PER +5, AGI +3, SUE +2. 10 niveles × 3 variantes (30 entradas en el sistema)."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/data/armas_sistema.json", "game/79_armas_accesibles.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "Armas de proyectil (Arco · Ballesta · Estilinga)", "subtitle": "Familia de arma · proyectil", "color": "#d97706", "attributes": [{"label": "Familia", "value": "Proyectil"}, {"label": "Stats base", "value": "PER +5, AGI +3, SUE +2"}, {"label": "Niveles", "value": "1–10"}, {"label": "Variantes por nivel", "value": "3"}, {"label": "Precio por nivel", "value": "20–650"}]}
---
Armas de proyectil (Arco · Ballesta · Estilinga) es un sistema de juego de Braviestale: Familia proyectil: PER +5, AGI +3, SUE +2. 10 niveles × 3 variantes (30 entradas en el sistema).
**Stats base:** PER +5, AGI +3, SUE +2  
**Variantes por nivel:** 3 (Arco, Ballesta, Estilinga)

## Descripción

Armas a distancia: priorizan percepción y agilidad.

## Armas por nivel

| Nivel | Precio | Variante 1 | Variante 2 | Variante 3 |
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

## Progresión de estadísticas

Cada nivel multiplica los stats base por `1 + (nivel − 1) × 0.12` (`79_armas_accesibles.rpy`). Los valores de combate por nivel están en `niveles_stats`.

| Nivel | Stats de combate |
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

Formato de `niveles_stats`: valor único por nivel.

> Fuentes: `game/data/armas_sistema.json`, `game/79_armas_accesibles.rpy`.
