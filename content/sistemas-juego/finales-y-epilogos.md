---
title: "Finales y epílogos"
subtitle: "Desenlace, epílogos por personaje y fiesta de completitud"
category: "sistemas-juego"
summary: "Combate final, despedida, reunión y créditos; epílogos por personaje, fiesta de completitud y el estado del continente tras liberar las almas."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/69_campana_final.rpy", "game/71_epilogos.rpy", "game/99_cierre_epilogos_20261101.rpy", "game/69_campana_compat.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "Finales y epílogos", "subtitle": "Desenlace y epílogos", "color": "#d97706", "attributes": [{"label": "Tipo", "value": "Estructura del desenlace"}, {"label": "Epílogos", "value": "7 personajes + apoyos"}, {"label": "Piezas", "value": "combate, despedida, reunión, créditos"}]}
---
Finales y epílogos es un sistema de juego de Braviestale: Combate final, despedida, reunión y créditos; epílogos por personaje, fiesta de completitud y el estado del continente tras liberar las almas.
**despedida**, la **reunión final**, los **créditos** y, después, los **epílogos por personaje**
y una **fiesta de completitud** (`game/69_campana_final.rpy`, `game/71_epilogos.rpy`,
`game/99_cierre_epilogos_20261101.rpy`).

<!-- spoiler -->
## Secuencia del final

| Pieza | Label | Función |
|---|---|---|
| Combate final | `campana_combate_final` | Resuelve el clímax de la campaña. |
| Despedida | `campana_despedida` | Cierra la travesía antes del epílogo. |
| Reunión final | `campana_reunion_final` | Encuentro posterior al final. |
| Créditos | `campana_creditos` | Cierre de la partida. |

Tras la etapa `continente_final`, si el avión está habilitado el grupo viaja a `fin_llegada`
(`game/69_campana_compat.rpy`).

## Epílogos por personaje

Cada compañero tiene su propio epílogo, y los apoyos (Bram, Ysolda) tienen el suyo:

- `epilogo_dorian` · `epilogo_mira` · `epilogo_theron` · `epilogo_wren` ·
  `epilogo_elyra` · `epilogo_sable` · `epilogo_bram`

Los epílogos se muestran una sola vez (se marcan como vistos) y dependen del estado del arco,
del romance y de quién sobrevive. Existe además un **epílogo conjunto de Dorian y Sable**
cuando el protagonista termina con Mira, ambos siguen vivos y los dos arcos están completados
(`dorian_sable_epilogo_conjunto`).

## La fiesta de completitud

Si todos los arcos están terminados, se celebra una fiesta de cumpleaños que reúne a quien
puede estar presente:

> **«Theron revisa el avión y acuerda las recogidas antes de ir a buscar a nadie. Cada uno
> conserva una vida a la que volver después de la fiesta.»**

> **«Las invitaciones pasan entre quienes pueden encontrarse. No habrá una recogida en avión;
> los lugares de quienes faltan se conservan sin hacerlos aparecer.»**

El diario registra: *«Fiesta de completitud: arcos terminados; N años cumplidos. Se reunieron
quienes podían estar. El calendario no cambió por celebrarlo.»*

## El continente después

Al liberar las almas, el Continente Olvidado empieza a recuperarse, pero no se cura solo:

> **«Entre la tierra removida asoman unos brotes. Son pequeños; no han cubierto las ruinas ni
> reparado lo que ocurrió aquí.»**

> **«La liberación de las almas dejó que la vida empezara a volver al continente. No ha curado
> por sí sola a los aldeanos transformados.»**

Si Ysolda cayó, el detalle final cambia:

> **«En el lugar donde Ysolda cayó, un brote se abre entre las piedras. [player_name!q] se
> detiene un momento antes de seguir al grupo.»**

> Fuentes: `game/69_campana_final.rpy`, `game/69_campana_compat.rpy`,
> `game/71_epilogos.rpy`, `game/99_cierre_epilogos_20261101.rpy`.
