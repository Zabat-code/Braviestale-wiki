#!/usr/bin/env python3
"""
Genera las imagenes pendientes con Pollinations (gratis, sin login) y las deja
listas para la wiki: sin marca de agua y con fondo transparente.

- Prompt base: estilo del juego (anime pictorico/acuarela, cel shading suave,
  anatomia estilizada, NO realista/3D), cuerpo completo, fondo blanco.
- Post-proceso PIL/numpy: recorte de bordes, clave de color blanco -> alfa,
  recorte al contenido.

Salida: /home/gerardo/.hermes/cache/scratch/generadas/<slug>.png
"""

import os
import io
import json
import time
import urllib.parse
import subprocess

import numpy as np
from PIL import Image

SCRATCH = "/home/gerardo/.hermes/cache/scratch"
OUT = os.path.join(SCRATCH, "generadas")
URL_BASE = "https://image.pollinations.ai/prompt/"

import descripciones_imgs as D

ESTILO = ("anime watercolor storybook painting, hand-painted look, bold clean shapes, "
          "flat cel shading with soft translucent washes, stylized anime anatomy, "
          "medium-low detail, vivid but soft colors. NOT realistic, NOT photorealistic, "
          "NOT 3D render, no text, no frame.")

REQUISITOS = ("WIDE FULL-BODY SHOT: the entire figure must be visible from head to feet/claws "
              "with clear empty space above and below, like a full-body character reference sheet; "
              "centered, clean readable silhouette, isolated on a flat solid pure white background "
              "(#FFFFFF), no texture, no gradient, no splashes.")


def prompt_para(item):
    tipo = "creature" if item["tipo"] == "enemigo" else "character"
    desc = D.obtener(item["slug"]) or item["descripcion_usada"]
    return (f"{ESTILO} Bestiary {tipo} illustration for a fantasy RPG: {desc}. {REQUISITOS}")


import postproceso_imagenes as PP

def quitar_fondo(img):
    """Deprecado: se usa postproceso_imagenes.procesar (flood fill + islas)."""
    raise RuntimeError("usar PP.procesar")


def generar(slug, prompt, seed, timeout=240):
    """Reintenta con backoff; en 402 pasa al modelo 'turbo' (mas barato)."""
    for intento, modelo in enumerate(["flux", "turbo", "flux"]):
        url = URL_BASE + urllib.parse.quote(prompt) + \
              f"?width=1024&height=1024&nologo=true&seed={seed}&model={modelo}"
        tmp = os.path.join(SCRATCH, "_tmp_gen.png")
        r = subprocess.run(["curl", "-sL", "--max-time", str(timeout),
                            "-o", tmp, "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        code = r.stdout.strip()
        if code == "200" and os.path.exists(tmp) and os.path.getsize(tmp) >= 5000:
            im = Image.open(tmp)
            w, h = im.size
            # margen de seguridad: el recorte inferior aleja la esquina donde sale la marca
            im = im.crop((int(w * 0.03), int(h * 0.03), int(w * 0.97), int(h * 0.95)))
            limpio = tmp + ".limpio.png"
            im.save(limpio, "PNG")
            destino = os.path.join(OUT, slug + ".png")
            PP.procesar(limpio, destino)
            return destino, "ok"
        if code not in ("402", "429", "503"):
            return None, f"http {code}"
        time.sleep(20 * (intento + 1))
    return None, "cupo 402 persistente"


def main():
    os.makedirs(OUT, exist_ok=True)
    lote = json.load(open(os.path.join(SCRATCH, "prompts_imgs.json"), encoding="utf-8"))
    hechos = {os.path.splitext(f)[0] for f in os.listdir(OUT)}
    pendientes = [p for p in lote if p["slug"] not in hechos]

    # permitir reanudar desde un indice
    inicio = int(os.environ.get("INICIO", "0"))
    pendientes = pendientes[inicio:]

    print(f"pendientes: {len(pendientes)}")
    log = {}
    ruta_log = os.path.join(SCRATCH, "progreso_pollinations.json")
    if os.path.exists(ruta_log):
        log = json.load(open(ruta_log, encoding="utf-8"))

    ok = fallos = 0
    t0 = time.time()
    for i, item in enumerate(pendientes, 1):
        slug = item["slug"]
        try:
            path, msg = generar(slug, prompt_para(item), seed=abs(hash(slug)) % 9999)
        except Exception as e:
            path, msg = None, str(e)[:120]
        if path:
            log[slug] = path
            ok += 1
            print(f"[{i}/{len(pendientes)}] OK {slug} ({os.path.getsize(path)//1024}KB)")
        else:
            fallos += 1
            print(f"[{i}/{len(pendientes)}] FALLO {slug}: {msg}")
        json.dump(log, open(ruta_log, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        time.sleep(1)

    print(f"\nfin: ok={ok} fallos={fallos} en {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
