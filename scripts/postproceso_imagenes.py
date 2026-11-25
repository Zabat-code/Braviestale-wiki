#!/usr/bin/env python3
"""
Post-proceso de imagenes generadas: fondo transparente y sin marcas.

1) ImageMagick flood-fill desde las cuatro esquinas (el fondo del generador no
   sale blanco puro, asi que el key por distancia no basta).
2) PIL/numpy: elimina islas de tinta pequenas (marcas de agua) y recorta al contenido.
"""

import os
import subprocess
from collections import deque

import numpy as np
from PIL import Image


def _flood_fill(ruta_in, ruta_out, fuzz=18):
    ancho, alto = Image.open(ruta_in).size
    esquinas = [(0, 0), (ancho - 1, 0), (0, alto - 1), (ancho - 1, alto - 1)]
    cmd = ["convert", ruta_in, "-fuzz", f"{fuzz}%", "-fill", "none"]
    for x, y in esquinas:
        cmd += ["-draw", f"matte {x},{y} floodfill"]
    cmd.append(ruta_out)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(ruta_out):
        raise RuntimeError(f"convert fallo: {r.stderr[:160]}")


def _quitar_islas(alfa, min_px=None):
    """Conserva solo las dos islas de tinta mas grandes; el resto se vuelve transparente."""
    m = alfa > 200
    h, w = m.shape
    if min_px is None:
        min_px = int(h * w * 0.004)          # <0.4% del area = probable marca
    visitada = np.zeros_like(m, dtype=bool)
    islasy_tam = []
    ys, xs = np.nonzero(m)
    for y0, x0 in zip(ys.tolist(), xs.tolist()):
        if visitada[y0, x0]:
            continue
        cola = deque([(y0, x0)])
        visitada[y0, x0] = True
        pixels = []
        while cola:
            y, x = cola.popleft()
            pixels.append((y, x))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and not visitada[ny, nx]:
                    visitada[ny, nx] = True
                    cola.append((ny, nx))
        islasy_tam.append(pixels)

    islasy_tam.sort(key=len, reverse=True)
    fuera = set()
    for isla in islasy_tam[2:]:              # conserva las 2 mas grandes
        if len(isla) < min_px:
            fuera.update(isla)
    if fuera:
        for y, x in fuera:
            m[y, x] = False
    return m


def procesar(ruta_in, ruta_out, fuzz=18):
    tmp = ruta_in + ".flood.png"
    _flood_fill(ruta_in, tmp, fuzz=fuzz)
    im = Image.open(tmp).convert("RGBA")
    arr = np.array(im)
    alfa = arr[..., 3].copy()
    m = _quitar_islas(alfa)
    arr[..., 3] = np.where(m, 255, 0).astype(np.uint8)
    out = Image.fromarray(arr, "RGBA")
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    out.save(ruta_out, "PNG")
    try:
        os.remove(tmp)
    except OSError:
        pass
    return out.size


if __name__ == "__main__":
    import sys
    print(procesar(sys.argv[1], sys.argv[2]))
