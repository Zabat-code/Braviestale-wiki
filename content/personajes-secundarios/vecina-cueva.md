---
title: "Adela"
subtitle: "Personaje secundario · 5 intervención(es) verificada(s)"
category: "personajes-secundarios"
summary: "Personaje secundario con 5 intervención(es) verificadas en 1 archivo(s) del código actual."
tags: "documentado,habitante,lore,npc,verificado"
image: "/assets/avatars/personajes/vecina-cueva.webp"
status: "DOCUMENTADO"
sources: [["docs/wiki_lore/personajes/Adela.md"]]
internal_id: ""
review_note: "**Adela** es un personaje secundario del juego con 5 intervención(es) localizadas en el código actual, distribuidas en 1 archivo(s) de guion. Este artículo consolida únicamente lo que el código actual dice: citas textuales, escenas y archivos de origen. No se infieren personalidad, motivaciones ni parentescos."
infobox: {"title": "Adela", "subtitle": "Personaje Secundario", "color": "#d4c4a9", "image": "/assets/avatars/personajes/vecina-cueva.webp", "attributes": [{"label": "ID de código", "value": "`vecina-cueva`"}, {"label": "Intervencias verificadas", "value": "5 en 1 archivo(s)"}, {"label": "Color de diálogo", "value": "<span style='color:#d4c4a9;font-weight:bold;'>#d4c4a9 ■</span>"}, {"label": "Primera escena registrada", "value": "dialogo adela cueva"}, {"label": "Estado", "value": "documentado en el proyecto; no ratificado automáticamente por el autor."}]}
---
Adela es un personaje secundario de Braviestale: Personaje secundario con 5 intervención(es) verificadas en 1 archivo(s) del código actual.
**Intervenciones verificadas:** 5

## Diálogos verificados

> **«La patrulla revisó el sendero después de que trajeran a ese muchacho. Ahora duermo mejor. Gracias por no tomar mis ruidos a broma.»**  
> — *Escena: dialogo adela cueva · `Guion 39_gremio_rutas_personales`*

> **«Mi casa queda junto a estas rocas. En días tranquilos se oyen los barcos; en días malos, prefiero cerrar los postigos.»**  
> — *Escena: dialogo adela cueva · `Guion 39_gremio_rutas_personales`*

> **«Cada noche oigo gruñidos cerca de la cueva. Una sombra enorme pasó entre los árboles. Dicen que puede ser un troll; yo no pienso acercarme sola.»**  
> — *Escena: dialogo adela cueva · `Guion 39_gremio_rutas_personales`*

> **«La entrada está al oeste. La patrulla encontró un trozo de tela que no parecía de aquí. Si hay alguien vivo, no lo dejéis dentro.»**  
> — *Escena: dialogo adela cueva · `Guion 39_gremio_rutas_personales`*

> **«Dejé el aviso con Irene. Esta es la autorización de la patrulla; pueden entrar. Si no ven claro el camino, vuelvan.»**  
> — *Escena: dialogo adela cueva · `Guion 39_gremio_rutas_personales`*

## Definición en código

- `Guion 39_gremio_rutas_personales` · SHA-256 `793aeaca4393400e2be12f8268b64526209966ac52b04ba859fb891ea4ec14ce`

```renpy
define vecina_cueva = Character("Adela", color="#d4c4a9")
```

```renpy
vecina_cueva "La patrulla revisó el sendero después de que trajeran a ese muchacho. Ahora duermo mejor. Gracias por no tomar mis ruidos a broma."
```

```renpy
vecina_cueva "Mi casa queda junto a estas rocas. En días tranquilos se oyen los barcos; en días malos, prefiero cerrar los postigos."
```

```renpy
vecina_cueva "Cada noche oigo gruñidos cerca de la cueva. Una sombra enorme pasó entre los árboles. Dicen que puede ser un troll; yo no pienso acercarme sola."
```

## Archivos de origen

| Archivo | SHA-256 |
|---|---|
| `39_gremio_rutas_personales.rpy` | `793aeaca4393400e…` |

> Fuente: fichas verificadas del código Ren'Py de Braviestale (wiki/verificada/personajes). Las citas son textuales; la asociación con cada escena es léxica, no una prueba de alcanzabilidad.

<!-- BIO-ARCOS-20261127 -->

## Intervenciones registradas

- `Guion 39_gremio_rutas_personales` — «vecina_cueva "La patrulla revisó el sendero después de que trajeran a ese muchacho. Ahora duermo mejor. Gracias por no tomar mis ruidos a broma."»
- `Guion 39_gremio_rutas_personales` — «vecina_cueva "Mi casa queda junto a estas rocas. En días tranquilos se oyen los barcos; en días malos, prefiero cerrar los postigos."»
- `Guion 39_gremio_rutas_personales` — «vecina_cueva "Cada noche oigo gruñidos cerca de la cueva. Una sombra enorme pasó entre los árboles. Dicen que puede ser un troll; yo no pienso acercarme sola."»

> Fuente: `wiki/verificada/personajes/vecina_cueva.md` (ficha derivada del código; no se inventan motivaciones).

## Contenido consolidado — Adela

Vecina de las rocas que informa de gruñidos y permite investigar la cueva de Dorian. La ubicación vigente debe consultarse en rutas_ciudadela: el mapa posterior desplaza este recorrido al bosque. Compartir imagen con Miranda no establece parentesco ni identidad. Confirmar continuidad y ampliar solo con decisiones del autor.

## Estado de verificación

- **Estado:** documentado en el proyecto; no ratificado automáticamente por el autor.
- **Ficha de origen:** `docs/wiki_lore/personajes/Adela.md`

## Pendiente

Confirmar continuidad y ampliar solo con decisiones del autor.

> Procedencia adicional: `docs/wiki_lore/personajes/Adela.md`.
