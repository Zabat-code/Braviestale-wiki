#!/usr/bin/env python3
"""
Braviestale Wiki — guía de compañeros: desbloqueo, afinidad y arcos.

Añade un artículo nuevo en `sistemas-juego` y enriquece las seis fichas de los
compañeros reclutables con tres apartados: cómo se une, cómo subir la afinidad
y cómo se desarrolla su historia. Todo el contenido procede de archivos del
juego (`game/...`) o de documentación del proyecto (`docs/...`) y se cita.

Idempotente: si el artículo ya existe se reemplaza; las secciones inyectadas
en las fichas se sustituyen entre marcadores. Respaldo previo y rebuild de FTS.

Fuentes principales:
  game/00_core.rpy, game/06_afinidad.rpy, game/07_habilidades.rpy,
  game/10_party.rpy, game/12_encargos_equipo.rpy, game/21_aldenbrock_dialogos.rpy,
  game/31_ciudadela_dialogos.rpy, game/32_ciudadela_reclutas.rpy,
  game/34_misiones_arcos_ciudadela.rpy, game/35_ajustes_sin_arte.rpy,
  game/50_arcos_mira.rpy ... game/55_arcos_sable.rpy,
  game/92_cabana_base_20261119.rpy, docs/MINIJUEGOS_CABANA_IMAGENES_20261124.md
"""

import os
import re
import shutil
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")
BACKUP = os.path.join(BASE_DIR, "data", "backups",
                      "braviestale_wiki.db.pre-guia-companeros-20261125")

SLUG_GUIA = "guia-companeros-afinidad"
INICIO = "<!-- GUIA_COMPANEROS_INICIO -->"
FIN = "<!-- GUIA_COMPANEROS_FIN -->"

GUIA_TITLE = "Guía de compañeros: desbloqueo, afinidad y arcos"
GUIA_SUBTITLE = "Cómo reunir al grupo y acercarte a cada uno"
GUIA_SUMMARY = ("Reclutamiento de los seis compañeros, escala de afinidad 0-100, "
                "habilidades y romance, con el desarrollo argumental de cada arco "
                "citado desde los archivos del juego.")
GUIA_INFOBOX = {
    "title": GUIA_TITLE,
    "subtitle": GUIA_SUBTITLE,
    "color": "#b45309",
    "attributes": [
        {"label": "Compañeros reclutables", "value": "Mira, Dorian, Theron, Wren, Elyra y Sable"},
        {"label": "Afinidad", "value": "0-100 · bloqueada / básica / mejorada / fuerte"},
        {"label": "Romance", "value": "Afinidad 80+ y personaje en la party activa"},
        {"label": "Fuente principal", "value": "game/06_afinidad.rpy · game/07_habilidades.rpy · game/10_party.rpy"},
        {"label": "Aviso", "value": "Contiene spoilers de los arcos personales"},
    ],
}
GUIA_TAGS = "sistemas-juego,companeros,afinidad,reclutamiento,guia,romance,arcos"

