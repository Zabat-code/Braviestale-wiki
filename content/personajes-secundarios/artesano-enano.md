---
title: "Borin"
subtitle: "Personaje secundario · 2 intervención(es) verificada(s)"
category: "personajes-secundarios"
summary: "Personaje secundario con 2 intervención(es) verificadas en 1 archivo(s) del código actual."
tags: "documentado,habitante,lore,npc,verificado"
image: "/assets/avatars/personajes/artesano-enano.webp"
status: "DOCUMENTADO"
sources: [["docs/wiki_lore/personajes/Borin.md"]]
internal_id: ""
review_note: "**Borin** es un personaje secundario del juego con 2 intervención(es) localizadas en el código actual, distribuidas en 1 archivo(s) de guion. Este artículo consolida únicamente lo que el código actual dice: citas textuales, escenas y archivos de origen. No se infieren personalidad, motivaciones ni parentescos."
infobox: {"title": "Borin", "subtitle": "Personaje Secundario", "color": "#d9bd9d", "image": "/assets/avatars/personajes/artesano-enano.webp", "attributes": [{"label": "ID de código", "value": "`artesano-enano`"}, {"label": "Intervencias verificadas", "value": "2 en 1 archivo(s)"}, {"label": "Color de diálogo", "value": "<span style='color:#d9bd9d;font-weight:bold;'>#d9bd9d ■</span>"}, {"label": "Primera escena registrada", "value": "dialogo habitante ciudadela"}, {"label": "Estado", "value": "documentado en el proyecto; no ratificado automáticamente por el autor."}]}
---
Borin es un personaje secundario de Braviestale: Personaje secundario con 2 intervención(es) verificadas en 1 archivo(s) del código actual.
**Intervenciones verificadas:** 2

## Diálogos verificados

> **«Reparo cerraduras. Thrain hace hojas que cortan; yo consigo que las puertas vuelvan a abrir. Menos aplausos, más clientes.»**  
> — *Escena: dialogo habitante ciudadela · `Guion 36_ciudadela_vidas_y_misiones`*

> **«El comerciante de allí vive mirando su mano. Algo le falta.»**  
> — *Escena: dialogo habitante ciudadela · `Guion 36_ciudadela_vidas_y_misiones`*

## Definición en código

- `Guion 36_ciudadela_vidas_y_misiones` · SHA-256 `e7f3041df0fc92683f9ada74f50e1198f4ad8ec17c9d1157fec4e80a540b02f6`

```renpy
define artesano_enano = Character("Borin", color="#d9bd9d")
```

```renpy
artesano_enano "Reparo cerraduras. Thrain hace hojas que cortan; yo consigo que las puertas vuelvan a abrir. Menos aplausos, más clientes."
```

```renpy
artesano_enano "El comerciante de allí vive mirando su mano. Algo le falta."
```

## Archivos de origen

| Archivo | SHA-256 |
|---|---|
| `36_ciudadela_vidas_y_misiones.rpy` | `e7f3041df0fc9268…` |

> Fuente: fichas verificadas del código Ren'Py de Braviestale (wiki/verificada/personajes). Las citas son textuales; la asociación con cada escena es léxica, no una prueba de alcanzabilidad.

<!-- BIO-ARCOS-20261127 -->

## Intervenciones registradas

- `Guion 36_ciudadela_vidas_y_misiones` — «artesano_enano "Reparo cerraduras. Thrain hace hojas que cortan; yo consigo que las puertas vuelvan a abrir. Menos aplausos, más clientes."»
- `Guion 36_ciudadela_vidas_y_misiones` — «artesano_enano "El comerciante de allí vive mirando su mano. Algo le falta."»

> Fuente: `wiki/verificada/personajes/artesano_enano.md` (ficha derivada del código; no se inventan motivaciones).

## Contenido consolidado — Borin

Artesano enano del distrito: repara cerraduras y distingue su oficio del de Thrain. Ya existe antes de la propuesta de la mina. No identificarlo automáticamente con el veterano minero. Confirmar continuidad y ampliar solo con decisiones del autor.

## Estado de verificación

- **Estado:** documentado en el proyecto; no ratificado automáticamente por el autor.
- **Ficha de origen:** `docs/wiki_lore/personajes/Borin.md`

## Pendiente

Confirmar continuidad y ampliar solo con decisiones del autor.

> Procedencia adicional: `docs/wiki_lore/personajes/Borin.md`.
