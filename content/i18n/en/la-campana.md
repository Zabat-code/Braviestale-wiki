---
slug: la-campana
title: "The Campaign"
summary: "Complete campaign walkthrough: 18 ordered stages that mark arcs, locations, and story conditions."
translation_status: reviewed
---

The campaign is a game system in Braviestale: Complete campaign walkthrough: 18 ordered stages that mark arcs, locations, and story conditions.

| # | Stage | Name | Related article |
|---|---|---|---|
| 1 | `previa` | Prelude | — |
| 2 | `recuperacion` | Recovery | — |
| 3 | `regreso_aldea` | Return to the village | — |
| 4 | `ballenar` | Puerto Ballenar | [Puerto Ballenar](#/wiki/puerto-ballenar) |
| 5 | `rovena` | Caleta Rovena | [Caleta Rovena](#/wiki/caleta-rovena) |
| 6 | `infiltracion` | Infiltration | — |
| 7 | `base_secta` | Sect base | — |
| 8 | `extenia` | Extenia | [Extenia](#/wiki/extenia) |
| 9 | `palacio` | Palace | — |
| 10 | `rey_escape` | The king's escape | — |
| 11 | `persecucion` | Pursuit | — |
| 12 | `quazelia_reunion` | Quazelia: meeting | [Lía](#/wiki/lia) |
| 13 | `quazelia_prueba` | Quazelia: the trial | [Lía](#/wiki/lia) |
| 14 | `quazelia_curso` | Quazelia: course | [Lía](#/wiki/lia) |
| 15 | `mundo_abierto` | Open world | — |
| 16 | `continente_final` | The Continente Olvidado | — |
| 17 | `despedida` | Farewell | — |
| 18 | `terminada` | Completed | — |

## Notes

- The order is linear: the current stage is compared with `CAMPANA_ORDEN.index(...)` to decide which city stories are available (`68_historias_ciudades.rpy`).
- Observed conditions: `qaz_acogida` requires reaching `quazelia_prueba`; `sable_familia` requires Sable's arc at level ≥ 3.
- The final stages (`mundo_abierto`, `continente_final`, `despedida`) open the postgame and the ending.

> Source: `game/64_campana_estado.rpy`, `game/68_historias_ciudades.rpy`.
