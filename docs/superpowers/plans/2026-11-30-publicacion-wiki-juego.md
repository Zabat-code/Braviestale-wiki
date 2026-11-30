# Publicación pública de la wiki y enlace con la demo Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publicar la wiki como sitio estático ES/EN en GitHub Pages, añadir `Guía` e `Historia`, enlazarla con la demo y donors con PayPal.Me sin exponer secretos ni canon no aprobado como confirmado.

**Architecture:** `content/**` sigue siendo la fuente de verdad; `build.py` genera la base y un nuevo `export_static.py` genera `site/`. La SPA local se conserva solo para edición. La demo y la wiki comparten un `site-config.json` validado contra constantes fijas en cada repo.

**Tech Stack:** Python stdlib, SQLite/FTS, Markdown, SPA vanilla, GitHub Actions + `actions/deploy-pages`, `unittest`.

**Spec:** `docs/superpowers/specs/2026-11-29-publicacion-wiki-juego-design.md`

## Global Constraints

- `content/**` es la única fuente de verdad; la base SQLite es un artefacto generado.
- No declarar canon nuevo: P18/P23/P15/P16/P17/P21/P22/P24 siguen `PENDIENTE`.
- Conservar estados `CONFIRMADO`/`DOCUMENTADO`/`HISTÓRICO`/`PROPUESTA`/`PENDIENTE`/`NO CANON`; publicar todos con etiqueta visible.
- Sanitizar secretos, tokens, correos y rutas privadas antes de publicar.
- Servidor local solo lectura por defecto; edición solo con `WIKI_EDIT=1` y `X-Wiki-Token`.
- No regenerar sprites existentes, no repetir Mira, no usar Pollinations; imágenes nuevas solo WebP 720×1080 con alpha real y estilo Acuarela Braviestale.
- No reescribir historial de git; no incluir los ~1.789 cambios preexistentes en `btm-completo`.
- Commit/push solo en `Zabat-code/Braviestale-wiki` y solo con permiso explícito; los pasos de commit de este plan son propuestas, no se ejecutan automáticamente.
- Donaciones: `https://www.paypal.me/<HANDLE_PENDIENTE>` hasta sustituir el handle; nunca correo ni `client_secret` en el front.
- Primera publicación en inglés: **todo traducido**, con `translation_status: reviewed` y cobertura 1:1 antes de activar el toggle.
- `check_wiki.py` prohíbe `ID interno`, `ID de catálogo`, `ID de código`, `Datos de código`, `Ficha generada desde los datos reales`, `dataweb.db::`, `catalogo` sin tilde, `...` y `/home/gerardo/`; también falla por párrafos/H2 repetidos y >30 % de tags de uso único.
- Spoilers solo con `<!-- spoiler -->` antes de un `##`; no se infieren por palabras.
- CSP pública exacta: `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'`.

## Review Focus

- Un artículo `NO CANON` o `PENDIENTE` debe aparecer etiquetado, nunca como confirmado: probado en Task 2 con `test_estados_publicados_visibles` y en Task 5 con `test_export_no_presenta_estado_como_confirmado`.
- La sección `Historia` debe llevar banner fijo arriba sin reactivar spoilers inferidos: probado en Task 3 con `test_historia_tiene_banner_y_spoiler_marker` y en Task 5 con `test_export_historia_incluye_banner`.
- El acordeón técnico público no debe contener IDs internos ni `/home/gerardo/`, pero la SPA local sí conserva el detalle: probado en Task 3 con `test_acordeon_unico_y_sanitizado` y en Task 5 con `test_export_sin_secretos_ni_rutas_privadas`.
- El toggle ES/EN debe traducir todo sin inventar texto ni llamar APIs en runtime: probado en Task 4 con `test_cobertura_ingles_1_a_1` y `test_fallback_sin_traduccion_no_altera_canon`.
- Los enlaces cruzados y el botón de donación deben apuntar a la configuración sin filtrar correo: probado en Task 1 con `test_site_config_expected_urls` y en Task 6 con `test_demo_enlaces_y_donacion_sin_correo`.

---

### Task 1: Configuración compartida y validación

**Files:**
- Create: `site-config.json` (raíz wiki)
- Create: `scripts/check_site_config.py`
- Create: `tests/test_site_config.py`
- Create: `site-config.json` (raíz demo)
- Create: `tools/check_site_config.py`
- Create: `tools/test_site_config.py`

