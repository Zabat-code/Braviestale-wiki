# Auditoría de los repositorios — 30 de noviembre de 2026

Alcance: wiki de Braviestale y demo pública. Se auditó sin borrar ni mover
archivos; no se modificaron `content/**`, el canon, la base de datos, los
sprites ni los sitios generados. La revisión de git fue de solo lectura y no se
hicieron commits ni push.

## Alcance y método

Evidencia local: `python3 -m unittest discover -s tests`,
`python3 scripts/check_wiki.py`, `python3 scripts/update_docs_counts.py --check`,
`python3 scripts/export_static.py --check`, `python3 tools/check_site_config.py`,
`python3 tools/test_site.py`, inventario de archivos con `find`/`du` y lectura
de los workflows. No se consultó el estado remoto de GitHub Actions ni de
GitHub Pages: ese estado queda marcado como **PENDIENTE** de verificación tras
la publicación autorizada.

Cifras comprobadas en el estado auditado: 453 artículos, 9 categorías, 244
redirecciones, 152 enlaces, 205 imágenes distintas enlazadas, 1797 ficheros
exportados, 70 pruebas del núcleo más 3 comprobaciones de presentación, cero
traducciones pendientes.

## Estructura e inventario

### Wiki

- `content/**` es la única fuente de verdad: un Markdown por artículo y un par
  `content/i18n/en/<slug>.md` por cada slug. `scripts/build.py` reconstruye la
  base SQLite de forma idempotente; la base es un artefacto derivado.
- `scripts/` contiene 54 archivos Python de primer nivel. El camino de
  publicación son `build.py`, `check_wiki.py`, `update_docs_counts.py`,
  `character_schema.py`, `i18n.py`, `biblia.py`, `check_site_config.py` y
  `export_static.py`, con migraciones en `scripts/migrations/`. Hay 15 scripts
  one-off con fecha en el nombre y otros parches históricos que no intervienen
  en CI; `HANDOFF.md` señala `extract_braviestale.py` como destructivo para la
  base.
- `server.py` y `public/` sostienen la SPA local de edición. `tests/` reúne las
  70 pruebas del núcleo; `tests/test_presentation.py` añade tres comprobaciones
  de documentación. `.github/workflows/` define `wiki-ci.yml` y `pages.yml`.
- `docs/superpowers/` guarda el plan y la especificación de la publicación.
  `site/` es el export estático generado: 1797 ficheros. No se versiona.

### Tamaño de `data/`

| Elemento | Tamaño aproximado | Rol |
|---|---:|---|
| `backups/` | 358 MiB | Copias locales; ignoradas por Git |
| `biblia-publica.sqlite` | 79 MiB | Export de la biblia; ignorado por Git |
| `braviestale-biblia.sqlite` | 78 MiB | Biblia versionada; artefacto separado de la wiki |
| `braviestale_wiki.db` | 7,0 MiB | Base publicada de la wiki, derivada de `content/**` |
| `*.bak-*` | 3,2 MiB + 0,9 MiB | Copias antiguas; ignoradas por Git |
| `-shm` / `-wal` | 32 KiB / 0 | Archivos volátiles de SQLite; ignorados por Git |
| `borrados-manifiesto.json` | 72 KiB | Registro de duplicados consolidados |
| `extracted_regions_lore.json` | 116 KiB | Entry de trabajo de regiones |
| `image-manifest.json` | 92 KiB | Inventario de imágenes |

### Demo

- `docs/` es el sitio publicado: portada, manual, guía con spoilers, avisos
  legales, páginas `jugar/`, `historial/` y assets. La guía se genera desde
  `docs/content/guia.md` con `tools/build_guia.py`.
- `tools/` contiene seis archivos Python: validación de configuración,
  pruebas del sitio, generación de la guía y de páginas, y preparación del
  alojamiento web. `site-config.json` comparte las cinco URLs públicas con la
  wiki. Los binarios jugables se distribuyen desde GitHub Releases, no desde
  este repositorio.

## Seguridad

- No hay correos, credenciales de cliente, rutas privadas ni el marcador del
  enlace de donación en el HTML exportado: la búsqueda sobre `site/**/*.html`
  devuelve cero coincidencias. El marcador pendiente solo está en artefactos de
  desarrollo —configuración, tests, scripts e informes internos—; las páginas publicadas muestran un aviso
  neutro en su lugar.
- El servidor local es de solo lectura por defecto. Toda escritura exige
  `WIKI_EDIT=1`, la cabecera `X-Wiki-Token` y origen local; si no se define el
  token, se genera uno en `data/.token`, ignorado por Git.
- La cabecera de seguridad del export es exacta:
  `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'`.
  No hay `fetch` a servicios externos: el artículo inglés se entrega como
  script externo `js/en/<slug>.js`.
- `wiki-ci.yml` no amplía permisos. `pages.yml` usa `contents: read` y, solo en
  el trabajo de despliegue, `pages: write` e `id-token: write`, con publicación
  desde Actions y concurrencia serializada.
- El fallback de traducción no altera las etiquetas de canon: una revisión
  pendiente muestra un aviso, nunca texto traducido presentado como ratificado.
- Donaciones: el botón apunta a la configuración compartida y no expone
  correo ni credenciales de pago. Las páginas legales de la demo declaran
  ausencia de cuenta, de analítica con datos personales y de almacenamiento de
  pagos.

