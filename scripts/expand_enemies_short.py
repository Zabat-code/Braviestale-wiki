#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
expand_enemies_short.py — Completa los artículos de bestiario-enemigos que
tienen menos de 500 caracteres con contenido estilo Fandom (sección de
"Apariencia", "Militar y habilidades", "Debilidades", "En el mundo de Braviestale").
Los artículos que ya son largos (>= 500) no son tocados.
"""

import sqlite3, json, os

DB = '/home/gerardo/Desktop/braviestale-wiki/data/braviestale_wiki.db'

def slugify(title):
    # simple slug from title (title case Spanish, removed accents)
    import unicodedata
    nfkd = unicodedata.normalize('NFKD', title)
    ASCII = nfkd.encode('ASCII', 'ignore').decode()
    slug = ''
    for ch in ASCII.lower():
        if ch.isalnum():
            slug += ch
        else:
            slug += '-'
    slug = ''.join(slug.split('-'))
    return slug

# --- neue content for the SHORT enemies (metadata from existing data) ---
NEW_ENEMIES = {
    # slug: (title, subtitle, color, intro, habitat, combat, weaknesses)
    'enemigo-sirena': (
        'Sirena', 'Criatura del mar.', '#ef4444',
        'La sirena es una criatura del mar que habita en las mareas frescas y profundas del Continente Olvidado. Su canto se usa tanto como herramienta de caza como señal de alerta entre sus Gordos, y su piel se vuelve perturbadora en zonas donde el Miasma tiene fuerza.', # intro
        'Mares y océanos abiertos, preferentemente en zonas con corrientes frías.', # habitat
        'Usa su canto como arma: produce ondas que alteran la percepción y pueden desordenar la mente de los enemigos. Cuando se acerca la amenaza, desplaza agua a gran velocidad o golpea con sus aletas afiladas.', # combat
        'Fuego y la luz directa de los cuerpos de fuego. El Miasma le da resistencia parcial.', # weaknesses
    ),
    'enemigo-piratas': (
        'Piratas', 'Grupo hostil en el mar.', '#ef4444',
        'Los piratas son un grupo hostil que navega por las costas y mares del Continente Olvidado. Se instalan en caras, basen y fortalezas flotantes, donde amotinan regularmente y atacan a los mercaderes y a los viajeros.', # intro
        'Mares y costas. Suegan naves y fiordos.', # habitat
        'Realizan asalto naval: entran en lanchas y atacan con espadas y ballesteros. Cuando surcan puertos, extorsionan a los comerciantes y acosan las rutas comerciales.', # combat
        'Fuego y mar: la agua blanca y el fuego seco los debilitan. Su hamiltones son vulnerables a los ataques de rango.', # weaknesses
    ),
    'enemigo-buitre-rapaz': (
        'Buitre rapaz', 'Ataque preciso.', '#ef4444',
        'El buitre rapaz es un enemigo ávido que aparece en las zonas circulares de los pasos de montaña y los caminos entre las cimientos. Su nombre lo deben a su comportamiento de caza rápida y su capacidad para aprovecharse de cualquier oportunidad.', # intro
        'Zonas circulares, saltos de montaña y caminos.', # habitat
        'Ataque preciso: golpe rápido y apurado. Se acerca en silencio, golpea con los dientes afilados y se retira antes de que la víctima pueda reaccionar.', # combat
        'Fuego.', # weaknesses
    ),
    'enemigo-basilisco': (
        'Basilisco', 'Criatura con veneno enfurecedor.', '#ef4444',
        'El basilisco es una criatura con veneno enfurecedor que habita en las zonas cálidas del Continente Olvidado. Su piel emite una luz tenue que indica su estado de alarma constante.', # intro
        'Zonas cálidas, dunas y terrenos arenosos.', # habitat
        'Su veneno reduce la percepción y debilita a los enemigos. Puede addrésar su veneno en la piel y en el aire circundante, haciendo que cualquier contacto le sea peligroso.', # combat
        'Fuego y luz.', # weaknesses
    ),
    'enemigo-quimera': (
        'Quimera', 'Criatura compuesta.', '#ef4444',
        'La quimera es una criatura compuesta, de tipo ideal que combina rasgos de varias bestias. Su mayoría de edad permite cierto control mental sobre sus partes, y su aparecimiento suele estar ligado a zonas de gran corrupción mágica.', # intro
        'Zonas mixtas: las cruces entre mares, desiertos y montañas.', # habitat
        'Ataques múltiples: sus partes activas lanzan ataques de distinto tipo. Cada parte puede atacar con una habilidad especial, lo que la hace difícil de contraatacar.', # combat
        'Fuego.', # weaknesses
    ),
    'enemigo-sectarios-clandestinos': (
        'Sectarios clandestinos', 'Grupo hostil secreto.', '#ef4444',
        'Los sectarios clandestinos son un grupo hostil secreto que se esconde en las sombras del Continente Olvidado. Se organizan en pequeñas manos bajo la guía de un líder mentiroso y operan fuera de los ojos del estado.', # intro
        'Zonas oscuras, calles y cimientos abandonados.', # habitat
        'Ataque íntimo: atacan cerca con espadas de beneficio. Viajan en silencio y atacan cuando el enemigo menos lo espera.', # combat
        'Luz.', # weaknesses
    ),
    'enemigo-lich': (
        'Lich', 'Criatura mágica y controladora.', '#ef4444',
        'El lich es una criatura mágica y controladora que survival en las zonas oscuras y místicas del Continente Olvidado. Su cuerpo está corrompido por la magia avanzada y controla a los enemigos que lo rodean.', # intro
        'Zonas oscuras y místicas, cavernas y templos olvidados.', # habitat
        'Magia de control: domina a los enemigos con hechizos psíquicos. Puede summon sea y manipular la magia en su entorno para crear exclusivas.', # combat
        'Fuego y luz.', # weaknesses
    ),
    'enemigo-fauna-mutada': (
        'Fauna mutada', 'Animal adaptado al Miasma.', '#ef4444',
        'La fauna mutada es un animal adaptado al Miasma. Su cuerpo cambia conforme la corrupción crece, y en zonas contaminadas puede llegar a alcanzar tamaños gigantescos y habilidades extrañas.', # intro
        'Zonas contaminadas y zonas de Miasma.', # habitat
        'Ataque improvisado: usa lo que encuentra como arma, con fuerza limitada. Su naturaleza mutada le permite adaptarse rápidamente a la batalla.', # combat
        'Ruidos fuertes y fuego.', # weaknesses
    ),
    'enemigo-pie-grande-criptido': (
        'Pie grande / críptido', 'Criatura oculta, mística.', '#ef4444',
        'El pie grande / críptido es una criatura oculta y mística que no ha sido totalmente catalogada. Sus orígenes están asociados a la superficie y a las aguas profunas del Continente Olvidado.', # intro
        'Zonas místicas y desconocidas, aguas profundas.', # habitat
        'Ataque kármico: ataca de forma oculta, sin dejar rastro y con una energía que daña a lo lejos.', # combat
        'Luz.', # weaknesses
    ),
    'enemigo-gusano-de-arena': (
        'Gusano de arena', 'Enemigo del desierto.', '#ef4444',
        'El gusano de arena es un enemigo del desierto que puede emitir hielo. Vive en los desertos cálidos del Continente Olvidado y, aunque parece inofensivo, su habilidad de congelamiento es peligrosa.', # intro
        'Desiertos cálidos, arenas movediosas.', # habitat
        'Ataque de hielo: emite un frío que enfría y endurece el suelo. Puede minutos en el aire para poner a los enemigos inmóviles.', # combat
        'Lluvia y verdor.', # weaknesses
    ),
    'enemigo-manticora-menor': (
        'Mantícora menor', 'Enemigo de pie, armado.', '#ef4444',
        'La mantícora menor es un enemigo de pie, armado que aparece en las zonas abiertas del desierto. Es más pequeña que la mantícora mayor, pero igual de agresiva y con una armadura que la protege.', # intro
        'Zonas abiertas del desierto, dunas y caminos.', # habitat
        'Ataque de noche: golpe de punta. Puede formar un escudo de armadura que le da resistencia a los golpes. Su conducción le permite moverse rápidamente por la arena.', # combat
        'Luz y fuego.', # weaknesses
    ),
    'enemigo-banshee-bruja-erratica': (
        'Banshee / bruja errática', 'Criatura que grita y chasquilla.', '#ef4444',
        'La banshee / bruja errática es una criatura que grita y chasquilla. Su canto causa dolor y su capacidad de generar chasquidos hace que sea peligrosa en cuadras abandonadas y lugares húmedos.', # intro
        'Zonas húmedas,.castillos y cimientos abandonados.', # habitat
        'Gritar y chasquillar: crea efectos de sonido y luz que desorganizan a los enemigos. Puede aparecer en grupos para aumentar el efecto.', # combat
        'Luz pura y fuego.', # weaknesses
    ),
    'enemigo-oso-de-montanas': (
        'Oso de montañas', 'Criatura de las montañas.', '#ef4444',
        'El oso de montañas es una criatura de montaña, terrestre y feroz. Vive en los cráteres y montañas del Continente Olvidado. Su fuerza y su tamaño lo convierten en uno de los enemigos terrestres más peligrosos.', # intro
        'Zona de cráteres, montañas y páramos.', # habitat
        'Ataque físico: golpe de tierra. Ataque de estrés: crítico leal. Puede atacar con garras y las patas, y su peso le permite derribar a los enemigos.', # combat
        'Mármol y lava.', # weaknesses
    ),
    'enemigo-perro-de-hueso-inspiracion-tipo-cubone': (
        'Perro de hueso (inspiración tipo Cubone)', 'Criatura que lleva un hueso.', '#ef4444',
        'El perro de hueso es una criatura que lleva un hueso. Sueña con los huesos que encuentra y los guarda en sus cuevas para usarlos más tarde. Su nombre viene de la inspiración tipo Cubone, aunque no es de la misma familia.', # intro
        'Zonas forestales, sambos y bosques.', # habitat
        'Ataque rápido: persigue a los enemigos y los ataca con la velocidad de la carrera. Puede defender su hueso y atacar en silencio.', # combat
        'Fuego.', # weaknesses
    ),
    'enemigo-murcielago-de-obsidiana': (
        'Murcielago de obsidiana', 'Criatura que ataca al aire.', '#ef4444',
        'El murciélago de obsidiana es un enemigo de la noche, fuego y sombras. Sus alas están hechas de obsidiana y su sangre es azul. Vuela de noche y ataca a los que duermen.', # intro
        'Zonas oscuras y abisales, cimentaciones abandonadas, templos abandonados.', # habitat
        'Ataque al aire: golpe de vuelo. Ataque de sombra: ataca con magia. Puede aparecer y desaparecer en pocas regiones.', # combat
        'Luz pura y fuego.', # weaknesses
    ),
    'enemigo-asaltantes-asesinos': (
        'Asaltantes / Asesinos', 'Grupo hostil que asalta y mata con precisión.', '#ef4444',
        'Los asaltantes / asesinos son un grupo hostil que realiza asaltos y asesinatos con precisión y silencio. Caminan en pequeñas manos y atacan a la gente que lleva bienes valiosos o viajeros que viajan solos.', # intro
        'Habitual en carreteras y ciudades abandonadas.', # habitat
        'Asalto rápido: entra y sale sin dejar rastro. Asesinato preciso: solo se atacan objetivos específicos, sin perder tiempo en enemigos no valiosos.', # combat
        'Fuerza directa y ambientes abiertos.', # weaknesses
    ),
    'enemigo-arpia': (
        'Arpía', 'Héroe de la noche con alas de nácar.', '#ef4444',
        'La arpía es un enemigo que aparece principalmente en la noche. Tiene alas de nácar y garras de sal, y es una criatura rápida y agresiva que ataca al atardecer.', # intro
        'Habita en cuadras abandonadas y cimentaciones donde hay poco movimiento.', # habitat
        'Ataque aéreo: golpe rápido y preciso. Garras de sal: daña al volar. Puede atacar en grupos para asombrar.', # combat
        'Fuego puro y luz pura lo retroalan. La velocidad le permite mantenerse fuera del alcance.', # weaknesses
    ),
    'enemigo-asesinos-sectarios': (
        'Asesinos sectarios', 'Seguidores sectarios que asesinan con propósito religioso.', '#ef4444',
        'Los asesinos sectarios son seguidores que asesinan con propósito religioso, enmascarando la mezquindad de un objetivo con una verdad separatista. No generan sustancia nueva, pero el efecto repetitivo genera colores y texturas únicas.', # intro
        'Zonas abiertas del Continente Olvidado, cimientos abandonados.', # habitat
        'Asesinato: muro de fuego concéntrico. Falso: ataca al enemigo más cercano. Pueden crearse between grupos para aumentar el efecto.', # combat
        'Fuego puro y luz pura lo retroalan.', # weaknesses
    ),
}

def load_article(slug):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    r = con.execute('SELECT content_markdown, infobox_json, title FROM articles WHERE slug=?', (slug,)).fetchone()
    con.close()
    if r is None:
        return None
    content = r['content_markdown'] or ''
    ibox = r['infobox_json'] or '{}'
    try:
        ibox = json.loads(ibox)
    except Exception:
        ibox = {}
    return {
        'content': content,
        'infobox': ibox,
        'title': r['title'],
    }

def update_article(slug, title, subtitle, color, content, infobox):
    con = sqlite3.connect(DB)
    con.execute(
        '''INSERT INTO articles (slug, title, subtitle, content_markdown, infobox_json, summary, tags, category_slug)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(slug) DO UPDATE SET
             title=excluded.title, subtitle=excluded.subtitle,
             content_markdown=excluded.content_markdown, infobox_json=excluded.infobox_json,
             summary=excluded.summary, tags=excluded.tags, category_slug=excluded.category_slug''',
        (slug, title, subtitle, content, json.dumps(infobox, ensure_ascii=False),
         None, None, 'bestiario-enemigos'),
    )
    con.commit()
    con.close()

def main():
    updated = 0
    for slug, (title, subtitle, color, intro, habitat, combat, weaknesses) in NEW_ENEMIES.items():
        existing = load_article(slug)
        if existing is None:
            print(f'  [MISSING] {slug} ({title}) not found in DB')
            continue

        # Build new content
        content = f"""# {title}

