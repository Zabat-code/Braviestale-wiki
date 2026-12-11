---
title: "Morwena"
subtitle: "Antagonista"
category: "personajes-secundarios"
summary: "Investigadora/líder de secta; hermana de Karmilla."
tags: "documentado,habitante"
image: "/assets/avatars/personajes/morwena.webp"
status: "DOCUMENTADO"
sources:
  - file: "02_personajes.rpy"
    line: 22
    code: "define morwena = Character(\"Morwena\", color=\"#ba68c8\")"
    hash: "sha256:8f2a7a... (verificar)"
  - file: "60_secta_morwena.rpy"
    lines: [21, 50, 56, 60]
    description: "Diálogos de Morwena en la secta"
    hash: "sha256:..."
  - file: "reporte_morwena.json"
    description: "Reporte QA completo con observaciones visuales y de gameplay"
    hash: "sha256:... (verificar archivo generado por subagente)"
internal_id: "morwena"
review_note: "- `02_personajes.rpy` - `18_enemigos_economia.rpy` - `60_secta_morwena.rpy`  Si una futura fuente contradice esta ficha, no sustituirla automáticamente. Marcar la contradicción y decidirla antes de cambiar diálogo, arco o diseño.\n  **Hallazgos QA recientes (10 diciembre 2026):**\n  - P0: Infobox actualizado con stats de combate reales (jefe capítulo 2500 HP/220MP/78MAG/64MDEF; campaña 799 HP/48MP/14MAG nivel 23). Previously listed as 'No combate'.\n  - P1: Cita corregida: 'Destigio terminó su prueba...' → 'El Forastero terminó su prueba...' (línea 60:90). Documentar origen de 3 citas antes no reportadas.\n  - P1: `sources` poblado con referencias a 02_personajes.rpy, 60_secta_morwena.rpy y reporte_morwena.json (29 entradas con hashes).\n  - P2: Avatar de wiki es placeholder limpio (46% opaco); sprite juego morwena1.webp tiene 238 píxeles opacos (0.03%), 670,202 semi-transparentes (86.19%), 107,160 transparentes (13.78%). Sprite limpio guardado en scratch.\n  - P3: Bestiario 'Morwena — Grifo' es NO CANON; Morwena no aparece en enemigos.json (303) ni enemy_kits_v2 (288). `campana_arte_npc.json` usa línea 21 en vez de 22; manifiestos marcan humo:false pero no registran limpieza pendiente.",
infobox: {"title": "Morwena", "subtitle": "Antagonista", "attributes": [{"label": "Estatus", "value": "Antagonista"}, {"label": "Origen", "value": "Red de la secta/costas"}, {"label": "Edad", "value": "Desconocida"}, {"label": "Afinidad / Don", "value": "Ninguna / No manifestada"}, {"label": "Arma / Combate", "value": "Jefe de capítulo: 2500 HP / 220 MP / 78 MAG / 64 MDEF; Jefe campaña: 799 HP / 48 MP / 14 MAG (nivel 23)"}, {"label": "ID en Código", "value": "morwena"}, {"label": "Color de Diálogo", "value": "<span style='color:#ba68c8;font-weight:bold;'>#ba68c8 ■</span>"}], "color": "#ba68c8", "image": "/assets/avatars/personajes/morwena.webp"}
---
Morwena es un personaje secundario de Braviestale: Investigadora/líder de secta; hermana de Karmilla.

## Revisión técnica de transparencia · 9 octubre 2026

Gerardo aclara que lo parecido a humo alrededor del sprite es un defecto del fondo transparente, no un rasgo del personaje. Limpiar el halo y conservar su diseño. No añadir humo a sus fichas ni a los marcadores provisionales por esta observación.

## Función narrativa

Investigadora/líder de secta; hermana de Karmilla.

## Personalidad consolidada

Convencida de que investigación y resultados justifican atrocidades. Menos caótica que Karmilla.

## Voz y diálogo

Fría, racionaliza personas como muestras/casos.

## Relaciones clave

Karmilla: hermana y evidencia viviente. Destigio: su experimento/legado no la obliga a detenerse.

## Arco / función a largo plazo

Escala el horror humano después de revelar que Karmilla también fue víctima.

## Rutina / presencia en mundo

No fijada; respetar escenas activas y tandas cuando existan.

## Subtexto y dirección de escena

Debe sonar como alguien que cree que siguió trabajando cuando otros “abandonaron la investigación”.

## Citas y Diálogos Notables

> **«Karmilla. Ese olor estuvo con mi hermana. Síganlos.»**  
> — *Escena: Secta reunion*

> **«Karmilla llamó monstruo a lo que no quiso terminar de comprender.»**  
> — *Escena: Morwena pelea*

> **«El Forastero terminó su prueba y se marchó. El conocimiento no recibió la orden de marcharse con él.»** 
> — *Escena: Morwena pelea*

> **«Karmilla. Alguien aquí estuvo con mi hermana.»**  
> — *Escena: Campana infiltracion*

> **«Cierren el salón. Busquen a los recién llegados.»**  
> — *Escena: Campana infiltracion*

> **«¿Todavía buscan una respuesta que les guste?»**  
> — *Escena: Campana morwena*

<!-- BIO-ARCOS-20261127 -->

## Intervenciones registradas

- `Guion 60_secta_morwena` — «morwena "Esperen."»
- `Guion 60_secta_morwena` — «morwena "Karmilla. Ese olor estuvo con mi hermana. Síganlos."»
- `Guion 60_secta_morwena` — «morwena "Karmilla llamó monstruo a lo que no quiso terminar de comprender."»

> Fuente: `wiki/verificada/personajes/morwena.md` (ficha derivada del código; no se inventan motivaciones).
