import os
import json
import sqlite3

BASE_DIR = "/home/gerardo/Desktop/braviestale-wiki"
DB_PATH = os.path.join(BASE_DIR, "data", "braviestale_wiki.db")

regions_data = [
    {
        "slug": "aldenbrock",
        "title": "Aldenbrock",
        "subtitle": "Aldea rural de artesanos, agricultores y origen de Kael",
        "category_slug": "facciones-reinos",
        "summary": "Aldea rural, familiar y agrícola; hogar de Kael, Bram, Mira y Dorian, marcada por el inicio de la aventura.",
        "infobox": {
            "title": "Aldenbrock",
            "subtitle": "Región Rural / Aldea de Origen",
            "attributes": [
                {"label": "Tipo", "value": "Aldea Rural & Artesanal"},
                {"label": "Clima", "value": "Templado / Boscoso"},
                {"label": "Afinidad Cultural", "value": "Tierra y Hogar"},
                {"label": "Colores Regionales", "value": "Verde bosque, Ocre, Marfil, Madera"},
                {"label": "Símbolos", "value": "Hogar, campos, camino, montañas, brote vegetal"},
                {"label": "Habitantes Clave", "value": "Kael, Bram, Mira, Dorian, Aldric"}
            ]
        },
        "content": """# Aldenbrock

**Aldenbrock** es la región inicial de *Braviestale*. Es una aldea rural, familiar, agrícola y de oficio, cuya identidad visual y comunitaria se fundamenta en el trabajo compartido, la tierra fértil y los lazos vecinales.

## Identidad Cultural
Aldenbrock no es un asentamiento militar ni imperial. Sus habitantes son campesinos, herreros, boticarios y artesanos. La vida cotidiana gira en torno a las estaciones, los ciclos de siembra y el apoyo mutuo.

## Lugares Relevantes
- **El Taller de Bram:** Espacio de herrería y carpintería donde Bram y Kael forjan herramientas y reparan enseres.
- **La Casa y Consultorio de Mira:** Punto de medicina botánica y sanación cotidiana atendido por Mira y su familia.
- **La Casa de Dorian:** Residencia tradicional de la familia de Dorian, con recuerdos de antiguas guardias.
- **Los Campos Bajos:** Extensiones de cultivo que bordean el camino principal.

## Familia Cromática y Heráldica
- **Colores:** Verde bosque, verde agrícola, crema marfil, ocre y marrón de tierra húmeda.
- **Símbolos:** La casa/hogar, los campos labrados, el arroyo cristalino y el brote vegetal discreto.
"""
    },
    {
        "slug": "puerto-ballenar",
        "title": "Puerto Ballenar",
        "subtitle": "La principal metrópolis marítima y comercial del este",
        "category_slug": "facciones-reinos",
        "summary": "Principal ciudad portuaria del este: eje del comercio, navegación transoceánica, astilleros y contratos del gremio.",
        "infobox": {
            "title": "Puerto Ballenar",
            "subtitle": "Metrópolis Portuaria",
            "attributes": [
                {"label": "Tipo", "value": "Gran Puerto Comercial"},
                {"label": "Clima", "value": "Marítimo / Costero Húmedo"},
                {"label": "Afinidad Cultural", "value": "Viento y Comercio"},
                {"label": "Colores Regionales", "value": "Azul marino profundo, Teal, Crema, Oro latón"},
                {"label": "Símbolos", "value": "Ancla, barco de vela, olas, marco marítimo"},
                {"label": "Habitantes Clave", "value": "Capitana Ree, Marinos, Mercaderes"}
            ]
        },
        "content": """# Puerto Ballenar

**Puerto Ballenar** es la principal ciudad portuaria del este en *Braviestale*. Es el nodo neurálgico del comercio marítimo, el intercambio de noticias continentales y la construcción naval.

## Identidad y Sociedad
A diferencia de una simple villa pesquera, Puerto Ballenar tiene escala de metrópolis mercantil:
- Tablones de contratos y gremios de navegantes.
- Muelles activos día y noche con mercancías exóticas y tripulaciones de múltiples orígenes.
- Vida nocturna bulliciosa en tabernas portuarias, donde circulan los rumores más recientes sobre el Miasma y rutas navales.

## Familia Cromática y Heráldica
- **Colores:** Azul marino profundo, azul verdoso / teal marítimo, crema y oro latón como acento metálico.
- **Símbolos:** El ancla ceremonial, el galeón con velas desplegadas y las olas del océano bravío.
"""
    },
    {
        "slug": "lumensia",
        "title": "Lumensia",
        "subtitle": "Ciudad sureña sagrada, bastión de la Luz y archivo del conocimiento",
        "category_slug": "facciones-reinos",
        "summary": "Ciudad sureña asociada a la luz, el aprendizaje, la sanación ceremonial, las altas academias y la dignidad litúrgica.",
        "infobox": {
            "title": "Lumensia",
            "subtitle": "Ciudad Sagrada y Académica",
            "attributes": [
                {"label": "Tipo", "value": "Ciudad Sagrada / Archivística"},
                {"label": "Clima", "value": "Cálido y Luminoso"},
                {"label": "Afinidad Cultural", "value": "Luz y Sabiduría"},
                {"label": "Colores Regionales", "value": "Marfil luminoso, Acero suave, Dorado claro, Blanco cálido"},
                {"label": "Símbolos", "value": "Arquitectura sagrada, halo solar, estrella de luz"},
                {"label": "Habitantes Clave", "value": "Sabios, Clérigos de Luz, Eruditos"}
            ]
        },
        "content": """# Lumensia

**Lumensia** es la venerada ciudad sagrada del sur en *Braviestale*. Reconocida como el faro del conocimiento espiritual y la medicina avanzada, representa la cosmovisión de la **Luz**: memoria, deber y purificación.

## Arquitectura y Cultura
- **Templos verticales:** Estructuras esbeltas de piedra clara y mármol pulido que canalizan la luz solar hacia naves ceremoniales.
- **Grandes Archivos:** Bibliotecas donde se preservan códices antiguos, genealogías y estudios sobre las afecciones del Miasma.
- **Ritos de Sanación:** Prácticas donde la botánica se combina con afinidades sagradas para tratar heridas que la medicina común no puede curar.

## Familia Cromática
- **Colores:** Marfil luminoso, azul grisáceo / acero suave, dorado claro y blanco cálido.
- **Principio de diseño:** Su identidad es de **Luz + Arquitectura Sagrada**, evitando la saturación militar de otras urbes.
"""
    },
    {
        "slug": "caleta-rovena",
        "title": "Caleta Rovena",
        "subtitle": "Ciudad costera del norte: fría, austera y resguardada por roca y mar",
        "category_slug": "facciones-reinos",
        "summary": "Asentamiento norteño protegido por ensenadas y acantilados; cultura marinera práctica, resistente y autosuficiente.",
        "infobox": {
            "title": "Caleta Rovena",
            "subtitle": "Costera Norteña",
            "attributes": [
                {"label": "Tipo", "value": "Asentamiento Costero Rocoso"},
                {"label": "Clima", "value": "Frío norteño / Vientos bravos"},
                {"label": "Afinidad Cultural", "value": "Resistencia y Mar"},
                {"label": "Colores Regionales", "value": "Verde petróleo, Salvia, Crema, Gris roca"},
                {"label": "Símbolos", "value": "Ensenada protegida, acantilados, nudo marinero"},
                {"label": "Habitantes Clave", "value": "Wren, Pescadores de altura"}
            ]
        },
        "content": """# Caleta Rovena

**Caleta Rovena** es una comunidad costera enclavada en las frías costas del norte. A diferencia del bullicio expansivo de Puerto Ballenar, Rovena es práctica, contenida y moldeada por los vientos implacables y los acantilados de piedra negra.

## Características Regionales
- **Navegación de altura:** Pescadores expertos en mareas difíciles y arrecifes traicioneros.
- **Medicina de campo:** Por el clima riguroso y los riesgos marítimos, sus médicos y boticarias (como Wren) tienen una formación excepcionalmente dura y efectiva.
- **Sociedad comunitaria:** Vínculos estrechos entre familias que comparten almacenes y salazones para soportar los inviernos.

## Familia Cromática
- **Colores:** Verde petróleo, verde mar oscuro, salvia, crema y gris carbón/roca.
"""
    },
    {
        "slug": "bahia-wyndmere",
        "title": "Bahía Wyndmere",
        "subtitle": "Ciudad costera sureña: atrevida, aventurera y en constante movimiento",
        "category_slug": "facciones-reinos",
        "summary": "Región marítima sureña más inquieta y móvil, famosa por sus navegantes audaces, contrabandistas y artesanos del viento.",
        "infobox": {
            "title": "Bahía Wyndmere",
            "subtitle": "Bahía de Corsarios y Mercaderes",
            "attributes": [
                {"label": "Tipo", "value": "Bahía de Exploración y Comercio Libre"},
                {"label": "Clima", "value": "Costero sureño cálido / Brisas rápidas"},
                {"label": "Afinidad Cultural", "value": "Viento y Libertad"},
                {"label": "Colores Regionales", "value": "Carbón, Azul petróleo oscuro, Oro envejecido"},
                {"label": "Símbolos", "value": "Vela inclinada, viento, ola espiral, rosa de navegación"}
            ]
        },
        "content": """# Bahía Wyndmere

**Bahía Wyndmere** es la región costera más atrevida y dinámica del sur de *Braviestale*. Su población vive al ritmo del viento veloz y las corrientes que conectan con los confines inexplorados del mapa.

## Cultura y Espíritu
- **Exploradores y audaces:** Cuna de pilotos de barcos rápidos que se aventuran más allá de las cartas de navegación aprobadas.
- **Mercados flotantes:** Puestos comerciales montados sobre pontones y barcazas comunicadas por pasarelas de madera.
- **Espíritu independiente:** Fuerte recelo hacia la autoridad de los imperios centrales y devoción pragmática al viento.

## Familia Cromática
- **Colores:** Carbón, azul petróleo muy oscuro, oro envejecido y salpicaduras frías de espuma marina.
"""
    },
    {
        "slug": "slevferia",
        "title": "Slevferia",
        "subtitle": "El santuario élfico en el umbral entre el plano físico y el espiritual",
        "category_slug": "facciones-reinos",
        "summary": "Frontera sagrada y rúnica habitada por los elfos; bosque ancestral donde las leyes de la materia y el espíritu se entrelazan.",
        "infobox": {
            "title": "Slevferia",
            "subtitle": "Frontera Élfica Sagrada",
            "attributes": [
                {"label": "Tipo", "value": "Santuario Espiritual Ancestral"},
                {"label": "Clima", "value": "Neblinas perpetuas / Luz filtrada"},
                {"label": "Afinidad Cultural", "value": "Ciclo Espiritual y Runas"},
                {"label": "Símbolos", "value": "Runas litúrgicas, geometría sagrada, árbol del umbral"},
                {"label": "Habitantes Clave", "value": "Lyanwe, Elfos de la Frontera"}
            ]
        },
        "content": """# Slevferia

**Slevferia** es el territorio élfico que custodia la frontera entre el mundo tangible y el reino espiritual en *Braviestale*. Para los elfos no es una nación con fronteras políticas, sino un umbral vivo.

## Cosmovisión Élfica
- **El Ciclo de las Almas:** Los elfos conservan la memoria de cómo las almas descansaban antes de la fractura causada por el Miasma.
- **Arquitectura Rúnica:** Ciudadelas integradas en árboles milenarios donde no se cortó una sola rama para construir; los edificios se guían mediante glifos luminosos.
- **Tensión histórica con los humanos:** Los elfos guardan dolor y desconfianza por la apropiación imprudente de runas mágicas en el pasado.
"""
    },
    {
        "slug": "quazelia",
        "title": "Quazelia",
        "subtitle": "Civilización tecnológica aislada con ingeniería rúnica y autómatas",
        "category_slug": "facciones-reinos",
        "summary": "Civilización tecnológicamente avanzada al este del Continente Olvidado; arquitectura modular, hangares y aleaciones únicas.",
        "infobox": {
            "title": "Quazelia",
            "subtitle": "Nación Tecnológica Aislada",
            "attributes": [
                {"label": "Tipo", "value": "Enclave Tecnológico / Magitech"},
                {"label": "Clima", "value": "Aislado / Clima controlado"},
                {"label": "Afinidad Cultural", "value": "Fuego, Metal y Lógica"},
                {"label": "Símbolos", "value": "Módulos geométricos, glifos lumínicos, engranajes rúnicos"},
                {"label": "Habitantes Clave", "value": "Lía de Quazelia, Ingenieros de Alba"}
            ]
        },
        "content": """# Quazelia

**Quazelia** es una avanzada civilización aislada en el extremo oriental del mapa. Su desarrollo difiere radicalmente del resto de los reinos: combinaron el estudio de minerales raros con ingeniería rúnica para crear una sociedad automatizada.

## Aspectos Clave
- **Autómatas y Maquinaria:** Creaciones mecánicas impulsadas por núcleos rúnicos que realizan labores industriales y defensivas.
- **Estética Modular:** Estructuras limpias, hangares metálicos y señalética luminosa sin los ornamentos medievales del continente.
- **Aislamiento prudente:** Mantienen vigilancia estricta hacia el Miasma del Continente Olvidado que los rodea por tierra.
"""
    },
    {
        "slug": "extenia",
        "title": "Extenia",
        "subtitle": "Nación militarista del norte con disciplina estatal e industria pesada",
        "category_slug": "facciones-reinos",
        "summary": "Poderosa nación norteña caracterizada por su disciplina militar, estética estatal semi-moderna y pragmatismo sin tapujos.",
        "infobox": {
            "title": "Extenia",
            "subtitle": "Potencia Militar del Norte",
            "attributes": [
                {"label": "Tipo", "value": "Estado Militarizado"},
                {"label": "Clima", "value": "Frío riguroso / Tierras altas"},
                {"label": "Afinidad Cultural", "value": "Acero, Disciplina y Deber"},
                {"label": "Símbolos", "value": "Estandarte geométrico, espadas cruzadas, murallas de hierro"}
            ]
        },
        "content": """# Extenia

**Extenia** es la potencia militar del norte en *Braviestale*. Su sociedad está organizada en jerarquías rígidas y su infraestructura refleja una eficiencia casi industrial comparada con el resto de los señoríos feudales.

## Rasgos Militares y Sociales
- **Cadena de mando inflexible:** Ciudadanos educados desde temprana edad en la defensa colectiva y el deber estatal.
- **Tecnología de asedio y defensa:** Forjas de acero endurecido y fortificaciones capaces de resistir embates prolongados del Miasma.
- **Presencia exterior:** Estandartes y destacamentos de Extenia patrullan pasos estratégicos, frecuentemente en tensión con los gremios independientes.
"""
    },
    {
        "slug": "continente-olvidado",
        "title": "Continente Olvidado",
        "subtitle": "La gran civilización caída, devorada por la ceniza, ruinas y el Miasma",
        "category_slug": "facciones-reinos",
        "summary": "Vasto territorio en ruinas que alguna vez albergó el corazón del mundo antiguo; hoy cubierto de ceniza, bestias y ecos espirituales.",
        "infobox": {
            "title": "Continente Olvidado",
            "subtitle": "Tierras Malditas / Ruinas Antiguas",
            "attributes": [
                {"label": "Tipo", "value": "Ruina Continental / Zona de Desastre"},
                {"label": "Peligro", "value": "Extremo (Miasma letal)"},
                {"label": "Afinidad Cultural", "value": "Sombra y Ruina"},
                {"label": "Amenazas", "value": "Ghouls, Vampiros, Slimes negros, Liches, Demonios"}
            ]
        },
        "content": """# Continente Olvidado

El **Continente Olvidado** es el escenario central de la tragedia histórica de *Braviestale*. Lo que en épocas remotas fue la cúspide de la civilización y el imperio, hoy yace fragmentado en ruinas sepultadas por ceniza y miasma.

## Naturaleza del Entorno
- **Ecosistema de Miasma:** El suelo destila sustancias corrosivas y las criaturas que lo habitan han mutado hacia el carroñeo espiritual.
- **Arquitectura Monumental Caída:** Colosos de piedra partida, arcos triunfales desmoronados y bibliotecas sepultadas donde aguardan los secretos de la caída.
- **Expediciones y Riesgo:** Solo cazadores de élite y expediciones respaldadas por afinidades de Luz se atreven a adentrarse, pues quienes mueren allí corren el riesgo de no cruzar el ciclo espiritual.
"""
    }
]

def load():
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    
    count = 0
    for reg in regions_data:
        cur.execute("""
            INSERT OR REPLACE INTO articles
            (slug, title, subtitle, category_slug, summary, content_markdown, infobox_json, tags, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            reg["slug"],
            reg["title"],
            reg["subtitle"],
            reg["category_slug"],
            reg["summary"],
            reg["content"],
            json.dumps(reg["infobox"], ensure_ascii=False),
            f"region,{reg['slug']},facciones-reinos"
        ))
        
        cur.execute("DELETE FROM articles_fts WHERE slug = ?", (reg["slug"],))
        cur.execute("""
            INSERT INTO articles_fts (slug, title, subtitle, summary, content_markdown, tags)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (reg["slug"], reg["title"], reg["subtitle"], reg["summary"], reg["content"], f"region,{reg['slug']}"))
        
        count += 1
        print(f"Loaded region: {reg['title']}")
        
    con.commit()
    con.close()
    print(f"\nSuccessfully loaded {count} canonical regions into braviestale_wiki.db!")

if __name__ == "__main__":
    load()
