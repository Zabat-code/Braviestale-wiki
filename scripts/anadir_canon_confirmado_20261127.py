#!/usr/bin/env python3
"""Añade al wiki los hallazgos del barrido de lore de 2026-11-27.

Regla: cada dato lleva su autoridad y su ruta de origen. Lo confirmado por el
autor se separa de las propuestas y del material histórico. No se reescribe el
contenido previo; se anexa una sección marcada y se reconstruye FTS.

Fuentes primarias leídas:
  jh/docs/wiki_lore/CANON_CONFIRMADO.md
  jh/docs/wiki_lore/analisis/registro_autoral_20261031.md
  jh/docs/wiki_lore/analisis/matriz_npc_y_dialogos_20261031.md
  jh/docs/arcos_autor_20261011/RESOLUCIONES.txt
  jh/docs/destigio_referencias_20261011/EVOLUCION_AUTOR.txt
  jh/docs/voces_dorian_sable_20261019/ENTREGA.txt
  jh/docs/wren_invocacion_20261012/DECISIONES_AUTOR.md
  jh/docs/theron_consulta_20261012/ENTREGA.txt
  jh/docs/conversaciones_milo_20261011/ENTREGA.txt
  jh/docs/wiki_lore/festividad_enana_portador_tierra.md
"""

import json
import os
import shutil
import sqlite3

BASE = "/home/gerardo/Desktop/braviestale-wiki"
DB = os.path.join(BASE, "data", "braviestale_wiki.db")
BACKUP = os.path.join(BASE, "data", "backups", "braviestale_wiki.db.pre-canon-confirmado-20261127")
MARK = "<!-- CANON-CONFIRMADO-20261127 -->"

C = "docs/wiki_lore/CANON_CONFIRMADO.md"
R = "docs/wiki_lore/analisis/registro_autoral_20261031.md"
A = "docs/arcos_autor_20261011/RESOLUCIONES.txt"
E = "docs/destigio_referencias_20261011/EVOLUCION_AUTOR.txt"
V = "docs/voces_dorian_sable_20261019/ENTREGA.txt"
W = "docs/wren_invocacion_20261012/DECISIONES_AUTOR.md"
T = "docs/theron_consulta_20261012/ENTREGA.txt"
M = "docs/conversaciones_milo_20261011/ENTREGA.txt"
F = "docs/wiki_lore/festividad_enana_portador_tierra.md"
NPC = "docs/wiki_lore/analisis/matriz_npc_y_dialogos_20261031.md"