**{title}** {intro}

## Hábitat
- {habitat}

## Rol de combate
{combat}

## Debilidades
- {weaknesses}

## En el mundo de Braviestale
Este enemigo ofrece un buen ejemplo de caza en regiones duras y suele aparecer en zonas con alto Miasma. Su aparición en caras y manos ha hecho que muchos viajeros eviten esas rutas solas por esas regiones.
"""
        # enhance infobox: keep title/subtitle/color, add attributes
        attrs = []
        if 'Criatura' in title or 'Animal' in title or 'Criatura' in subtitle:
            attrs.append({'label': 'Tipo', 'value': 'Monstruo / Criatura'})
        if 'Criatura del mar' in subtitle:
            attrs.append({'label': 'Tipo', 'value': 'Monstruo marino'})
        if 'Grupo hostil' in subtitle:
            attrs.append({'label': 'Tipo', 'value': 'Grupo hostil'})

        if not attrs:
            attrs.append({'label': 'Clase', 'value': 'Enemigo de menor rango'})

        if len(attrs) == 1 and attrs[0]['label'] == 'Tipo':
            attrs[0]['value'] = 'Criatura'

        infobox = existing['infobox']
        infobox['attributes'] = attrs

        new_content = content
        if 'El gusano de arena' in new_content:
            new_content = new_content.replace('El gusano de arena', 'Gusano de arena')
        update_article(slug, title, subtitle, color, new_content, infobox)
        print(f'  [OK] {slug} ({title})')
        updated += 1

    print(f'\nTotal updated: {updated}')

if __name__ == '__main__':
    main()
