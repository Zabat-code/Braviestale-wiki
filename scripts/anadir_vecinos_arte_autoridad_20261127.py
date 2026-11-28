#!/usr/bin/env python3
"""Braviestale Wiki — vecinos, arte y autoridad (2026-11-27).

Fuentes citables (solo lectura), todas bajo jh/docs/wiki_lore/:
  * sistemas/vecinos_arte_20261031.md        (lote de arte provisional; piloto Federica)
  * sistemas/guardias_y_arte_20261031.md     (guardias y tres religiosos aprobados)
  * analisis/matriz_npc_y_dialogos_20261031.md (charla diaria parcial A26b–A26f)
  * misiones/termas_ballenar.md              (Brígida y termas)
  * misiones/encargos_culinarios.md          (Greta, Coral, Miro, Orin)
  * CANON_CONFIRMADO.md                      (habitantes restantes de la mina)

Reglas: cada dato lleva autoridad y ruta con línea. CONFIRMADO, PROPUESTA,
HISTÓRICO y NO CANON se publican en apartados distintos; lo implementado no se
eleva a canon. No se reescribe el contenido previo: se anexa una sección
marcada, se reconstruye FTS y el rerun no cambia nada.
"""

import os
import re
import shutil
import sqlite3
from collections import defaultdict

BASE = "/home/gerardo/Desktop/braviestale-wiki"
DB = os.path.join(BASE, "data", "braviestale_wiki.db")
BACKUP = os.path.join(
    BASE, "data", "backups", "braviestale_wiki.db.pre-vecinos-autoridad-20261127"
)
MARK = "<!-- VECINOS-AUTORIDAD-20261127 -->"

LORE = "/media/gerardo/1C02208A02206ACA2/Braviestale/01-proyecto/btm-completo/jh/docs/wiki_lore"
ARTE = "docs/wiki_lore/sistemas/vecinos_arte_20261031.md"
GUARD = "docs/wiki_lore/sistemas/guardias_y_arte_20261031.md"
MATRIZ = "docs/wiki_lore/analisis/matriz_npc_y_dialogos_20261031.md"
TERMAS = "docs/wiki_lore/misiones/termas_ballenar.md"
COCINA = "docs/wiki_lore/misiones/encargos_culinarios.md"
CANON = "docs/wiki_lore/CANON_CONFIRMADO.md"

SECCIONES = ["CONFIRMADO", "PROPUESTA", "HISTÓRICO", "NO CANON"]
BLOQUES = defaultdict(lambda: defaultdict(list))

Fuentes = [ARTE, GUARD, MATRIZ, TERMAS, COCINA, CANON]


def add(slug, seccion, texto, fuente):
    """Añade un dato con su autoridad y su cita; la cita se añade al renderizar."""
    assert seccion in SECCIONES, seccion
    assert fuente.startswith("docs/wiki_lore/"), fuente
    BLOQUES[slug][seccion].append((texto, fuente))


def comprobar_fuentes():
    for rel in Fuentes:
        ruta = os.path.join(LORE, rel[len("docs/wiki_lore/"):])
        if not os.path.isfile(ruta):
            raise SystemExit(f"Fuente no encontrada: {ruta}")
    for slug, secciones in BLOQUES.items():
        for seccion, datos in secciones.items():
            for texto, fuente in datos:
                if not re.search(r"\b(docs/wiki_lore/[A-Za-z0-9_./-]+\.md)(?::[0-9,\-\s y]+)?$", fuente):
                    raise SystemExit(f"Cita mal formada en {slug}: {fuente}")


def bloque(slug):
    lineas = [MARK, "", "## Registro de arte, charla y autoridad (2026-11-27)", ""]
    for seccion in SECCIONES:
        lineas += [f"### {seccion}", ""]
        datos = BLOQUES[slug].get(seccion, [])
        if datos:
            for texto, fuente in datos:
                lineas.append(f"- {texto} (Fuente: `{fuente}`)")
        else:
            lineas.append(
                "- Sin datos nuevos citables en las fuentes revisadas para este apartado; "
                "no se añade contenido."
            )
        lineas.append("")
    return "\n".join(lineas).rstrip() + "\n"