SECCIONES = {
    "kael": [
        ("CONFIRMADO POR GERARDO", C + ":11-15", [
            "Durante la semana en Quazelia, Kael toma el curso de vuelo por las tardes con o sin Theron. Si Theron está presente, ambos aprenden juntos.",
            "Theron quiere ser el piloto y Kael le deja hacerlo. Kael también sabe pilotar y puede hacerlo cuando Theron no esté.",
            "La decisión prevalece sobre las notas antiguas que reservaban el avión a Theron o exigían pterodáctilos si faltaba; los pterodáctilos opcionales siguen sin decidirse.",
        ]),
        ("CONFIRMADO POR GERARDO", C + ":70", [
            "Wren tiene ascendencia enana, baja estatura y cabello naranja.",
        ]),
        ("CANON DEL AUTOR", A + ":36", [
            "Kael se presenta al dueño de la casa de apuestas como vecino de Aldenbrock.",
        ]),
    ],
    "ysolda": [
        ("CONFIRMADO POR EL AUTOR", A + ":27-31", [
            "La dueña del orfanato la acogió cuando solo tenía pérdida. Quiere ofrecer esa luz a otros, tener una gran familia y abrir una casa de acogida; la cuidadora permanece sin nombre nuevo.",
            "Canta en privado, ha practicado mucho, teme que la escuchen ensayar y desea cantar en un teatro por una noche. Admite que también quiere aplausos.",
            "El amigo del orfanato organizaba apuestas por cosas cotidianas; lo adoptaron y nunca volvieron a verse. Apostar le recuerda a él, además de gustarle competir y molestarle perder.",
        ]),
        ("CONFIRMADO POR GERARDO", C + ":135-143", [
            "Ysolda usa Holy sobre sí misma, es decir, sobre el cuerpo que comparte con Destigio: la magia lo hiere gravemente y causa su destrucción definitiva, y también le causa daño mortal.",
            "Conserva solo un breve tiempo para despedirse de Kael. Es un sacrificio consciente, no una resurrección fallida.",
            "La ruta directa —obtener el avión y volar al Continente Olvidado sin desviarse ni salir de él— es la única excepción en que sobrevive.",
        ]),
        ("CONFIRMADO POR GERARDO", C + ":186-195", [
            "El gran árbol se condiciona a su muerte real. Si Ysolda vive, la recuperación del continente se expresa con vegetación y fauna pequeña, no con un memorial póstumo.",
            "La fiesta depende de completitud de arcos, no del simple paso de días ni de Ysolda viva.",
        ]),
    ],
    "mira": [
        ("CONFIRMADO POR EL AUTOR", A + ":22-25", [
            "Quiere probar vestidos, aprender a bailar, conocer una ciudad por placer y compartir una salida con su madre.",
            "Puede tener deseos ordinarios y sentir culpa a la vez; pide compañía y cercanía con humor propio sin obligar a iniciar romance ni generar afinidad repetible.",
            "El cierre con Miranda da espacio al abrazo y a lo que quieren contarse; ser cariñosa no sustituye su oficio, criterio o capacidad de decidir.",
        ]),
        ("HISTÓRICO — EXPLÍCITAMENTE NO CANON", "dataweb.db::documentation_index.content (BTM-LIST.md)", [
            "«Mira/dulces» figura entre los ejemplos marcados explícitamente como no canon en el material histórico; no debe elevarse a gusto confirmado sin ratificación.",
        ]),
    ],
    "wren": [
        ("CONFIRMADO POR GERARDO", C + ":70", [
            "Wren tiene ascendencia enana, baja estatura y cabello naranja.",
        ]),
        ("CONFIRMADO POR EL AUTOR", W + ":3-7", [
            "Puede recibir su invocación antes de Holy: el espíritu causa daño leve a dos enemigos y sana al equipo, conservando su función de apoyo; Holy debe ser claramente más fuerte.",
            "Los valores numéricos elegidos son provisionales y deben justificarse; no se han ratificado cifras de daño o curación.",
        ]),
        ("CONFIRMADO POR EL AUTOR", A + ":9-13", [
            "En Extenia, la acción «Wren · Visitar al Espíritu de Luz» concede Holy a Wren, con coste de 30 PM y sin exigir nivel 56 ni vencer al espíritu.",
        ]),
    ],
    "ralf": [
        ("CONFIRMADO POR EL AUTOR", A + ":6-13", [
            "Mientras Ralf vive y el arco está pendiente, la visita al Espíritu de Luz bendice el collar por el vínculo con el de Wren; no exige traer al enfermo a Extenia y la bendición se concede una sola vez.",
            "Con bendición, Wren abre el vínculo con Fénix y Ralf elige volver, recordando a ambos padres y conservando sus propias ganas de pescar y salir.",
            "Sin bendición, Ralf muere acompañado por Wren: es una rama nueva que sustituye la anterior resurrección incondicional. Ambos desenlaces completan el arco y desbloquean Fénix.",
        ]),
    ],
    "dorian": [
        ("CONFIRMADO POR EL AUTOR", A + ":15-20", [
            "Recibe una oferta optativa de formación para mando de división en la plaza de Ciudadela, tras recuperarse del ataque y solo si fue rescatado, vive y está disponible.",
            "Al partir sale de activos, reservas y roster de viaje. Vuelve a reserva tras dos visitas en días distintos de Kael y Mira, decide regresar por compartir el camino con ellos y conserva la aspiración de ser caballero.",
            "Si Mira murió, su diálogo reconoce la pérdida; su arco familiar con Héctor no se completa ni se sustituye con esta formación.",
        ]),
        ("CONFIRMADO POR GERARDO", C + ":72", [
            "Doran es el nombre antiguo de Dorian. Héctor vive y Dorian lo encuentra en un bar de Extenia.",
        ]),
        ("CONFIRMADO POR GERARDO", V + ":38-51", [
            "El epílogo compartido Dorian/Sable se da si Kael termina con Mira, ambos están vivos y ambos arcos están completos: «No necesitan convertirse en pareja para entenderse».",
            "El cierre visible es `campana_creditos` (`game/69_campana_final.rpy`); queda pendiente el playtest del autor.",
        ]),
    ],
    "sable": [
        ("CONFIRMADO POR GERARDO", C + ":72", [
            "Sable es ex-Sombra.",
        ]),
        ("CONFIRMADO POR EL AUTOR", R + ":90-98", [
            "De noche está en el bar salvo obligación de historia; bebiendo está más parlanchina y amigable, sobria es competitiva en el Coliseo y profesional en el gremio.",
            "La historia, ausencia, muerte o reclutamiento prevalecen sobre el horario; la convivencia no autoriza romances nuevos forzados ni reduce a los personajes a un adjetivo.",
        ]),
    ],
    "marek": [
        ("CONFIRMADO POR GERARDO", C + ":72", [
            "Puede sacrificarse para bloquear un golpe crítico contra Sable: hay intento de resurrección y despedida, sin recuperación.",
        ]),
    ],
    "belios": [
        ("CONFIRMADO POR GERARDO", C + ":72", [
            "Está muerto; Elyra visita por primera vez su tumba.",
        ]),
    ],
    "hector": [
        ("CONFIRMADO POR GERARDO", C + ":72", [
            "Héctor vive y Dorian lo halla en un bar de Extenia.",
        ]),
    ],
    "elyra": [
        ("CONFIRMADO POR GERARDO", C + ":72", [
            "Elyra tiene el Don de Viento y visita por primera vez la tumba de Belios.",
        ]),
    ],
    "alindras": [
        ("CONFIRMADO POR GERARDO", C + ":113-121", [
            "Es la madre de Elyra, sacerdotisa de las doctrinas del elemento Aire y proporciona la cura para las alteraciones.",
            "Los elfos prefieren no intervenir porque están a salvo y anteriores intentos de ayudar salieron mal; es una postura cultural descrita por el autor, no una opinión universal.",
            "No fijan todavía procedimiento, materiales, alcance ni si «True Dispel» es el nombre definitivo del tratamiento.",
        ]),
    ],
    "cargador-orco": [
        ("CONFIRMADO POR GERARDO", C + ":41-43", [
            "Los orcos son comunidades humanas expuestas durante generaciones a criaturas contaminadas, con resistencia espiritual; son más frecuentes en Extenia.",
            "El trabajador del muelle debe verse más humano y con ropa civil; el marinero verde existente se reserva para una criatura acuática con identidad distinta.",
        ]),
    ],
    "destigio": [
        ("CONFIRMADO POR EL AUTOR", E + ":6-22", [
            "Durante la Gran Guerra es caos sin mente: una criatura de hambre y destrucción, sin discursos, ideología ni deseo de culto.",
            "Al poseer al minero aparece una entidad fría que aprende a vivir entre humanos, mata por necesidad y procura no dejar rastros.",
            "Conforme domina el cuerpo advierte que envejece más rápido: la ciencia le permite concebir recuperar su poder sin límites, sin perseguir admiración ni gobierno por sí mismos.",
            "Trata a Morwena y Karmilla como mascotas y experimentos que dan buenos resultados; conocen una cara más afable, sin implicar igualdad, amor o lealtad.",
        ]),
        ("CONFIRMADO POR EL AUTOR", R + ":16-28", [
            "La secuencia vigente tiene tres batallas: Destigio humano, Lucyfer volando sobre el lago con el grupo en tierra, y forma colosal tras nueva inmersión y derrumbe.",
            "La frase literal de la aclaración: «en el segundo destio se lanza al lago de miasma con ysoda [...] los chos estas en tierra y lucifer vuela [...] la terncer al el lanzarce de nuevo al misma la tierra se derruba».",
            "Supera la distribución histórica de dos fases humanas y Lucyfer en tercera; el puente del mockup es un añadido erróneo, no un elemento autorizado.",
        ]),
        ("CONFIRMADO POR GERARDO", C + ":98-104", [
            "Los diarios indican que debe regresar al origen de la gran batalla: el Continente Olvidado. En Quazelia identifican el lugar por la descripción y el rumbo observado y entregan una brújula de navegación, no un rastreador mágico.",
        ]),
        ("CONFIRMADO POR GERARDO", C + ":137-143", [
            "Destrucción definitiva: la acción desde el huésped compartido aprovecha su vulnerabilidad actual; no queda otro núcleo superviviente por defecto. El destino de las almas retenidas y del Miasma sigue sin definirse.",
        ]),
    ],
    "theron": [
        ("CONFIRMADO", T + ":1", [
            "«Analizar» cuesta 2 PM y consume turno la primera vez por especie; las consultas posteriores muestran información sin PM ni turno y persisten en `bestiario_theron`.",
            "Puede abrirse sin PM y bajo silencio porque recuerda datos, no lanza magia. En grupos mixtos un enemigo desconocido sigue exigiendo PM. Los jefes siguen sin ficha.",
        ]),
        ("CONFIRMADO POR GERARDO", C + ":11-15", [
            "Durante la semana en Quazelia, Kael toma el curso de vuelo por las tardes con o sin Theron; si Theron está, aprenden juntos. Theron quiere ser el piloto y Kael se lo cede, aunque Kael también sabe pilotar.",
        ]),
    ],
    "milo": [
        ("CONFIRMADO / IMPLEMENTADO", M + ":4", [
            "Milo usa escala `.46` frente a `.82` de los adultos, con origen vertical de 140 px; su historia y misión mencionan sombreros de paja.",
        ]),
    ],
    "los-clanes-enanos": [
        ("CONFIRMADO POR GERARDO", C + ":25-35", [
            "Los refugiados en cuevas ya eran de baja estatura; se conservó por herencia genética, no por radiación. Un grupo de elfos los ayudó a volver al sol.",
            "Los enanos robaron tecnología rúnica a quienes los ayudaron y la combinaron con ingeniería humana; los elfos vivieron esa apropiación como profanación y quedó una rivalidad histórica.",
            "No están confirmados fechas, identidad de los responsables del robo, ciudad ancestral ni reglas detalladas de las máquinas híbridas.",
        ]),
        ("DOCUMENTADO EN JH / SIN RATIFICACIÓN EXPRESA", F + ":1-20", [
            "Jorsten Vardjord es el primer portador del don de Tierra y da nombre al Día de San Jorsten, jornada de descanso obligatorio por tradición minera.",
            "Los mineros canónicos son Grogf (jefe de cuadrilla y hermano de Thrain), Maura (esposa de Grogf y gestión de la mina), Brummel y Torkeyn (mineros jóvenes).",
        ]),
    ],
    "la-mina-de-los-enanos": [
        ("DOCUMENTADO EN JH / SIN RATIFICACIÓN EXPRESA", F + ":10-20", [
            "Orden previsto del arco: entrega de herramientas, cacería en la cueva, Día de San Jorsten en la ciudad con Grogf, Maura, Brummel y Torkeyn, y regreso del dragón de la falla.",
            "Jorsten Vardjord es el portador original del don de Tierra recordado por los enanos.",
        ]),
    ],
    "dueno-apuestas-arcos": [
        ("CANON DEL AUTOR", A + ":33-40", [
            "Es el amigo adoptado del orfanato de Ysolda; se usa el oficio como nombre visible, pendiente de que el autor le dé uno propio.",
            "Recuerda que ella negaba querer jugar, discutía las reglas al perder y celebraba días al ganar; perdió una apuesta de silencio por preguntarle si estaba triste y cantaba al recoger el patio disimulando si descubrían un oyente.",
            "En su despedida por la adopción apostaron quién lloraría primero, pero nunca quisieron comprobar el resultado. No se añaden juegos nuevos, retrato, reencuentro físico ni nombre propio.",
        ]),
    ],
    "mercader-escolta": [
        ("HISTÓRICO / PROPUESTA — NO CANON", "dataweb.db::documentation_index.content (BTM-LIST.md)", [
            "Silvan captura crías de lobo para venderlas: dato procedente de material histórico/propuesta, no canon vigente ni implementación confirmada.",
        ]),
    ],
    "greta": [
        ("HISTÓRICO / PROPUESTA — NO CANON", "dataweb.db::documentation_index.content (CONTINUIDAD-NARRATIVA.md)", [
            "El autor señaló un problema en la rutina nocturna de Greta; se registra como observación histórica, no como rutina ratificada.",
        ]),
    ],
}