## Contenido

- El modelo de estados es `CONFIRMADO`, `DOCUMENTADO`, `HISTÓRICO`,
  `PROPUESTA`, `PENDIENTE` y `NO CANON`, definido en `STYLE.md` y visible en la
  ficha pública. En la base auditada hay 397 artículos `DOCUMENTADO`, 49
  `NO CANON` y 7 `PENDIENTE`; el registro autoral del 28-11-2026 fija cinco
  deidades y dones y el orden de tres fases de la batalla final.
- `check_wiki.py` termina con `RESULTADO: OK`: estado presente en todos los
  artículos, sin secretos ni rutas privadas y sin fugas de Markdown de gestión.
  Los spoilers dependen del marcador `<!-- spoiler -->`, no de inferencias por
  palabras.
- Las 453 traducciones están revisadas: cero pendientes. El export genera 453
  páginas `/en/wiki/<slug>/` y 453 scripts `js/en/<slug>.js` además de las
  páginas españolas; cada artículo lleva canonical, OG, JSON-LD `Article` y
  `hreflang`, con `sitemap.xml`, `robots.txt` y `404.html`.
- La demo mantiene la guía y el manual como páginas legibles en ES/EN, con
  enlaces cruzados a la wiki y avisos legales. Los textos de la guía salen de
  un único Markdown editable, no de copias divergentes.

## Publicación y verificación

- `python3 -m unittest discover -s tests`: 70 pruebas del núcleo en verde, más
  tres de presentación una vez creados los documentos.
- `python3 scripts/check_wiki.py`: OK. `python3 scripts/update_docs_counts.py
  --check`: OK. `python3 scripts/export_static.py --check`: OK, 1797 ficheros.
- `python3 tools/check_site_config.py` y `python3 tools/test_site.py`: OK en la
  demo (7 pruebas).
- `pages.yml` genera, verifica y publica `site/` desde Actions al hacer push en
  `main`. No hay evidencia local de que el flujo remoto haya corrido: el
  estado de Pages y de los check runs de GitHub queda **PENDIENTE**.

## Deuda

### P0

No se encontraron hallazgos bloqueantes en el estado local: no hay fugas de
secretos en el HTML publicado, la integridad del contenido pasa y la
exportación es reproducible. La publicación sigue supeditada a la autorización
explícita para hacer push; mientras tanto no se publica nada.

### P1

1. **Scripts one-off con poder de escritura.** Conviven con el pipeline de
   publicación 15 scripts fechados y otros parches históricos; `HANDOFF.md`
   marca `extract_braviestale.py` como destructivo para la base. Recomendación:
   dejarlos fuera de CI y del export, documentar su naturaleza histórica en el
   propio encabezado y no ejecutarlos sin una copia de trabajo. No se propone
   borrarlos ni moverlos.
2. **Volumen de `data/`.** Las copias y las dos bases de la biblia suman varios
   cientos de MiB. El export ya excluye `data/**` y Git ignora backups,
   volátiles y la biblia pública; conviene revisar periódicamente la política
   de qué artefacto se versiona y mantener documentada la separación entre
   base de la wiki y biblia. No se propone borrar ni mover nada.
3. **Estado remoto sin confirmar.** Los workflows están configurados, pero no
   hay comprobación local de ejecución en GitHub. Recomendación: verificar el
   check run y el despliegue de Pages después del push autorizado.
4. **Herramienta auxiliar sin versionar en la demo.** `tools/build_pages.py`
   aparece como archivo local no registrado. Recomendación: decidir, antes de
   publicar, si se documenta como herramienta de trabajo o si se mantiene fuera
   del repositorio; conservar el archivo hasta esa decisión.

### P2

1. **Categorías en inglés incompletas.** No se generan páginas `en/category/`:
   el export produce 9 páginas `category/` en español y ninguna bajo `en/`. El
   índice `site/en/index.html` enlaza las categorías con rutas `category/...`,
   es decir, con las páginas en español. Recomendación: generar las rutas
   `en/category/<slug>/` y actualizar los enlaces del índice EN, con una
   prueba de regresión que compruebe ambos hechos.
2. **Enlace de donación pendiente.** Los dos `site-config.json` de desarrollo
   conservan el marcador del handle de PayPal.Me; el sitio publicado muestra
   «Enlace de donaciones pendiente de publicación». Recomendación: sustituir el
   marcador por el handle real en la configuración de desarrollo, regenerar y
   verificar el export; nunca publicar un correo, una credencial ni el marcador
   literal en HTML o documentación.
3. **Contenido pendiente de revisión humana.** Hay 7 artículos `PENDIENTE` y
   49 `NO CANON`, además del inventario de procedencia pendiente y la colisión
   Mira/Bran registrada en `HANDOFF.md`. Recomendación: revisar con el autor;
   no promover estados ni redefinir el canon ratificado sin su confirmación.
4. **Cobertura de i18n en navegación.** Las páginas de artículo EN están
   completas, pero la navegación por categoría todavía vuelve al español.
   Recomendación: resolver después del punto 1 y revisar canonical y
   `hreflang` de las nuevas páginas de categoría.

## Fuera de alcance

No se borró ni movió ningún archivo; no se tocó `content/**`, el canon, la
base de datos, los sprites ni los sitios generados; no se hizo commit, push ni
publicación; no se publicó ningún handle de PayPal.
