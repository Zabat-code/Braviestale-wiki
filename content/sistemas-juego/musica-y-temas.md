---
title: "Música y temas"
subtitle: "Inventario de pistas del juego"
category: "sistemas-juego"
summary: "Catálogo de la música, ambientes y efectos declarados en el código del juego."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/76_audio_regiones_v3.rpy", "game/59_audio_puente_emocional.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "Música y temas", "subtitle": "Inventario de pistas del juego", "color": "#b45309", "attributes": [{"label": "Pistas base", "value": "32"}, {"label": "Temas V3", "value": "14"}, {"label": "Ambientes", "value": "7"}, {"label": "Efectos", "value": "38"}]}
---
Música y temas es un sistema de juego de Braviestale: Catálogo de la música, ambientes y efectos declarados en el código del juego.

## Tema principal y escenas (`AUDIO_MUSIC` base)

| Clave | Archivo |
|---|---|
| `aldenbrock_day` | `audio/music/aldenbrock_day.ogg` |
| `aldenbrock_night` | `audio/music/aldenbrock_night.ogg` |
| `battle_boss` | `audio/music/battle_boss.ogg` |
| `battle_folk` | `audio/music/battle_folk.ogg` |
| `battle_unknown` | `audio/music/battle_unknown.ogg` |
| `bram_memory` | `audio/music/bram_memory.ogg` |
| `bridge_boundary` | `audio/music/bridge_boundary.ogg` |
| `citadel_day` | `audio/music/citadel_day.ogg` |
| `coliseum_duel` | `audio/music/coliseum_duel.ogg` |
| `defeat_sting` | `audio/music/defeat_sting.ogg` |
| `dorian_learning` | `audio/music/dorian_learning.ogg` |
| `elyra_old_home` | `audio/music/elyra_old_home.ogg` |
| `gift_air` | `audio/music/gift_air.ogg` |
| `gift_earth` | `audio/music/gift_earth.ogg` |
| `gift_fire` | `audio/music/gift_fire.ogg` |
| `gift_light` | `audio/music/gift_light.ogg` |
| `gift_shadow` | `audio/music/gift_shadow.ogg` |
| `gift_water` | `audio/music/gift_water.ogg` |
| `gray_forest` | `audio/music/gray_forest.ogg` |
| `guild_irene` | `audio/music/guild_irene.ogg` |
| `inn_home` | `audio/music/inn_home.ogg` |
| `library_theron` | `audio/music/library_theron.ogg` |
| `loss_farewell` | `audio/music/loss_farewell.ogg` |
| `main_theme` | `audio/music/main_theme.ogg` |
| `mira_water` | `audio/music/mira_water.ogg` |
| `monastery_records` | `audio/music/monastery_records.ogg` |
| `rest_sting` | `audio/music/rest_sting.ogg` |
| `romance_quiet` | `audio/music/romance_quiet.ogg` |
| `sable_stillness` | `audio/music/sable_stillness.ogg` |
| `temple_shelter` | `audio/music/temple_shelter.ogg` |
| `victory_sting` | `audio/music/victory_sting.ogg` |
| `wren_treatment` | `audio/music/wren_treatment.ogg` |

## Temas V3 por región, cueva y combate

Asignados en `game/76_audio_regiones_v3.rpy` (`AUDIO_V3_TEMAS`, `AUDIO_V3_REGIONES`).

| Clave | Archivo | Región que lo activa |
|---|---|---|
| `ballenar_port` | `audio/ampliacion_20261011/music/v3/ballenar_port-v3.ogg` | BAL |
| `rovena_tide` | `audio/ampliacion_20261011/music/v3/rovena_tide-v3.ogg` | ROV |
| `wyndmere_bay` | `audio/ampliacion_20261011/music/v3/wyndmere_bay-v3.ogg` | WYN |
| `lumensia_wind` | `audio/ampliacion_20261011/music/v3/lumensia_wind-v3.ogg` | LUM |
| `slevferia_veil` | `audio/ampliacion_20261011/music/v3/slevferia_veil-v3.ogg` | SLV |
| `extenia_frontier` | `audio/ampliacion_20261011/music/v3/extenia_frontier-v3.ogg` | EXT, PALACIO |
| `quazelia_circuits` | `audio/ampliacion_20261011/music/v3/quazelia_circuits-v3.ogg` | QAZ |
| `sea_voyage` | `audio/ampliacion_20261011/music/v3/sea_voyage-v3.ogg` | BARCO |
| `flight_horizon` | `audio/ampliacion_20261011/music/v3/flight_horizon-v3.ogg` | — |
| `cavern_depths` | `audio/ampliacion_20261011/music/v3/cavern_depths-v3.ogg` | — |
| `secta_whispers` | `audio/ampliacion_20261011/music/v3/secta_whispers-v3.ogg` | BASE |
| `forgotten_city` | `audio/ampliacion_20261011/music/v3/forgotten_city-v3.ogg` | FINAL |
| `battle_dragon` | `audio/ampliacion_20261011/music/v3/battle_dragon-v3.ogg` | — |
| `battle_miasma` | `audio/ampliacion_20261011/music/v3/battle_miasma-v3.ogg` | — |

## Ambientes

| Clave | Archivo |
|---|---|
| `aldenbrock_day` | `audio/ambience/amb_aldenbrock_day.ogg` |
| `aldenbrock_night` | `audio/ambience/amb_aldenbrock_night.ogg` |
| `apothecary` | `audio/ambience/amb_apothecary.ogg` |
| `forest` | `audio/ambience/amb_gray_forest.ogg` |
| `forge` | `audio/ambience/amb_forge.ogg` |
| `rain_soft` | `audio/ambience/amb_lluvia_suave-v1.ogg` |
| `temple` | `audio/ambience/amb_temple.ogg` |
| `gotera_karmilla` | `audio/ambience/gotera_karmilla-v1.ogg` |

## Efectos

El catálogo `AUDIO_SFX` declara **38** efectos (interfaz, mundo, combate, magia y sistema), bajo `audio/sfx/`.

## Prioridades narrativas

El puente emocional y la estancia con Karmilla conservan prioridad sobre la música de región; la lluvia tenue y la gotera de 90 segundos se mantienen según `game/59_audio_puente_emocional.rpy` y sus ajustes posteriores.

## Ver también

- [[La campaña]]
- [[Los Dones y Afinidades Elementales]]