NUEVOS = {
    "maque": {
        "title": "Maque",
        "subtitle": "Antagonista del orfanato · revelación indirecta",
        "category": "personajes-secundarios",
        "summary": "Antagonista del orfanato cuya biografía se revela por pistas, no en una confesión directa.",
        "content": "\n".join([
            "# Maque",
            "",
            "Antagonista del orfanato. La Prioridad de los héroes es rescatar a los niños: "
            "Maque no debe contar su biografía completa en una confesión frente al grupo.",
            "",
            MARK,
            "",
            "## Detalles autorales",
            "",
            "- **CONFIRMADO POR EL AUTOR** · `docs/wiki_lore/analisis/registro_autoral_20261031.md:129-138`:",
            "  - Los testimonios posteriores usan sueños familiares y el monstruo como amigo imaginario; el jugador interpreta pistas que los niños no comprenden.",
            "  - El refugio es subterráneo, oscuro y desagradable; la ropa oculta la putrefacción y las víctimas anteriores se sugieren sin detalles gráficos.",
            "  - La culpa no lo absuelve ni justifica entregar niños como pago; no se le vincula a Destigio sin fuente.",
            "  - Se registran zombi/Sombra, parálisis, confusión y veneno; no se añade Sueño al combate por usar sueños en la narración.",
            "- **Estado de implementación:**\n  - Prerrequisito, revisión indirecta, visita posterior y repertorio aplicados con QA focal ES/EN; arte/cubacho definitivos y recorrido completo pendientes.",
            "",
        ]),
    },
    "guardia-muralla": {
        "title": "Guardia de la muralla (corpulento)",
        "subtitle": "Rol de guardia · `guardia_muralla`",
        "category": "personajes-secundarios",
        "summary": "Guardia corpulento de Ciudadela, con relevo por tandas y diálogo diario acotado.",
        "content": "\n".join([
            "# Guardia de la muralla (corpulento)",
            "",
            "Rol identificado en runtime como `guardia_muralla`, con recurso "
            "`soldado_ciudadela_corpulento.webp` y variante `corpulento`. Tiene relevo "
            "por tandas: sus temas personales deben condicionarse a esa presentación.",
            "",
            MARK,
            "",
            "## Detalles autorales",
            "",
            "- **CONFIRMADO POR EL AUTOR** · `docs/wiki_lore/analisis/matriz_npc_y_dialogos_20261031.md:9-19`:",
            "  - Corpulento con función, comida al acabar el turno y opinión sobre otro personaje.",
            "  - Los diálogos concretos nuevos son redacción de implementación revisable, no canon ratificado por el hecho de instalarlos.",
            "  - No se crean nombres, actores, horarios ni imágenes nuevas; la matriz completa sigue pendiente de conciliación.",
            "",
        ]),
    },
    "guardia-coliseo-izq": {
        "title": "Guardia del Coliseo (rubio alto)",
        "subtitle": "Rol de guardia · `guardia_coliseo_izq`",
        "category": "personajes-secundarios",
        "summary": "Guardia rubio alto del Coliseo; su miedo a Sable depende de los slots activos.",
        "content": "\n".join([
            "# Guardia del Coliseo (rubio alto)",
            "",
            "Rol identificado en runtime como `guardia_coliseo_izq`, con recurso "
            "`soldado_ciudadela_rubio_alto.webp`. El ID separado `soldado` usa la imagen "
            "original de pelo oscuro: no se le adjudican por error los rasgos de este guardia.",
            "",
            MARK,
            "",
            "## Detalles autorales",
            "",
            "- **CONFIRMADO POR EL AUTOR** · `docs/wiki_lore/analisis/matriz_npc_y_dialogos_20261031.md:9-19`:",
            "  - Teme a Sable solo cuando ella no está entre los dos slots activos.",
            "  - Es cortés con Mira/Wren presentes y rechazó una invitación de Elyra; no tiene pareja pasada ni crueldad universal.",
            "",
        ]),
    },
    "lucyfer": {
        "title": "Lucyfer",
        "subtitle": "Forma de Destigio / Ysolda · diseño confirmado",
        "category": "bestiario-enemigos",
        "summary": "Forma fusionada de luz corrompida; diseño confirmado por el autor, con secuencia vigente revisada el 31-10-2026.",
        "content": "\n".join([
            "# Lucyfer",
            "",
            "Forma resultante de la fusión entre Ysolda y Destigio. El nombre lo reconoce "
            "Theron por los archivos del templo viejo de Quazelia; no lo inventa.",
            "",
            MARK,
            "",
            "## Diseño confirmado y secuencia vigente",
            "",
            "- **CONFIRMADO POR EL AUTOR** · `docs/wiki_lore/CANON_CONFIRMADO.md:145-161`:",
            "  - Cuerpo musculoso y andrógino, con rasgos de Ysolda y Destigio; piel blanca con venas negras, ojos amarillos sin blanco y cabello largo con mechones plateados.",
            "  - Seis alas: dos de paloma, dos de cuervo y dos de murciélago; ropa de Ysolda teñida de negro, descalza y con alquitrán.",
            "  - Según el registro vigente del 31-10, Lucyfer vuela sobre el lago en la segunda batalla; el recurso técnico `images/enemigos/lucyfer-fase3.webp` conserva ese nombre por histórico, no porque siga en tercera posición.",
            "- **PROPUESTA DEL AUTOR EN DEFINICIÓN** · `docs/wiki_lore/analisis/registro_autoral_20261031.md:50-74`:",
            "  - Vuela con lanza en el encargo de animación posterior; la documentación del 29 llamaba espada al arma. Registrar el cambio sin afirmar que siempre se llamó lanza.",
            "  - «Mal de ojo» se propone con 35% base por efecto y sorteos independientes; lista de aflicciones, resistencias y costes siguen pendientes.",
            "",
        ]),
    },
}


