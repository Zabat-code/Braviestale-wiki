# Matriz de cobertura juego -> wiki

Fuente juego: `/home/gerardo/Desktop/btm/jh/game` (596 archivos, 17 JSON en `data/`).
Fuente wiki: `/home/gerardo/Desktop/braviestale-wiki/content` (453 artículos).

## Cobertura por categoría (DB)
| Categoría | Artículos | Sin imagen | Documentado |
|---|---:|---:|---:|
| personajes-secundarios | 248 | 170 | 245 |
| bestiario-enemigos | 126 | 1 | 80 |
| sistemas-juego | 22 | 22 | 21 |
| historia | 13 | 13 | 13 |
| lore-mundo | 12 | 12 | 10 |
| regiones | 10 | 10 | 10 |
| personajes-principales | 8 | 0 | 8 |
| facciones | 7 | 7 | 3 |
| guia | 7 | 7 | 7 |

## Datos canónicos del juego detectados
- Enemigos: 44 base (`data/enemigos.json`) + 41 postdemo (`data/enemigos_postdemo.json`).
- Armas: 6 familias x 10 niveles x 3 variantes (`data/armas_sistema.json`).
- Repertorio: 6 compañeros + 6 dones + 3 físicas Kael (`data/repertorio_20261011.json`).
- Estados: 170 tooltips ES/EN (`data/estados_tooltips.json`).
- Historias postdemo: 166 personajes, 42 arcos urbanos (`data/historias_postdemo.json`).
- Campaña: 18 etapas en `CAMPANA_ORDEN` (`64_campana_estado.rpy`).

## Brechas prioritarias
- **Guía**: falta guía completa de misiones secundarias paso a paso, huevos de pascua, misiones sensibles al tiempo, rutas de reclutamiento/romance por decisión, y cobertura postdemo/endgame.
- **Personajes principales**: ampliar con datos de juego (stats/crecimiento, habilidades por afinidad, armas, combos, misiones personales, triggers, romance) manteniendo canon y spoilers.
- **Bestiario**: alinear con datos JSON (zona, job, elemento, afinidades, drops, oro, jefe), distinguir base/postdemo y bosses de historia.
- **Regiones/sistemas**: añadir nodos, servicios, encuentros, economía, condiciones de acceso, y sistemas de combate/tiempo/guardado.
- **IA/UX**: home tipo Fandom con hubs "Postgame/recuerdo" y "Guía completa"; navegación por portales; plantillas consistentes; estilo demo Braviestale.
- **Seguridad/publicación**: mantener export estático, CSP estricta, sin secretos/rutas privadas, sin dependencias externas nuevas innecesarias; GitHub Pages workflow.