def cargar_arte_vecinos():
    """79 registros `Nombre · ID · nodo`; la línea de cada uno se usa como cita."""
    ruta = os.path.join(LORE, ARTE[len("docs/wiki_lore/"):])
    n = 0
    for linea in open(ruta, encoding="utf-8"):
        n += 1
        if n > 106:
            break
        m = re.search(r"^-\s+(.+?)\s+·\s+`([a-z0-9_]+)`\s+·\s+`([a-z0-9_]+)`", linea)
        if not m:
            continue
        nombre, ident, nodo = m.groups()
        slug = ident.replace("_", "-")
        add(slug, "CONFIRMADO",
            "[CONFIRMADO POR EL AUTOR] El autor autorizó usar el arte del lote del "
            "31-10-2026 y dejar ajustes/pulidos para más adelante; la entrega no cambia "
            "nombres, oficios, diálogos, historias, requisitos ni recompensas.",
            f"{ARTE}:3")
        add(slug, "HISTÓRICO",
            f"[DOCUMENTADO EN JH] La entrega de arte registra a {nombre.strip()} con ID "
            f"`{ident}` y nodo `{nodo}`.",
            f"{ARTE}:{n}")
        add(slug, "HISTÓRICO",
            "[DOCUMENTADO EN JH] El lote quedó registrado en `99_vecinos_arte_20261031.rpy`; "
            "los PNG instalados están en `images/sprites/vecinos_20261031/`.",
            f"{ARTE}:109")
        add(slug, "PROPUESTA",
            "[PENDIENTE] Los ajustes y el pulido quedan diferidos; la entrega no anuncia "
            "revisión completa de campaña ni aprobación definitiva del acabado artístico.",
            f"{ARTE}:3,111")
        add(slug, "NO CANON",
            "[LÍMITE / NO CANON] El lote se conserva como arte provisional: la nota registra "
            "87 sprites PROVISIONALES, `ArtGate` cerrado, `author_approval_evidence` nulo y "
            "aprobación artística falsa; publicar la nota no cambia canon ni diseño aprobado.",
            f"{ARTE}:120")
    return n


def cargar_piloto_federica():
    slug = "vec-lum-ceria"
    add(slug, "HISTÓRICO",
        "[DOCUMENTADO EN JH] Piloto posterior de acabado: existe un ÚNICO piloto corregido "
        "real de `vec_lum_ceria`, generado en la cuenta web existente tras el reset; PNG "
        "crudo 1024x1536 con alfa real y derivado 674x1536 con margen, downscale, contraste "
        "blanco/gris/turquesa y manos revisadas.",
        f"{ARTE}:114-116")
    add(slug, "PROPUESTA",
        "[PENDIENTE] Ojos, óvalo, proporciones y acabado siguen para revisión real del autor; "
        "la salida no se usó para extender la serie ni para sustituir el original.",
        f"{ARTE}:116,118")
    add(slug, "NO CANON",
        "[LÍMITE / NO CANON] La QA fue técnica, privada y sólo española: no demuestra estilo "
        "aceptado, campaña completa ni nuevas traducciones; `ArtGate` sigue cerrado, "
        "`author_approval_evidence` es nulo y este piloto añade 0 sprites.",
        f"{ARTE}:118-120")