def respaldar():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copy2(DB, BACKUP)


def rebuild(cur, slug):
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags
                   FROM articles WHERE slug=?""", (slug,))


def main():
    print("Canon confirmado y detalles autorales — 2026-11-27")
    respaldar()
    con = sqlite3.connect(DB)
    cur = con.cursor()
    tocados = 0
    creados = 0

    for slug, bloques in SECCIONES.items():
        fila = cur.execute("SELECT content_markdown FROM articles WHERE slug=?", (slug,)).fetchone()
        if not fila:
            print("! sin artículo:", slug)
            continue
        md = fila[0] or ""
        if MARK in md:
            continue
        partes = [MARK, "", "## Canon confirmado y detalles autorales (2026-11-27)", ""]
        for autoridad, fuente, bullets in bloques:
            partes.append(f"### {autoridad}")
            partes.append("")
            partes.append(f"Fuente: `{fuente}`")
            partes.append("")
            partes += ["- " + b for b in bullets]
            partes.append("")
        md = md.rstrip() + "\n\n" + "\n".join(partes).rstrip() + "\n"
        cur.execute("UPDATE articles SET content_markdown=?, updated_at=CURRENT_TIMESTAMP WHERE slug=?",
                    (md, slug))
        rebuild(cur, slug)
        tocados += 1
        print("+", slug)

    for slug, datos in NUEVOS.items():
        if cur.execute("SELECT 1 FROM articles WHERE slug=?", (slug,)).fetchone():
            continue
        cur.execute("""INSERT INTO articles
            (slug,title,subtitle,category_slug,summary,content_markdown,infobox_json,image_path,tags,views,updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,0,CURRENT_TIMESTAMP)""",
            (slug, datos["title"], datos["subtitle"], datos["category"], datos["summary"],
             datos["content"], json.dumps({"title": datos["title"], "subtitle": datos["subtitle"]},
                                          ensure_ascii=False), None,
             "personaje,lore,canon-confirmado"))
        rebuild(cur, slug)
        creados += 1
        print("+ NUEVO", slug)

    con.commit()
    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    dup = cur.execute("SELECT COUNT(*) FROM (SELECT slug FROM articles GROUP BY slug HAVING COUNT(*)>1)").fetchone()[0]
    marcados = cur.execute("SELECT COUNT(*) FROM articles WHERE content_markdown LIKE ?", (f"%{MARK}%",)).fetchone()[0]
    print(f"actualizados={tocados} · creados={creados}")
    print(f"verificación: artículos={total} fts={fts} dup={dup} marcados={marcados}")
    con.close()


if __name__ == "__main__":
    main()
