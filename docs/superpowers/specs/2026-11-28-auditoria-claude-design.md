# Aplicación íntegra de la auditoría de Claude — diseño corto

## Intento
Aplicar los 39 ítems de `AUDITORIA_BRAVIESTALE_WIKI.md` (documento de auditoría local, fuera del repositorio) más el ajuste BIB-01
(biblia en SQLite separado para evitar el aviso de 82 MB), sin inventar canon y sin pérdida de contenido.

## Enfoque elegido
El usuario pidió «todas aplicalas», así que no se reabre cada decisión. Se aplican defaults conservadores:
- Lore sin fuente/incoherente: se etiqueta como `PROPUESTA`/`PENDIENTE` con aviso, no se borra.
- Habitantes/enemigos: se consolidan secciones repetidas, no se retiran páginas.
- `sargento-kael`: imagen a `NULL` y nota de desambiguación; identidad queda pendiente del autor.
- Ilustraciones dudosas: `NULL` cuando hay evidencia de error; no se regeneran con proveedores externos.
- Historial de git: no se reescribe (operación destructiva); se informa.
- Licencia: archivo `LICENSE.md` de derechos reservados, sin conceder derechos de terceros.
- `content/*.md`: se adopta como fuente de verdad y la DB pasa a artefacto generado; el editor escribe ambos.

## Orden de ejecución
1. Seguridad/servidor (SEG-01…08, FE-05, BIB-01).
2. Frontend (FE-01…04, UX-01…08).
3. Datos (DAT-01…06, CON-01…07).
4. Imágenes (IMG-01…04).
5. Documentación, tests y CI (DAT-03, DAT-04, DOC-01).
6. Verificación con `scripts/check_wiki.py`, tests y escaneo de secretos.

## No objetivos
- No cambiar canon publicado el 28-11-2026.
- No regenerar sprites ni usar Pollinations.
- No publicar secretos, correos ni rutas locales.

## Aprobación
El usuario aprobó la ejecución directa con «todas aplicalas»; este documento registra los defaults elegidos.
