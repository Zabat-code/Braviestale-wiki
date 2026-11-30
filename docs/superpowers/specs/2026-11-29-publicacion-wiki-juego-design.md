# Diseño: publicación pública de la wiki y enlace con la demo (2026-11-29)

## Intento y por qué

Convertir la wiki local en una **biblia pública, verificable y legible** de Braviestale, publicada en GitHub Pages con la misma calidad de presentación que `Braviestale-demo`, sin exponer secretos ni presentar canon no aprobado como confirmado. La demo y la wiki serán **dos sitios separados** que se referencian entre sí: juego → manual, guía y wiki; wiki → jugar, manual y guía.

El lector final quiere historia, lore, personalidad, curiosidades y misiones contadas de forma concisa pero detallada. No quiere rutas de sprites, IDs de código ni detalles de programación en el flujo de lectura.

## Objetivos

1. Publicar la wiki como sitio estático en `https://zabat-code.github.io/Braviestale-wiki/`.
2. Añadir las secciones `Guía` e `Historia` con contenido narrativo, no técnico.
3. Mantener `content/**` como única fuente de verdad; la base SQLite sigue siendo artefacto generado.
4. Añadir toggle ES/EN para interfaz y, progresivamente, para artículos.
5. Enlazar demo ↔ wiki y hacer que la guía de la demo pueda mantenerse desde una fuente editable.
6. Añadir un botón de donaciones con **PayPal.Me**, sin correo ni credenciales en el repositorio.
7. Mantener la edición local detrás de `WIKI_EDIT=1` + `X-Wiki-Token`; la versión pública no tendrá API de escritura.

## No objetivos y anti-objetivos

- No declarar canon nuevo. Los temas P18/P23/P15/P16/P17/P21/P22/P24 siguen **PENDIENTE**.
- No cerrar pendientes del autor, no reescribir `PENDIENTES_CANON`, no cambiar la doctrina vigente de cinco Dones por la histórica de seis.
- No regenerar sprites existentes, no repetir a Mira, no usar Pollinations. Imágenes nuevas solo WebP 720×1080 con alpha real y estilo Acuarela Braviestale.
- No incluir los ~1.789 cambios preexistentes de `btm-completo` en este trabajo.
- No reescribir historial de git.
- No meter correos, tokens, `client_secret`, claves de API ni rutas privadas en HTML, JSON ni Markdown publicado.
- No presentar contenido `NO CANON`/`PENDIENTE` como confirmado; sí publicarlo con su etiqueta de estado visible.
- No ads, no analítica con PII, no paywall.

## Restricciones

- `python3 scripts/build.py --check`, `python3 scripts/check_wiki.py`, `python3 scripts/update_docs_counts.py --check` y `python3 -m unittest discover -s tests` deben pasar.
- `check_wiki.py` prohíbe patrones técnicos en el cuerpo (`ID interno`, `Datos de código`, `dataweb.db::`, `/home/gerardo/`, etc.), párrafos o H2 repetidos y más del 30 % de etiquetas de uso único.
- `build.py` y `server.py` tienen listas de categorías separadas: `guia` e `historia` deben añadirse a ambas antes de crear `content/guia/` y `content/historia/`.
- Los spoilers solo se declaran con `<!-- spoiler -->` antes de un `##`. No se infieren por palabras.
- Commit/push solo en `Zabat-code/Braviestale-wiki` y **solo con permiso explícito**; los cambios en `Braviestale-demo` también requerirán permiso antes de pushear.

## Decisiones ya tomadas por el autor

- Fuente de contenido: **mixto juego + wiki**. Lo que no tenga evidencia se marca `PENDIENTE`.
- Detalles técnicos: **plegados al final de la ficha**, fuera del flujo de lectura.
- Spoilers en `Historia`: **aviso fijo y resumido arriba de la página**, con tonalidad visible; no se puede ocultar.
- Donaciones: **PayPal.Me**.
- Tono de referencia: `content/personajes-principales/mira.md` e `ysolda.md`.
- Guía de la demo de referencia: `https://zabat-code.github.io/Braviestale-demo/guia.html` (demo 1.8.5).

