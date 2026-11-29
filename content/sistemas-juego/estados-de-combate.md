---
title: "Estados de combate"
subtitle: "Afinidades, runas y estados: descripciones oficiales"
category: "sistemas-juego"
summary: "Catálogo de estados con su descripción oficial y la escala de probabilidades de afinidad."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/data/estados_tooltips.json", "game/13_bestiario.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "Estados de combate", "subtitle": "Afinidades, runas y estados: descripciones oficiales", "color": "#d97706", "attributes": [{"label": "Tipo", "value": "Sistema de combate"}, {"label": "Estados documentados", "value": "42"}]}
---
Estados de combate es un sistema de juego de Braviestale: Catálogo de estados con su descripción oficial y la escala de probabilidades de afinidad.

| Estado | Descripción |
|---|---|
| **Aturdido** | Impide actuar mientras el estado siga activo. |
| **Bendicion** | Potencia la magia y las curaciones compatibles. |
| **Calor** | Reduce la defensa mágica. |
| **Ceguera** | Aumenta la probabilidad de fallar ataques físicos. |
| **Claridad** | Impide recibir Confusión. |
| **Condena** | Al agotarse, causa daño basado en la vida que conserve el afectado. |
| **Confusion** | Puede gastar la acción atacando por error a otro combatiente. |
| **Congelado** | Impide actuar mientras el estado siga activo. |
| **Contragolpe** | Estado definido, pero sin efecto activo conectado en el motor actual. |
| **Coraza** | Refuerza las defensas física y mágica. |
| **Cubrir** | Intercepta parte del daño directo dirigido a un aliado. No redirige el daño periódico. |
| **Debilidad** | Reduce el ataque físico. |
| **Desorientado** | Retrasa el siguiente turno. No se suma con Frío o Pesado. |
| **Eclipse** | Causa daño periódico y puede persistir tras el combate. |
| **Escudo** | Reduce a la mitad el daño recibido. |
| **Fangoso** | Retrasa el siguiente turno por el barro. |
| **Foco** | Refuerza la siguiente magia ofensiva compatible. |
| **Frio** | Retrasa el siguiente turno. No se suma con Pesado o Desorientado. |
| **Fuerza** | Aumenta el ataque físico. |
| **Incendio** | Causa daño periódico de fuego mayor que Quemadura. |
| **Inmunidad** | Bloquea la aplicación de nuevos estados negativos. |
| **Invisible** | Aumenta la evasión frente a ataques físicos. |
| **Maldicion** | Reduce la potencia mágica y puede persistir tras el combate. |
| **Mareo** | Puede hacer fallar los ataques físicos. |
| **Mojado** | Reduce la evasión del afectado frente a ataques físicos. |
| **Paralisis** | Puede impedir la acción del afectado. |
| **Pesado** | Retrasa el siguiente turno. No se suma con Frío o Desorientado. |
| **Precision** | Puede convertir ataques físicos en golpes críticos. |
| **Prisa** | Reduce la espera hasta el próximo turno. |
| **Provocar** | Atrae ataques de los enemigos que responden a provocaciones. |
| **Quemadura** | Causa daño periódico por quemadura. |
| **Regeneracion** | Recupera salud al comenzar el turno. No reanima a un caído. |
| **Runa_ataque_doble** | Duplica la capacidad ofensiva física y mágica mientras dure la runa. |
| **Runa_defensa_doble** | Duplica las defensas física y mágica mientras dure la runa. |
| **Runa_velocidad_doble** | Reduce la espera entre acciones mientras dure la runa. |
| **Sangrado** | Causa daño periódico por sangrado. |
| **Santuario** | Reduce el daño mágico recibido. |
| **Silencio** | Impide las magias incompatibles con Silencio; no todos los ataques físicos. |
| **Sueno** | Impide actuar mientras el estado siga activo. |
| **Veneno** | Causa daño periódico por veneno. |
| **Vuelo** | Aumenta la evasión frente a ataques físicos. |
| **Vulnerable** | Reduce la defensa física. |

La escala de afinidad que dispara estos estados es: `normal` (20% de probabilidad de estado), `resiste` (10%), `debil` (60%), `nulo` (0%) y `absorbe` (0% + absorción) (`13_bestiario.rpy`, `AFIN_BESTIARIO`).

> Fuente: `game/data/estados_tooltips.json`, `game/13_bestiario.rpy`.