GUIA_CONTENT = """# Guía de compañeros: desbloqueo, afinidad y arcos

> **Aviso:** esta guía describe el desarrollo completo de los seis arcos
> personales. Si prefieres descubrirlo jugando, lee solo la tabla de
> desbloqueo y la sección «Cómo funciona la afinidad».

Hay compañeros que se unen porque les ganas una apuesta, otros porque vuelves
una tercera vez con las monedas justas, y uno que se une cuando ya llevas a todos
los demás. En Braviestale el reclutamiento no es una lista de regalos: es una
consecuencia de haber prestado atención. Esta guía reúne, con fuentes del juego,
qué hay que hacer para que cada uno dé el paso y qué ocurre después.

## Los seis de un vistazo

| Compañero | Dónde | Condición para que se una | Primer vínculo | Cierre de su arco |
|---|---|---|---|---|
| [Mira](#/wiki/mira) | Aldenbrock | Aceptar sus tres encargos, entregarlos y volver | +5 afinidad | +15 afinidad al curar a Miranda |
| [Dorian](#/wiki/dorian) | Aldenbrock | Terminar «La apuesta de los goblins» y preguntar si se une | +5 afinidad (+3 si ganas el quinto goblin) | +15 afinidad al encontrar a Héctor |
| [Theron](#/wiki/theron) | Ciudadela / monasterio | Resolver «La autoría de Theron» y ofrecerle un sitio | +5 afinidad | Tres desenlaces posibles ante Occam |
| [Wren](#/wiki/wren) | Gremio de Ciudadela | Tres contrataciones de 50 monedas y 4 combates cada una | Sin bono inicial; acuerdo sobre ingredientes raros | +20 afinidad al cerrar el arco de Ralf |
| [Elyra](#/wiki/elyra) | Muralla de Ciudadela | Tener ya a Mira, Dorian, Theron, Wren y Sable | +10 afinidad | +20 afinidad al leer la carta de Hernes |
| [Sable](#/wiki/sable) | Coliseo de Ciudadela | Ganar dos veces a Gorrak y vencerla en duelo matutino | +15 afinidad | +20 afinidad al resolverse lo de Marek |

> Fuente: `game/12_encargos_equipo.rpy`, `game/21_aldenbrock_dialogos.rpy`,
> `game/10_party.rpy`, `game/31_ciudadela_dialogos.rpy`,
> `game/32_ciudadela_reclutas.rpy`, `game/34_misiones_arcos_ciudadela.rpy`,
> `game/35_ajustes_sin_arte.rpy`, `game/50_arcos_mira.rpy` a `game/55_arcos_sable.rpy`.

## Cómo funciona la afinidad

La afinidad va de **0 a 100** y `modificar_afinidad()` la mantiene dentro de ese
rango. No hay una sola barra: hay umbrales que desbloquean comportamientos.

| Afinidad | Umbral (`umbral_afinidad`) | Efecto en la habilidad especial |
|---|---|---|
| 0-24 | `bloqueada` | La habilidad responde «Afinidad insuficiente». |
| 25-49 | `basica` | Se abre la versión simple de la habilidad. |
| 50-74 | `mejorada` | La versión mejora (más turnos, más objetivo, más curación). |
| 75-100 | `fuerte` | Mantiene la versión mejorada y permite acercarse al romance. |

Habilidades por compañero (`game/07_habilidades.rpy`):

- **Mira**: barrera de defensa mágica del grupo → barrera mayor, más turnos.
- **Dorian**: se interpone y absorbe gran parte del daño → protege al grupo 2 turnos.
- **Theron**: revela el tipo elemental del enemigo → revela también la debilidad de arma.
- **Wren**: cura al grupo → curación mayor.
- **Elyra**: debilita a un enemigo → debilita a todos los enemigos.
- **Sable**: frenesí con crítico aumentado → crítico y duración aumentados.

Para el romance, `puede_romance()` exige **afinidad 80 o más** y que el
personaje esté en `party_activa`, no solo en reserva. Las escenas de romance
existen para Mira, Wren, Elyra y Sable; en los labels revisados no hay una
escena equivalente para Dorian ni Theron, aunque ambos figuren en
`romance_state`. Rechazar una confesión baja la afinidad (Mira pierde 5) y
romper una relación la deja en 75 como máximo (`romper_romance()`).

### Formas de ganar afinidad

- **Charlas en Ciudadela**: muchas preguntas dan +1, +2 o +3 la primera vez
  (o una vez por día, según la opción). Algunas respuestas restan: en la ficha
  de Mira hay una opción con -2 (`game/31_ciudadela_dialogos.rpy`).
- **Gremio y misiones**: ayudar a ordenar los casos de Wren (+2) o preparar su
  medicina (+5) son ejemplos concretos (`game/34_misiones_arcos_ciudadela.rpy`).
- **Cabaña del sur**: bar, cena, desayuno y limpiar dan +1; trabajar, física,
  magia, patrullar y biblioteca dan +2. Compartir habitación por primera vez
  da +1 (`game/92_cabana_base_20261119.rpy`).
- **Minijuegos de la cabaña**: ganar pescar con lanza, bajada en escudo, pulso
  o tiro al blanco da +1 afinidad con el compañero y experiencia
  (`docs/MINIJUEGOS_CABANA_IMAGENES_20261124.md`).
- **Arcos personales**: las etapas finales entregan los saltos grandes:
  Mira +15, Dorian +15, Theron +15 en Quazelia, Wren +20, Elyra +20 y Sable +20.

> Fuente: `game/00_core.rpy`, `game/06_afinidad.rpy`, `game/07_habilidades.rpy`,
> `game/31_ciudadela_dialogos.rpy`, `game/34_misiones_arcos_ciudadela.rpy`,
> `game/50_arcos_mira.rpy` a `game/55_arcos_sable.rpy`,
> `game/92_cabana_base_20261119.rpy`,
> `docs/MINIJUEGOS_CABANA_IMAGENES_20261124.md`.

## Los seis, uno a uno

### Mira — la sanadora que dejó de medirlo todo dos veces

**Cómo se une.** En Aldenbrock acepta «Los encargos de Mira»: ungüento para
Bram, vendas para el soldado y un remedio para Nadia. Entrega los tres paquetes
y vuelve a hablar con ella. `terminar_encargos_mira` la añade al equipo con +5
afinidad; si la party está llena, queda en «Disponibles».

**Cómo subir la afinidad.** Además de las charlas de Ciudadela, la cabaña y los
minijuegos, sus cenas familiares y los encargos refuerzan el vínculo. La etapa
final del arco suma +15.

**Cómo se desarrolla su historia.** Al principio sabe pelear, pero «todavía no
está acostumbrada a que algo intente matarla de verdad». En el barrio de
refugiados deja de medirlo todo dos veces porque, si lo hace, alguien empeora
mientras cuenta. Después Aldric está muerto y Miranda ya no parece humana: Mira
mira la puerta de su casa y no entra, convencida de que la vida también debía
tener margen para correcciones. Con los apuntes y la técnica que le enseñó
Alindras prepara el tratamiento; la alteración cede, Miranda vuelve a ser ella,
pero Aldric no vuelve y la casa tampoco. «Hoy no sé por dónde empezar. ¿Podemos
quedarnos así un momento?» Si ambos son pareja de [Kael](#/wiki/kael), Mira y
Elyra acuerdan reglas claras para el poliamor.

> Fuente: `game/12_encargos_equipo.rpy`, `game/21_aldenbrock_dialogos.rpy`,
> `game/31_ciudadela_dialogos.rpy`, `game/50_arcos_mira.rpy`.

### Dorian — el chico que quería una armadura y aprendió a mirar antes de lanzarse

**Cómo se une.** Compite en «La apuesta de los goblins»: cuatro o cinco goblins,
según te atrevas con el quinto. Ganar o perder deja disponible el
reclutamiento; luego preguntas «¿Quieres unirte a mi equipo?» en Aldenbrock y
se une con +5. Si tú abates el quinto goblin antes que él, sumas +3 extra.

**Cómo subir la afinidad.** Charlas en Ciudadela, cabaña, minijuegos y, sobre
todo, no confundir su orgullo con una burla: aceptar que quiere ser caballero
por elegir su propio camino abre sus conversaciones. El cierre del arco da +15.

**Cómo se desarrolla su historia.** Quiere dinero, estatus y una armadura que no
haya pertenecido a su abuelo; en realidad quiere que nadie lo mire como «al hijo
del herrero del pueblo». La hombrera que usa sí fue de su abuelo caballero.
Cuando su madre cambia, Tomas cambia y su padre no vuelve, decide que no va a
perder a nadie más: «Entonces voy a hacer que dependa». Tras el rechazo de Mira,
Sable lo entrena en la taberna a esquivar sin atacar y a esperar una apertura:
«No necesito que pienses como Theron. Necesito que mires antes de lanzarte». En
Extenia encuentra a Héctor vivo en un bar; el hacha que cargó medio viaje no era
un monstruo. Su padre le dice que no puede proteger a todo el mundo, que es
parte de la familia, no su escudo. Dorian llora y por primera vez deja de buscar
algo que golpear para no sentirlo.

> Fuente: `game/12_encargos_equipo.rpy`, `game/21_aldenbrock_dialogos.rpy`,
> `game/10_party.rpy`, `game/51_arcos_dorian.rpy`.

### Theron — tres años de trabajo, un nombre ajeno y una teoría que se equivocó mejor

**Cómo se une.** Hablas con él en la Ciudadela y eliges «¿Qué necesitas?» para
abrir «La autoría de Theron». El camino pasa por el diario de Occam en el
monasterio, el códice custodiado en el sendero del Bosque y la presentación de
pruebas. Entonces `theron_desbloqueado` se activa: vuelve a hablar con él y
acepta «¿Quieres unirte al equipo?» (+5).

**Cómo subir la afinidad.** Las preguntas precisas le importan: con INT 6 en la
biblioteca, señalar que necesita fechas y método en vez de una discusión ya da
+2. Después están las charlas diarias, la cabaña, los minijuegos y los +15 de
Quazelia.

**Cómo se desarrolla su historia.** Lleva tres años trabajando en una teoría de
acoplamiento rúnico y Occam puso su nombre encima; pide gente que sepa abrir una
cerradura sin escribir un tratado sobre ella, y lleva un martillo «para ajustar
mecanismos» que también sirve si algo intenta matarlos. Tras demostrar la
autoría lo expulsan: no piensa volver a casa derrotado y pide viajar hasta
reunir dinero o encontrar una teoría que valga más que su regreso. En Quazelia
descubre que se equivocaba, y sonríe: las runas no son recipientes, son
interfaces. «Ya puedo pilotar. Y ahora sé exactamente cuánto no sé. Es una
sensación maravillosa.» El cierre le deja tres salidas: exigir el puesto de
Occam, rechazarlo y pedir su salida, o perdonarlo, corregir la autoría y
compartir el conocimiento.

> Fuente: `game/31_ciudadela_dialogos.rpy`, `game/34_misiones_arcos_ciudadela.rpy`,
> `game/10_party.rpy`, `game/53_arcos_theron.rpy`.

### Wren — la curandera que se negó a trabajar por lástima

**Cómo se une.** En el gremio de Ciudadela contrata sus servicios: 50 monedas
por cuatro combates. Durante el contrato entra en la party activa y los demás
compañeros quedan disponibles; al terminar vuelven. Después de **tres**
contrataciones dice que le conviene seguir y se queda con un trato explícito:
los ingredientes raros del botín son para ella, no los documentos ni las
recompensas de encargos.

**Cómo subir la afinidad.** Ayudarle a ordenar los casos con INT 6 da +2;
conseguir la esencia de alraune y preparar la medicina para Ralf da +5. Suman
las charlas del gremio, la cabaña, los minijuegos y los +20 del final de su arco.

**Cómo se desarrolla su historia.** Saluda preguntando cuánto paga y a qué hora
se sale; el «hola» llega después. Trabaja, hace pociones, estudia y vigila que
su hermano Ralf siga respirando. Ralf no quiere vivir solo para que ella no
tenga miedo: quiere ir a la feria, pescar un pez ridículo y elegir él el sitio
donde sentarse. Wren acepta, y él le pide que traiga pan. Para su tratamiento
buscan alraunes en el sendero. Al final, si el collar de Ralf recibió la
bendición bajo el altar de Extenia, Wren pronuncia Fénix: la luz sostiene una
puerta mientras él decide cruzar, los colgantes se quiebran y el don no puede
repetirse. Si no hay bendición, Wren se queda sosteniéndole la mano hasta el
último suspiro. En romance no admite medias tintas y rechaza empezar si ya
tienes otra pareja.

> Fuente: `game/32_irene_gremio.rpy`, `game/34_misiones_arcos_ciudadela.rpy`,
> `game/35_ajustes_sin_arte.rpy`, `game/52_arcos_wren.rpy`, `game/06_afinidad.rpy`.

### Elyra — dos siglos y todavía corre cuando algo duele

**Cómo se une.** La encuentras en la muralla de Ciudadela. No basta con hablar:
su condición es que ya estén reclutados Mira, Dorian, Theron, Wren y Sable. Si
no, ella misma lo dice: «Reúne a Mira, Dorian, Theron, Wren y Sable. Yo llego al
final, como el postre». Con el grupo completo, «¿Viajarías con nosotros?» la
hace unirse con +10.

**Cómo subir la afinidad.** Sus conversaciones diarias dan +1 o +2; en la
cabaña hay actividades compartidas con Mira que requieren que ambas tengan al
menos 15 de afinidad. El tiro al blanco con ella da +1 si ganas, y la carta de
Hernes en Lumensia abre su etapa final (+20).

**Cómo se desarrolla su historia.** Semielfa de 200 años con apariencia de 22,
disfruta de lo que encuentra y a veces usa otra aventura para aplazar una
conversación. En Lumenia abre la casa de su padre humano: Thomas no prometió
verla crecer, prometió verla nacer, y no llegó. En Slevferia su madre Alindras
le dice: «Saber cómo termina algo no significa que no valga la pena vivirlo».
Madre e hija se abrazan por primera vez en cincuenta años y acuerdan volver a
hablar sin respuestas preparadas. Después el nieto de Hernes le entrega una
carta guardada durante años y Elyra visita por primera vez desde su muerte la
tumba de Belios: «Te ves horrible. Yo sigo estupenda». Intenta sonreír, no
puede, y por fin se queda hasta terminar de llorar. Su romance no promete lo que
no se puede cumplir: «Amigos con ventajas. Suena eficiente».

> Fuente: `game/86_apoyo_mira_wren.rpy`, `game/31_ciudadela_dialogos.rpy`,
> `game/36_ciudadela_vidas_y_misiones.rpy`, `game/54_arcos_elyra.rpy`,
> `docs/MINIJUEGOS_CABANA_IMAGENES_20261124.md`.

### Sable — la samurái que eligió su propio nombre

**Cómo se une.** En el Coliseo de Ciudadela acepta hablar después de que venzas
a Gorrak dos veces: «Gánale dos veces a Gorrak. Después hablamos de pelear tú y
yo». Con `mision_coliseo` activa, el duelo solo se ofrece por la mañana; ganarlo
la añade al equipo con +15 de afinidad.

**Cómo subir la afinidad.** Las charlas del Coliseo dan +1, +2 o +3, el tiro al
blanco y la cabaña suman puntos, y la resolución de su arco entrega +20.

**Cómo se desarrolla su historia.** Antes era samurái, tenía Sombra, fuerza y
demasiada confianza; perdió el Don y aprendió a no necesitarlo. Sueña con su
antiguo grupo derrotado y con Geras desapareciendo entre gritos: Marek lo había
contratado para cuidarla sin saber cómo pedirle que volviera. En Bahía
Wyndmere nadie conoce el nombre de Sable, pero Orin reconoce la descripción de
Roselia. En el bote, con las manos limpias y las armas dejadas a un lado, le dice
a su padre: «Quiero pescar contigo. Lo de Geras todavía tenemos que hablarlo» y
le exige: «Y llámame Sable. Es el nombre que elegí». Un monstruo marino obliga a
pelear a Mano Limpia: evasión, lectura y contraataque. Marek puede sobrevivir o
morir; en ese caso ni las pociones, ni el desfibrilador, ni Fénix lo devuelven.
Su romance lo resume sin adornos: «Pelear contigo es fácil. Necesitarte es la
parte que no me gusta».

> Fuente: `game/31_ciudadela_dialogos.rpy`, `game/32_ciudadela_reclutas.rpy`,
> `game/34_misiones_arcos_ciudadela.rpy`, `game/55_arcos_sable.rpy`.

## Quienes no están en este sistema

- **Kael** es el protagonista, no un reclutamiento.
- **Bram** aparece desde el inicio de la partida y tiene su propio epílogo, pero
  no figura en el diccionario de afinidad ni tiene un label de reclutamiento en
  los archivos revisados (`game/00_core.rpy`, `game/71_epilogos.rpy`).
- **Ysolda** tiene epílogo propio y su desenlace se decide en la campaña
  principal, sin entrada en el sistema de afinidad de los seis compañeros
  (`game/71_epilogos.rpy`).
- **Marek** forma parte del arco de Sable; no se añade a `afinidad` ni a
  `agregar_companero()` (`game/00_core.rpy`, `game/55_arcos_sable.rpy`).

## Cómo se conecta con los finales

Completar los seis arcos abre la reunión de todo el grupo en la cabaña del sur
después de los epílogos individuales. Los desenlaces dependen del arco, del
reclutamiento, de la pareja y de quién siga vivo; por eso volver por una
conversación o ganar un minijuego no es solo números: cambia qué escena se
escribe al final. Ver [Finales y epílogos](#/wiki/finales-y-epilogos).

> Fuente: `game/71_epilogos.rpy`, `game/99_cierre_epilogos_20261101.rpy`.
"""

