---
slug: estados-de-combate
title: "Combat Statuses"
summary: "Catalog of statuses with their official descriptions and the affinity probability scale."
translation_status: reviewed
---

Combat Statuses is a game system in Braviestale: Catalog of statuses with their official descriptions and the affinity probability scale.

| Status | Description |
|---|---|
| **Aturdido** | Prevents acting while the status remains active. |
| **Bendicion** | Boosts compatible magic and healing. |
| **Calor** | Reduces magical defense. |
| **Ceguera** | Increases the chance of missing physical attacks. |
| **Claridad** | Prevents receiving Confusion. |
| **Condena** | When it expires, deals damage based on the health the affected character has left. |
| **Confusion** | May spend the action attacking another combatant by mistake. |
| **Congelado** | Prevents acting while the status remains active. |
| **Contragolpe** | Status defined, but with no active effect connected in the current engine. |
| **Coraza** | Strengthens physical and magical defenses. |
| **Cubrir** | Intercepts part of the direct damage aimed at an ally. Doesn't redirect periodic damage. |
| **Debilidad** | Reduces physical attack. |
| **Desorientado** | Delays the next turn. Doesn't stack with Frío or Pesado. |
| **Eclipse** | Deals periodic damage and may persist after combat. |
| **Escudo** | Halves the damage received. |
| **Fangoso** | Delays the next turn because of the mud. |
| **Foco** | Strengthens the next compatible offensive spell. |
| **Frio** | Delays the next turn. Doesn't stack with Pesado or Desorientado. |
| **Fuerza** | Increases physical attack. |
| **Incendio** | Deals periodic fire damage greater than Quemadura. |
| **Inmunidad** | Blocks the application of new negative statuses. |
| **Invisible** | Increases evasion against physical attacks. |
| **Maldicion** | Reduces magical power and may persist after combat. |
| **Mareo** | May cause physical attacks to miss. |
| **Mojado** | Reduces the affected character's evasion against physical attacks. |
| **Paralisis** | May prevent the affected character from acting. |
| **Pesado** | Delays the next turn. Doesn't stack with Frío or Desorientado. |
| **Precision** | May turn physical attacks into critical hits. |
| **Prisa** | Reduces the wait until the next turn. |
| **Provocar** | Draws attacks from enemies that respond to taunts. |
| **Quemadura** | Deals periodic burn damage. |
| **Regeneracion** | Restores health at the start of the turn. Doesn't revive a fallen character. |
| **Runa_ataque_doble** | Doubles physical and magical offensive power while the rune lasts. |
| **Runa_defensa_doble** | Doubles physical and magical defenses while the rune lasts. |
| **Runa_velocidad_doble** | Reduces the wait between actions while the rune lasts. |
| **Sangrado** | Deals periodic bleeding damage. |
| **Santuario** | Reduces magical damage received. |
| **Silencio** | Blocks spells incompatible with Silencio; not all physical attacks. |
| **Sueno** | Prevents acting while the status remains active. |
| **Veneno** | Deals periodic poison damage. |
| **Vuelo** | Increases evasion against physical attacks. |
| **Vulnerable** | Reduces physical defense. |

The affinity scale that triggers these statuses is: `normal` (20% status chance),
`resiste` (10%), `debil` (60%), `nulo` (0%) and `absorbe` (0% + absorption)
(`13_bestiario.rpy`, `AFIN_BESTIARIO`).

> Source: `game/data/estados_tooltips.json`, `game/13_bestiario.rpy`.
