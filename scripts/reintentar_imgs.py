#!/usr/bin/env python3
"""Reintento anti-cupo de las imagenes que fallaron o quedaron con fondo."""

import os
import sys
import json
import time

sys.path.insert(0, "/home/gerardo/Desktop/braviestale-wiki/scripts")
import gen_pollinations as G
import postproceso_imagenes as PP

from PIL import Image
import numpy as np

OUT = G.OUT
SCRATCH = G.SCRATCH

SLUGS = [
    "enemigo-fantasma-errante", "enemigo-karmilla-arp-a", "enemigo-minotauro",
    "enemigo-murcielago-de-obsidiana", "enemigo-oso-de-montanas",
    "enemigo-pie-grande-criptido", "enemigo-quimera", "enemigo-sectarios-clandestinos",
    "enemigo-sirena", "enemigo-vampiro", "belios", "hernes",
    "enemigo-guardi-n-de-arena", "enemigo-lobo-l-der-del-huerto",
    "enemigo-manticora-menor", "enemigo-robot-centinela",
]

prompts = {p["slug"]: p for p in json.load(open(os.path.join(SCRATCH, "prompts_imgs.json"), encoding="utf-8"))}


def alfa_ok(ruta):
    a = np.array(Image.open(ruta).convert("RGBA"))
    return (a[..., 3] < 10).mean() > 0.10


def main():
    ok, fallos = [], []
    for ronda in range(3):
        pend = [s for s in SLUGS if not (os.path.exists(os.path.join(OUT, s + ".png")) and alfa_ok(os.path.join(OUT, s + ".png")))]
        if not pend:
            break
        print(f"ronda {ronda+1}: {len(pend)} pendientes", flush=True)
        for s in pend:
            try:
                path, msg = G.generar(s, G.prompt_para(prompts[s]), seed=abs(hash(s)) % 9999)
            except Exception as e:
                path, msg = None, str(e)[:100]
            if path and alfa_ok(path):
                ok.append(s)
                print(f"  OK {s} ({os.path.getsize(path)//1024}KB)", flush=True)
            else:
                fallos.append((s, msg))
                print(f"  FALLO {s}: {msg}", flush=True)
            time.sleep(45)
        if pend:
            print("pausa larga anti-cupo (90s)...", flush=True)
            time.sleep(90)
    print(f"\nRESULTADO: ok={len(ok)} | aun fallidos={sorted(set(s for s,_ in fallos))}")


if __name__ == "__main__":
    main()
