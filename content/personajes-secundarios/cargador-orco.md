---
title: "Ruk"
subtitle: "Personaje secundario · 3 intervención(es) verificada(s)"
category: "personajes-secundarios"
summary: "Personaje secundario con 3 intervención(es) verificadas en 1 archivo(s) del código actual."
tags: "documentado,habitante,lore,npc,verificado"
image: "/assets/avatars/personajes/cargador-orco.webp"
status: "DOCUMENTADO"
sources: [["docs/wiki_lore/personajes/Ruk.md"]]
internal_id: ""
review_note: "**Ruk** es un personaje secundario del juego con 3 intervención(es) localizadas en el código actual, distribuidas en 1 archivo(s) de guion. Este artículo consolida únicamente lo que el código actual dice: citas textuales, escenas y archivos de origen. No se infieren personalidad, motivaciones ni parentescos."
infobox: {"title": "Ruk", "subtitle": "Personaje Secundario", "color": "#bfd0ac", "image": "/assets/avatars/personajes/cargador-orco.webp", "attributes": [{"label": "ID de código", "value": "`cargador-orco`"}, {"label": "Intervencias verificadas", "value": "3 en 1 archivo(s)"}, {"label": "Color de diálogo", "value": "<span style='color:#bfd0ac;font-weight:bold;'>#bfd0ac ■</span>"}, {"label": "Primera escena registrada", "value": "dialogo habitante ciudadela"}, {"label": "Estado", "value": "documentado en el proyecto; no ratificado automáticamente por el autor."}]}
---
Ruk es un personaje secundario de Braviestale: Personaje secundario con 3 intervención(es) verificadas en 1 archivo(s) del código actual.
**Intervenciones verificadas:** 3

## Diálogos verificados

> **«Mi turno empieza cuando llega un barco, no cuando lo dice un reloj. Hoy llegaron dos. Si me ves sentado, déjame cinco minutos.»**  
> — *Escena: dialogo habitante ciudadela · `Guion 36_ciudadela_vidas_y_misiones`*

> **«Los que traen mercancía por tierra ya no tienen que dar aquel rodeo. Me contaron que ustedes despejaron el sendero. Menos bolsas perdidas, menos gente preguntando cómo va a pagar lo que falta. Gracias.»**  
> — *Escena: dialogo habitante ciudadela · `Guion 36_ciudadela_vidas_y_misiones`*

> **«Rebeca suele venir por aquí. No hace falta contarle una historia triste cada vez; también sabe reírse.»**  
> — *Escena: dialogo habitante ciudadela · `Guion 36_ciudadela_vidas_y_misiones`*

## Definición en código

- `Guion 36_ciudadela_vidas_y_misiones` · SHA-256 `e7f3041df0fc92683f9ada74f50e1198f4ad8ec17c9d1157fec4e80a540b02f6`

```renpy
define cargador_orco = Character("Ruk", color="#bfd0ac")
```

```renpy
cargador_orco "Mi turno empieza cuando llega un barco, no cuando lo dice un reloj. Hoy llegaron dos. Si me ves sentado, déjame cinco minutos."
```

```renpy
cargador_orco "Los que traen mercancía por tierra ya no tienen que dar aquel rodeo. Me contaron que ustedes despejaron el sendero. Menos bolsas perdidas, menos gente preguntando cómo va a pagar lo que falta. Gracias."
```

```renpy
cargador_orco "Rebeca suele venir por aquí. No hace falta contarle una historia triste cada vez; también sabe reírse."
```

## Archivos de origen

| Archivo | SHA-256 |
|---|---|
| `36_ciudadela_vidas_y_misiones.rpy` | `e7f3041df0fc9268…` |

> Fuente: fichas verificadas del código Ren'Py de Braviestale (wiki/verificada/personajes). Las citas son textuales; la asociación con cada escena es léxica, no una prueba de alcanzabilidad.

<!-- BIO-ARCOS-20261127 -->

## Intervenciones registradas

- `Guion 36_ciudadela_vidas_y_misiones` — «cargador_orco "Mi turno empieza cuando llega un barco, no cuando lo dice un reloj. Hoy llegaron dos. Si me ves sentado, déjame cinco minutos."»
- `Guion 36_ciudadela_vidas_y_misiones` — «cargador_orco "Los que traen mercancía por tierra ya no tienen que dar aquel rodeo. Me contaron que ustedes despejaron el sendero. Menos bolsas perdidas, menos gente preguntando cómo va a pagar lo que falta. Gracias."»
- `Guion 36_ciudadela_vidas_y_misiones` — «cargador_orco "Rebeca suele venir por aquí. No hace falta contarle una historia triste cada vez; también sabe reírse."»

> Fuente: `wiki/verificada/personajes/cargador_orco.md` (ficha derivada del código; no se inventan motivaciones).

## Contenido consolidado — Ruk

Cargador orco del muelle, con turnos determinados por la llegada de barcos. Reconoce las consecuencias del encargo contra goblins. El autor pide ropa civilizada y apariencia más humana; el monstruo marino reutilizado debe tener otra identidad. Confirmar continuidad y ampliar solo con decisiones del autor.

## Estado de verificación

- **Estado:** documentado en el proyecto; no ratificado automáticamente por el autor.
- **Ficha de origen:** `docs/wiki_lore/personajes/Ruk.md`

## Pendiente

Confirmar continuidad y ampliar solo con decisiones del autor.

> Procedencia adicional: `docs/wiki_lore/personajes/Ruk.md`.

<!-- CANON-CONFIRMADO-20261127 -->

## Canon confirmado y detalles autorales (2026-11-27)

### CONFIRMADO POR GERARDO

Fuente: `Canon confirmado`

- Los orcos son comunidades humanas expuestas durante generaciones a criaturas contaminadas, con resistencia espiritual; son más frecuentes en Extenia.
- El trabajador del muelle debe verse más humano y con ropa civil; el marinero verde existente se reserva para una criatura acuática con identidad distinta.
