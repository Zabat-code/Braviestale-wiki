---
title: "La campaña"
subtitle: "Las 18 etapas de CAMPANA_ORDEN"
category: "sistemas-juego"
summary: "Recorrido completo de la campaña: 18 etapas ordenadas que marcan arcos, localizaciones y condiciones de historia."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/64_campana_estado.rpy", "game/68_historias_ciudades.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "La campaña", "subtitle": "Las 18 etapas de CAMPANA_ORDEN", "color": "#d97706", "attributes": [{"label": "Tipo", "value": "Estructura de la campaña"}, {"label": "Etapas", "value": "18"}]}
---
La campaña es un sistema de juego de Braviestale: Recorrido completo de la campaña: 18 etapas ordenadas que marcan arcos, localizaciones y condiciones de historia.

| # | Etapa | Nombre | Artículo relacionado |
|---|---|---|---|
| 1 | `previa` | Previa | — |
| 2 | `recuperacion` | Recuperación | — |
| 3 | `regreso_aldea` | Regreso a la aldea | — |
| 4 | `ballenar` | Puerto Ballenar | [Puerto Ballenar](#/wiki/puerto-ballenar) |
| 5 | `rovena` | Caleta Rovena | [Caleta Rovena](#/wiki/caleta-rovena) |
| 6 | `infiltracion` | Infiltración | — |
| 7 | `base_secta` | Base de la secta | — |
| 8 | `extenia` | Extenia | [Extenia](#/wiki/extenia) |
| 9 | `palacio` | Palacio | — |
| 10 | `rey_escape` | La huida del rey | — |
| 11 | `persecucion` | Persecución | — |
| 12 | `quazelia_reunion` | Quazelia: reunión | [Lía](#/wiki/lia) |
| 13 | `quazelia_prueba` | Quazelia: la prueba | [Lía](#/wiki/lia) |
| 14 | `quazelia_curso` | Quazelia: curso | [Lía](#/wiki/lia) |
| 15 | `mundo_abierto` | Mundo abierto | — |
| 16 | `continente_final` | El Continente Olvidado | — |
| 17 | `despedida` | Despedida | — |
| 18 | `terminada` | Terminada | — |

## Notas

- El orden es lineal: la etapa actual se compara con `CAMPANA_ORDEN.index(...)` para decidir qué historias de ciudades están disponibles (`68_historias_ciudades.rpy`).
- Condiciones observadas: `qaz_acogida` requiere llegar a `quazelia_prueba`; `sable_familia` requiere el arco de Sable en nivel ≥ 3.
- Las etapas finales (`mundo_abierto`, `continente_final`, `despedida`) abren el postgame y el cierre.

> Fuente: `game/64_campana_estado.rpy`, `game/68_historias_ciudades.rpy`.
