# Guía de estilo de lore

Norma breve para escribir o revisar artículos de `content/<categoria>/<slug>.md`.
La fuente de verdad es el Markdown; la base SQLite se genera con
`scripts/build.py`. Si algo contradice esta guía, manda el canon publicado.

## 1. Estado de cada dato

Todo dato publicado lleva un estado explícito en el frontmatter (`status`) o en
la nota de procedencia. No se mezclan niveles de autoridad en una misma frase.

| Estado | Significado |
|---|---|
| `CONFIRMADO` | Ratificado por Gerardo (registro autoral o confirmación directa). |
| `DOCUMENTADO` | Procede de código, fichas verificadas o documentación citada. |
| `HISTÓRICO` | Versión antigua o descartada; se conserva, no rige el canon actual. |
| `PROPUESTA` | Idea de worldbuilding o borrador; nunca se presenta como canon. |
| `PENDIENTE` | Sin fuente suficiente; pendiente de revisión del autor. |
| `NO CANON` | Ilustración de IA, inspiración visual o dato explícitamente descartado. |

Ejemplos publicados: «Mira/dulces», «Sable/sushi» y «Wren/fantasmas» son
`NO CANON`; la salamandra con magma es solo inspiración visual. El registro
autoral del 28-11-2026 fija **cinco** deidades/dones (Luz, Fuego, Agua,
Tierra y Viento) y el orden de tres fases de la batalla final; no se redefinen
en los artículos de sistemas ni en entradas `PROPUESTA`.

## 2. Procedencia

- Cita la fuente con su ruta relativa legible: `game/…`, `docs/…`, o el nombre
  del registro autoral. Nada de rutas locales, `archivo:línea`, correos ni
  secretos en el cuerpo del artículo.
- Un dato implementado en código no se convierte automáticamente en canon.
- Si dos fuentes se contradicen, se conserva la ficha canónica y se anota la
  contradicción como `HISTÓRICO`/`PENDIENTE`. No se inventa una resolución.
- Los IDs internos, lotes de revisión y notas de producción van a `internal_id`,
  `sources` y `review_note` del frontmatter, nunca al texto visible.

## 3. Redacción

- Primera frase enciclopédica: «X es un/a [tipo] de [lugar] que [hecho clave]»,
  con dos o tres datos concretos y verificables. Sin adjetivos valorativos
  («una de las presencias más fiables»), sin eslóganes de subtítulo.
- Tercera persona, presente del universo, tono neutro. El cuerpo describe el
  mundo; la dirección de arte y las notas de producción van a un apartado
  plegado «Entre bastidores» o a metadatos.
- Un solo `##` por idea, sin numeración artificial ni reglas horizontales.
  No repetir encabezados ni párrafos: `check_wiki.py` lo detecta.
- Los spoilers (muerte, final, secta, postgame) se marcan en su sección y se
  dejan fuera del índice de búsqueda. El infobox no adelanta muertes.
- Enlaces internos explícitos: `[[slug|texto]]` o `#/wiki/<slug>`. El
  autoenlace del cliente no substituye a la fuente.

## 4. Imágenes

- Formato preferido **WebP con transparencia (alpha)**; conserva el alpha de
  los sprites originales, sin aplanarlo sobre blanco ni negro.
- Miniaturas de **256 px** para tarjetas; la imagen completa solo en la ficha.
- Si no hay una ilustración correcta y verificada, `image: ""` y la interfaz
  muestra el fallback **«Sin ilustración»**. Mejor vacío que una imagen
  equivocada; nunca reutilices el retrato de otro personaje.
- Ilustraciones generadas por IA se etiquetan `NO CANON` y no se regeneran con
  proveedores externos sin autorización expresa.

## 5. Antes de publicar

```bash
python3 scripts/build.py
python3 scripts/check_wiki.py
python3 -m unittest discover -s tests
python3 scripts/update_docs_counts.py --check
```
