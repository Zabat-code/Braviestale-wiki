#!/usr/bin/env python3
"""Publica en la wiki el canon confirmado por Gerardo el 28-11-2026.

Idempotente y sin red: hace copia de seguridad de la BD, deja las fuentes de la
ficha v2 de Ysolda legibles (nombre de documento, sin `archivo:línea`), recarga
esa ficha con su cargador original y crea/actualiza dos entradas de lore:

  * cinco-deidades-y-ciclo-de-almas
  * batalla-final

No publica, no commitea y no toca app.js. Los estados CONFIRMADO / HISTÓRICO /
PROPUESTA / NO CANON van separados y cada nota numérica tiene su retorno.
"""
import collections
import importlib.util
import json
import os
import re
import shutil
import sqlite3
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE, "data", "braviestale_wiki.db")
BACKUP = os.path.join(
    BASE, "data", "backups",
    "braviestale_wiki.db.bak-20261128-canon-deidades-y-fases-" + time.strftime("%Y%m%d-%H%M%S"),
)
# El borrador externo solo se reescribe si se pide explícitamente.
WRITE_DRAFT = os.environ.get("WIKI_WRITE_DRAFT", "") == "1"
DRAFT = os.path.join(BASE, "..", "SESION_AUTONOMA_20261127", "WIKI_PUBLICA_YSOLDA_V2_BORRADOR.md")
LOADER = os.path.join(BASE, "scripts", "cargar_ficha_publica_ysolda_v2_20261127.py")
MARCO = (
    "**Marco canónico:** "
    "[Las cinco deidades y el ciclo de las almas](#/wiki/cinco-deidades-y-ciclo-de-almas) · "
    "[La batalla final](#/wiki/batalla-final)."
)

# Las citas de la ficha v2 se sustituyen por nombre de documento legible.
# La clave es la ruta tal como aparece antes de `:` en el borrador.
DOCUMENTOS = {
    "docs/arte/canon_personajes/YSOLDA__Ysolda.md": "Canon de personajes (Ysolda)",
    "docs/wiki_lore/CANON_CONFIRMADO.md": "Canon confirmado",
    "docs/wiki_lore/PENDIENTES_CANON.md": "Pendientes de canon",
    "docs/wiki_lore/analisis/registro_autoral_20261031.md": "Registro autoral del 31-10-2026 (análisis)",
    "docs/wiki_lore/misiones/ramas_y_finales.md": "Ramas y finales",
    "docs/wiki_lore/misiones/cierre_completitud_y_memoria.md": "Cierre, completitud y memoria",
    "docs/wiki_lore/misiones/secuencia_principal_ballenar_final.md": "Secuencia principal y cierre",
    "docs/wiki_lore/mundo/cosmologia.md": "Cosmología (ciclo espiritual, dioses y Antiguos)",
    "docs/wiki_lore/personajes/DESTIGIO__Destigio.md": "Canon de personajes (Destigio)",
    "docs/wiki_lore/propuestas_20261031/01_final_ysolda_y_almas.md": "Propuesta de final (Ysolda y las almas)",
    "docs/wiki_lore/propuestas_20261031/13_epilogo_ysolda_elric.md": "Propuesta de epílogo (Ysolda y Elric)",
    "docs/wiki_lore/propuestas_20261031/14_ysolda_cantando_refugio.md": "Propuesta (Ysolda cantando en el refugio)",
    "docs/wiki_lore/registro_autoral_20261127_ysolda_sombra.md": "Registro autoral del 27-11-2026 (Ysolda y Sombra)",
    "docs/arcos_autor_20261011/RESOLUCIONES.txt": "Resoluciones de arcos",
    "/home/gerardo/Desktop/SESION_AUTONOMA_20261127/INVENTARIO_PENDIENTES_CANON.md": "Inventario de pendientes de canon",
    "game/02_personajes.rpy": "Definición de personajes",
    "game/03_tiempo.rpy": "Sistema de tiempo",
    "game/17_magia.rpy": "Sistema de magia",
    "game/21_aldenbrock_dialogos.rpy": "Diálogos de Aldenbrock",
    "game/26_templos_elementales.rpy": "Templos elementales",
    "game/31_ciudadela_dialogos.rpy": "Diálogos de la Ciudadela",
    "game/36_ciudadela_vidas_y_misiones.rpy": "Vidas y misiones de la Ciudadela",
    "game/57_eventos_secundarios_v2.rpy": "Eventos secundarios",
    "game/58_revision_aldea.rpy": "Revisión de la aldea",
    "game/61_ysolda_destigio.rpy": "Escena Ysolda y Destigio",
    "game/65_campana_nodos.rpy": "Nodos de campaña",
    "game/66_campana_historia.rpy": "Historia de la campaña",
    "game/69_arcos_voces_autor.rpy": "Arcos (voces del autor)",
    "game/69_campana_final.rpy": "Campaña final",
    "game/75_magia_acuerdos.rpy": "Acuerdos de magia",
    "game/89_campana_documentos.rpy": "Documentos de campaña",
    "game/99_cierre_epilogos_20261101.rpy": "Epílogos de cierre",
    "game/ysolda_canto_nocturno.rpy": "Canto nocturno de Ysolda",
}