def cargar_religiosos():
    datos = {
        "vec-bal-toria": ("Águeda", "devota de `templo_ballenar`", "mujer de cabello corto rizado", 21),
        "vec-bal-calen": ("Benito", "cuidador del mismo templo", "hombre corpulento", 22),
        "vec-lum-aneth": ("Fabiola", "cuidadora del campanario de `lum_templo`", "mujer de trenza rojiza", 23),
    }
    for slug, (nombre, oficio, aspecto, linea) in datos.items():
        ident = slug.replace("-", "_")
        add(slug, "CONFIRMADO",
            f"[CONFIRMADO POR EL AUTOR] {nombre} (`{ident}`), {oficio}: {aspecto}. El autor "
            "aceptó el acabado actual y pospuso su pulido.",
            f"{GUARD}:{linea},25")
        add(slug, "CONFIRMADO",
            "[CONFIRMADO POR EL AUTOR] La lámina autorizada se separó sin modificar su "
            "original; se conservan nombre, oficio, diálogos, historias y requisitos y sólo "
            "se sustituyen sus marcadores.",
            f"{GUARD}:19,25")
        add(slug, "PROPUESTA",
            "[PENDIENTE] El pulido quedó pospuesto y no se declara que el acabado sea idéntico "
            "al de Kael y Mira.",
            f"{GUARD}:25")
        add(slug, "HISTÓRICO",
            "[DOCUMENTADO EN JH] Entrega de tres religiosos aprobados para usar ahora; no se "
            "reemplaza a Nerea, al sacerdote de Ciudadela ni a protagonistas.",
            f"{GUARD}:17-25")
        add(slug, "NO CANON",
            "[LÍMITE / NO CANON] La verificación cubre política y recorridos aislados ES/EN: "
            "no equivale a recorrer toda la campaña ni a verificar su balance.",
            f"{GUARD}:29")
        add(slug, "NO CANON",
            "[LÍMITE / NO CANON] Ideas de recetas, eventos, ropa de dormir y ampliación de base "
            "se registran aparte; esta integración no las implementa.",
            f"{GUARD}:33")


def cargar_guardias():
    add("guardia-coliseo-izq", "CONFIRMADO",
        "[DOCUMENTADO EN JH] En la presentación normal, la entrada del Coliseo muestra al "
        "rubio alto; como máximo un guardia del grupo por nodo/BG y tanda, sin repetir al "
        "rubio dentro y fuera del Coliseo.",
        f"{GUARD}:5,7,10")
    add("guardia-coliseo-izq", "PROPUESTA",
        "[PENDIENTE] Los tres temas diarios y sus variantes son corte vertical implementado, "
        "no roster completo; no se crean nombres, actores, horarios ni imágenes nuevas.",
        f"{MATRIZ}:17,19")
    add("guardia-coliseo-izq", "HISTÓRICO",
        "[DOCUMENTADO EN JH] `guardias_plan.py` contiene la política pura; "
        "`99_guardias_ciudadela_20261031.rpy` adapta presentación y reparto y la pantalla de "
        "nodos solicita la variante sin modificar el ID de conversación.",
        f"{GUARD}:15")
    add("guardia-coliseo-izq", "NO CANON",
        "[LÍMITE / NO CANON] El ensayo adicional con pruebas históricas de Ren/Leandro no "
        "acabó dentro del límite de tiempo; no se anuncia como aprobado y el lint conserva "
        "avisos.",
        f"{GUARD}:31")

    add("guardia-muralla", "CONFIRMADO",
        "[DOCUMENTADO EN JH] En la presentación normal, el Norte muestra a la morena y al "
        "corpulento con relevos deterministas por día/tanda; como máximo un guardia del grupo "
        "por nodo/BG y tanda, y salir y volver al mismo puesto durante una tanda no cambia "
        "su aspecto.",
        f"{GUARD}:5,8,11")
    add("guardia-muralla", "PROPUESTA",
        "[PENDIENTE] Los temas personales deben condicionarse a la presentación para no "
        "dárselos al relevo con otra cara; sigue pendiente conciliar el censo completo y "
        "todas las condiciones, ausencias y rutas.",
        f"{MATRIZ}:10,21")
    add("guardia-muralla", "HISTÓRICO",
        "[DOCUMENTADO EN JH] La política de presentación vive en `guardias_plan.py` y se "
        "adapta en `99_guardias_ciudadela_20261031.rpy`, sin cambiar IDs de conversación.",
        f"{GUARD}:15")
    add("guardia-muralla", "NO CANON",
        "[LÍMITE / NO CANON] Los diálogos concretos nuevos son redacción de implementación "
        "revisable, NO canon ratificado por el hecho de instalarlos; no se crean nombres, "
        "actores, horarios ni imágenes.",
        f"{MATRIZ}:19")

    add("soldado", "CONFIRMADO",
        "[DOCUMENTADO EN JH] El soldado de Aldenbrock y las imágenes de combate no se "
        "reemplazan globalmente.",
        f"{GUARD}:12")
    add("soldado", "PROPUESTA",
        "[PENDIENTE] No se registra a este rol entre los cortes de charla diaria verificados "
        "en la matriz; el censo completo sigue pendiente de conciliación.",
        f"{MATRIZ}:7,39")
    add("soldado", "HISTÓRICO",
        "[DOCUMENTADO EN JH] El ID separado `soldado` usa la imagen original de pelo oscuro, "
        "distinta del recurso `soldado_ciudadela_rubio_alto.webp`.",
        f"{MATRIZ}:11")
    add("soldado", "NO CANON",
        "[LÍMITE / NO CANON] No adjudicarle por error el miedo a Sable ni el rechazo de Elyra: "
        "ambos rasgos pertenecen a `guardia_coliseo_izq`.",
        f"{MATRIZ}:11")