SECCIONES = {
    "mira": """### Cómo se une, cómo crece su vínculo

**Se une** en Aldenbrock cuando aceptas sus tres encargos (Bram, el soldado y
Nadia), los entregas y vuelves a hablar con ella: +5 de afinidad. Si no hay
hueco en la party activa, queda en «Disponibles».

**Sube la afinidad** con las charlas de Ciudadela, la cabaña del sur, los
minijuegos y su arco (+15 al final). Sus cenas familiares y los encargos también
cuentan; alguna respuesta áspera la baja, como la opción con -2 del diálogo de
Ciudadela.

**Su historia** va de la sanadora que sabe pelear pero no está acostumbrada a
que intenten matarla, al barrio de refugiados donde no puede medirlo todo dos
veces, al día en que Aldric está muerto y Miranda ya no parece humana. Con lo
que le enseñó Alindras prepara el tratamiento: su madre vuelve a ser ella, pero
Aldric no vuelve y la casa tampoco. Se queda abrazada y deja que la siguiente
pregunta espere. Ver la [guía de compañeros](#/wiki/guia-companeros-afinidad).

> Fuente: `game/12_encargos_equipo.rpy`, `game/21_aldenbrock_dialogos.rpy`,
> `game/31_ciudadela_dialogos.rpy`, `game/50_arcos_mira.rpy`.
""",
    "dorian": """### Cómo se une, cómo crece su vínculo

**Se une** después de «La apuesta de los goblins» en Aldenbrock: termina el
reto (aunque lo gane él) y aparece la pregunta «¿Quieres unirte a mi equipo?».
Recibe +5 de afinidad, o +8 si tú cazas el quinto goblin antes.

**Sube la afinidad** con las charlas de Ciudadela, la cabaña, los minijuegos y
el cierre de su arco (+15). Tomarse en serio su deseo de ser caballero —y no
reírse de la hombrera de su abuelo— abre algunas de sus mejores respuestas.

**Su historia** empieza con una armadura que no haya pertenecido a su abuelo y
termina en un bar de Extenia, abrazando a un padre al que creía muerto. En
medio, la familia rota, el rechazo de Mira y Sable enseñándole a esquivar sin
atacar: «No necesito que pienses como Theron. Necesito que mires antes de
lanzarte». Cuando Héctor le dice que no puede proteger a todo el mundo, Dorian
por fin deja de buscar algo que golpear. Ver la [guía de compañeros](#/wiki/guia-companeros-afinidad).

> Fuente: `game/12_encargos_equipo.rpy`, `game/21_aldenbrock_dialogos.rpy`,
> `game/10_party.rpy`, `game/51_arcos_dorian.rpy`.
""",
    "theron": """### Cómo se une, cómo crece su vínculo

**Se une** al resolver «La autoría de Theron»: diario de Occam en el
monasterio, códice en el sendero del Bosque y pruebas presentadas. Cuando
`theron_desbloqueado` se activa, hablas con él en Ciudadela y aceptas que se
una (+5).

**Sube la afinidad** con preguntas precisas —con INT 6 en la biblioteca, hablar
de fechas y método da +2—, las charlas diarias, la cabaña, los minijuegos y los
+15 de Quazelia.

**Su historia** es la de tres años de investigación con el nombre de otro.
Occam lo expulsa y Theron prefiere viajar derrotado antes que volver a casa.
En Quazelia descubre que su teoría estaba equivocada y se alegra: las runas son
interfaces, no recipientes. Ante Occam puede exigir su puesto, pedir que lo
saquen, o corregir la autoría y compartir el conocimiento. Ver la
[guía de compañeros](#/wiki/guia-companeros-afinidad).

> Fuente: `game/31_ciudadela_dialogos.rpy`, `game/34_misiones_arcos_ciudadela.rpy`,
> `game/10_party.rpy`, `game/53_arcos_theron.rpy`.
""",
    "wren": """### Cómo se une, cómo crece su vínculo

**Se une** en el gremio de Ciudadela tras tres contrataciones: 50 monedas y
cuatro combates por cada una. Al tercer contrato deja de cobrar y se queda con
un acuerdo sobre los ingredientes raros del botín.

**Sube la afinidad** ayudándole a ordenar los casos (INT 6, +2), preparando la
medicina de Ralf (+5), con las charlas del gremio, la cabaña, los minijuegos y
los +20 del final de su arco.

**Su historia** empieza con un «¿Cuánto paga?» y sigue con una casa donde
trabaja, estudia y vigila que su hermano respire. Ralf quiere ir a la feria y
elegir él el sitio; Wren aprende a dejar la bolsa de medicinas junto a la puerta
y a mirar el agua con él. Con la bendición del collar, Fénix sostiene la puerta
para que Ralf decida vivir; sin ella, Wren se queda hasta su despedida. No
admite medias tintas en el romance. Ver la [guía de compañeros](#/wiki/guia-companeros-afinidad).

> Fuente: `game/34_misiones_arcos_ciudadela.rpy`, `game/35_ajustes_sin_arte.rpy`,
> `game/52_arcos_wren.rpy`, `game/06_afinidad.rpy`.
""",
    "elyra": """### Cómo se une, cómo crece su vínculo

**Se une** en la muralla de Ciudadela solo cuando ya están reclutados Mira,
Dorian, Theron, Wren y Sable; pregunta «¿Viajarías con nosotros?» y llega con
+10 de afinidad. Si falta alguien, ella misma pide que los reúnas antes.

**Sube la afinidad** con las charlas diarias (+1 o +2), las actividades de
cabaña compartidas con Mira (algunas exigen 15 de afinidad en ambas), el tiro
al blanco y la carta de Hernes en Lumensia, que cierra su arco con +20.

**Su historia** atraviesa la casa de su padre humano en Lumenia, a Alindras en
Slevferia y la tumba de Belios. Dos siglos después sigue corriendo cuando algo
duele, pero por primera vez en décadas no busca otra aventura para escapar: se
queda hasta terminar de llorar. Ver la [guía de compañeros](#/wiki/guia-companeros-afinidad).

> Fuente: `game/86_apoyo_mira_wren.rpy`, `game/31_ciudadela_dialogos.rpy`,
> `game/36_ciudadela_vidas_y_misiones.rpy`, `game/54_arcos_elyra.rpy`.
""",
    "sable": """### Cómo se une, cómo crece su vínculo

**Se une** en el Coliseo de Ciudadela: hay que vencer dos veces a Gorrak, tener
activa `mision_coliseo` y aceptar el duelo por la mañana. La victoria la añade
al equipo con +15 de afinidad.

**Sube la afinidad** con las charlas del Coliseo (+1 a +3), el tiro al blanco,
la cabaña y el cierre de su arco (+20).

**Su historia** la lleva de samurái con Sombra a combatiente a Mano Limpia que
aprendió a no necesitar el Don. Tras el reencuentro con Marek en Bahía
Wyndmere —donde la llamaban Roselia— pesca con él y le pide que use el nombre
que ella eligió. Él puede sobrevivir al monstruo marino o no; la escuela de
dolor de Sable no se resuelve con una poción. Ver la [guía de compañeros](#/wiki/guia-companeros-afinidad).

> Fuente: `game/31_ciudadela_dialogos.rpy`, `game/32_ciudadela_reclutas.rpy`,
> `game/34_misiones_arcos_ciudadela.rpy`, `game/55_arcos_sable.rpy`.
""",
}