## Approaches considerados

### Publicación

1. **SPA actual servida por Python.** Descartado para público: depende de JS, no indexa bien, no tiene sitemap/canonical y expone superficie de servidor.
2. **Export estático desde la DB generada.** Elegido. `build.py` prepara la base y `scripts/export_static.py` genera `site/` con HTML por artículo, categoría, índice A-Z, búsqueda precargada, `sitemap.xml`, `robots.txt`, OpenGraph y JSON-LD. La SPA local se conserva para edición.
3. **Export estático desde Markdown directo.** Descartado: duplicaría el parser y podría desalinearse con `build.py --check`.

### Traducción

1. **Traducción automática en el navegador con API externa.** Descartado: necesita clave, rompe el modo estático, no es indexable y puede cambiar canon por mala traducción.
2. **Diccionario de UI + archivos bilingües versionados.** Elegido. Reutiliza el patrón de `docs/i18n.js` de la demo para botones y navegación; el cuerpo de artículos se guarda como `content/i18n/en/<slug>.md` con `translation_status`. Si no hay traducción, se muestra el español y una insignia «Traducción pendiente», nunca un texto inventado.
3. **Solo traducir la interfaz.** Descartado como objetivo final, pero válido como primera entrega si se decide escalar.

### Donaciones

1. **PayPal.Me.** Elegido por el autor. Enlace estático, sin correo en el código, sin secretos, sin script externo y fácil de traducir.
2. **PayPal Donate SDK con cuenta Business.** Descartado por ahora: exige cuenta Business y script externo; queda como opción futura cambiando una sola configuración.
3. **Ko-fi.** Descartado por ahora; se podría añadir como secondario sin cambiar el diseño.

## Diseño acordado

### 0. Política de estados publicados

Se publican **todos** los artículos, incluidos `HISTÓRICO`, `PROPUESTA`, `NO CANON` y `PENDIENTE`, con el estado visible en la cabecera y en la procedencia. No se ocultan del índice A-Z, de la búsqueda ni del `sitemap.xml`, porque la biblia debe poder verificarse. Lo que se sanitiza es contenido sensible (correos, tokens, rutas privadas), no el estado. Los ocho temas P18/P23/P15/P16/P17/P21/P22/P24 siguen marcados como `PENDIENTE`.

### 1. Contenido nuevo

- Nuevas categorías `guia` e `historia` en `CATEGORY_DEFAULTS` (`scripts/build.py`) y `ALLOWED_CATEGORIES` (`server.py`).
- `content/guia/`:
  - `indice.md`: puerta de entrada, enlaces internos y a la demo/manual.
  - `recorrido-demo.md`: adaptación sin IDs de `guia.html` (Aldenbrock → Ciudadela), con aviso de spoiler y enlace a la guía original.
  - `misiones-principales.md`: las 18 etapas de la campaña, en lenguaje de jugador.
  - `armas.md`: cómo obtener y elegir armas; enlaza a las páginas existentes de familias, sin repetirlas.
  - `companeros.md`: reclutamiento y afinidad; enlaza a `sistemas-juego/guia-companeros-afinidad.md`.
  - `romances.md`: reglas vigentes (>=80 afinidad y compañero activo; Wren sin pareja simultánea) y `PENDIENTE` donde las escenas no tienen llamador.
  - `secundarias.md`: gremio, tablón y arcos urbanos como contenido opcional.
- `content/historia/`:
  - `indice.md` con el banner fijo de spoilers.
  - Doce capítulos: Año Cero; Aldenbrock; Ciudadela; Ballenar/Rovena; Rovena/Wyndmere; Extenia; Pacífico y Gorrak; Quazelia; mundo abierto; Continente Olvidado; batalla final; despedida y epílogos.
  - Cada capítulo: resumen conciso, detalles verificables, procedencia al final y `PENDIENTE` explícito cuando haya contradicción (por ejemplo P12).
