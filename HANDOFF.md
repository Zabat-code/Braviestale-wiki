# HANDOFF — Braviestale Wiki (para el siguiente agente)

> Documento de retoma. Léelo completo antes de tocar nada. No depende de ninguna
> conversación previa. Si algo contradice este archivo, el código manda.

---

## 0. TL;DR

- Proyecto: wiki local estilo Fandom para el juego **Braviestale** (`btm/jh`).
- Ruta: `/home/gerardo/Desktop/braviestale-wiki`
- Base: `data/braviestale_wiki.db` (SQLite + FTS5) · **431 artículos**, 7 categorías.
- Levantar: `./start.sh` o `python3 server.py` → `http://localhost:8080`.
- Fuente canónica del juego (solo **lectura**): `/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh`
- Historial detallado de la expansión: `~/.hermes/documentacion/braviestale-wiki/EXPANSION-20261124.md`
- Convención: **no inventar canon**. Todo dato nuevo debe venir de un archivo del juego
  y citarse. Ver §4.

---

## 1. Estructura del proyecto

```
braviestale-wiki/
├── data/braviestale_wiki.db        # SQLite: categories, articles, articles_fts (FTS5)
├── data/borrados-manifiesto.json   # filas eliminadas (recuperables)
├── public/                         # frontend (Tailwind + Lucide + Marked.js)
│   ├── index.html  js/app.js  css/wiki.css
│   └── assets/avatars/{personajes,enemies}/   # retratos y sprites (.webp/.png)
├── scripts/                        # 23 scripts idempotentes (ver §5)
├── server.py                       # HTTP + API REST (puerto 8080)
├── start.sh
├── README.md                       # documentación técnica + handoff original
└── HANDOFF.md                      # este archivo
```

### API
`GET /api/stats` · `GET /api/categories` · `GET /api/articles?category=&limit=` ·
`GET /api/articles/{slug}` · `GET /api/search?q=` · `POST /api/articles`

Rutas front: `#/` , `#/wiki/<slug>` , `#/category/<slug>` , `#/indice`.

---

## 2. Fuentes canónicas del juego (lectura única)

| Fuente | Contenido |
|---|---|
| `jh/docs/arte/canon_personajes/*.md` | 59 fichas: personalidad, voz, relaciones, arco |
| `jh/game/.../wiki/verificada/personajes/*.md` | 84 fichas con citas textuales + SHA por archivo |
| `jh/game/data/enemigos.json` | 44 enemigos: stats, job, elemento, afin, drops, zona, oro |
| `jh/game/data/enemigos_postdemo.json` | 41 enemigos postdemo + `arte[*].nota_kael` |
| `jh/game/data/historias_postdemo.json` | 166 habitantes postdemo (oficio, frases, arcos, reparto) |
| `jh/game/data/armas_sistema.json` | 6 familias × 10 niveles × 3 variantes |
| `jh/game/data/estados_tooltips.json` | descripciones de estados |
| `jh/game/13_bestiario.rpy` | `BESTIARIO_FLAVOR`, `ZONA_BESTIARIO`, `JOB_BESTIARIO`, `AFIN_BESTIARIO` |
| `jh/game/17_magia.rpy` · `15_tecnicas_combinadas.rpy` | magias, definitivas, combos |
| `jh/game/64_campana_estado.rpy` | `CAMPANA_ORDEN` (18 etapas) |
| `jh/game/32_irene_gremio.rpy` · `70_postgame_veltes.rpy` · `84_encargos_enanos_cueva.rpy` · `60_secta_morwena.rpy` | lore/sistemas |
| `jh/docs/ajustes_objetos_dones_20261013/CAMBIOS.md` | botica, bonos de Don |
| `jh_worldbuilding_lore_enemigos.md` (raíz de Braviestale) | ideas de worldbuilding (**propuesta, no canon ratificado**) |

---

## 3. Estado actual (2026-11-24)

Tras `scripts/organizar_wiki_20261124.py` la taxonomía está repartida por tipo de
entrada; los slugs y el estilo visual no cambiaron. `facciones-reinos` se dividió en
`regiones` y `facciones` (el frontend redirige el enlace antiguo), y los sistemas
salieron de `lore-mundo`.