DEIDADES_MD = """# Las cinco deidades y el ciclo de las almas

> **Aviso:** esta entrada describe la verdad del mundo y el final de la historia; está pensada para quien ya terminó la partida y quiere contrastar lo que vio con el canon vigente.

Las deidades no son creadores ajenos al ciclo: son el título que recibe la mayor conciencia de almas unificadas. Hay cinco, una por don —Luz, Fuego, Agua, Tierra y Viento— y solo la de la Luz ha sido siempre la misma desde el principio de los tiempos.<sup id="ref1"><a href="#fn1">1</a></sup><sup id="ref2"><a href="#fn2">2</a></sup>

**Índice:** [Historia del ciclo](#acordeon-biografia) · [Deidades y dones](#acordeon-detalles) · [La Sombra sin deidad](#acordeon-detalles) · [Estado del canon](#acordeon-detalles) · [Referencias](#acordeon-referencias)

## Historia del ciclo espiritual

- **CONFIRMADO.** Toda forma de vida tiene alma. Al morir, va al mundo espiritual, olvida y se convierte en energía.
- **CONFIRMADO.** Esa energía regresa al mundo como una nueva forma de vida. No se garantiza conservar la identidad entre encarnaciones.
- **CONFIRMADO.** Algunas almas se aferran a emociones o afinidades y forman espíritus grandes.
- **CONFIRMADO.** La mayor conciencia colectiva recibe el título de deidad.
- **CONFIRMADO.** Las deidades se alimentan de almas y energía; al perder identidad y forma, vuelven a ser energía y reencaran el ciclo.
- **CONFIRMADO.** «Deidad» es un título, no una entidad fija. La única excepción confirmada es la deidad de la Luz: ha sido la misma desde el principio de los tiempos. No se infiere de esto una jerarquía entre deidades ni un destino distinto para las otras cuatro.<sup id="ref2b"><a href="#fn2">2</a></sup>

## Las cinco deidades y sus dones

| Deidad | Don que representa |
|---|---|
| Deidad de la Luz | Luz |
| Deidad del Fuego | Fuego |
| Deidad del Agua | Agua |
| Deidad de la Tierra | Tierra |
| Deidad del Viento | Viento |

- **CONFIRMADO.** Son cinco deidades y cada una representa un don. El registro no da nombres propios para las cuatro que no son la Luz, ni fija un orden de preeminencia entre ellas.<sup id="ref1b"><a href="#fn1">1</a></sup>
- **HISTÓRICO.** Con los siglos, el culto público olvidó la historia original y llegó a adorar a Radia como diosa. Es una creencia religiosa posterior, no la forma original del culto de los cinco dioses.<sup id="ref3"><a href="#fn3">3</a></sup>
- **PROPUESTA.** No hay propuestas ratificadas que añadan rangos, una sexta afinidad o un destino distinto para las cuatro deidades restantes; cualquier desarrollo en ese sentido requiere decisión expresa del autor.

## La Sombra sin deidad

- **CONFIRMADO.** La Sombra es un elemento presente desde siempre y la antítesis de la Luz, pero no tiene deidad. Para formar una, los cúmulos de espíritus tendrían que alinearse y pensar como una sola entidad en armonía completa; los de Sombra se destruyen o se devoran entre sí.
- **CONFIRMADO.** Destigio es lo más cercano a una deidad de oscuridad, sin serlo. Esto no añade una sexta deidad ni una sexta afinidad al sistema de los cinco dones.<sup id="ref4"><a href="#fn4">4</a></sup>

## Estado del canon y fuentes

### CONFIRMADO

- Cinco deidades, un don cada una: Luz, Fuego, Agua, Tierra y Viento.
- Ciclo de las almas y «deidad» como título; la de la Luz es la misma desde el principio de los tiempos.
- La Sombra no tiene deidad; Destigio se le acerca sin serlo.

### HISTÓRICO

- El culto tardío que adoró a Radia como diosa; se conserva como creencia religiosa, no como verdad original.
- La versión antigua que ponía a Lucifer en tercera fase se documenta en La batalla final; no se reintroduce aquí.

### PROPUESTA

- Ninguna ratificada sobre jerarquías, nombres de las otras cuatro deidades o una sexta afinidad.

### NO CANON

- **Solo inspiración visual.** La salamandra con magma y joyas es una referencia de diseño para la forma de una deidad: no es criatura del canon, no está evolucionada de nada y no introduce especie, criatura ni evento. Si se usa, debe figurar como inspiración visual, nunca como hecho narrativo.<sup id="ref5"><a href="#fn5">5</a></sup>

## Referencias y decisiones

Las fuentes se citan por nombre de documento. Los números del texto llevan a esta lista.

<p id="fn1">1. CONFIRMADO POR GERARDO, 28-11-2026 — cinco deidades y sus dones: <code>Registro autoral del 28-11-2026 (deidades, ciclo y fases)</code>; <code>Canon confirmado (actualización del 28-11-2026)</code>. <a href="#ref1">↑</a> <a href="#ref1b">↑</a></p>

<p id="fn2">2. CONFIRMADO POR GERARDO, 28-11-2026 — ciclo de almas, deidad como título y permanencia de la Luz: <code>Registro autoral del 28-11-2026 (deidades, ciclo y fases)</code>; <code>Cosmología (ciclo espiritual, dioses y Antiguos)</code>. <a href="#ref2">↑</a> <a href="#ref2b">↑</a></p>

<p id="fn3">3. HISTÓRICO / CREENCIA — culto tardío a Radia: <code>Cosmología (ciclo espiritual, dioses y Antiguos)</code>. <a href="#ref3">↑</a></p>

<p id="fn4">4. CONFIRMADO POR GERARDO, 27-11-2026 — Sombra sin deidad y Destigio como lo más cercano: <code>Registro autoral del 27-11-2026 (Ysolda y Sombra)</code>. <a href="#ref4">↑</a></p>

<p id="fn5">5. NO CANON, solo inspiración visual — salamandra con magma y joyas: <code>Registro autoral del 28-11-2026 (deidades, ciclo y fases)</code>. <a href="#ref5">↑</a></p>
"""

