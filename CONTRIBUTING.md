# Cómo contribuir

Todo el contenido se edita como texto en `content/<categoria>/<slug>.md`.
La base `data/braviestale_wiki.db` es un artefacto generado: no se edita a mano
y el editor del servidor escribe ambos sitios para que un `build` no pierda
cambios.

## Flujo

1. Crea una rama o copia de trabajo; no reescribas historial ni hagas push sin
   autorización expresa.
2. Edita `content/*.md` respetando [`STYLE.md`](STYLE.md): frontmatter con
   `title`, `subtitle`, `category`, `summary`, `tags`, `image`, `status`,
   `sources`, `internal_id`, `review_note` e `infobox`; el cuerpo Markdown va
   después de la segunda línea `---`.
3. Reconstruye y verifica:

   ```bash
   python3 scripts/build.py
   python3 scripts/build.py --check
   python3 scripts/check_wiki.py
   python3 -m unittest discover -s tests
   python3 scripts/update_docs_counts.py
   ```

   `build.py` es idempotente y aplica `scripts/migrations/*.py` en orden.
   Los tests usan un puerto efímero y copias temporales de la base y de
   `content/`; nunca tocan los archivos publicados.
4. Revisa el diff: ni fugas internas, ni canon redefinido, ni imágenes rotas.

## Normas duras

- **No inventar canon.** Cada dato nuevo procede de `game/…`, `docs/…` o de un
  registro autoral citado. Un dato implementado no es canon ratificado. En
  duda: `PENDIENTE`/`PROPUESTA` con nota, nunca afirmación enciclopédica.
- **No redefinir el canon publicado** el 28-11-2026 (cinco Dones y el ciclo de
  las almas; orden de tres fases de la batalla final). Las correcciones van al
  registro autoral, no a una reescritura silenciosa.
- **No regenerar sprites ni ilustraciones existentes.** No se usan
  Pollinations ni proveedores externos. Para una imagen dudosa, pon `image: ""`
  y deja que aparezca «Sin ilustración». Las nuevas imágenes son WebP con
  alpha y miniaturas de 256 px.
- **No ejecutar** `scripts/extract_braviestale.py`: recrea la base y destruye
  contenido. Los scripts históricos con fecha son migraciones, no ingestas.
- **No publicar secretos**: nada de rutas locales, correos, tokens ni claves en
  artículos, tests o documentación (`data/.token` está fuera del repo).
- La biblia (`data/braviestale-biblia.sqlite`) es un artefacto separado,
  gestionado por `scripts/biblia.py`; no se mezcla con los artículos.

La licencia es de **todos los derechos reservados**; véase
[`LICENSE.md`](LICENSE.md). No redistribuyas ni uses el contenido con fines
comerciales sin autorización expresa de Gerardo.
