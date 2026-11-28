# HANDOFF — Braviestale Wiki (para el siguiente agente)

> Documento de retoma. Léelo completo antes de tocar nada. No depende de ninguna
> conversación previa. Si algo contradice este archivo, el código manda.

---

## 0. TL;DR

- Proyecto: wiki local estilo Fandom para el juego **Braviestale** (`btm/jh`).
- Ruta: `.`
- Base: `data/braviestale_wiki.db` (SQLite + FTS5) · **432 artículos**, 7 categorías, más las tablas `bible_*` de la biblia única (2026-11-28).
- Levantar: `./start.sh` o `python3 server.py` → `http://localhost:8080`.
- Biblia única: `scripts/biblia.py` (ingesta, búsqueda, exportación) y la ruta `#/biblia`. Ver §README «Biblia única».
- Fuente canónica del juego (solo **lectura**): `repositorio-btm/jh`
- Historial detallado de la expansión: `~/.hermes/documentacion/braviestale-wiki/EXPANSION-20261124.md`
- Convención: **no inventar canon**. Todo dato nuevo debe venir de un archivo del juego
  y citarse. Ver §4.

---

## 1. Estructura del proyecto

```
braviestale-wiki/
├── data/braviestale_wiki.db        # SQLite: articles + articles_fts + bible_items/sources/fts
├── data/borrados-manifiesto.json   # filas eliminadas (recuperables)
├── data/biblia-publica.sqlite      # exportación generada, ignorada por Git
├── public/                         # frontend (Tailwind + Lucide + Marked.js)
│   ├── index.html  js/app.js  css/wiki.css
│   └── assets/avatars/{personajes,enemies}/   # retratos y sprites (.webp/.png)
├── scripts/                        # 36 scripts .py, la mayoría idempotentes (ver §5)
├── server.py                       # HTTP + API REST (puerto 8080)
├── start.sh
├── README.md                       # documentación técnica + handoff original
└── HANDOFF.md                      # este archivo
```

### API
`GET /api/stats` · `GET /api/categories` · `GET /api/articles?category=&limit=` ·
`GET /api/articles/{slug}` · `GET /api/search?q=` · `POST /api/articles` ·
`GET /api/biblia/stats` · `GET /api/biblia/search?q=&status=` · `GET /api/biblia/item?id=`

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

## 3. Estado actual (2026-11-27)

Tras `scripts/organizar_wiki_20261124.py` la taxonomía está repartida por tipo de
entrada; los slugs y el estilo visual no cambiaron. `facciones-reinos` se dividió en
`regiones` y `facciones` (el frontend redirige el enlace antiguo), y los sistemas
salieron de `lore-mundo`. El 27 se consolidaron los duplicados de personaje y se
añadieron 4 fichas citadas: el total bajó de 431 a 425 y luego subió a 430.

| Categoría | Artículos | Contenido |
|---|---|---|
| personajes-principales | 8 | Los ocho compañeros |
| personajes-secundarios | 248 | Habitantes y NPCs (tras la fusión de 29 slugs) |
| bestiario-enemigos | 126 | Enemigos y jefes (+`lucyfer`) |
| regiones | 10 | Países y ciudades |
| facciones | 7 | Gobiernos, gremios y pueblos |
| sistemas-juego | 22 | Magia, armas, objetos, progresión, música, campaña, guía de compañeros, cumpleaños… |
| lore-mundo | 9 | Cosmogonía, Dones, Miasma, templos, cronología |
| **Total** | **430** | 425 tras la fusión + 4 fichas de canon + `cumpleanos-19-y-reunion` |

- FTS: 430 filas, sin duplicados de slug ni de título; 0 imágenes rotas.
- `enriquecer_biografias_arcos_20261127.py` añadió a **las 259 fichas de
  personaje** una sección marcada `<!-- BIO-ARCOS-20261127 -->` con biografía
  y detalles útiles (nombre en juego, oficio, zona, nodo, personalidad,
  frases, gustos textuales, arcos) para los 166 habitantes postdemo; citas
  textuales con archivo y línea para 89 fichas verificadas; y síntesis
  canónica para 4. Los 11 títulos con alias (`sabio-aldous`, `capitana-ree`…)
  se resolvieron por el ID de código. Respaldo:
  `data/backups/braviestale_wiki.db.pre-biografias-20261127`. Verificación en su
  momento: artículos=431, fts=431, duplicados=0, rotas=0, 259 fichas marcadas
  (253 tras la fusión de duplicados).
