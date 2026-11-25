#!/usr/bin/env python3
"""
Pasada final de limpieza sobre las imagenes generadas:
- recorte de bordes (por ahi queda la marca)
- flood fill mas abierto (fuzz 24%)
- eliminacion de islas considerando tinta semitransparente
Solo adopta el resultado si la transparencia total no empeora.
"""

import os
import sys

sys.path.insert(0, "/home/gerardo/Desktop/braviestale-wiki/scripts")
import numpy as np
from PIL import Image
import postproceso_imagenes as PP

OUT = "/home/gerardo/.hermes/cache/scratch/generadas"


def fraccion(ruta):
    a = np.array(Image.open(ruta).convert("RGBA"))
    return (a[..., 3] < 10).mean()


def limpiar(ruta):
    im = Image.open(ruta).convert("RGBA")
    w, h = im.size
    im2 = im.crop((int(w * 0.02), int(h * 0.02), int(w * 0.98), int(h * 0.955)))
    tmp_in = ruta + ".in.png"
    tmp_out = ruta + ".out.png"
    im2.save(tmp_in, "PNG")

    # flood fill abierto
    ancho, alto = im2.size
    esquinas = [(0, 0), (ancho - 1, 0), (0, alto - 1), (ancho - 1, alto - 1)]
    import subprocess
    cmd = ["convert", tmp_in, "-fuzz", "24%", "-fill", "none"]
    for x, y in esquinas:
        cmd += ["-draw", f"matte {x},{y} floodfill"]
    cmd.append(tmp_out)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return None

    arr = np.array(Image.open(tmp_out).convert("RGBA"))
    alfa = arr[..., 3].copy()
    m = PP._quitar_islas(alfa)
    arr[..., 3] = np.where(m, 255, 0).astype(np.uint8)
    out = Image.fromarray(arr, "RGBA")
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    final = ruta + ".final.png"
    out.save(final, "PNG")
    return final


def main():
    slugs = [f[:-4] for f in sorted(os.listdir(OUT)) if f.endswith(".png")]
    mejorados = empeorados = 0
    for s in slugs:
        ruta = os.path.join(OUT, s + ".png")
        antes = fraccion(ruta)
        try:
            final = limpiar(ruta)
        except Exception as e:
            print(f"  ERROR {s}: {str(e)[:70]}")
            continue
        if not final:
            continue
        despues = fraccion(final)
        if despues >= antes - 0.02:
            os.replace(final, ruta)
            for f in (ruta + ".in.png", ruta + ".out.png"):
                try:
                    os.remove(f)
                except OSError:
                    pass
            mejorados += 1
        else:
            empeorados += 1
            try:
                os.remove(final)
            except OSError:
                pass
            for f in (ruta + ".in.png", ruta + ".out.png"):
                try:
                    os.remove(f)
                except OSError:
                    pass
    print(f"revisadas={len(slugs)} adoptadas={mejorados} descartadas={empeorados}")


if __name__ == "__main__":
    main()
