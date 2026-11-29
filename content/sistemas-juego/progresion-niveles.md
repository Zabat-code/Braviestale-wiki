---
title: "Progresión y niveles"
subtitle: "Curvas de experiencia adaptadas de Final Fantasy IV"
category: "sistemas-juego"
summary: "Curvas de HP, MP y atributos de los siete perfiles jugables, del nivel 1 al 100."
tags: "documentado,pendiente,sistema"
image: ""
status: "PENDIENTE"
sources: [["docs/wiki_lore/PENDIENTES_CANON.md"]]
internal_id: ""
review_note: "Sin fuente detectable en el contenido; revisar procedencia. Procedencia pendiente de confirmación; no se afirma canon."
infobox: {"title": "Progresión y niveles", "subtitle": "Curvas de experiencia adaptadas de Final Fantasy IV", "color": "#b45309", "attributes": [{"label": "Perfiles", "value": "7"}, {"label": "Rango", "value": "1–100"}, {"label": "Adaptación", "value": "Interpolación de puntos de referencia; nivel inicial remapeado a 1; HP/PM reescalados; atributos propios; después de 70 extensión determinista, sin pérdidas aleatorias de stats."}]}
---
Progresión y niveles es un sistema de juego de Braviestale: Curvas de HP, MP y atributos de los siete perfiles jugables, del nivel 1 al 100.

## Cómo se construyó

- `referencia`: «FFIV juego principal 2D/PSP; puntos publicados como datos extraídos de PSP. No es un volcado completo del juego.»
- `adaptacion`: «Interpolación de puntos de referencia; nivel inicial remapeado a 1; HP/PM reescalados; atributos propios; después de 70 extensión determinista, sin pérdidas aleatorias de stats.»
- `columnas_referencia`: `nivel`, `hp`, `mp`, `fue`, `agi`, `vit`, `int`, `sab`.
- Las curvas propias añaden `def`, `per`, `vol`, `sue` y `car` a esas columnas.

## Perfiles adaptados

| Perfil | Rol | Referencia | HP inicial | MP inicial |
|---|---|---|---:|---:|
| Kael (`prota`) | Portador equilibrado | cecil ×1 | 80 | 18 |
| Dorian | Guerrero resistente | kain ×1 | 90 | 12 |
| Mira | Maga equilibrada | rosa ×0.5, palom ×0.5 | 65 | 28 |
| Wren | Sanadora | rosa ×1 | 70 | 32 |
| Theron | Mago ofensivo | palom ×1 | 60 | 30 |
| Sable | Combatiente veloz | edge ×1 | 75 | 12 |
| Elyra | Exploradora | edge ×0.6, rosa ×0.4 | 75 | 20 |

## Curvas por nivel (muestra)

Se muestran los niveles 1, 10, 20, 30, 40, 50, 60, 70 y 100. La tabla completa, nivel por nivel hasta el 100, está en el JSON citado.

### Kael (`prota`)

| nivel | hp | mp | fue | agi | vit | int | sab | def | per | vol | sue | car |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 80 | 18 | 7 | 6 | 6 | 5 | 6 | 3 | 5 | 5 | 4 | 5 |
| 10 | 186 | 41 | 10 | 8 | 9 | 9 | 10 | 5 | 6 | 8 | 6 | 6 |
| 20 | 354 | 67 | 16 | 9 | 15 | 11 | 14 | 9 | 7 | 11 | 8 | 8 |
| 30 | 575 | 93 | 27 | 13 | 24 | 16 | 18 | 16 | 9 | 14 | 11 | 10 |
| 40 | 1045 | 119 | 38 | 18 | 32 | 20 | 22 | 21 | 12 | 17 | 13 | 12 |
| 50 | 1738 | 145 | 52 | 22 | 41 | 25 | 27 | 28 | 15 | 21 | 16 | 14 |
| 60 | 2460 | 171 | 66 | 27 | 51 | 29 | 31 | 34 | 18 | 24 | 18 | 16 |
| 70 | 3249 | 200 | 74 | 31 | 60 | 33 | 36 | 41 | 20 | 28 | 21 | 18 |
| 100 | 4904 | 260 | 93 | 41 | 79 | 40 | 45 | 54 | 26 | 34 | 28 | 24 |

### Dorian