BATALLA_MD = """# La batalla final

> **Aviso:** esta entrada describe el desenlace y corrige la numeración antigua; está escrita para quien ya terminó la partida.

El cierre tiene tres fases, no cuatro: Destigio en su forma humana, Lucifer volando sobre el lago de Miasma mientras el grupo queda en tierra, y la forma colosal tras una nueva inmersión y el derrumbe del suelo. El orden quedó fijado el 31-10-2026 y fue confirmado de nuevo el 28-11-2026.<sup id="ref1"><a href="#fn1">1</a></sup>

**Índice:** [Desenlace](#acordeon-biografia) · [Orden vigente](#acordeon-detalles) · [Estado del canon](#acordeon-detalles) · [Referencias](#acordeon-referencias)

## Historia del desenlace

- **CONFIRMADO.** Primera fase: Destigio pelea con su cuerpo actual en el escenario ordinario de esa zona. No se empieza sobre un puente ni entre ruinas ya derrumbadas.
- **CONFIRMADO.** Segunda fase: Destigio se lanza al lago de Miasma con Ysolda; Lucifer vuela sobre el lago y el grupo permanece en tierra. El contenedor o cápsula debe haberse establecido antes de la transición; no se inventa otro cautiverio para sostener una imagen.
- **CONFIRMADO.** Tercera fase: nueva inmersión, derrumbe del suelo y aparición de la forma colosal. No se ha fijado un nombre propio nuevo para esa forma ni el apoyo exacto del grupo tras el derrumbe.
- **CONFIRMADO.** Ysolda usa Holy sobre el cuerpo compartido; la magia hiere a Destigio y lo destruye, y también le causa daño mortal. Destigio sale como humo, pronuncia su discurso y muere definitivamente. En la ruta principal Ysolda se despide de Kael y muere; la ruta directa —avión al Continente Olvidado sin desviarse ni salir de él— es la única excepción. Los hechos están confirmados, pero el encaje de Holy, el derrumbe y las rutas sigue pendiente de cotejo: no se presenta como una integración ya cerrada en el código.<sup id="ref2"><a href="#fn2">2</a></sup>

## Orden vigente de las tres fases

| Fase | Denominación | Qué ocurre |
|---|---|---|
| 1 | Destigio | Cuerpo humano, combate en el escenario ordinario. |
| 2 | Lucifer | Vuela sobre el lago de Miasma; el grupo está en tierra. |
| 3 | Coloso de Miasma | Nueva inmersión, derrumbe y forma colosal. |

- **CONFIRMADO, vigente.** Tres fases en ese orden. La versión anterior con Lucifer en tercera no se usa para revertir la dirección vigente.
- **HISTÓRICO.** La distribución del 29-10-2026 situaba a Lucifer en tercera y se conserva solo como trazabilidad en Canon confirmado.<sup id="ref3"><a href="#fn3">3</a></sup>
- **NO CANON / deuda de implementación.** Que el código siga usando la numeración antigua para las imágenes es deuda de implementación, no canon alternativo: no añade una cuarta batalla ni devuelve a Lucifer al tercer puesto.<sup id="ref4"><a href="#fn4">4</a></sup>
- **PROPUESTA.** Un borde rocoso conectado tras el derrumbe es propuesta escénica revisable, no canon acordado. No se resuelve con puente ni islas flotantes.<sup id="ref5"><a href="#fn5">5</a></sup>

## Estado del canon y fuentes

### CONFIRMADO

- Tres fases: Destigio, Lucifer, coloso de Miasma.
- Escenario y continuidad: lago subterráneo, grupo en tierra en la segunda fase, contenedor previo.
- Desenlace: Holy desde el huésped compartido, humo, discurso y despedida; excepción de la ruta directa.

### HISTÓRICO

- Reparto del 29-10 con Lucifer en tercera; se conserva para comparar, no para restaurar.

### PROPUESTA

- Borde rocoso conectado tras el derrumbe; revisable, sin aprobación.

### NO CANON

- Puente del mockup, añadido erróneo del generador.
- Numeración antigua del código: deuda de implementación, no canon alternativo.
- La salamandra con magma y joyas es solo inspiración visual; véase Las cinco deidades y el ciclo de las almas.

## Referencias y decisiones

Las fuentes se citan por nombre de documento. Los números del texto llevan a esta lista.

<p id="fn1">1. CONFIRMADO POR GERARDO, 28-11-2026 y 31-10-2026 — orden de las tres fases: <code>Registro autoral del 28-11-2026 (deidades, ciclo y fases)</code>; <code>Registro autoral del 31-10-2026 (análisis)</code>. <a href="#ref1">↑</a></p>

<p id="fn2">2. CONFIRMADO — escenario, contenedor, Holy y despedida: <code>Canon confirmado (actualización del 31-10-2026)</code>; <code>Campaña final</code>. <a href="#ref2">↑</a></p>

<p id="fn3">3. HISTÓRICO — versión del 29-10 con Lucifer en tercera: <code>Canon confirmado (sección histórica de fases)</code>. <a href="#ref3">↑</a></p>

<p id="fn4">4. NO CANON / deuda de implementación — la numeración del código no cambia el canon: <code>Registro autoral del 31-10-2026 (análisis)</code>; <code>Registro autoral del 28-11-2026 (deidades, ciclo y fases)</code>. <a href="#ref4">↑</a></p>

<p id="fn5">5. PROPUESTA / NO CANON — borde rocoso, puente del mockup y acabado de la referencia: <code>Registro autoral del 31-10-2026 (análisis)</code>. <a href="#ref5">↑</a></p>
"""

