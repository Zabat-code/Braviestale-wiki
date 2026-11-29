---
title: "Coordinadora"
subtitle: "Personaje secundario · 5 intervención(es) verificada(s)"
category: "personajes-secundarios"
summary: "Personaje secundario con 5 intervención(es) verificadas en 2 archivo(s) del código actual."
tags: "documentado,habitante,npc,verificado"
image: "/assets/avatars/personajes/enlace-quazelia.webp"
status: "DOCUMENTADO"
sources: ""
internal_id: ""
review_note: "**Coordinadora** es un personaje secundario del juego con 5 intervención(es) localizadas en el código actual, distribuidas en 2 archivo(s) de guion. Este artículo consolida únicamente lo que el código actual dice: citas textuales, escenas y archivos de origen. No se infieren personalidad, motivaciones ni parentescos."
infobox: {"title": "Coordinadora", "subtitle": "Personaje Secundario", "color": "#b7cbe0", "image": "/assets/avatars/personajes/enlace-quazelia.webp", "attributes": [{"label": "ID de código", "value": "`enlace-quazelia`"}, {"label": "Intervencias verificadas", "value": "5 en 2 archivo(s)"}, {"label": "Color de diálogo", "value": "<span style='color:#b7cbe0;font-weight:bold;'>#b7cbe0 ■</span>"}, {"label": "Primera escena registrada", "value": "campana contacto quazelia"}]}
---
Coordinadora es un personaje secundario de Braviestale: Personaje secundario con 5 intervención(es) verificadas en 2 archivo(s) del código actual.
**Intervenciones verificadas:** 5

## Diálogos verificados

> **«El traductor no vuelve ciertas las palabras. Díganme qué pasó y qué pueden mostrar.»**  
> — *Escena: campana contacto quazelia · `Guion 67_campana_viajes`*

> **«Necesito comparar esos registros con el rumbo. Mientras tanto les daremos equipo de campo. Nadie debe salir a buscar a los suyos sin lo necesario.»**  
> — *Escena: campana contacto quazelia · `Guion 67_campana_viajes`*

> **«La tierra baldía de estos mapas coincide con el rumbo y con el lugar que describen los diarios. Ustedes lo llaman Continente Olvidado.»**  
> — *Escena: campana pruebas quazelia · `Guion 67_campana_viajes`*

> **«Sabemos adónde parece haber ido. Ayudarles requiere algo más que un relato. Ree quiere ver cómo trabajan juntos.»**  
> — *Escena: campana pruebas quazelia · `Guion 67_campana_viajes`*

> **«Eso sí podemos evaluar. Tendrán ayuda para el viaje y una brújula. Aprenderán a usar el avión antes de salir.»**  
> — *Escena: campana prueba hangar · `Guion 67_campana_viajes`*

## Definición en código

- `Guion 66_campana_historia` · SHA-256 `5b1bc1b36420069a403fa3277ceb636da874d40952036c2cc219e40b167411cd`

```renpy
define enlace_quazelia = Character("Coordinadora", color="#b7cbe0", what_outlines=[(1,"#3b526c",0,0)])
```

- `Guion 67_campana_viajes` · SHA-256 `5017f608478224c013a7f3e2121daff821f2b9d01f79c02bc0761bcc536f03cf`

```renpy
enlace_quazelia "El traductor no vuelve ciertas las palabras. Díganme qué pasó y qué pueden mostrar."
```

```renpy
enlace_quazelia "Necesito comparar esos registros con el rumbo. Mientras tanto les daremos equipo de campo. Nadie debe salir a buscar a los suyos sin lo necesario."
```

```renpy
enlace_quazelia "La tierra baldía de estos mapas coincide con el rumbo y con el lugar que describen los diarios. Ustedes lo llaman Continente Olvidado."
```

## Archivos de origen

| Archivo | SHA-256 |
|---|---|
| `66_campana_historia.rpy` | `5b1bc1b36420069a…` |
| `67_campana_viajes.rpy` | `5017f608478224c0…` |

> Fuente: fichas verificadas del código Ren'Py de Braviestale (wiki/verificada/personajes). Las citas son textuales; la asociación con cada escena es léxica, no una prueba de alcanzabilidad.

<!-- BIO-ARCOS-20261127 -->

## Intervenciones registradas

- `Guion 67_campana_viajes` — «enlace_quazelia "El traductor no vuelve ciertas las palabras. Díganme qué pasó y qué pueden mostrar."»
- `Guion 67_campana_viajes` — «enlace_quazelia "Necesito comparar esos registros con el rumbo. Mientras tanto les daremos equipo de campo. Nadie debe salir a buscar a los suyos sin lo necesario."»
- `Guion 67_campana_viajes` — «enlace_quazelia "La tierra baldía de estos mapas coincide con el rumbo y con el lugar que describen los diarios. Ustedes lo llaman Continente Olvidado."»

> Fuente: `wiki/verificada/personajes/enlace_quazelia.md` (ficha derivada del código; no se inventan motivaciones).