| nivel | hp | mp | fue | agi | vit | int | sab | def | per | vol | sue | car |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 90 | 12 | 8 | 6 | 8 | 3 | 4 | 5 | 5 | 7 | 4 | 5 |
| 10 | 295 | 28 | 14 | 10 | 14 | 4 | 7 | 9 | 7 | 9 | 6 | 6 |
| 20 | 616 | 46 | 23 | 15 | 21 | 4 | 10 | 14 | 10 | 12 | 8 | 8 |
| 30 | 1029 | 64 | 32 | 20 | 28 | 5 | 13 | 19 | 13 | 14 | 11 | 10 |
| 40 | 1564 | 82 | 42 | 25 | 35 | 6 | 17 | 24 | 16 | 17 | 13 | 12 |
| 50 | 2214 | 100 | 52 | 30 | 43 | 7 | 22 | 30 | 19 | 20 | 16 | 14 |
| 60 | 2896 | 118 | 59 | 35 | 50 | 8 | 25 | 34 | 22 | 23 | 18 | 16 |
| 70 | 3582 | 138 | 66 | 39 | 57 | 8 | 28 | 39 | 25 | 25 | 21 | 18 |
| 100 | 5022 | 180 | 80 | 49 | 71 | 10 | 35 | 49 | 31 | 30 | 28 | 24 |

### Mira

| nivel | hp | mp | fue | agi | vit | int | sab | def | per | vol | sue | car |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 65 | 28 | 4 | 7 | 5 | 8 | 8 | 3 | 5 | 5 | 4 | 5 |
| 10 | 223 | 79 | 10 | 10 | 9 | 12 | 12 | 6 | 7 | 8 | 6 | 6 |
| 20 | 457 | 134 | 15 | 13 | 14 | 17 | 16 | 9 | 9 | 11 | 8 | 8 |
| 30 | 761 | 188 | 19 | 15 | 19 | 22 | 21 | 13 | 10 | 15 | 11 | 10 |
| 40 | 1137 | 243 | 23 | 18 | 23 | 26 | 27 | 16 | 12 | 19 | 13 | 12 |
| 50 | 1570 | 298 | 27 | 21 | 28 | 31 | 32 | 19 | 13 | 23 | 16 | 14 |
| 60 | 2031 | 352 | 30 | 25 | 33 | 36 | 35 | 23 | 16 | 25 | 18 | 16 |
| 70 | 2529 | 408 | 34 | 28 | 37 | 40 | 38 | 25 | 18 | 28 | 21 | 18 |
| 100 | 3577 | 524 | 41 | 34 | 45 | 50 | 43 | 31 | 21 | 31 | 28 | 24 |

### Wren

| nivel | hp | mp | fue | agi | vit | int | sab | def | per | vol | sue | car |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 70 | 32 | 3 | 6 | 5 | 6 | 9 | 3 | 5 | 7 | 4 | 5 |
| 10 | 233 | 90 | 9 | 10 | 9 | 7 | 15 | 6 | 7 | 12 | 6 | 6 |
| 20 | 480 | 149 | 15 | 13 | 14 | 9 | 23 | 9 | 9 | 18 | 8 | 8 |
| 30 | 803 | 212 | 21 | 16 | 19 | 11 | 31 | 13 | 11 | 24 | 11 | 10 |
| 40 | 1205 | 276 | 27 | 18 | 23 | 12 | 40 | 16 | 12 | 30 | 13 | 12 |
| 50 | 1671 | 339 | 33 | 21 | 28 | 14 | 48 | 19 | 14 | 36 | 16 | 14 |
| 60 | 2166 | 400 | 36 | 24 | 34 | 15 | 53 | 23 | 16 | 40 | 18 | 16 |
| 70 | 2699 | 462 | 39 | 28 | 37 | 17 | 57 | 25 | 18 | 43 | 21 | 18 |
| 100 | 3819 | 592 | 46 | 34 | 44 | 20 | 65 | 30 | 22 | 49 | 28 | 24 |

### Theron

