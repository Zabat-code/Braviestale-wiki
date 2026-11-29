---
title: "Los Dones y Afinidades Elementales"
subtitle: "Los seis principios mágicos que rigen la cosmovisión de Braviestale"
category: "sistemas-juego"
summary: "Los seis principios mágicos y espirituales que rigen la magia y cosmovisión."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/59_sable_coliseo.rpy", "game/13_bestiario.rpy", "docs/ajustes_objetos_dones_20261013/CAMBIOS.md", "game/73_rituales_elementales.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "Los Dones y Afinidades Elementales", "subtitle": "Los seis principios mágicos que rigen la cosmovisión de Braviestale", "color": "#f59e0b", "attributes": [{"label": "Cantidad", "value": "Seis Dones elementales"}, {"label": "Tipo", "value": "Principios mágicos / Espirituales"}, {"label": "Función", "value": "Rigen la magia, la naturaleza y la mente"}, {"label": "Afinidades", "value": "Asociaciones entre dones y criaturas"}, {"label": "Importancia", "value": "Base de la magia y la espiritualidad"}]}
---
Los Dones y Afinidades Elementales es un sistema de juego de Braviestale: Los seis principios mágicos y espirituales que rigen la magia y cosmovisión.

## Los Dones

Cada Don representa un aspecto fundamental del universo:

- **Luz** — La verdad, la claridad, la vida pura.
- **Fuego** — El calor, la creación, la transformación.
- **Agua** — La vida, la purificación, la fluidez.
- **Viento** — El movimiento, la libertad, el conocimiento.
- **Tierra** — La estabilidad, la memoria, la base.
- **Miasma** — La corrupción, el fin, la transformación oscura.

## Afinidades elementales

Cada Don tiene afinidades con otras esferas. Por ejemplo, la Luz se afina con el Agua, y el Fuego se afina con el Viento. Estas afinidades permiten canalizar varias fuerzas a la vez.

## Relación con el Miasma

El Miasma es el Don contrario a todo lo demás. Si el Fuego encenderá, el Miasma lo consumirá. Si la Tierra sostiene, el Miasma lo corromperá.

## Legado

Los Dones son una fuente de identidad cultural. Las tradiciones, las artes y la filosofía de Braviestale están ligadas a los Dones. Los templos y los rituales de los Antiguos mantienen en la sociedad la conexión con los Dones.

## Estados elementales en combate

Las afinidades elementales aplican estados concretos al combatir. El duelo de Sable usa esta tabla de runas (`59_sable_coliseo.rpy`):

| Elemento | Estado |
|---|---|
| Fuego | Quemadura |
| Agua | Mojado |
| Tierra | Pesado |
| Aire | Desorientado |
| Luz | Ceguera |
| Sombra | Maldición |

En el bestiario, la relación elemental sigue la escala: `normal` (20% de probabilidad de estado), `resiste` (10%), `debil` (60%), `nulo` (0%) y `absorbe` (0% + absorción) (`13_bestiario.rpy`, `AFIN_BESTIARIO`).

> Fuente: `game/59_sable_coliseo.rpy`, `game/13_bestiario.rpy`.

## Bonos de Don del protagonista

Los seis Dones otorgan un bono concreto al recibirlos (`docs/ajustes_objetos_dones_20261013/CAMBIOS.md`):

| Don | Bono |
|---|---|
| Fuego | +5 puntos porcentuales de probabilidad de crítico |
| Luz | +5% ataque mágico |
| Sombra | +5% ataque físico |
| Agua | +5% defensa mágica |
| Tierra | +5% defensa física |
| Aire | +5% suerte, carisma y percepción |

El diario anota el bono al recibir el Don y los porcentajes se redondean al entero más
cercano en estadísticas de combate.

> Fuente: `docs/ajustes_objetos_dones_20261013/CAMBIOS.md`.

## Los seis Dones jugables

En el juego los Dones seleccionables son **Fuego, Agua, Tierra, Aire, Luz y Sombra** (`game/73_rituales_elementales.rpy`, `docs/ajustes_objetos_dones_20261013/CAMBIOS.md`). Las denominaciones mitológicas «Viento» y «Miasma» de las secciones anteriores pertenecen al mundo narrativo: el Miasma es la fuerza opuesta a los Dones, no un Don que el protagonista pueda recibir.
