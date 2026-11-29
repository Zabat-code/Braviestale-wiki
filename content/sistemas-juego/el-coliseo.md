---
title: "El Coliseo"
subtitle: "Arena de Ciudadela: duelos, runas elementales y apuestas"
category: "sistemas-juego"
summary: "Espacio de combate de Ciudadela donde Sable y Greg tienen duelos con reglas propias; los combates de arena usan enemigos específicos y las runas elementales aplican estados."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/59_sable_coliseo.rpy", "game/83_greg_coliseo.rpy", "game/34_misiones_arcos_ciudadela.rpy", "game/data/enemigos.json"]]
internal_id: ""
review_note: ""
infobox: {"title": "El Coliseo", "subtitle": "Arena de Ciudadela: duelos, runas elementales y apuestas", "color": "#d97706", "attributes": [{"label": "Tipo", "value": "Ubicación / sistema de combate"}, {"label": "Ciudad", "value": "Ciudadela"}, {"label": "Duelos propios", "value": "Sable, Greg"}, {"label": "Mecánica", "value": "Runas elementales y estados"}]}
---
El Coliseo es un sistema de juego de Braviestale: Espacio de combate de Ciudadela donde Sable y Greg tienen duelos con reglas propias; los combates de arena usan enemigos específicos y las runas elementales aplican estados.

## Duelos destacados

- **Sable:** duelo fijo equivalente a nivel 8, con perfil de IA `sable_coliseo`, evasión alta (base del duelo duplicada con poción) y selección rotativa de **runas elementales**. (`59_sable_coliseo.rpy`)
- **Greg:** duelo opcional tras reclutar a Sable; nivel 12, afinidad **Sombra**, ataque de **Impacto**, con **drenaje de MP** al golpear. (`83_greg_coliseo.rpy`)

## Runas elementales

En el duelo de Sable, cada runa aplica un estado distinto (`RUNAS_SABLE`):

| Elemento | Estado |
|---|---|
| Fuego | Quemadura |
| Agua | Mojado |
| Tierra | Pesado |
| Aire | Desorientado |
| Luz | Ceguera |
| Sombra | Maldición |

## Enemigos de arena

El catálogo de enemigos incluye variantes específicas del Coliseo: **Aspirante del Coliseo**, **Guardián de Arena**, **Veterano del Coliseo** y **Guerrero del Coliseo**, además de **Guardia del Coliseo**, **Viajera** y **Showman**.

> Fuentes: `game/59_sable_coliseo.rpy`, `game/83_greg_coliseo.rpy`,
> `game/34_misiones_arcos_ciudadela.rpy`, `game/data/enemigos.json`.