- `anadir_personajes_wiki_lore_20261127.py` dio de alta 23 fichas desde
  `docs/wiki_lore/personajes/`. `fusionar_duplicados_wiki_lore_20261127.py`
  las consolidó junto con 6 pares preexistentes: **29 slugs fusionados**,
  1 enlace interno reescrito, 425 artículos. Respaldo:
  `data/backups/braviestale_wiki.db.pre-fusion-wiki-lore-20261127`. Cada borrado
  está en `data/borrados-manifiesto.json` (31 entradas). El alta se hizo
  idempotente por alias, de modo que un rerun da `creados=0`.
- `anadir_canon_confirmado_20261127.py` anexó a **21 fichas** una sección
  `<!-- CANON-CONFIRMADO-20261127 -->` con autoridad y cita explícitas, y creó
  4 fichas nuevas: `maque`, `guardia-muralla`, `guardia-coliseo-izq`, `lucyfer`.
  Respaldo: `data/backups/braviestale_wiki.db.pre-canon-confirmado-20261127`.
  Verificación tras esa pasada: artículos=429, fts=429, canon=25. Rerun: 0 cambios.
- `anadir_convivencia_cumpleanos_20261127.py` añadió convivencia y atuendos de
  descanso a 7 compañeros (`mira`, `wren`, `theron`, `dorian`, `kael`, `sable`,
  `elyra`), el coste de dos cuerpos por el Miasma a `destigio` y creó
  `cumpleanos-19-y-reunion`. Respaldo:
  `data/backups/braviestale_wiki.db.pre-convivencia-cumpleanos-20261127`.
  Verificación final: artículos=430, fts=430, dup=0, fdup=0, títulos_dup=0,
  rotas=0, bio=253, canon=25, fusionadas=23, convivencia=8, miasma=1. Rerun: 0 cambios.
- `anadir_vecinos_arte_autoridad_20261127.py` anexó a **90 fichas** la sección
  `<!-- VECINOS-AUTORIDAD-20261127 -->` con cuatro apartados explícitos
  (CONFIRMADO / PROPUESTA / HISTÓRICO / NO CANON), cada dato con ruta `docs/wiki_lore/...`
  y línea. Abarca los 79 registros de `sistemas/vecinos_arte_20261031.md` (arte
  provisional; piloto de Federica), tres religiosos y la política de guardias de
  `sistemas/guardias_y_arte_20261031.md`, 15 vecinos con charla diaria parcial de
  `analisis/matriz_npc_y_dialogos_20261031.md`, Brígida/termas, Greta/Coral/Miro/Orin y
  los dos habitantes restantes de la mina de `CANON_CONFIRMADO.md:74`. Respaldo:
  `data/backups/braviestale_wiki.db.pre-vecinos-autoridad-20261127`. Rerun: 0 cambios.
  Verificación final: artículos=430, fts=430, dup=0, fdup=0, títulos_dup=0, rotas=0,
  desajuste de contenido FTS=0, marcados=90; canon=25, convivencia=8, bio=253.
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
3. **Autoridad**: separar siempre **CONFIRMADO POR EL AUTOR**, **PROPUESTA**,
   **HISTÓRICO** y **NO CANON**, con la ruta `docs/...` o `dataweb.db` en la cita.
   Un dato del código o un borrador no se convierte en canon por estar implementado.
   Ejemplos de no canon: «Mira/dulces», «Sable/sushi», «Wren/fantasmas».
4. **Imágenes**: solo asignar `image_path` si el archivo **existe**. Sin heurísticas laxas
   (un tiburón no es un gladiador). Mejor `NULL` que una imagen equivocada.
5. **FTS**: todo `UPDATE` de `articles` exige reconstruir la fila de `articles_fts`.
   Verificar: `SELECT COUNT(*) FROM articles_fts` == artículos, y sin slugs repetidos.
6. **Idempotencia**: los scripts usan marcadores, `INSERT OR REPLACE` o alias + rebuild
   de FTS. No ejecutar `extract_braviestale.py` salvo que se quiera recrear la base
   (destruye contenido).
7. **Borrados**: requieren decisión explícita del usuario, salvo la fusión de duplicados
   documentada el 2026-11-27. Todo lo eliminado está en `data/borrados-manifiesto.json`.
8. **Estilo visual** (del autor): anime pictórico/acuarela, **cuerpo completo**, **fondo
   transparente**, **no realista/3D**, sin marca de agua. Un solo acento por clip y
   Bosque Gris sobre papel neutro; sin micrograno, punteado ni contornos vectoriales
   sobre los personajes.

---

## 5. Scripts y orden de ejecución