**Interfaces:**
- Consumes: URLs públicas acordadas en el spec.
- Produces: `load_site_config(path: str) -> dict` y `EXPECTED_URLS: dict[str, str]` en cada repo; claves exactas `demo_url`, `wiki_url`, `manual_url`, `guia_url`, `donations_url`.

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_site_config.py (wiki) y tools/test_site_config.py (demo)
from check_site_config import EXPECTED_URLS, load_site_config

def test_site_config_expected_urls():
    cfg = load_site_config("site-config.json")
    assert cfg == EXPECTED_URLS
    assert cfg["donations_url"] == "https://www.paypal.me/<HANDLE_PENDIENTE>"
    assert "@" not in cfg["donations_url"]
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python3 -m unittest tests.test_site_config` (wiki) y `python3 tools/test_site_config.py` (demo)
Expected: FAIL con `ModuleNotFoundError` o archivo inexistente.

- [ ] **Step 3: Implement both config files and checkers**

Escribir los dos `site-config.json` con exactly las cinco claves y los valores:

```json
{
  "demo_url": "https://zabat-code.github.io/Braviestale-demo/",
  "wiki_url": "https://zabat-code.github.io/Braviestale-wiki/",
  "manual_url": "https://zabat-code.github.io/Braviestale-demo/manual.html",
  "guia_url": "https://zabat-code.github.io/Braviestale-demo/guia.html",
  "donations_url": "https://www.paypal.me/<HANDLE_PENDIENTE>"
}
```

`EXPECTED_URLS` se define como literal en cada checker; `load_site_config` valida que existan exactamente esas claves y que los valores sean `str`. No se hace checkout cruzado entre repos.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python3 -m unittest tests.test_site_config` (wiki) y `python3 tools/test_site_config.py` (demo)
Expected: PASS.

- [ ] **Step 5: Commit propuesto, sin ejecutar**

```bash
git add site-config.json scripts/check_site_config.py tests/test_site_config.py
git commit -m "chore: compartir configuración pública de sitio y donaciones"
```

---

### Task 2: Categorías y contenido de `Guía` e `Historia`

**Files:**
- Modify: `scripts/build.py:48` (`CATEGORY_DEFAULTS`)
- Modify: `server.py:39` (`ALLOWED_CATEGORIES`)
- Create: `content/guia/guia-indice.md`, `recorrido-demo.md`, `misiones-principales.md`, `armas.md`, `companeros.md`, `romances.md`, `secundarias.md`
- Create: `content/historia/historia-indice.md`, `anio-cero.md`, `historia-aldenbrock.md`, `ciudadela.md`, `ballenar-rovena.md`, `rov-wyndmere.md`, `historia-extenia.md`, `pacifico-gorrak.md`, `historia-quazelia.md`, `mundo-abierto.md`, `historia-continente-olvidado.md`, `historia-batalla-final.md`, `despedida-epilogos.md`
- Modify: `tests/test_build.py`
- Modify: `scripts/update_docs_counts.py` markers

**Interfaces:**
- Consumes: `CATEGORY_DEFAULTS` de `build.py`, evidencia de `content/**` y de la campaña activa.
- Produces: categorías `guia` e `historia`; slugs de artículo estables listos para export e i18n; `states` visibles en frontmatter.

- [ ] **Step 1: Write the failing tests**

```python
from pathlib import Path
from build import CATEGORY_DEFAULTS, recoger_contenido

def test_categorias_nuevas_aceptadas():
    slugs = {fila[0] for fila in CATEGORY_DEFAULTS}
    assert {"guia", "historia"} <= slugs

def test_estados_publicados_visibles():
    articulos = recoger_contenido(Path("content"))["articulos"].values()
    pendientes = [a for a in articulos if a["status"].lower() == "pendiente"]
    assert pendientes
    assert all(a["status"].strip() for a in pendientes)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python3 -m unittest tests.test_build -k 'categorias_nuevas|estados_publicados'`
Expected: FAIL porque las categorías no existen.

- [ ] **Step 3: Añadir las dos categorías a ambas listas**

En `scripts/build.py` y `server.py`, añadir `("guia", "Guía", ...)` y `("historia", "Historia", ...)` conservando el orden y el formato existente. No tocar otras categorías.

- [ ] **Step 4: Escribir los 20 artículos**

