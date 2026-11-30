"""Task 1: la wiki valida su propio site-config.json sin checkout cruzado."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

# El checker vive en scripts/, no en la raíz; el comando `unittest` no lo ve.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from check_site_config import EXPECTED_URLS, load_site_config  # noqa: E402


def test_site_config_expected_urls():
    cfg = load_site_config("site-config.json")
    assert cfg == EXPECTED_URLS
    assert cfg["donations_url"] == "https://www.paypal.me/<HANDLE_PENDIENTE>"
    assert "@" not in cfg["donations_url"]


class SiteConfigTest(unittest.TestCase):
    """Permite que `unittest` descubra la comprobación anterior."""

    def test_site_config_expected_urls(self):
        test_site_config_expected_urls()


if __name__ == "__main__":
    unittest.main()
