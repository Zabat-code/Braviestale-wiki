---
title: "Director"
subtitle: "Personaje secundario · 5 intervención(es) verificada(s)"
category: "personajes-secundarios"
summary: "Personaje secundario con 5 intervención(es) verificadas en 1 archivo(s) del código actual."
tags: "documentado,habitante,npc,verificado"
image: "/assets/avatars/personajes/director-teatro.webp"
status: "DOCUMENTADO"
sources: ""
internal_id: ""
review_note: "**Director** es un personaje secundario del juego con 5 intervención(es) localizadas en el código actual, distribuidas en 1 archivo(s) de guion. Este artículo consolida únicamente lo que el código actual dice: citas textuales, escenas y archivos de origen. No se infieren personalidad, motivaciones ni parentescos."
infobox: {"title": "Director", "subtitle": "Personaje Secundario", "color": "#d7bc91", "image": "/assets/avatars/personajes/director-teatro.webp", "attributes": [{"label": "ID de código", "value": "`director-teatro`"}, {"label": "Intervencias verificadas", "value": "5 en 1 archivo(s)"}, {"label": "Color de diálogo", "value": "<span style='color:#d7bc91;font-weight:bold;'>#d7bc91 ■</span>"}, {"label": "Primera escena registrada", "value": "teatro audicion"}]}
---
Director es un personaje secundario de Braviestale: Personaje secundario con 5 intervención(es) verificadas en 1 archivo(s) del código actual.
**Intervenciones verificadas:** 5

## Diálogos verificados

> **«Necesito un actor de pie. Descansa y vuelve cuando puedas sostener la escena.»**  
> — *Escena: teatro audicion · `Guion 77_ocio_teatro_casino`*

> **«La prueba es una pelea. El dragón es de cartón; el fantasma, una sábana; el vampiro se quita los dientes para almorzar.»**  
> — *Escena: teatro audicion · `Guion 77_ocio_teatro_casino`*

> **«Aquí se usan armas de utilería. Quiero actuación, no magia ni heridas. Si parece que vas a caer, paro el ensayo.»**  
> — *Escena: teatro audicion · `Guion 77_ocio_teatro_casino`*

> **«Bien. La escena se entiende, el dragón sigue en una pieza y nadie necesita un sanador. Eso es una audición aprobada.»**  
> — *Escena: teatro audicion · `Guion 77_ocio_teatro_casino`*

> **«¡Corten! No me sirve una escena en la que el actor apenas se sostiene. Volvemos a ensayar cuando quieras.»**  
> — *Escena: teatro audicion · `Guion 77_ocio_teatro_casino`*

## Definición en código

- `Guion 77_ocio_teatro_casino` · SHA-256 `10be130b1137648bd6e4d3543ec2f651f29af0e32a042621c5856694e93acddb`

```renpy
define director_teatro = Character("Director", color="#d7bc91")
```

```renpy
director_teatro "Necesito un actor de pie. Descansa y vuelve cuando puedas sostener la escena."
```

```renpy
director_teatro "La prueba es una pelea. El dragón es de cartón; el fantasma, una sábana; el vampiro se quita los dientes para almorzar."
```

```renpy
director_teatro "Aquí se usan armas de utilería. Quiero actuación, no magia ni heridas. Si parece que vas a caer, paro el ensayo."
```

## Archivos de origen

| Archivo | SHA-256 |
|---|---|
| `77_ocio_teatro_casino.rpy` | `10be130b1137648b…` |

> Fuente: fichas verificadas del código Ren'Py de Braviestale (wiki/verificada/personajes). Las citas son textuales; la asociación con cada escena es léxica, no una prueba de alcanzabilidad.

<!-- BIO-ARCOS-20261127 -->

## Intervenciones registradas

- `Guion 77_ocio_teatro_casino` — «director_teatro "Necesito un actor de pie. Descansa y vuelve cuando puedas sostener la escena."»
- `Guion 77_ocio_teatro_casino` — «director_teatro "La prueba es una pelea. El dragón es de cartón; el fantasma, una sábana; el vampiro se quita los dientes para almorzar."»
- `Guion 77_ocio_teatro_casino` — «director_teatro "Aquí se usan armas de utilería. Quiero actuación, no magia ni heridas. Si parece que vas a caer, paro el ensayo."»

> Fuente: `wiki/verificada/personajes/director_teatro.md` (ficha derivada del código; no se inventan motivaciones).
