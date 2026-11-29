---
title: "Encargos del gremio"
subtitle: "Los diez contratos reales del catálogo, con recompensas y cadenas"
category: "sistemas-juego"
summary: "Tabla de los contratos definidos en ENCARGOS_GREMIO: tres iniciales encadenados, cuatro del arco de la mina y tres especiales de grupo experimentado."
tags: "documentado,sistema"
image: ""
status: "DOCUMENTADO"
sources: [["game/32_irene_gremio.rpy", "game/33_gremio_minijefes.rpy"]]
internal_id: ""
review_note: ""
infobox: {"title": "Encargos del gremio", "subtitle": "Los diez contratos reales del catálogo, con recompensas y cadenas", "color": "#d97706", "attributes": [{"label": "Tipo", "value": "Índice de misiones"}, {"label": "Cantidad", "value": "10 contratos"}, {"label": "Iniciales", "value": "goblins, escolta, objeto"}]}
---
Encargos del gremio es un sistema de juego de Braviestale: Tabla de los contratos definidos en ENCARGOS_GREMIO: tres iniciales encadenados, cuatro del arco de la mina y tres especiales de grupo experimentado.

| Contrato | Título | Oro | Objetos | Previo |
|---|---|---|---|---|
| `goblins` | Limpiar el sendero de goblins | 20 | Poción ×1 | — |
| `escolta` | Escoltar al comerciante | 25 | — | `goblins` |
| `objeto` | Recuperar el registro robado | 30 | Poción ×1 | `escolta` |
| `mina_herramientas` | Herramientas para la mina | 35 | Poción ×1 | `objeto` (y mina rehabitada) |
| `mina_caceria` | Cacería en la cueva | 40 | Éter ×1 | `mina_herramientas` |
| `mina_san_jorsten` | El Día de San Jorsten | 30 | Poción ×1 | `mina_caceria` |
| `mina_regreso_dragon` | El regreso del dragón | 80 | Poción ×2 | `mina_san_jorsten` |
| `manticora` | Mantícora Alfa | 80 | Aguijón de mantícora ×2 | — (especial) |
| `ciclope` | Cíclope Acorazado | 100 | Mineral de miasma ×1 | — (especial) |
| `sirena` | Sirena Matriarca | 90 | Cristal marino ×2 | — (especial) |

## Notas de diseño

- **Cadena de la mina:** `mina_herramientas` → `mina_caceria` → `mina_san_jorsten` → `mina_regreso_dragon`. Requiere que la mina esté rehabitada tras la caída del dragón de la falla.
- **Especiales:** los tres encargos de «grupo experimentado» resuelven minijefes con combate propio.
- **Silvan** es el cliente del encargo de escolta; el relato descubre que también extrae crías del nido, y Irene lo deja anotado para futuras solicitudes.

> Fuente: `game/32_irene_gremio.rpy` (ENCARGOS_GREMIO, RELATOS_ENCARGOS_GREMIO),
> `game/33_gremio_minijefes.rpy`.