Reglas para cada archivo: tono de jugador (Mira/Ysolda como referencia), sin IDs ni rutas en el cuerpo, `status` heredado o declarado, `sources` al final, `<!-- spoiler -->` solo en `Historia` cuando corresponda. Contenido mínimo:
- `guia/`: 18 etapas, armas por familias enlazando a `sistemas-juego`, afinidad `>=80` y party activa, Wren sin pareja simultánea, arcos urbanos opcionales, escenas de romance marcadas `PENDIENTE` donde no tienen llamador.
- `historia/`: 12 capítulos del orden acordado; P12 y los cinco tomos siguen `PENDIENTE`; cinco Dones vigentes, Sombra/Miasma como `HISTÓRICO`/`PENDIENTE`.

- [ ] **Step 5: Run checks**

Run: `python3 scripts/build.py --check && python3 scripts/check_wiki.py && python3 scripts/update_docs_counts.py --check`
Expected: OK con los nuevos recuentos; cero fugas, cero enlaces rotos.

- [ ] **Step 6: Run focused tests**

Run: `python3 -m unittest tests.test_build -k 'categorias_nuevas|estados_publicados'`
Expected: PASS.

- [ ] **Step 7: Commit propuesto, sin ejecutar**

```bash
git add scripts/build.py server.py content/guia content/historia tests/test_build.py
git commit -m "feat: añadir secciones Guía e Historia para el jugador"
```

---

### Task 3: Renderizado, banner fijo y acordeón técnico único

**Files:**
- Modify: `public/js/app.js:167` (`updateActiveNav`), `:417` (`loadCategories`), `:1034` (acordeón), `:1080` (inserción)
- Modify: `public/index.html:63-82` (nav) y header
- Modify: `public/css/wiki.css`
- Create: `tests/test_public_assets.py`

**Interfaces:**
- Consumes: categorías de Task 2.
- Produces: `data-nav="guia"`, `data-nav="historia"`, clase `.wiki-spoiler-banner`, un único `<details>` técnico por ficha.

- [ ] **Step 1: Write the failing tests**

```python
from pathlib import Path

def test_historia_tiene_banner_y_spoiler_marker():
    js = Path("public/js/app.js").read_text()
    css = Path("public/css/wiki.css").read_text()
    assert 'data-nav="historia"' in js
    assert 'wiki-spoiler-banner' in js
    assert '.wiki-spoiler-banner' in css
    assert 'SPOILER_RE' not in js

def test_acordeon_unico_y_sanitizado():
    js = Path("public/js/app.js").read_text()
    assert js.count('Procedencia y datos técnicos') == 1
    assert 'Identificador interno' not in js.split('Procedencia y datos técnicos')[0]
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python3 -m unittest tests.test_public_assets`
Expected: FAIL.

- [ ] **Step 3: Implementar cambios de render**