RELACIONES_EXTRA = """## Cómo se forma el grupo

La tabla anterior describe los vínculos; el orden en que esas personas se unen
y lo que hay que hacer para ganárselas está en la
[guía de compañeros](#/wiki/guia-companeros-afinidad).
"""


def respaldar():
    os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
    if not os.path.exists(BACKUP):
        shutil.copy2(DB_PATH, BACKUP)
        print("  + respaldo:", os.path.relpath(BACKUP, BASE_DIR))
    else:
        print("  = respaldo ya existente:", os.path.relpath(BACKUP, BASE_DIR))


def rebuild_fts(cur, slug):
    cur.execute("DELETE FROM articles_fts WHERE slug=?", (slug,))
    cur.execute("""INSERT INTO articles_fts (slug,title,subtitle,summary,content_markdown,tags)
                   SELECT slug,title,subtitle,summary,content_markdown,tags
                   FROM articles WHERE slug=?""", (slug,))


def limpiar_legado(texto):
    """Quita bloques inyectados por una versión anterior que no dejó marcadores."""
    for titulo in ("### Cómo se une, cómo crece su vínculo",
                   "## Cómo se forma el grupo"):
        texto = re.sub(r"\n*" + re.escape(titulo) + r"\n.*?(?=\n## |\Z)",
                       "\n", texto, flags=re.S)
    return texto