| Categoría | Artículos | Contenido |
|---|---|---|
| personajes-principales | 8 | Los ocho compañeros |
| personajes-secundarios | 251 | Habitantes y NPCs |
| bestiario-enemigos | 125 | Enemigos y jefes |
| regiones | 10 | Países y ciudades |
| facciones | 7 | Gobiernos, gremios y pueblos |
| sistemas-juego | 21 | Magia, armas, objetos, progresión, música, campaña, guía de compañeros… |
| lore-mundo | 9 | Cosmogonía, Dones, Miasma, templos, cronología |
| **Total** | **431** | +1 artículo: `guia-companeros-afinidad` (2026-11-25) |

- FTS: 431 filas, sin duplicados; 0 imágenes rotas.
- Respaldo previo al reorden: `data/backups/braviestale_wiki.db.pre-organizacion`.
- Frontend: índice A–Z (`#/indice`), filtros por inicial y etiqueta dentro de cada
  categoría, y carga completa de artículos para enlaces cruzados (antes se cortaba en 300).
- Fichas de los ocho compañeros: pestañas sustituidas por acordeones `<details>`
  (Biografía cerrada por spoilers; Personalidad y Detalles abiertos; Curiosidades
  solo si hay contenido). El infobox ya no repite el nombre sobre la imagen: el
  color pasó a ser un filete superior.
- `enriquecer_fichas_20261125.py` añadió a las 8 fichas tema/arquetipo, arco,
  padres (solo los explícitos), arma y las 3 estadísticas que más suben de 1 a 100,
  con cita de `docs/arte/canon_personajes/*.md` y `game/data/progresion_ff4_jh.json`.
  No se asignó zodiaco: no aparece en las fuentes revisadas. Respaldo:
  `data/backups/braviestale_wiki.db.pre-fichas-20261125`.
- `anadir_guia_companeros_20261125.py` creó `guia-companeros-afinidad` (reclutamiento,
  afinidad 0-100, habilidades, romance y los seis arcos) y amplió las fichas de
  Mira, Dorian, Theron, Wren, Elyra y Sable con «Cómo se une / cómo crece su vínculo /
  su historia», todo citado desde `game/*.rpy` y `docs/*.md`. Las secciones llevan
  marcadores para poder reejecutar el script sin duplicarlas. Respaldo:
  `data/backups/braviestale_wiki.db.pre-guia-companeros-20261125`.
- Imágenes: 49 generadas por IA (marcadas «Generado por IA (no canónico)» en el infobox),
  resto son sprites reales del juego copiados a `public/assets/avatars/`.

---

## 4. Convención de contenido (IMPORTANTE)

1. **No inventar**: cada dato debe proceder de un archivo del juego y citarse (`game/...` o
   `docs/...`). La wiki distingue **canon confirmado en código** de **propuesta de worldbuilding**.
2. **Nunca sustituir una ficha canónica** por otra fuente sin marcar la contradicción.
3. **Imágenes**: solo asignar `image_path` si el archivo **existe**. Sin heurísticas laxas
   (un tiburón no es un gladiador). Mejor `NULL` que una imagen equivocada.
4. **FTS**: todo `UPDATE` de `articles` exige reconstruir la fila de `articles_fts`.
   Verificar: `SELECT COUNT(*) FROM articles_fts` == artículos, y sin slugs repetidos.
5. **Idempotencia**: los scripts usan `INSERT OR REPLACE` + rebuild de FTS. No ejecutar
   `extract_braviestale.py` salvo que se quiera recrear la base (destruye contenido).
6. **Borrados**: requieren decisión explícita del usuario. Los ya aplicados se registraron en
   `data/borrados-manifiesto.json`.
7. **Estilo visual** (del autor): anime pictórico/acuarela, **cuerpo completo**, **fondo
   transparente**, **no realista/3D**, sin marca de agua.

---

## 5. Scripts y orden de ejecución

