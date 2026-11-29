---
title: "El Gremio de Encargos"
subtitle: "Centro de contratos de Ciudadela: Irene registra, Greg aconseja"
category: "sistemas-juego"
summary: "Irene centraliza la aceptación, seguimiento y pago de los contratos; Greg ofrece consejo según el encargo activo. Los avisoscombinan caza, escolta, recuperación e investigación."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/32_irene_gremio.rpy", "game/33_gremio_minijefes.rpy", "game/31_ciudadela_dialogos.rpy", "game/77_gremio_ladrones.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "El Gremio de Encargos", "subtitle": "Centro de contratos de Ciudadela: Irene registra, Greg aconseja", "color": "#d97706", "attributes": [{"label": "Tipo", "value": "Organización / sistema de misiones"}, {"label": "Sede", "value": "Ciudadela"}, {"label": "Encargada", "value": "Irene"}, {"label": "Consejero", "value": "Greg"}, {"label": "Contratos base", "value": "10 (ver Encargos del gremio)"}]}
---
El Gremio de Encargos es un sistema de juego de Braviestale: Irene centraliza la aceptación, seguimiento y pago de los contratos; Greg ofrece consejo según el encargo activo. Los avisoscombinan caza, escolta, recuperación e investigación.

## Función en el mundo

El gremio opera como vehículo de lore: cada contrato trae contexto local (quién pidió ayuda, por qué apareció la amenaza, qué se cree). No es solo una lista de misiones: los encargos encadenan entre sí y cambian el estado del mundo (por ejemplo, la mina solo se reabre después de la caída del dragón).

## Cómo funciona

- **Aceptación y pago:** centralizados en Irene.
- **Encadenado:** varios encargos tienen requisito previo (`previo`); los de la mina forman una cadena lineal.
- **Recompensas:** oro y objetos (poción, éter, componentes especiales).
- **Minijefes:** los encargos especiales (mantícora, cíclope, sirena) derivan a peleas con reglas propias en `33_gremio_minijefes.rpy`.
- **Relatos:** cada encargo define contexto, condiciones, objetivo, cierre e respuesta de Irene.

## Personajes del gremio

| Personaje | Papel |
|---|---|
| Irene | Registra, acepta, paga y hace follow-up de los contratos. |
| Greg | Aventurero veterano que da consejo táctico por encargo activo. |
| Silvan | Comerciante que solicita escolta (no es del gremio). |

> Fuentes: `game/32_irene_gremio.rpy`, `game/33_gremio_minijefes.rpy`,
> `game/31_ciudadela_dialogos.rpy`, `game/77_gremio_ladrones.rpy`.