NUEVAS = {
    "cinco-deidades-y-ciclo-de-almas": {
        "title": "Las cinco deidades y el ciclo de las almas",
        "subtitle": "Cinco dones, un ciclo que no se detiene · canon confirmado 28-11-2026",
        "summary": (
            "Las cinco deidades representan los dones de Luz, Fuego, Agua, Tierra y Viento; "
            "«deidad» es un título del ciclo de las almas y solo la Luz ha sido siempre la misma."
        ),
        "markdown": DEIDADES_MD,
        "infobox": {
            "title": "Las cinco deidades y el ciclo de las almas",
            "subtitle": "",
            "attributes": [
                {"label": "Dones", "value": "Luz · Fuego · Agua · Tierra · Viento"},
                {"label": "Naturaleza", "value": "Título de una conciencia colectiva, no entidad fija"},
                {"label": "Ciclo", "value": "Muerte → mundo espiritual → olvido → energía → nueva vida"},
                {"label": "Excepción", "value": "La deidad de la Luz ha sido siempre la misma"},
                {"label": "Sombra", "value": "Sin deidad; Destigio es lo más cercano, sin serlo"},
            ],
            "color": "#f1dfae",
            "edition": "Ficha pública · canon confirmado 28-11-2026",
        },
    },
    "batalla-final": {
        "title": "La batalla final",
        "subtitle": "Tres fases: Destigio → Lucifer → coloso de Miasma · canon vigente 28-11-2026",
        "summary": (
            "Orden vigente de la batalla final en tres fases: Destigio, Lucifer y coloso de Miasma. "
            "La numeración antigua con Lucifer en tercera se conserva como histórico."
        ),
        "markdown": BATALLA_MD,
        "infobox": {
            "title": "La batalla final",
            "subtitle": "",
            "attributes": [
                {"label": "Fases", "value": "Tres"},
                {"label": "Orden vigente", "value": "1 Destigio · 2 Lucifer · 3 coloso de Miasma"},
                {"label": "Escenario", "value": "Caverna con lago subterráneo de Miasma"},
                {"label": "Versión antigua", "value": "Lucifer en tercera: histórico, no canon vigente"},
            ],
            "color": "#dcaeae",
            "edition": "Ficha pública · canon confirmado 28-11-2026",
        },
    },
}