def inyectar(texto, bloque):
    bloque_marcado = INICIO + "\n" + bloque.strip() + "\n" + FIN
    texto = re.sub(re.escape(INICIO) + r".*?" + re.escape(FIN),
                   "", texto, flags=re.S)
    texto = re.sub(r"(?m)^<!-- GUIA_COMPANEROS_(?:INICIO|FIN) -->\n?", "", texto)
    texto = limpiar_legado(texto)
    return texto.rstrip() + "\n\n" + bloque_marcado + "\n"


def main():
    respaldar()
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    # Artículo nuevo (o reemplazo idempotente).
    cur.execute("SELECT 1 FROM articles WHERE slug=?", (SLUG_GUIA,))
    if cur.fetchone():
        cur.execute("""UPDATE articles SET title=?, subtitle=?, summary=?,
                       content_markdown=?, infobox_json=?, tags=?,
                       updated_at=CURRENT_TIMESTAMP WHERE slug=?""",
                    (GUIA_TITLE, GUIA_SUBTITLE, GUIA_SUMMARY, GUIA_CONTENT,
                     __import__("json").dumps(GUIA_INFOBOX, ensure_ascii=False),
                     GUIA_TAGS, SLUG_GUIA))
        print("  ~ actualizado:", SLUG_GUIA)
    else:
        cur.execute("""INSERT INTO articles
                       (slug,title,subtitle,category_slug,summary,content_markdown,
                        infobox_json,image_path,tags,updated_at)
                       VALUES (?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)""",
                    (SLUG_GUIA, GUIA_TITLE, GUIA_SUBTITLE, "sistemas-juego",
                     GUIA_SUMMARY, GUIA_CONTENT,
                     __import__("json").dumps(GUIA_INFOBOX, ensure_ascii=False),
                     None, GUIA_TAGS))
        print("  + nuevo:", SLUG_GUIA)
    rebuild_fts(cur, SLUG_GUIA)

    # Fichas de los seis compañeros.
    for slug, bloque in SECCIONES.items():
        fila = cur.execute("SELECT content_markdown FROM articles WHERE slug=?",
                           (slug,)).fetchone()
        if not fila:
            print("  ! falta el artículo:", slug)
            continue
        nuevo = inyectar(fila[0], bloque)
        cur.execute("""UPDATE articles SET content_markdown=?,
                       updated_at=CURRENT_TIMESTAMP WHERE slug=?""", (nuevo, slug))
        rebuild_fts(cur, slug)
        print("  ~ ficha ampliada:", slug)

    # Enlace de descubrimiento desde la tabla de relaciones.
    fila = cur.execute("SELECT content_markdown FROM articles WHERE slug=?",
                       ("relaciones-entre-personajes",)).fetchone()
    if fila:
        cur.execute("""UPDATE articles SET content_markdown=?,
                       updated_at=CURRENT_TIMESTAMP WHERE slug=?""",
                    (inyectar(fila[0], RELACIONES_EXTRA),
                     "relaciones-entre-personajes"))
        rebuild_fts(cur, "relaciones-entre-personajes")
        print("  ~ enlace añadido: relaciones-entre-personajes")

    con.commit()

    total = cur.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    fts = cur.execute("SELECT COUNT(*) FROM articles_fts").fetchone()[0]
    dup = cur.execute("""SELECT COUNT(*) FROM
                         (SELECT slug FROM articles_fts GROUP BY slug HAVING COUNT(*)>1)""").fetchone()[0]
    print("\nVerificación: artículos=%d fts=%d duplicados_fts=%d" % (total, fts, dup))
    con.close()


if __name__ == "__main__":
    main()