```bash
cd scripts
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
python3 gen_pollinations.py          # DESACTIVADO: Pollinations rechazado por el autor (baja calidad)
python3 reintentar_imgs.py           # reintenta fallos
python3 assign_generated_images.py   # monta y marca procedencia
python3 merge_duplicates.py          # fusiona duplicados confirmados
python3 organizar_wiki_20261124.py   # reordena categorías + progresión/música (idempotente)
python3 enriquecer_fichas_20261125.py # fichas de los 8 compañeros (idempotente)
python3 anadir_guia_companeros_20261125.py # guía + 6 fichas (idempotente)
python3 enriquecer_biografias_arcos_20261127.py # biografías, gustos y arcos de 259 personajes (idempotente)
python3 anadir_personajes_wiki_lore_20261127.py  # alta desde wiki_lore/personajes (idempotente por alias)
python3 fusionar_duplicados_wiki_lore_20261127.py # consolida 29 slugs + enlaces (idempotente)
python3 anadir_canon_confirmado_20261127.py      # canon/propuesta/histórico citados + 4 fichas (idempotente)
python3 anadir_convivencia_cumpleanos_20261127.py # convivencia, atuendos y cumpleaños (idempotente)
python3 anadir_vecinos_arte_autoridad_20261127.py # vecinos/arte/charla con autoridades separadas (idempotente)
```

Imágenes (post-proceso): `postproceso_imagenes.py` (flood fill + islas), `limpiar_final.py`
(bordes/halos), `descripciones_imgs.py` (textos por criatura).

---

## 6. Pendiente conocido (posibles siguientes pasos)

- **Arte congelado**: el autor descartó Pollinations (baja calidad; las opciones decentes
  piden login/pago) y ChatGPT para dibujos. La línea de cron quedó **comentada**. No
  reactivar ningún backend sin autorización nueva. La cola `cola_imagenes.txt` (149
  personajes con marcador) sigue en
  `Arte_Nuevo_Mira_Kael/`; el orden acordado es personajes →
  enemigos → ojos. No instalar nada en `game/`.
- **Wiki**: seguir en bucle con arcos/gustos/detalles citables, consistencia FTS e
  imágenes ya existentes; sin commit, push ni publicación sin permiso explícito.
- **Ojos**: tema diferido al final; no usar ChatGPT para ellos.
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
cd . && python3 - <<'EOF'
import sqlite3, os
con=sqlite3.connect('data/braviestale_wiki.db'); cur=con.cursor()
tot=cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
fts=cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
dup=cur.execute("SELECT COUNT(*) FROM (SELECT slug FROM articles GROUP BY slug HAVING COUNT(*)>1)").fetchone()[0]
fdup=cur.execute("SELECT COUNT(*) FROM (SELECT slug FROM articles_fts GROUP BY slug HAVING COUNT(*)>1)").fetchone()[0]
tdup=cur.execute("SELECT COUNT(*) FROM (SELECT title FROM articles GROUP BY title HAVING COUNT(*)>1)").fetchone()[0]
rotas=sum(1 for s,p in cur.execute("SELECT slug,image_path FROM articles WHERE image_path IS NOT NULL AND image_path<>''")
          if not os.path.exists(os.path.join('public', p.lstrip('/'))))
canon=cur.execute("SELECT COUNT(*) FROM articles WHERE content_markdown LIKE '%CANON-CONFIRMADO-20261127%'").fetchone()[0]
print(f"articulos={tot} fts={fts} dup={dup} fdup={fdup} titulos_dup={tdup} rotas={rotas} canon={canon}")
EOF
```

Objetivo (2026-11-27): `articulos=430 fts=430 dup=0 fdup=0 titulos_dup=0 rotas=0 canon=25`.
Tras la última pasada añadir también `vecinos_autoridad=90` (marker
`VECINOS-AUTORIDAD-20261127`); se recomienda comparar contenido FTS con `IS NOT` porque
`NULL` y cadena vacía no son el mismo valor en SQLite.

Limpieza 2026-11-27 (sesión autónoma): `scripts/deduplicar_biografias_vecinos_20261127.py`
quitó 332 bloques `## Biografía y detalles útiles` repetidos en 166 fichas;
conserva la última copia (la que lleva `VECINOS-AUTORIDAD-20261127`). Respaldo
`data/backups/braviestale_wiki.db.pre-dedup-biografias-20261127`. Rerun: 0 cambios.
Verificado: `articulos=430 fts=430 dup=0 fdup=0 titulos_dup=0 rotas=0`,
`vecinos_autoridad=90`, 0 fichas con bloques duplicados.

Smoke test de API (servidor levantado solo para la prueba y detenido):
`/api/stats` → `{"total_articles": 430, "total_characters": 256,
"total_enemies": 126, "total_lore": 9}`; `/api/articles/cumpleanos-19-y-reunion`
devuelve el marcador `CONVIVENCIA-20261127`; `/api/search?q=Miasma` devuelve 15
resultados (la respuesta es una lista, no un objeto).