def respaldar():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    shutil.copy2(DB, BACKUP)
    print("+ respaldo:", os.path.relpath(BACKUP, BASE))


def normalizar_draft_ysolda():
    """Sustituye rutas `archivo:línea` por nombres de documento legibles."""
    with open(DRAFT, encoding="utf-8") as fh:
        original = fh.read()

    def legible(match):
        partes = []
        for token in match.group(1).split(";"):
            token = token.strip()
            clave = token.split(":", 1)[0]
            partes.append(DOCUMENTOS.get(clave, token))
        dedup = [p for i, p in enumerate(partes) if i == 0 or p != partes[i - 1]]
        return "<code>" + "; ".join(dedup) + "</code>"

    texto = re.sub(r"<code>([^<]+)</code>", legible, original)
    if MARCO not in texto:
        marca = "**Índice:** [Biografía]"
        pos = texto.find(marca)
        if pos < 0:
            raise ValueError("no se encontró el índice del borrador de Ysolda")
        fin = texto.find("\n", pos)
        texto = texto[:fin + 1] + "\n" + MARCO + "\n" + texto[fin + 1:]

    if texto != original:
        if WRITE_DRAFT:
            with open(DRAFT, "w", encoding="utf-8") as fh:
                fh.write(texto)
            print("+ borrador de Ysolda: fuentes legibles y marco canónico añadido")
        else:
            print("= borrador externo intacto (WIKI_WRITE_DRAFT=1 para reescribirlo)")
    else:
        print("= borrador de Ysolda ya estaba normalizado")

    if re.search(r"(?:docs/|game/|/home/)[\w/.-]+:\d", texto):
        raise ValueError("quedaron citas con archivo:línea en el borrador de Ysolda")
    notas = re.findall(r'id="fn\d+"', texto)
    if len(notas) != 36:
        raise ValueError(f"la ficha de Ysolda debe tener 36 notas; hay {len(notas)}")


