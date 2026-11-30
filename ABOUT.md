# Sobre la wiki de Braviestale

## Historia

La wiki empezó como una enciclopedia local para el proyecto Braviestale
(`btm/jh`) y se publicó primero como base SQLite con una interfaz de solo
lectura. Después se añadieron la biblia como artefacto separado, el registro
autoral de canon del 28-11-2026, la plantilla única de personajes y las
secciones `Guía` e `Historia` para el jugador. El último paso fue un par
inglés revisado por cada artículo y un export estático publicable en GitHub
Pages, sin exponer la base ni las rutas de trabajo.

Las decisiones de la auditoría inicial se aplicaron sin borrar contenido: el
lore sin fuente o incoherente se marcó `PROPUESTA` o `PENDIENTE`, las
ilustraciones sin autoridad se etiquetaron `NO CANON`, la identidad de
`sargento-kael` quedó pendiente y los duplicados se registraron en un
manifiesto. El historial de Git no se reescribió.

## Alcance

Cubre personajes, regiones, facciones, bestiario, sistemas de juego, la guía
del recorrido y la historia del mundo. La fuente de verdad es el Markdown de
`content/**`; la base SQLite y el sitio `site/` son derivados. La biblia
(`data/braviestale-biblia.sqlite`) indexa lore, arte y documentación con sus
estados, pero no sustituye a los 453 artículos ni se mezcla con la base de la
wiki.

La demo jugable es un proyecto hermano: contiene los binarios y la
documentación de uso. Esta wiki no distribuye código fuente del juego ni
sprites nuevos; las fuentes de juego y los documentos de arte se consultan en
modo de solo lectura.

## Decisiones de canon

El registro autoral del 28-11-2026 fija cinco deidades y sus dones (Luz,
Fuego, Agua, Tierra y Viento), la deidad como título del ciclo de almas con la
Luz como excepción, y la batalla final en tres fases: Destigio, Lucifer y el
coloso de Miasma. La versión anterior, con Lucifer en tercera posición, se
conserva como `HISTÓRICO`.

Los estados publicados son `CONFIRMADO`, `DOCUMENTADO`, `HISTÓRICO`,
`PROPUESTA`, `PENDIENTE` y `NO CANON`. Un dato implementado en el juego no
pasa a ser canon por ese hecho; si dos fuentes se contradicen se conserva la
ficha canónica y la contradicción se anota, sin inventar una resolución. Los
spoilers solo se ocultan donde el Markdown declare la sección con
`<!-- spoiler -->`.

En la base auditada hay 397 artículos `DOCUMENTADO`, 49 `NO CANON` y 7
`PENDIENTE`. Las dudas de procedencia, la colisión Mira/Bran y la identidad de
`sargento-kael` siguen pendientes de revisión del autor; véase
[HANDOFF.md](HANDOFF.md).

## Licencia

Todos los derechos reservados a Gerardo. No se permite la redistribución ni
el uso comercial sin autorización expresa; el canon y las traducciones están
incluidos. Véase [`LICENSE.md`](LICENSE.md).

## Documentos relacionados

- [Guía de estilo](STYLE.md) y [normas de contribución](CONTRIBUTING.md).
- [Auditoría del repositorio 2026-11-30](docs/auditoria-repo-2026-11-30.md).
- [Especificación de la publicación](docs/superpowers/specs/2026-11-29-publicacion-wiki-juego-design.md).
