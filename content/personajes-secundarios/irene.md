---
title: "Irene"
subtitle: "Personaje secundario · 44 intervención(es) verificada(s)"
category: "personajes-secundarios"
summary: "Personaje secundario con 44 intervención(es) verificadas en 6 archivo(s) del código actual."
tags: "documentado,habitante,npc,verificado"
image: "/assets/avatars/personajes/irene.webp"
status: "DOCUMENTADO"
sources: ""
internal_id: "irene"
review_note: "**Irene** es un personaje secundario del juego con 44 intervención(es) localizadas en el código actual, distribuidas en 6 archivo(s) de guion. Este artículo consolida únicamente lo que el código actual dice: citas textuales, escenas y archivos de origen. No se infieren personalidad, motivaciones ni parentescos."
infobox: {"title": "Irene", "subtitle": "Personaje Secundario", "color": "#a7d7ca", "image": "/assets/avatars/personajes/irene.webp", "attributes": [{"label": "ID de código", "value": "`irene`"}, {"label": "Intervencias verificadas", "value": "44 en 6 archivo(s)"}, {"label": "Color de diálogo", "value": "<span style='color:#a7d7ca;font-weight:bold;'>#a7d7ca ■</span>"}, {"label": "Primera escena registrada", "value": "bienvenida irene"}]}
---
Irene es un personaje secundario de Braviestale: Personaje secundario con 44 intervención(es) verificadas en 6 archivo(s) del código actual.
**Intervenciones verificadas:** 44

## Diálogos verificados

> **«Bienvenidos al gremio. Soy Irene; llevo el registro de encargos y me aseguro de que nadie se vaya sin cobrar lo que le corresponde.»**  
> — *Escena: bienvenida irene · `Guion 32_irene_gremio`*

> **«Si buscan trabajo, hablen conmigo. Les diré qué hay disponible y dónde tienen que ir. Después vuelvan para que verifique el encargo y les entregue la recompensa.»**  
> — *Escena: bienvenida irene · `Guion 32_irene_gremio`*

> **«Wren es una de nuestras curanderas. Si van a salir juntos, acuerden primero las condiciones con ella.»**  
> — *Escena: bienvenida irene · `Guion 32_irene_gremio`*

> **«Veamos tu registro. Los trabajos pendientes de cobro también están aquí.»**  
> — *Escena: irene tablon · `Guion 32_irene_gremio`*

> **«Wren trabaja por su cuenta: cincuenta monedas por cuatro combates. Las condiciones se acuerdan con ella.»**  
> — *Escena: irene tablon · `Guion 32_irene_gremio`*

> **«Mis encargos y sus contrataciones son cosas distintas. Puedes realizar los trabajos con el equipo que elijas.»**  
> — *Escena: irene tablon · `Guion 32_irene_gremio`*

> **«[_irene_descripcion]»**  
> — *Escena: irene tablon · `Guion 32_irene_gremio`*

> **«[_irene_contexto]»**  
> — *Escena: irene tablon · `Guion 32_irene_gremio`*

## Definición en código

- `Guion 02_personajes` · SHA-256 `12c054680ab1060cb37d74f214b2ffdfbff386b1f7bf15098b16a2900808b4a5`

```renpy
define irene = Character("Irene", color="#a7d7ca")
```

- `Guion 32_irene_gremio` · SHA-256 `549c34e1ce13f93284f5a13d6a345f5183b48a0fb5f14686eb2a645b621fbf62`

```renpy
irene "Bienvenidos al gremio. Soy Irene; llevo el registro de encargos y me aseguro de que nadie se vaya sin cobrar lo que le corresponde."
```

```renpy
irene "Si buscan trabajo, hablen conmigo. Les diré qué hay disponible y dónde tienen que ir. Después vuelvan para que verifique el encargo y les entregue la recompensa."
```

```renpy
irene "Wren es una de nuestras curanderas. Si van a salir juntos, acuerden primero las condiciones con ella."
```

## Archivos de origen

| Archivo | SHA-256 |
|---|---|
| `02_personajes.rpy` | `12c054680ab1060c…` |
| `32_irene_gremio.rpy` | `549c34e1ce13f932…` |
| `37_coliseo_fugitivo.rpy` | `48f025378aa77e6b…` |
| `39_gremio_rutas_personales.rpy` | `793aeaca4393400e…` |
| `47_asalto_escenas.rpy` | `c316b924a8b2b51a…` |
| `68_trio_y_subsuelo.rpy` | `9c65ccd5a1ef57a2…` |

> Fuente: fichas verificadas del código Ren'Py de Braviestale (wiki/verificada/personajes). Las citas son textuales; la asociación con cada escena es léxica, no una prueba de alcanzabilidad.

<!-- BIO-ARCOS-20261127 -->

## Intervenciones registradas

- `Guion 32_irene_gremio` — «irene "Bienvenidos al gremio. Soy Irene; llevo el registro de encargos y me aseguro de que nadie se vaya sin cobrar lo que le corresponde."»
- `Guion 32_irene_gremio` — «irene "Si buscan trabajo, hablen conmigo. Les diré qué hay disponible y dónde tienen que ir. Después vuelvan para que verifique el encargo y les entregue la recompensa."»
- `Guion 32_irene_gremio` — «irene "Wren es una de nuestras curanderas. Si van a salir juntos, acuerden primero las condiciones con ella."»

> Fuente: `wiki/verificada/personajes/irene.md` (ficha derivada del código; no se inventan motivaciones).