def cargar_charla_diaria():
    grupos = {
        31: (39, [("vec-lum-ceria", "Federica"), ("celin-lumensia", "Cosme"),
                  ("vela-lumensia", "Prudencia")]),
        44: (50, [("vec-lum-naire", "Luciana"), ("vec-lum-uren", "Enzo"),
                  ("vec-lum-yuren", "Marcelo")]),
        58: (66, [("vec-bal-bela", "Brígida"), ("vec-bal-eume", "Dolores"),
                  ("vec-bal-falen", "Esteban")]),
        71: (79, [("vec-bal-odel", "Leopoldo"), ("vec-bal-lisel", "Salomé"),
                  ("vec-bal-otil", "Fermín")]),
        84: (86, [("vec-bal-senae", "Néstor"), ("vec-bal-iria", "Esperanza"),
                  ("vec-bal-naldo", "Gonzalo")]),
    }
    for ini, (fin, personas) in grupos.items():
        for slug, nombre in personas:
            add(slug, "HISTÓRICO",
                f"[DOCUMENTADO EN JH] Corte A26 con charla diaria parcial verificada para "
                f"{nombre}: tres temas, variantes y cierre finito con memoria y rotación; se "
                "conserva el avatar habitual para servicios y misiones.",
                f"{MATRIZ}:{ini}")
            add(slug, "PROPUESTA",
                "[PENDIENTE] La redacción es revisable sobre metadatos/arcos V2 activos y NO "
                "es canon ratificado automáticamente; hablar no resuelve arcos, no da "
                "recompensas, no cura y no avanza el reloj.",
                f"{MATRIZ}:{ini},{fin - 1}")
            add(slug, "NO CANON",
                "[LÍMITE / NO CANON] Catálogo parcial, no matriz completa: no se certifican "
                "campaña completa, A26 exhaustivo, aceptación artística ni activación en la "
                "partida visible.",
                f"{MATRIZ}:{fin}")
    matices = [
        ("celin-lumensia", "PROPUESTA", "Sus variantes posteriores requieren progreso real de "
         "LUM-02/LUM-04; no se resuelve su arco ni se curan recursos por hablar.",
         f"{MATRIZ}:31,33"),
        ("vela-lumensia", "PROPUESTA", "Sus variantes posteriores requieren progreso real de "
         "LUM-02/LUM-04; no se resuelve su arco ni se reservan habitaciones por hablar.",
         f"{MATRIZ}:31,33"),
        ("celin-lumensia", "HISTÓRICO", "Sus fichas Markdown enlazadas por el metadato no se "
         "encontraron; no se inventó una biografía que las sustituyera.",
         f"{MATRIZ}:33"),
        ("vela-lumensia", "HISTÓRICO", "Sus fichas Markdown enlazadas por el metadato no se "
         "encontraron; no se inventó una biografía que las sustituyera.",
         f"{MATRIZ}:33"),
        ("vec-lum-uren", "HISTÓRICO", "El contexto posterior de Enzo está condicionado a LUM-02; "
         "la charla no produce una canción ni completa la misión.",
         f"{MATRIZ}:44,46"),
        ("vec-bal-bela", "HISTÓRICO", "Brígida y Dolores comparten selector real del registro; "
         "el contexto BAL-04 condiciona variantes sin resolver la misión.",
         f"{MATRIZ}:58,60"),
        ("vec-bal-eume", "HISTÓRICO", "Brígida y Dolores comparten selector real del registro; "
         "el contexto BAL-02 condiciona variantes sin resolver la misión.",
         f"{MATRIZ}:58,60"),
        ("vec-bal-odel", "HISTÓRICO", "Leopoldo y Salomé están presentes juntos en la herrería "
         "con cuotas independientes; cancelar un tema no consume charla.",
         f"{MATRIZ}:71,73"),
        ("vec-bal-lisel", "HISTÓRICO", "Leopoldo y Salomé están presentes juntos en la herrería "
         "con cuotas independientes; cancelar un tema no consume charla.",
         f"{MATRIZ}:71,73"),
        ("vec-bal-otil", "PROPUESTA", "Fermín distingue el estado de BAL03: el acuerdo de pesas "
         "sólo se menciona después de completar los pasos reales del arco; el estado se preparó "
         "en prueba, no se jugó BAL03.",
         f"{MATRIZ}:71,73"),
    ]
    for slug, seccion, texto, fuente in matices:
        add(slug, seccion, f"[DETALLE / {seccion.upper()}] {texto}", fuente)
    for slug in ("vec-ext-ruma", "vec-ext-sen", "vec-ext-turen"):
        add(slug, "NO CANON",
            "[LÍMITE / NO CANON] Enriqueta, Otis y Mateo son de Extenia y NO se trasladaron al "
            "puerto de Ballenar en el corte A26f.",
            f"{MATRIZ}:84")


