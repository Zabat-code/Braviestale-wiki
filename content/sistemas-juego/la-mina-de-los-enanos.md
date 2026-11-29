---
title: "La mina de los enanos"
subtitle: "Arco de Grogf: San Jorsten, el dragón de la falla y la roca viva"
category: "sistemas-juego"
summary: "La mina se reabre tras la caída del dragón de la falla; los enanos la trabajan y la defienden de las bestias de la roca viva."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/84_encargos_enanos_cueva.rpy", "game/32_irene_gremio.rpy", "game/36_ciudadela_vidas_y_misiones.rpy", "game/31_ciudadela_dialogos.rpy"]]
internal_id: ""
review_note: "### DOCUMENTADO EN JH / SIN RATIFICACIÓN EXPRESA  ### CONFIRMADO  - [CONFIRMADO POR GERARDO] Los dos habitantes restantes de la mina son una mujer que presta curación por parte de la iglesia y un refugiado contratado sin oficio definido. El veterano es distinto de Borin. (Fuente: `Canon confirmado`)  ### PROPUESTA  - [PROPUESTA NO RATIFICADA] Autorización temporal, recibo, nombres de mineros y misiones posteriores son desarrollos propuestos para hacer viable la secuencia. (Fuente: `Canon confirmado`)  ### HISTÓRICO  - [HISTÓRICO SUPERADO] La versión anterior describía seis habitantes: veterano, aprendiz, esposa anciana del veterano y un orco; los otros dos papeles no se habían elegido. (Fuente: `Canon confirmado`)  ### NO CANON  - [NO CANON / PENDIENTE] No se fija nombre propio para la curandera ni oficio para el refugiado; no se elevan a canon por aparecer en la implementación. (Fuente: `Canon confirmado`)"
infobox: {"title": "La mina de los enanos", "subtitle": "Arco de Grogf: San Jorsten, el dragón de la falla y la roca viva", "color": "#d97706", "attributes": [{"label": "Tipo", "value": "Región / arco de misiones"}, {"label": "Capataz", "value": "Grogf"}, {"label": "Amenaza", "value": "Fauna de la roca viva y el Dragón de la Falla"}, {"label": "Encargos", "value": "4 (cadena de la mina)"}]}
---
La mina de los enanos es un sistema de juego de Braviestale: La mina se reabre tras la caída del dragón de la falla; los enanos la trabajan y la defienden de las bestias de la roca viva.

## Personajes

| Personaje | Notas |
|---|---|
| Grogf | Capataz; habla de «trabajo honesto: pesado, sucio y sin canciones épicas». |
| Maura, Brummel, Torkeyn | Cuadrilla minera con arte propio (Brummel es el joven de la bufanda; Torkeyn, el de la barba trenzada y el farol). |
| Borin | Artesano enano de Ciudadela: «Reparo cerraduras. Thrain hace hojas que cortan; yo consigo que las puertas vuelvan a abrir.» |

## La cadena de encargos

`mina_herramientas` (Thrain entrega picos y herramientas) → `mina_caceria` (bestias de la roca viva frenan el trabajo) → `mina_san_jorsten` (los mineros descansan por tradición) → `mina_regreso_dragon` (el **Dragón de la Falla** vuelve a la mina).

## La roca viva

La galería infestada aloja fauna cavernaria específica del arco: **armadillo ocre**, **murciélago eco**, **araña pedernal** y **escarabajo cuarzo** (objetivo de caza: 5 de cada uno). Dos guardias fijos —**Guardia de la entrada** y **Guardia de la galería**— resguardan el corredor.

## Reapertura

La mina se considera rehabitada cuando el dragón de la falla ha sido vencido (`mina_rehabitada()`), lo cual desbloquea los encargos de herramientas y los posteriores.

> Fuentes: `game/84_encargos_enanos_cueva.rpy`, `game/32_irene_gremio.rpy`,
> `game/36_ciudadela_vidas_y_misiones.rpy`, `game/31_ciudadela_dialogos.rpy`.

<!-- CANON-CONFIRMADO-20261127 -->

## Canon confirmado y detalles autorales (2026-11-27)

Fuente: `Festividad Enana Portador Tierra`

- Orden previsto del arco: entrega de herramientas, cacería en la cueva, Día de San Jorsten en la ciudad con Grogf, Maura, Brummel y Torkeyn, y regreso del dragón de la falla.
- Jorsten Vardjord es el portador original del don de Tierra recordado por los enanos.

<!-- VECINOS-AUTORIDAD-20261127 -->