- Todas las fichas de personaje usan el esquema único de `scripts/character_schema.py`; los campos del grupo `registro` (`code_id`, `block`, `first_scene`, `interventions`, `dialog_color`) se pliegan al final junto con «Procedencia y datos técnicos», sin acordeones duplicados.
- En la SPA local el acordeón mantiene el detalle para curaduría. En el export público `export_static.py` sustituye IDs internos y rutas de archivo por etiquetas legibles («Guion de campaña», «Ficha de personaje»); no publica `/home/gerardo/`.
- Campo sin dato: «Información aún no disponible» en plantilla; campos contextuales se omiten.

### 2. Renderizado

- `app.js`:
  - `updateActiveNav()` reconoce `guia`, `historia`, `indice` y `biblia`.
  - `loadCategories()` muestra las doscategorías nuevas en el drawer.
  - Un único acordeón técnico al final de la ficha.
  - Banner de `Historia` insertado antes del contenido, con `position: sticky` bajo el header, accesible y no ocultable.
  - No reactivar `SPOILER_RE`; el marcador sigue siendo `<!-- spoiler -->`.
- `wiki.css`: estilos del banner (`wiki-spoiler-banner`) y del acordeón unificado.
- `index.html`: añadir enlaces `Guía`, `Historia`, `Jugar`, `Manual` y donación, todos traducibles y con `rel="noopener"` si abren otra pestaña.

### 3. Arquitectura de publicación

- `scripts/export_static.py` lee la DB generada y escribe `site/`:
  - `/index.html`, `/indice/index.html`, `/wiki/<slug>/index.html`, `/category/<slug>/index.html`, `/buscar/index.html`.
  - `/en/...` para artículos traducidos; `/es/...` opcional como alias canónico.
  - `sitemap.xml`, `robots.txt`, `404.html`, `.nojekyll`.
  - OpenGraph, canonical y `JSON-LD Article` por página.
- GitHub Actions en el repo wiki: `build → check → export → actions/upload-pages-artifact → actions/deploy-pages`. Sin subir `data/`, backups ni biblias pesadas.
- La SPA local sigue en `server.py` con modo solo lectura por defecto; la edición requiere `WIKI_EDIT=1` y token.
- CSP pública: `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'`. Con PayPal.Me no hace falta permitir `paypalobjects.com`.

### 4. i18n

- Wiki: nuevo `public/js/i18n.js` con el mismo patrón que la demo (`tr()`, `setPageLanguage()`, `?lang=en`, `localStorage`), ampliado con claves para `Guía`, `Historia`, donación, «Traducción pendiente» y el banner.
- Cuerpo: `content/i18n/en/<slug>.md` y campos `title_en`, `summary_en`, `translation_status` en la base/export.
- El autor eligió **todo traducido en la primera publicación**: se genera un par EN para cada artículo de `content/**`, se revisa contra el original y se marca `translation_status: reviewed`. CI exige cobertura 1:1 antes de habilitar el botón ES/EN público.
- Nunca se traduce automáticamente en tiempo de ejecución ni se inventa una traducción para cumplir el toggle. La generación es offline, versionada y revisable.

### 5. Enlaces cruzados y configuración compartida

Archivo `site-config.json` en cada repo con la misma forma:

```json
{
  "demo_url": "https://zabat-code.github.io/Braviestale-demo/",
  "wiki_url": "https://zabat-code.github.io/Braviestale-wiki/",
  "manual_url": "https://zabat-code.github.io/Braviestale-demo/manual.html",
  "guia_url": "https://zabat-code.github.io/Braviestale-demo/guia.html",
  "donations_url": "https://www.paypal.me/<HANDLE_PENDIENTE>"
}
```

El autor eligió dejar el handle como placeholder; el botón no se activa hasta sustituir ese valor.