def recargar_ysolda():
    spec = importlib.util.spec_from_file_location("cargador_ysolda_v2", LOADER)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    modulo.main()


def validar_notas(markdown, slug):
    citas = re.findall(r'href="#(fn\d+)"', markdown)
    notas = re.findall(r'id="(fn\d+)"', markdown)
    ids = re.findall(r'id="([^"]+)"', markdown)
    if set(citas) != set(notas):
        raise ValueError(f"{slug}: notas rotas {sorted(set(citas) ^ set(notas))}")
    if len(ids) != len(set(ids)):
        repetidos = [k for k, v in collections.Counter(ids).items() if v > 1]
        raise ValueError(f"{slug}: ids repetidos {repetidos}")
    for num in notas:
        parrafo = re.search(rf'<p id="{num}">(.*?)</p>', markdown, re.S)
        if not parrafo or f'href="#{num.replace("fn", "ref")}"' not in parrafo.group(1):
            raise ValueError(f"{slug}: {num} sin retorno a su referencia")
    if re.search(r"(?:docs/|game/|/home/)[\w/.-]+:\d", markdown):
        raise ValueError(f"{slug}: quedaron citas archivo:línea")
    if re.search(r"\.(?:webp|png|jpe?g)\b", markdown):
        raise ValueError(f"{slug}: nombre de archivo de imagen en el cuerpo")


def limpiar_markdown(markdown, titulo):
    """La app pinta el título y genera el índice: el markdown no debe duplicarlos."""
    lineas = markdown.strip().split("\n")
    if lineas and lineas[0].strip() == f"# {titulo.strip()}":
        lineas = lineas[1:]
        while lineas and not lineas[0].strip():
            lineas.pop(0)
    lineas = [ln for ln in lineas if not ln.strip().startswith("**Índice:**")]
    return "\n".join(lineas).strip() + "\n"


def rebuild_fts(cur, slug):
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute(
        "INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags) "
        "SELECT slug,title,subtitle,summary,content_markdown,tags FROM articles WHERE slug=?",
        (slug,),
    )


def main():
    print("Canon confirmado del 28-11-2026 · cinco deidades, ciclo y fases")
    respaldar()
    normalizar_draft_ysolda()
    recargar_ysolda()

    con = sqlite3.connect(DB)
    cur = con.cursor()
    for slug, datos in NUEVAS.items():
        md = limpiar_markdown(datos["markdown"], datos["title"])
        validar_notas(md, slug)
        cur.execute(
            """INSERT INTO articles
               (slug,title,subtitle,category_slug,summary,content_markdown,infobox_json,image_path,tags,views,updated_at)
               VALUES (?,?,?,?,?,?,?,NULL,?,0,CURRENT_TIMESTAMP)
               ON CONFLICT(slug) DO UPDATE SET
                 title=excluded.title, subtitle=excluded.subtitle,
                 category_slug=excluded.category_slug, summary=excluded.summary,
                 content_markdown=excluded.content_markdown, infobox_json=excluded.infobox_json,
                 image_path=NULL, tags=excluded.tags, updated_at=CURRENT_TIMESTAMP""",
            (slug, datos["title"], datos["subtitle"], "lore-mundo", datos["summary"],
             md, json.dumps(datos["infobox"], ensure_ascii=False),
             "lore,canon-confirmado,wiki-publica,2026-11-28"),
        )
        rebuild_fts(cur, slug)
        print("+ entrada:", slug)
    con.commit()

    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    dup = cur.execute(
        "SELECT COUNT(*) FROM (SELECT slug FROM articles GROUP BY slug HAVING COUNT(*)>1)"
    ).fetchone()[0]
    ysolda = cur.execute(
        "SELECT content_markdown FROM articles WHERE slug='ysolda'"
    ).fetchone()[0]
    print(f"verificación: artículos={total} fts={fts} dup={dup} "
          f"notas_ysolda={ysolda.count('<p id=\"fn')}")
    con.close()


if __name__ == "__main__":
    main()
