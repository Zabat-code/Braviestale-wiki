---
title: "Mano limpia (Guantes · Guanteletes · Garras)"
subtitle: "Familia de arma · manolimpia"
category: "sistemas-juego"
summary: "Familia manolimpia: AGI +4, PER +2, DEF +2. 10 niveles × 3 variantes (30 entradas en el sistema)."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/data/armas_sistema.json", "game/79_armas_accesibles.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "Mano limpia (Guantes · Guanteletes · Garras)", "subtitle": "Familia de arma · manolimpia", "color": "#d97706", "attributes": [{"label": "Familia", "value": "Manolimpia"}, {"label": "Stats base", "value": "AGI +4, PER +2, DEF +2"}, {"label": "Niveles", "value": "1–10"}, {"label": "Variantes por nivel", "value": "3"}, {"label": "Precio por nivel", "value": "20–650"}]}
---
Mano limpia (Guantes · Guanteletes · Garras) es un sistema de juego de Braviestale: Familia manolimpia: AGI +4, PER +2, DEF +2. 10 niveles × 3 variantes (30 entradas en el sistema).
**Stats base:** AGI +4, PER +2, DEF +2  
**Variantes por nivel:** 3 (Guantes, Guanteletes, Garras)

## Descripción

Combate sin arma: guantes y garras; agilidad, percepción y defensa.

## Armas por nivel

| Nivel | Precio | Variante 1 | Variante 2 | Variante 3 |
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