- Demo: nav del index, `manual.html` y `guia.html` enlazan a la wiki; la sección «Cómo jugar» muestra Manual, Guía y Wiki como tarjetas.
- Wiki: header y portada enlazan a Jugar, Manual y Guía.
- `guia.html` pasa a generarse desde un Markdown editable con `tools/build_guia.py`, manteniendo el texto actual como base. El contenido canónico de la guía larga vive en la wiki; la guía de la demo queda como resumen jugable vinculado.
- Cada repo valida su propio `site-config.json` contra constantes fijas compartidas copiadas en ambos repos; no se hace checkout cruzado ni se necesitan permisos extra en Actions.

### 6. Donaciones, legal y confianza

- Botón «Apoya el proyecto ↗» / «Support the project ↗» que abre `donations_url` con `target="_blank" rel="noopener noreferrer"`.
- Decisión de diseño: botón destacado en la wiki y enlace discreto en el pie de la demo; `privacidad.html` y `terminos.html` existen en ambos sitios, en ES y EN, generados desde la misma plantilla.
- Texto corto, traducido: «Las donaciones apoyan el proyecto; no compran canon ni contenido exclusivo.»
- No se muestra el correo de PayPal en ningún archivo público. Si se usa cuenta Business más adelante, se cambia el valor por un enlace alojado de PayPal; no se pasa `client_secret` al front.
- Páginas estáticas `privacidad.html` y `terminos.html`: sin cuenta, sin analítica PII, derechos reservados, donaciones voluntarias y no reembolsables según PayPal.
- Antes de activar el botón: 2FA con app de autenticación, contraseña única larga y revisión de actividad en PayPal.

## Archivos principales a tocar

- Wiki: `scripts/build.py`, `scripts/check_wiki.py`, `scripts/update_docs_counts.py`, `scripts/export_static.py` (nuevo), `server.py`, `public/index.html`, `public/js/app.js`, `public/js/i18n.js` (nuevo), `public/css/wiki.css`, `content/guia/**`, `content/historia/**`, `content/i18n/**`, `tests/test_build.py`, `tests/test_server.py`, `README.md`, `HANDOFF.md`, `.github/workflows/wiki-ci.yml`, `.github/workflows/pages.yml` (nuevo), `site-config.json`.
- Demo: `docs/index.html`, `docs/manual.html`, `docs/guia.html`, `docs/i18n.js`, `docs/app.js`, `docs/lectura.css`, `docs/site-config.js` (nuevo), `tools/build_guia.py` (nuevo), `README.md`, `site-config.json`.

## Verificación

1. `python3 scripts/build.py --check`
2. `python3 scripts/check_wiki.py`
3. `python3 scripts/update_docs_counts.py --check`
4. `python3 -m unittest discover -s tests`
5. `python3 scripts/export_static.py --check` (si no difiere de lo publicado)
6. Navegador: `/wiki/<slug>`, `/category/historia`, `/en/wiki/<slug>`, portada y banner fijo.
7. Comprobar que el HTML público no contiene `@`, `/home/gerardo/`, `client_secret`, `token` ni IDs de código en el cuerpo.
8. Comprobar en demo y wiki que los cuatro enlaces (Jugar, Manual, Guía, Wiki) y el botón de donación apuntan a `site-config.json`.

## Lo que queda abierto

- Sustituir `<HANDLE_PENDIENTE>` por el enlace PayPal.Me real antes de activar el botón.
- Autorización para commit/push en ambos repositorios.

## Decisiones del diseño que puedes revisar

- Publicar todos los estados de canon con etiqueta visible en lugar de excluir los no confirmados.
- Sanitizar el acordeón técnico solo en el export público; conservarlo íntegro en la SPA local de edición.
- Validar `site-config.json` contra constantes fijas, sin checkout cruzado entre repos.
- Poner el botón de donación destacado en la wiki y discreto en el pie de la demo, con páginas legales en ambos sitios.