def cargar_termas():
    slug = "vec-bal-bela"
    add(slug, "CONFIRMADO",
        "[CONFIRMADO POR EL AUTOR] Las termas están cerradas hasta rescatar al propietario "
        "retenido por la secta; el nombre propio del dueño no está confirmado. Brígida es la "
        "registradora existente: no se crea otra Brígida.",
        f"{TERMAS}:3-4")
    add(slug, "PROPUESTA",
        "[IMPLEMENTACIÓN CANDIDATA / NO LORE] Servicio candidato no aplicado al original: "
        "2 monedas, una tanda y recuperación incremental/topada de 25% de PV/PM; precio, "
        "intervalo y porcentaje son balance revisable.",
        f"{TERMAS}:6-9")
    add(slug, "HISTÓRICO",
        "[DOCUMENTADO EN JH] Se prepararon aviso en `bal_camino`, consulta en `bal_registro`, "
        "conversación tras abrir `wyn_base_celdas`, regreso y reapertura; el flag general de "
        "sanadores no acredita por sí solo el rescate.",
        f"{TERMAS}:7")
    add(slug, "NO CANON",
        "[LÍMITE / NO CANON] No hay interior termal aprobado ni sprite aceptado del dueño; "
        "se mantiene `TERMAS_ARTE_APROBADO=False` y no se declaran termas terminadas o "
        "jugables en producción.",
        f"{TERMAS}:14-15")


def cargar_cocina():
    datos = {
        "greta": ("Greta", "conserva su función de aldeana chismosa, no pasa a ser cocinera "
                  "profesional", "`greta_puchero` · Puchero de plaza: Greta / `plaza`, "
                  "Aldenbrock, desde nivel 4; `jabalí_acorazado` de Aldenbrock–Bosque Gris, "
                  "2 unidades de `cul_corte_jabali`", "13,16"),
        "coral": ("Coral", "conserva su trabajo en la taberna", "`coral_cazuela` · Cazuela de "
                  "la costa: Coral / `taberna_ballenar`; `cangrejo_colosal` de Caleta Rovena, "
                  "2 unidades de `cul_carne_cangrejo`", "14,16"),
        "miro": ("Miro", "no se convierte en chef", "el autor aprobó desarrollar recetas, pero "
                 "el encargo activo pertenece a Greta y a Coral", "5,13-14"),
        "orin": ("Orin", "sigue siendo pescadora y madre de Sable en Wyndmere", "el autor "
                 "aprobó desarrollar recetas, pero el encargo activo pertenece a Greta y a "
                 "Coral", "5,13-14"),
    }
    for slug, (nombre, papel, detalle, lineas_detalle) in datos.items():
        add(slug, "CONFIRMADO",
            f"[CONFIRMADO POR EL AUTOR] El autor aprobó desarrollar recetas/encargos y obtener "
            f"carne de criaturas determinadas sólo después de aceptar la misión. {nombre} {papel}.",
            f"{COCINA}:5")
        add(slug, "PROPUESTA",
            "[IMPLEMENTACIÓN REVISABLE] Las recetas concretas, títulos, cantidades y coste son "
            "decisiones de implementación revisables; NO se presentan como lore nuevo ratificado.",
            f"{COCINA}:5")
        add(slug, "HISTÓRICO",
            f"[DOCUMENTADO EN JH] {detalle}. Aceptar no cobra ingredientes ni tiempo; el corte "
            "sólo aparece si se derrota una criatura elegida con encargo aceptado.",
            f"{COCINA}:{lineas_detalle},18,22")
        add(slug, "NO CANON",
            "[LÍMITE / NO CANON] No se declara un backend general de recocinado ilimitado ni un "
            "minijuego animado; no se reinició la partida visible ni se verificó activación en "
            "ella.",
            f"{COCINA}:34,59")


