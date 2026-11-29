---
title: "Viajera"
subtitle: "Personaje secundario · 2 intervención(es) verificada(s)"
category: "personajes-secundarios"
summary: "Personaje secundario con 2 intervención(es) verificadas en 1 archivo(s) del código actual."
tags: "documentado,habitante,npc,verificado"
image: "/assets/avatars/personajes/viajera-coliseo.webp"
status: "DOCUMENTADO"
sources: ""
internal_id: ""
review_note: "**Viajera** es un personaje secundario del juego con 2 intervención(es) localizadas en el código actual, distribuidas en 1 archivo(s) de guion. Este artículo consolida únicamente lo que el código actual dice: citas textuales, escenas y archivos de origen. No se infieren personalidad, motivaciones ni parentescos."
infobox: {"title": "Viajera", "subtitle": "Personaje Secundario", "color": "#c8b5d7", "image": "/assets/avatars/personajes/viajera-coliseo.webp", "attributes": [{"label": "ID de código", "value": "`viajera-coliseo`"}, {"label": "Intervencias verificadas", "value": "2 en 1 archivo(s)"}, {"label": "Color de diálogo", "value": "<span style='color:#c8b5d7;font-weight:bold;'>#c8b5d7 ■</span>"}, {"label": "Primera escena registrada", "value": "dialogo viajera coliseo"}]}
---
Viajera es un personaje secundario de Braviestale: Personaje secundario con 2 intervención(es) verificadas en 1 archivo(s) del código actual.
**Intervenciones verificadas:** 2

## Diálogos verificados

> **«¿Eres la escolta? Habla bajo. Este vestido oculta mejor una cara que una capucha en una ciudad llena de guardias.»**  
> — *Escena: dialogo viajera coliseo · `Guion 37_coliseo_fugitivo`*

> **«Creo que mi abuela acaba de mudarse.»**  
> — *Escena: control salida ren · `Guion 37_coliseo_fugitivo`*

## Definición en código

- `Guion 37_coliseo_fugitivo` · SHA-256 `48f025378aa77e6b98d26bfdfefbec211e5c665817fc2e393d6f585432262010`

```renpy
define viajera_coliseo = Character("Viajera", color="#c8b5d7")
```

```renpy
viajera_coliseo "¿Eres la escolta? Habla bajo. Este vestido oculta mejor una cara que una capucha en una ciudad llena de guardias."
```

```renpy
viajera_coliseo "Beeee."
```

```renpy
viajera_coliseo "Creo que mi abuela acaba de mudarse."
```

## Archivos de origen

| Archivo | SHA-256 |
|---|---|
| `37_coliseo_fugitivo.rpy` | `48f025378aa77e6b…` |

> Fuente: fichas verificadas del código Ren'Py de Braviestale (wiki/verificada/personajes). Las citas son textuales; la asociación con cada escena es léxica, no una prueba de alcanzabilidad.

<!-- BIO-ARCOS-20261127 -->

## Intervenciones registradas

- `Guion 37_coliseo_fugitivo` — «viajera_coliseo "¿Eres la escolta? Habla bajo. Este vestido oculta mejor una cara que una capucha en una ciudad llena de guardias."»
- `Guion 37_coliseo_fugitivo` — «viajera_coliseo "Beeee."»
- `Guion 37_coliseo_fugitivo` — «viajera_coliseo "Creo que mi abuela acaba de mudarse."»

> Fuente: `wiki/verificada/personajes/viajera_coliseo.md` (ficha derivada del código; no se inventan motivaciones).
