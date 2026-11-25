#!/usr/bin/env python3
"""
Genera los prompts para las imagenes pendientes de Braviestale, siguiendo la
regla maestra de arte del juego (anime pictorico / acuarela, formas limpias,
detalle medio-bajo, sin micrograno), sobre fondo neutro y sin texto.

Entrada: scratch/objetivos_imgs.json (lista de {slug,titulo,tipo,descripcion})
Salida:  scratch/prompts_imgs.json con {slug, archivo_sugerido, prompt}
"""

import json
import os

SCRATCH = "/home/gerardo/.hermes/cache/scratch"

BASE_ENEMIGO = (
    "Bestiary creature illustration for a fantasy RPG, anime watercolor storybook style: "
    "bold readable silhouette, clean shapes, medium-low detail, soft warm light, visible "
    "brush strokes, vivid but not noisy colors. Full body, centered, on a plain neutral "
    "light background, no text, no frame, no watermark.\n\nCreature: {desc}"
)

BASE_PERSONAJE = (
    "Character portrait for a fantasy RPG, anime watercolor storybook style: upper body, "
    "expressive face, clean shapes, medium-low detail, soft warm light, visible brush "
    "strokes. Centered on a plain neutral light background, no text, no frame, no watermark."
    "\n\nCharacter: {desc}"
)


def limpiar(desc):
    d = desc.strip()
    d = d.replace("**", "").replace("`", "")
    # quitar repeticion del titulo al inicio
    return d[:220].strip()


def main():
    objs = json.load(open(os.path.join(SCRATCH, "objetivos_imgs.json"), encoding="utf-8"))
    salida = []
    for o in objs:
        desc = limpiar(o["descripcion"])
        base = BASE_PERSONAJE if o["tipo"] == "personaje" else BASE_ENEMIGO
        prompt = base.format(desc=desc)
        carpeta = "personajes" if o["tipo"] == "personaje" else "enemies"
        salida.append({
            "slug": o["slug"],
            "titulo": o["titulo"],
            "tipo": o["tipo"],
            "carpeta": carpeta,
            "descripcion_usada": desc,
            "prompt": prompt,
        })
    json.dump(salida, open(os.path.join(SCRATCH, "prompts_imgs.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"prompts generados: {len(salida)}")
    print("\n--- ejemplo ---")
    print(json.dumps(salida[0], ensure_ascii=False, indent=1)[:700])


if __name__ == "__main__":
    main()