def cargar_mina():
    slug = "la-mina-de-los-enanos"
    add(slug, "CONFIRMADO",
        "[CONFIRMADO POR GERARDO] Los dos habitantes restantes de la mina son una mujer que "
        "presta curación por parte de la iglesia y un refugiado contratado sin oficio definido. "
        "El veterano es distinto de Borin.",
        f"{CANON}:74")
    add(slug, "PROPUESTA",
        "[PROPUESTA NO RATIFICADA] Autorización temporal, recibo, nombres de mineros y "
        "misiones posteriores son desarrollos propuestos para hacer viable la secuencia.",
        f"{CANON}:52")
    add(slug, "HISTÓRICO",
        "[HISTÓRICO SUPERADO] La versión anterior describía seis habitantes: veterano, "
        "aprendiz, esposa anciana del veterano y un orco; los otros dos papeles no se habían "
        "elegido.",
        f"{CANON}:51")
    add(slug, "NO CANON",
        "[NO CANON / PENDIENTE] No se fija nombre propio para la curandera ni oficio para el "
        "refugiado; no se elevan a canon por aparecer en la implementación.",
        f"{CANON}:74")


def respaldar():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copy2(DB, BACKUP)
        print("+ respaldo", os.path.relpath(BACKUP, BASE))


def rebuild(cur, slug):
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags
                   FROM articles WHERE slug=?""", (slug,))


def main():
    print("Vecinos, arte y autoridad — 2026-11-27")
    lineas_arte = cargar_arte_vecinos()
    cargar_piloto_federica()
    cargar_religiosos()
    cargar_guardias()
    cargar_charla_diaria()
    cargar_termas()
    cargar_cocina()
    cargar_mina()
    comprobar_fuentes()

    con = sqlite3.connect(DB)
    cur = con.cursor()
    respaldar()
    actualizados = omitidos = 0
    for slug in sorted(BLOQUES):
        fila = cur.execute("SELECT content_markdown FROM articles WHERE slug=?", (slug,)).fetchone()
        if not fila:
            print("! sin artículo:", slug)
            omitidos += 1
            continue
        md = fila[0] or ""
        if MARK in md:
            continue
        cur.execute(
            "UPDATE articles SET content_markdown=?, updated_at=CURRENT_TIMESTAMP WHERE slug=?",
            (md.rstrip() + "\n\n" + bloque(slug), slug),
        )
        rebuild(cur, slug)
        actualizados += 1
        print("+", slug)
    con.commit()

    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    dup = cur.execute("SELECT COUNT(*) FROM (SELECT slug FROM articles GROUP BY slug HAVING COUNT(*)>1)").fetchone()[0]
    marcados = cur.execute("SELECT COUNT(*) FROM articles WHERE content_markdown LIKE ?", (f"%{MARK}%",)).fetchone()[0]
    print(f"líneas de arte leídas={lineas_arte} · slugs preparados={len(BLOQUES)}")
    print(f"actualizados={actualizados} · sin artículo={omitidos}")
    print(f"verificación: artículos={total} fts={fts} dup={dup} marcados={marcados}")
    con.close()


if __name__ == "__main__":
    main()
