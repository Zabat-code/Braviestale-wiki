"""Valida el site-config.json de este repo contra constantes fijas compartidas.

Copia idéntica en la wiki y en la demo: no se hace checkout cruzado.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

EXPECTED_URLS = {
    "demo_url": "https://zabat-code.github.io/Braviestale-demo/",
    "wiki_url": "https://zabat-code.github.io/Braviestale-wiki/",
    "manual_url": "https://zabat-code.github.io/Braviestale-demo/manual.html",
    "guia_url": "https://zabat-code.github.io/Braviestale-demo/guia.html",
    "donations_url": "https://www.paypal.me/<HANDLE_PENDIENTE>",
}

CONFIG_PATH = Path(__file__).resolve().parents[1] / "site-config.json"


def load_site_config(path: str) -> dict:
    """Lee el JSON y exige exactamente las cinco claves, todas con valor str."""
    datos = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(datos, dict):
        raise ValueError("site-config.json debe ser un objeto JSON")
    llaves = set(datos)
    if llaves != set(EXPECTED_URLS):
        faltan = sorted(set(EXPECTED_URLS) - llaves)
        sobran = sorted(llaves - set(EXPECTED_URLS))
        raise ValueError(f"claves incorrectas: faltan {faltan}, sobran {sobran}")
    for clave, valor in datos.items():
        if not isinstance(valor, str):
            raise ValueError(f"{clave} debe ser str, no {type(valor).__name__}")
    return datos


def main() -> int:
    try:
        cfg = load_site_config(str(CONFIG_PATH))
    except (OSError, ValueError) as exc:
        print(f"FAIL: {exc}")
        return 1
    if cfg != EXPECTED_URLS:
        print("FAIL: los valores no coinciden con EXPECTED_URLS")
        return 1
    print("PASS: site-config.json válido")
    return 0


if __name__ == "__main__":
    sys.exit(main())
