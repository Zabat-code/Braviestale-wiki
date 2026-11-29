---
title: "Armas de corte (Espada · Hoja · Filo)"
subtitle: "Familia de arma · corte"
category: "sistemas-juego"
summary: "Familia corte: FUE +4, AGI +2. 10 niveles × 3 variantes (30 entradas en el sistema)."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/data/armas_sistema.json", "game/79_armas_accesibles.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "Armas de corte (Espada · Hoja · Filo)", "subtitle": "Familia de arma · corte", "color": "#d97706", "attributes": [{"label": "Familia", "value": "Corte"}, {"label": "Stats base", "value": "FUE +4, AGI +2"}, {"label": "Niveles", "value": "1–10"}, {"label": "Variantes por nivel", "value": "3"}, {"label": "Precio por nivel", "value": "20–650"}]}
---
Armas de corte (Espada · Hoja · Filo) es un sistema de juego de Braviestale: Familia corte: FUE +4, AGI +2. 10 niveles × 3 variantes (30 entradas en el sistema).
**Stats base:** FUE +4, AGI +2  
**Variantes por nivel:** 3 (Espada, Hoja, Filo)

## Descripción

Armas de filo cuerpo a cuerpo: equilibradas, rápidas y directas.

## Armas por nivel

| Nivel | Precio | Variante 1 | Variante 2 | Variante 3 |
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

## Progresión de estadísticas

Cada nivel multiplica los stats base por `1 + (nivel − 1) × 0.12` (`79_armas_accesibles.rpy`). Los valores de combate por nivel están en `niveles_stats`.

| Nivel | Stats de combate |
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

Formato de `niveles_stats`: valor único por nivel.

> Fuentes: `game/data/armas_sistema.json`, `game/79_armas_accesibles.rpy`.