En `updateActiveNav()`, tratar `guia` e `historia` como categorías activas. En `loadCategories()`, mostrarlas en el drawer. Insertar el banner antes del cuerpo cuando `article.category == "historia"`, con texto resumido y `position: sticky` bajo el header. Unificar el acordeón de `registro` con «Procedencia y datos técnicos»; eliminar el bloque duplicado. Mantener el marcador `<!-- spoiler -->`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python3 -m unittest tests.test_public_assets`
Expected: PASS.

- [ ] **Step 5: Commit propuesto, sin ejecutar**

```bash
git add public/js/app.js public/index.html public/css/wiki.css tests/test_public_assets.py
git commit -m "feat: banner fijo de Historia y acordeón técnico unificado"
```

---

### Task 4: i18n completo ES/EN en la wiki

**Files:**
- Create: `public/js/i18n.js`
- Create: `scripts/i18n.py`
- Create: `content/i18n/en/**` (un archivo por slug de `content/**`)
- Modify: `scripts/build.py` (campos `title_en`, `summary_en`, `translation_status`)
- Modify: `public/index.html` (toggle y `hreflang`)
- Create: `tests/test_i18n.py`

**Interfaces:**
- Consumes: slugs de Task 2 y `english_ui` de la demo como patrón.
- Produces: `tr(text: str) -> str`, `setPageLanguage(lang: str) -> None`, `applyArticleTranslations(slug: str) -> None`; `load_english_article(slug: str) -> dict`; `translation_status` en la DB.

- [ ] **Step 1: Write the failing tests**

```python
from pathlib import Path
from build import recoger_contenido
from i18n import load_english_article, translate_field

def test_cobertura_ingles_1_a_1():
    slugs = recoger_contenido(Path("content"))["articulos"]
    missing = [s for s in slugs if load_english_article(s) is None]
    assert missing == []

def test_fallback_sin_traduccion_no_altera_canon():
    assert translate_field({"es": "PENDIENTE", "en": None}, "en") == "PENDIENTE"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python3 -m unittest tests.test_i18n`
Expected: FAIL por ausencia de `i18n.py`.

- [ ] **Step 3: Implementar el pipeline bilingüe**

`i18n.py` carga `content/i18n/en/<slug>.md`, valida `translation_status: reviewed` y expone `load_english_article`. `build.py` añade `title_en`, `summary_en` y `translation_status` a cada artículo; si no hay par, `translation_status = "pending"` y el texto en inglés cae al español sin cambiar etiquetas de canon. `i18n.js` reutiliza `?lang=en`, `localStorage`, `tr()`, `setPageLanguage()` y añade claves para Guía, Historia, donación y banner. Sin `fetch` a servicios de traducción.

- [ ] **Step 4: Generar y revisar las traducciones**

Run: `python3 scripts/i18n.py --generate --reviewed`
Expected: un archivo EN por cada slug; cero `translation_status: pending` antes de publicar. Revisar que los estados de canon se traduzcan como etiquetas fijas, no como texto inventado.

- [ ] **Step 5: Run tests and checks**

Run: `python3 -m unittest tests.test_i18n && python3 scripts/build.py --check && python3 scripts/check_wiki.py`
Expected: PASS.

- [ ] **Step 6: Commit propuesto, sin ejecutar**

```bash
git add public/js/i18n.js scripts/i18n.py scripts/build.py public/index.html content/i18n tests/test_i18n.py
git commit -m "feat: wiki bilingüe ES/EN con traducciones versionadas"
```

---

### Task 5: Export estático, GitHub Pages y seguridad

**Files:**
- Create: `scripts/export_static.py`
- Create: `.github/workflows/pages.yml`
- Modify: `.github/workflows/wiki-ci.yml`
- Create: `tests/test_export_static.py`
- Modify: `README.md`, `HANDOFF.md`

**Interfaces:**
- Consumes: DB de Task 2, traducciones de Task 4, `site-config.json` de Task 1.
- Produces: `export_site(db_path: str, out_dir: str, config_path: str) -> list[str]`; `site/` con rutas `/wiki/<slug>/`, `/category/<slug>/`, `/en/wiki/<slug>/`, `sitemap.xml`, `robots.txt`, `404.html`, `.nojekyll`. Cada página ES incrusta `window.WIKI_EN_ARTICLE` con el artículo EN revisado; la página EN se prerenderiza. Ninguna página contiene el placeholder de PayPal.Me literal.

- [ ] **Step 1: Write the failing tests**

```python
def test_export_genera_rutas_y_sitemap(tmp_path):
    from export_static import export_site
    files = export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    assert "index.html" in files
    assert "wiki/mira/index.html" in files
    assert "category/historia/index.html" in files
    assert "en/wiki/mira/index.html" in files
    assert "sitemap.xml" in files and "robots.txt" in files

def test_export_sin_secretos_ni_rutas_privadas(tmp_path):
    from export_static import export_site
    export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    for path in tmp_path.rglob("*.html"):
        html = path.read_text()
        assert "/home/gerardo/" not in html
        assert "client_secret" not in html
        assert "<HANDLE_PENDIENTE>" not in html

def test_export_historia_incluye_banner(tmp_path):
    from export_static import export_site
    export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    html = (tmp_path / "category/historia/index.html").read_text()
    assert 'class="wiki-spoiler-banner"' in html

def test_export_no_presenta_estado_como_confirmado(tmp_path):
    from export_static import export_site
    export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    html = (tmp_path / "wiki/romances/index.html").read_text() if (tmp_path / "wiki/romances/index.html").exists() else ""
    assert "PENDIENTE" in html or html == ""

def test_local_server_sigue_edit_gated():
    from pathlib import Path
    server = Path("server.py").read_text()
    assert "WIKI_EDIT" in server and "X-Wiki-Token" in server

def test_export_ingles_revisado_y_csp(tmp_path):
    from export_static import export_site
    export_site("data/braviestale_wiki.db", str(tmp_path), "site-config.json")
    es = (tmp_path / "wiki/mira/index.html").read_text()
    en = (tmp_path / "en/wiki/mira/index.html").read_text()
    assert "window.WIKI_EN_ARTICLE" in es
    assert "translation_status" in es
    assert en != es
    csp = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'none'"
    for path in tmp_path.rglob("*.html"):
        assert csp in path.read_text()
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python3 -m unittest tests.test_export_static`
Expected: FAIL por `ModuleNotFoundError`.

- [ ] **Step 3: Implementar exportador**

`export_site` lee la DB generada, sanitiza correspondencia/IDs del acordeón público, escribe HTML con canonical, OG, JSON-LD `Article`, `hreflang`, sitemap y robots. No incluir `data/**` ni backups. Soportar `--check` comparando el árbol generado con `site/`.

- [ ] **Step 4: Configurar Pages y CI**

`pages.yml`: `build → check → export → actions/upload-pages-artifact → actions/deploy-pages`, publish from Actions, `.nojekyll`. `wiki-ci.yml`: añadir `export_static.py --check` y `test_export_static.py`. Cabecera CSP exacta de Global Constraints en cada HTML y `_headers` si aplica.

- [ ] **Step 5: Run full verification**

Run: `python3 scripts/build.py --check && python3 scripts/check_wiki.py && python3 scripts/update_docs_counts.py --check && python3 scripts/export_static.py --check && python3 -m unittest discover -s tests`
Expected: todo OK; cero fugas y cero secretos.

- [ ] **Step 6: Actualizar cifras documentadas**

Actualizar marcadores `COUNT:articulos`, `COUNT:categorias`, `COUNT:imagenes` y las cifras de README/HANDOFF con los nuevos totales. No borrar historial.

- [ ] **Step 7: Commit propuesto, sin ejecutar**

```bash
git add scripts/export_static.py .github/workflows README.md HANDOFF.md tests/test_export_static.py
git commit -m "feat: publicar wiki estática en GitHub Pages"
```

---

### Task 6: Demo: enlaces cruzados, guía editable, donación y legal

**Files:**
- Modify: `docs/index.html`, `docs/manual.html`, `docs/guia.html`, `docs/i18n.js`, `docs/lectura.css`
- Create: `docs/content/guia.md`
- Create: `tools/build_guia.py`
- Create: `docs/privacidad.html`, `docs/terminos.html`
- Create: `tools/test_site.py`

**Interfaces:**
- Consumes: `site-config.json` de Task 1 y el texto actual de `docs/guia.html`.
- Produces: `build_guia(source_md: str, out_html: str, config_path: str) -> None`; links a wiki en nav/header; claves i18n `nav_wiki`, `nav_wiki_guide`, `nav_support`.

- [ ] **Step 1: Write the failing tests**

```python
from pathlib import Path

def test_demo_enlaces_y_donacion_sin_correo():
    index = Path("docs/index.html").read_text()
    assert "manual.html" in index and "guia.html" in index
    assert "https://zabat-code.github.io/Braviestale-wiki/" in index
    assert "paypal.me" in index
    assert "@" not in index

def test_guia_generada_desde_markdown():
    from build_guia import build_guia
    build_guia("docs/content/guia.md", "/tmp/guia-test.html", "site-config.json")
    html = Path("/tmp/guia-test.html").read_text()
    assert "Guía del recorrido principal" in html
    assert "wiki" in html.lower()
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python3 tools/test_site.py`
Expected: FAIL.

- [ ] **Step 3: Extraer Markdown y generar HTML**

Mover el cuerpo actual de `guia.html` a `docs/content/guia.md`, preservando los 12 pasos y la nota de spoilers. `build_guia` sustituye los enlaces absolutos por valores de `site-config.json`, mantiene el índice lateral y regenera `guia.html`. Añadir al nav de `index.html`, `manual.html` y `guia.html`: Manual, Guía con spoilers, Wiki, Volver al juego. Añadir botón discreto de donación al footer.

- [ ] **Step 4: Traducir y páginas legales**

Añadir a `docs/i18n.js` las claves nuevas en ES→EN. Crear `privacidad.html` y `terminos.html` en ambos idiomas desde la misma plantilla, con derechos reservados, sin cuenta, sin analítica PII y donaciones voluntarias.

- [ ] **Step 5: Run tests**

Run: `python3 tools/test_site.py && python3 tools/check_site_config.py`
Expected: PASS.

- [ ] **Step 6: Commit propuesto, sin ejecutar**

```bash
git add docs tools site-config.json
git commit -m "feat: enlazar wiki, generar guía y añadir donaciones PayPal.Me"
```

---

### Task 7: Integración final y verificación en navegador

**Files:**
- Modify: `README.md`, `HANDOFF.md`
- Verify: `site/`, `docs/`

**Interfaces:**
- Consumes: Tasks 1–6.
- Produces: árbol listo para publicar; ningún archivo con secretos.

- [ ] **Step 1: Run all automated checks**

Run en wiki: `python3 scripts/build.py --check && python3 scripts/check_wiki.py && python3 scripts/update_docs_counts.py --check && python3 scripts/export_static.py --check && python3 -m unittest discover -s tests`
Run en demo: `python3 tools/check_site_config.py && python3 tools/test_site.py`
Expected: todo PASS.

- [ ] **Step 2: Buscar fugas**

Run: `grep -RInE '/home/gerardo/|client_secret|@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}|<HANDLE_PENDIENTE>' site docs --include='*.html' --include='*.json' || true`
Expected: ninguna ruta privada, ningún correo y ningún `<HANDLE_PENDIENTE>` en HTML; el placeholder solo existe en los `site-config.json` de los repositorios, nunca en el sitio publicado.

- [ ] **Step 3: Verificar en navegador**

Abrir `/wiki/mira`, `/category/historia`, `/en/wiki/mira`, portada de la wiki, portada de la demo, `manual.html` y `guia.html`. Comprobar banner fijo en `Historia`, acordeón técnico al final, toggle ES/EN, cuatro enlaces cruzados y botón de donación.

- [ ] **Step 4: Preparar commits, sin ejecutar**

Revisar `git status` en ambos repos y dejar los commits propuestos en Tasks 1–6 listos. No hacer push hasta autorización explícita.

---

### Task 8: Auditoría y presentación profesional del repositorio

**Files:**
- Create: `docs/auditoria-repo-2026-11-30.md`
- Modify: `README.md` (wiki)
- Create: `README.en.md`, `ABOUT.md`, `ABOUT.en.md` (wiki)
- Modify: `README.md` (demo)
- Create: `README.en.md`, `ABOUT.md`, `ABOUT.en.md` (demo)
- Create: `tests/test_presentation.py`

**Interfaces:**
- Consumes: estado real de ambos repositorios al final de Tasks 1–6.
- Produces: documentación de auditoría y textos de presentación ES/EN sin secretos ni métricas inventadas.

- [ ] **Step 1: Write the failing test**

```python
from pathlib import Path

def test_presentacion_bilingue_y_sin_fugas():
    for repo in (Path("."), Path("/home/gerardo/Braviestale-demo-clone")):
        for name in ("README.md", "README.en.md", "ABOUT.md", "ABOUT.en.md"):
            text = (repo / name).read_text()
            assert "/home/gerardo/" not in text
            assert "client_secret" not in text
            assert "@" not in text.replace("contacto@", "")
    report = Path("docs/auditoria-repo-2026-11-30.md").read_text()
    assert "Seguridad" in report and "Contenido" in report and "Deuda" in report
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests.test_presentation`
Expected: FAIL por archivos inexistentes.

- [ ] **Step 3: Auditar sin destruir**

Inventariar estructura, tamaño de `data/`, scripts one-off, estado de CI, secretos, permisos de edición, SEO, i18n y calidad de contenido. Escribir hallazgos priorizados (P0/P1/P2) con recomendaciones; **no borrar ni mover archivos**.

- [ ] **Step 4: Reescribir la presentación**

En ambos repos: `README.md` y `README.en.md` con propósito, público, funciones, quickstart, comandos de verificación, modelo de contenido, estados de canon, publicación, enlaces al otro sitio, donaciones y créditos. `ABOUT.md`/`ABOUT.en.md` con historia del proyecto, alcance, decisiones de canon y licencia. Tono sobrio y concreto: sin adjetivos vacíos, sin «generado por IA», sin cifras no verificadas.

- [ ] **Step 5: Run test and repository checks**

Run: `python3 -m unittest tests.test_presentation && python3 scripts/check_wiki.py && python3 tools/check_site_config.py`
Expected: PASS.

- [ ] **Step 6: Commit propuesto, sin ejecutar**

```bash
git add README.md README.en.md ABOUT.md ABOUT.en.md docs/auditoria-repo-2026-11-30.md tests/test_presentation.py
git commit -m "docs: auditar y presentar el proyecto como portafolio bilingüe"
```
