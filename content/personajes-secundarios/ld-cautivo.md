---
title: "Ladrón capturado"
subtitle: "Personaje secundario · 5 intervención(es) verificada(s)"
category: "personajes-secundarios"
summary: "Personaje secundario con 5 intervención(es) verificadas en 1 archivo(s) del código actual."
tags: "documentado,habitante,npc,verificado"
image: "/assets/avatars/personajes/ld-cautivo.webp"
status: "DOCUMENTADO"
sources: ""
internal_id: ""
review_note: "**Ladrón capturado** es un personaje secundario del juego con 5 intervención(es) localizadas en el código actual, distribuidas en 1 archivo(s) de guion. Este artículo consolida únicamente lo que el código actual dice: citas textuales, escenas y archivos de origen. No se infieren personalidad, motivaciones ni parentescos."
infobox: {"title": "Ladrón capturado", "subtitle": "Personaje Secundario", "color": "#c2baaa", "image": "/assets/avatars/personajes/ld-cautivo.webp", "attributes": [{"label": "ID de código", "value": "`ld-cautivo`"}, {"label": "Intervencias verificadas", "value": "5 en 1 archivo(s)"}, {"label": "Color de diálogo", "value": "<span style='color:#c2baaa;font-weight:bold;'>#c2baaa ■</span>"}, {"label": "Primera escena registrada", "value": "ladrones conversacion"}]}
---
Ladrón capturado es un personaje secundario de Braviestale: Personaje secundario con 5 intervención(es) verificadas en 1 archivo(s) del código actual.
**Intervenciones verificadas:** 5

## Diálogos verificados

> **«Fui a reconocer las reservas, no a pedir ayuda a los sabios. El rey quiere mi información. No se queda a repartir el dinero: tiene un barco escondido.»**  
> — *Escena: ladrones conversacion · `Guion 77_gremio_ladrones`*

> **«Ese cuento se lo contó a ustedes. A mí me prometió un lugar a bordo.»**  
> — *Escena: ladrones conversacion · `Guion 77_gremio_ladrones`*

> **«¿Me llevan otra vez a una celda?»**  
> — *Escena: ladrones monasterio · `Guion 77_gremio_ladrones`*

> **«Antes de entregarme: no me quiere de vuelta porque seamos grandes amigos. Me mandó a estudiar las reservas. Yo sé qué puertas llevan al dinero.»**  
> — *Escena: ladrones intercambio · `Guion 77_gremio_ladrones`*

> **«Tiene un barco escondido. Cuando robe, se irá con los que eligió. Lo de ayudar a los pobres era para ustedes.»**  
> — *Escena: ladrones intercambio · `Guion 77_gremio_ladrones`*

## Definición en código

- `Guion 77_gremio_ladrones` · SHA-256 `39d415521b90ab1093b50bc26d6e63b3db2a224e529d8ca114716df6c868c7b1`

```renpy
define ld_cautivo = Character("Ladrón capturado", color="#c2baaa")
```

```renpy
ld_cautivo "Fui a reconocer las reservas, no a pedir ayuda a los sabios. El rey quiere mi información. No se queda a repartir el dinero: tiene un barco escondido."
```

```renpy
ld_cautivo "Ese cuento se lo contó a ustedes. A mí me prometió un lugar a bordo."
```

```renpy
ld_cautivo "¿Me llevan otra vez a una celda?"
```

## Archivos de origen

| Archivo | SHA-256 |
|---|---|
| `77_gremio_ladrones.rpy` | `39d415521b90ab10…` |

> Fuente: fichas verificadas del código Ren'Py de Braviestale (wiki/verificada/personajes). Las citas son textuales; la asociación con cada escena es léxica, no una prueba de alcanzabilidad.

<!-- BIO-ARCOS-20261127 -->

## Intervenciones registradas

- `Guion 77_gremio_ladrones` — «ld_cautivo "Fui a reconocer las reservas, no a pedir ayuda a los sabios. El rey quiere mi información. No se queda a repartir el dinero: tiene un barco escondido."»
- `Guion 77_gremio_ladrones` — «ld_cautivo "Ese cuento se lo contó a ustedes. A mí me prometió un lugar a bordo."»
- `Guion 77_gremio_ladrones` — «ld_cautivo "¿Me llevan otra vez a una celda?"»

> Fuente: `wiki/verificada/personajes/ld_cautivo.md` (ficha derivada del código; no se inventan motivaciones).
