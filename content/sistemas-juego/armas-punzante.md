---
title: "Armas punzantes (Lanza · Aguijón · Pica)"
subtitle: "Familia de arma · punzante"
category: "sistemas-juego"
summary: "Familia punzante: FUE +2, PER +4. 10 niveles × 3 variantes (30 entradas en el sistema)."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/data/armas_sistema.json", "game/79_armas_accesibles.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "Armas punzantes (Lanza · Aguijón · Pica)", "subtitle": "Familia de arma · punzante", "color": "#d97706", "attributes": [{"label": "Familia", "value": "Punzante"}, {"label": "Stats base", "value": "FUE +2, PER +4"}, {"label": "Niveles", "value": "1–10"}, {"label": "Variantes por nivel", "value": "3"}, {"label": "Precio por nivel", "value": "20–650"}]}
---
Armas punzantes (Lanza · Aguijón · Pica) es un sistema de juego de Braviestale: Familia punzante: FUE +2, PER +4. 10 niveles × 3 variantes (30 entradas en el sistema).
**Stats base:** FUE +2, PER +4  
**Variantes por nivel:** 3 (Lanza, Aguijón, Pica)

## Descripción

Armas de alcance y precisión: premian leer al enemigo.

## Armas por nivel

| Nivel | Precio | Variante 1 | Variante 2 | Variante 3 |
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

## Progresión de estadísticas

Cada nivel multiplica los stats base por `1 + (nivel − 1) × 0.12` (`79_armas_accesibles.rpy`). Los valores de combate por nivel están en `niveles_stats`.

| Nivel | Stats de combate |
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

Formato de `niveles_stats`: valor único por nivel.

> Fuentes: `game/data/armas_sistema.json`, `game/79_armas_accesibles.rpy`.