| nivel | hp | mp | fue | agi | vit | int | sab | def | per | vol | sue | car |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 60 | 30 | 3 | 6 | 4 | 9 | 6 | 3 | 5 | 5 | 4 | 5 |
| 10 | 201 | 89 | 9 | 8 | 8 | 16 | 7 | 6 | 6 | 6 | 6 | 6 |
| 20 | 403 | 152 | 13 | 10 | 13 | 24 | 9 | 9 | 7 | 7 | 8 | 8 |
| 30 | 663 | 213 | 16 | 13 | 18 | 32 | 11 | 13 | 9 | 9 | 11 | 10 |
| 40 | 982 | 274 | 17 | 16 | 22 | 40 | 12 | 16 | 11 | 10 | 13 | 12 |
| 50 | 1345 | 335 | 19 | 19 | 27 | 47 | 14 | 19 | 13 | 11 | 16 | 14 |
| 60 | 1734 | 397 | 22 | 23 | 31 | 55 | 16 | 22 | 15 | 12 | 18 | 16 |
| 70 | 2157 | 461 | 26 | 26 | 36 | 63 | 18 | 25 | 17 | 14 | 21 | 18 |
| 100 | 3047 | 594 | 35 | 32 | 45 | 79 | 21 | 32 | 21 | 16 | 28 | 24 |

### Sable

| nivel | hp | mp | fue | agi | vit | int | sab | def | per | vol | sue | car |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 75 | 12 | 7 | 9 | 6 | 3 | 3 | 3 | 6 | 5 | 4 | 5 |
| 10 | 332 | 27 | 12 | 13 | 10 | 5 | 5 | 6 | 8 | 6 | 6 | 6 |
| 20 | 643 | 44 | 18 | 17 | 14 | 8 | 7 | 9 | 11 | 8 | 8 | 8 |
| 30 | 981 | 61 | 24 | 21 | 17 | 11 | 9 | 11 | 13 | 10 | 11 | 10 |
| 40 | 1341 | 78 | 30 | 25 | 22 | 14 | 10 | 14 | 16 | 10 | 13 | 12 |
| 50 | 1754 | 95 | 34 | 29 | 26 | 17 | 11 | 17 | 18 | 11 | 16 | 14 |
| 60 | 2204 | 112 | 38 | 33 | 29 | 20 | 13 | 19 | 20 | 12 | 18 | 16 |
| 70 | 2685 | 129 | 42 | 37 | 33 | 23 | 15 | 22 | 23 | 14 | 21 | 18 |
| 100 | 3696 | 165 | 51 | 46 | 40 | 29 | 18 | 27 | 28 | 16 | 28 | 24 |

### Elyra

| nivel | hp | mp | fue | agi | vit | int | sab | def | per | vol | sue | car |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 75 | 20 | 6 | 8 | 6 | 6 | 6 | 3 | 8 | 5 | 4 | 5 |
| 10 | 289 | 47 | 11 | 12 | 10 | 8 | 10 | 6 | 10 | 8 | 6 | 6 |
| 20 | 570 | 75 | 17 | 16 | 14 | 10 | 14 | 9 | 13 | 11 | 8 | 8 |
| 30 | 898 | 104 | 23 | 19 | 18 | 13 | 18 | 11 | 15 | 14 | 11 | 10 |
| 40 | 1273 | 134 | 29 | 23 | 23 | 15 | 23 | 15 | 17 | 18 | 13 | 12 |
| 50 | 1705 | 164 | 34 | 26 | 27 | 17 | 27 | 18 | 19 | 21 | 16 | 14 |
| 60 | 2170 | 193 | 38 | 30 | 32 | 20 | 29 | 21 | 21 | 22 | 18 | 16 |
| 70 | 2669 | 222 | 41 | 33 | 35 | 22 | 32 | 23 | 23 | 24 | 21 | 18 |
| 100 | 3717 | 283 | 49 | 41 | 42 | 27 | 38 | 28 | 28 | 29 | 28 | 24 |

## Puntos de referencia originales

Fuente externa usada por el adaptador (no canon de Braviestale):

- cecil: https://finalfantasy.fandom.com/wiki/Cecil_(Final_Fantasy_IV_party_member)
- kain: https://finalfantasy.fandom.com/wiki/Kain_(Final_Fantasy_IV_party_member)
- rosa: https://finalfantasy.fandom.com/wiki/Rosa_(Final_Fantasy_IV_party_member)
- edge: https://finalfantasy.fandom.com/wiki/Edge_(Final_Fantasy_IV_party_member)
- palom: https://finalfantasy.fandom.com/wiki/Palom_(Final_Fantasy_IV_party_member)

## Ver también

- [[Los Dones y Afinidades Elementales]]
- [[Magias por personaje]]
- [[Objetos y materiales]]
