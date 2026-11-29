---
title: "Jefe del consejo"
subtitle: "Personaje secundario · 4 intervención(es) verificada(s)"
category: "personajes-secundarios"
summary: "Personaje secundario con 4 intervención(es) verificadas en 1 archivo(s) del código actual."
tags: "documentado,habitante,npc,verificado"
image: "/assets/avatars/personajes/jefe-ballenar.webp"
status: "DOCUMENTADO"
sources: ""
internal_id: ""
review_note: "**Jefe del consejo** es un personaje secundario del juego con 4 intervención(es) localizadas en el código actual, distribuidas en 1 archivo(s) de guion. Este artículo consolida únicamente lo que el código actual dice: citas textuales, escenas y archivos de origen. No se infieren personalidad, motivaciones ni parentescos."
infobox: {"title": "Jefe del consejo", "subtitle": "Personaje Secundario", "color": "#c9b387", "image": "/assets/avatars/personajes/jefe-ballenar.webp", "attributes": [{"label": "ID de código", "value": "`jefe-ballenar`"}, {"label": "Intervencias verificadas", "value": "4 en 1 archivo(s)"}, {"label": "Color de diálogo", "value": "<span style='color:#c9b387;font-weight:bold;'>#c9b387 ■</span>"}, {"label": "Primera escena registrada", "value": "campana consejo ballenar"}]}
---
Jefe del consejo es un personaje secundario de Braviestale: Personaje secundario con 4 intervención(es) verificadas en 1 archivo(s) del código actual.
**Intervenciones verificadas:** 4

## Diálogos verificados

> **«Recibimos su mensaje. Quisiéramos mandar sanadores, pero varios de los nuestros también desaparecieron.»**  
> — *Escena: campana consejo ballenar · `Guion 66_campana_historia`*

> **«Dos testigos la nombran. Los demás solo recuerdan gente preguntando quién sabía curar. No voy a decirles que tenemos una prueba completa.»**  
> — *Escena: campana consejo ballenar · `Guion 66_campana_historia`*

> **«En Rovena anuncian una reunión. Averigüen dónde llevan a los secuestrados. Si los encuentran, organizaremos ayuda para Ciudadela.»**  
> — *Escena: campana consejo ballenar · `Guion 66_campana_historia`*

> **«Un registro de embarques y las reuniones que preparan cerca de los almacenes. No persigan a cualquier vecino que escuche un sermón.»**  
> — *Escena: campana consejo ballenar · `Guion 66_campana_historia`*

## Definición en código

- `Guion 66_campana_historia` · SHA-256 `5b1bc1b36420069a403fa3277ceb636da874d40952036c2cc219e40b167411cd`

```renpy
define jefe_ballenar = Character("Jefe del consejo", color="#c9b387", what_outlines=[(1,"#544332",0,0)])
```

```renpy
jefe_ballenar "Recibimos su mensaje. Quisiéramos mandar sanadores, pero varios de los nuestros también desaparecieron."
```

```renpy
jefe_ballenar "Dos testigos la nombran. Los demás solo recuerdan gente preguntando quién sabía curar. No voy a decirles que tenemos una prueba completa."
```

```renpy
jefe_ballenar "En Rovena anuncian una reunión. Averigüen dónde llevan a los secuestrados. Si los encuentran, organizaremos ayuda para Ciudadela."
```

## Archivos de origen

| Archivo | SHA-256 |
|---|---|
| `66_campana_historia.rpy` | `5b1bc1b36420069a…` |

> Fuente: fichas verificadas del código Ren'Py de Braviestale (wiki/verificada/personajes). Las citas son textuales; la asociación con cada escena es léxica, no una prueba de alcanzabilidad.

<!-- BIO-ARCOS-20261127 -->

## Intervenciones registradas

- `Guion 66_campana_historia` — «jefe_ballenar "Recibimos su mensaje. Quisiéramos mandar sanadores, pero varios de los nuestros también desaparecieron."»
- `Guion 66_campana_historia` — «jefe_ballenar "Dos testigos la nombran. Los demás solo recuerdan gente preguntando quién sabía curar. No voy a decirles que tenemos una prueba completa."»
- `Guion 66_campana_historia` — «jefe_ballenar "En Rovena anuncian una reunión. Averigüen dónde llevan a los secuestrados. Si los encuentran, organizaremos ayuda para Ciudadela."»

> Fuente: `wiki/verificada/personajes/jefe_ballenar.md` (ficha derivada del código; no se inventan motivaciones).