```bash
cd /home/gerardo/Desktop/braviestale-wiki/scripts
python3 extract_braviestale.py        # SOLO recreación inicial (destruye)
python3 enrich_characters.py         # citas/colores
python3 load_regions.py              # regiones y facciones
python3 add_missing_characters.py    # NPCs verificados
python3 merge_canon_characters.py     # secciones canónicas ausentes
python3 add_game_enemies.py          # enemigos.json real
python3 fix_enemy_subtitles.py       # normaliza títulos/zonas
python3 add_postdemo_enemies.py      # enemigos postdemo
python3 add_lore_entries.py          # lore/sistemas
python3 add_relations_index.py       # índice de relaciones
python3 add_postdemo_characters.py   # 166 habitantes postdemo
python3 add_armas_familias.py        # armas
python3 add_system_entries.py        # campaña/estados/objetos
python3 add_magic_entries.py         # magias y combos
python3 add_endings_entry.py         # finales y epílogos
python3 enrich_postdemo.py           # escenas, compañeros, sprites
python3 link_images.py               # sprites -> fichas sin retrato
python3 gen_image_prompts.py         # prompts de imagen
python3 gen_pollinations.py          # genera pendientes (gratis, retry anti-cupo)
python3 reintentar_imgs.py           # reintenta fallos
python3 assign_generated_images.py   # monta y marca procedencia
python3 merge_duplicates.py          # fusiona duplicados confirmados
python3 organizar_wiki_20261124.py   # reordena categorías + progresión/música (idempotente)
python3 enriquecer_fichas_20261125.py # fichas de los 8 compañeros (idempotente)
python3 anadir_guia_companeros_20261125.py # guía + 6 fichas (idempotente)
```

Imágenes (post-proceso): `postproceso_imagenes.py` (flood fill + islas), `limpiar_final.py`
(bordes/halos), `descripciones_imgs.py` (textos por criatura).

---

## 6. Pendiente conocido (posibles siguientes pasos)

- **Regenerar con ChatGPT** las imágenes que el autor no apruebe: la cuenta Free recorta el
  cupo diario (~1:32 PM). Requiere su sesión en Brave + relay de Playwriter
  (`playwriter-personal serve --host 127.0.0.1`, sesión con `--browser install:Brave:<key>`).
- ✅ Progresión numérica documentada en `progresion-niveles` (2026-11-24).
- ✅ Inventario de música/ambientes/efectos en `musica-y-temas` (2026-11-24).
- **`data/repertorio_20261011.json`**, `danques_en.json` y catálogos `*_en` (versión inglesa) sin integrar.
- **Partituras `.mid`**: inventario de pistas OGG ya cubierto; los `.mid` siguen fuera de la wiki.
- **Grafo visual** de relaciones (el índice ya es parseable para D3/vis.js).

---

## 7. Trampas ya descubiertas (no repetir)

1. `os.path.exists('public' + p)` → ruta rota: usa `os.path.join('public', p.lstrip('/'))`.
2. Coincidencias parciales de sprites asignan arte equivocado: solo stems exactos.
3. Normalizar `_`→`-` rompe `dev_ph_*`: claves crudas y variantes.
4. El fondo de los generadores rara vez es blanco puro: el key por distancia falla; usa
   flood-fill (`convert ... -draw "matte x,y floodfill"`).
5. Los `image_path` heredados pueden apuntar a extensiones inexistentes: comprueba existencia
   real, no solo `IS NOT NULL`.
6. El frontend aplana el canal alfa al visualizar: verifica transparencia con PIL/numpy, no a ojo.

---

## 8. Verificación rápida post-trabajo

```bash
cd /home/gerardo/Desktop/braviestale-wiki && python3 - <<'EOF'
import sqlite3, os
con=sqlite3.connect('data/braviestale_wiki.db'); cur=con.cursor()
tot=cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
fts=cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
dup=cur.execute("SELECT COUNT(*) FROM (SELECT slug FROM articles GROUP BY slug HAVING COUNT(*)>1)").fetchone()[0]
fdup=cur.execute("SELECT COUNT(*) FROM (SELECT slug FROM articles_fts GROUP BY slug HAVING COUNT(*)>1)").fetchone()[0]
rotas=sum(1 for s,p in cur.execute("SELECT slug,image_path FROM articles WHERE image_path IS NOT NULL")
          if not os.path.exists(os.path.join('public', p.lstrip('/'))))
print(f"articulos={tot} fts={fts} dup={dup} fdup={fdup} rotas={rotas}")
EOF
```

Objetivo: `dup=0`, `fdup=0`, `rotas=0`, `fts==articulos`.
