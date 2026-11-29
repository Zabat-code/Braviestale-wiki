---
title: "Payaso"
subtitle: "Personaje secundario · 3 intervención(es) verificada(s)"
category: "personajes-secundarios"
summary: "Personaje secundario con 3 intervención(es) verificadas en 1 archivo(s) del código actual."
tags: "documentado,habitante,npc,verificado"
image: "/assets/avatars/personajes/payaso-teatro.webp"
status: "DOCUMENTADO"
sources: ""
internal_id: ""
review_note: "**Payaso** es un personaje secundario del juego con 3 intervención(es) localizadas en el código actual, distribuidas en 1 archivo(s) de guion. Este artículo consolida únicamente lo que el código actual dice: citas textuales, escenas y archivos de origen. No se infieren personalidad, motivaciones ni parentescos."
infobox: {"title": "Payaso", "subtitle": "Personaje Secundario", "color": "#e9ac8d", "image": "/assets/avatars/personajes/payaso-teatro.webp", "attributes": [{"label": "ID de código", "value": "`payaso-teatro`"}, {"label": "Intervencias verificadas", "value": "3 en 1 archivo(s)"}, {"label": "Color de diálogo", "value": "<span style='color:#e9ac8d;font-weight:bold;'>#e9ac8d ■</span>"}, {"label": "Primera escena registrada", "value": "teatro funcion payaso"}]}
---
Payaso es un personaje secundario de Braviestale: Personaje secundario con 3 intervención(es) verificadas en 1 archivo(s) del código actual.
**Intervenciones verificadas:** 3

## Diálogos verificados

> **«He prometido ocho chistes buenos. De momento, tengo ocho.»**  
> — *Escena: teatro funcion payaso · `Guion 77_ocio_teatro_casino`*

> **«[_teatro_texto_chiste]»**  
> — *Escena: teatro funcion payaso · `Guion 77_ocio_teatro_casino`*

> **«¡Gracias! ¡Aplausos de pie! Bueno, estaban levantándose para salir, pero cuentan.»**  
> — *Escena: teatro funcion payaso · `Guion 77_ocio_teatro_casino`*

## Definición en código

- `Guion 77_ocio_teatro_casino` · SHA-256 `10be130b1137648bd6e4d3543ec2f651f29af0e32a042621c5856694e93acddb`

```renpy
define payaso_teatro = Character("Payaso", color="#e9ac8d")
```

```renpy
payaso_teatro "He prometido ocho chistes buenos. De momento, tengo ocho."
```

```renpy
payaso_teatro "[_teatro_texto_chiste]"
```

```renpy
payaso_teatro "¡Gracias! ¡Aplausos de pie! Bueno, estaban levantándose para salir, pero cuentan."
```

## Archivos de origen

| Archivo | SHA-256 |
|---|---|
| `77_ocio_teatro_casino.rpy` | `10be130b1137648b…` |

> Fuente: fichas verificadas del código Ren'Py de Braviestale (wiki/verificada/personajes). Las citas son textuales; la asociación con cada escena es léxica, no una prueba de alcanzabilidad.

<!-- BIO-ARCOS-20261127 -->

## Intervenciones registradas

- `Guion 77_ocio_teatro_casino` — «payaso_teatro "He prometido ocho chistes buenos. De momento, tengo ocho."»
- `Guion 77_ocio_teatro_casino` — «payaso_teatro "[_teatro_texto_chiste]"»
- `Guion 77_ocio_teatro_casino` — «payaso_teatro "¡Gracias! ¡Aplausos de pie! Bueno, estaban levantándose para salir, pero cuentan."»

> Fuente: `wiki/verificada/personajes/payaso_teatro.md` (ficha derivada del código; no se inventan motivaciones).
