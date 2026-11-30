"""Task 3: banner fijo de Historia y acordeón técnico único en la SPA."""

from __future__ import annotations

import unittest
from pathlib import Path


def test_historia_tiene_banner_y_spoiler_marker():
    js = Path("public/js/app.js").read_text()
    css = Path("public/css/wiki.css").read_text()
    assert 'data-nav="historia"' in js
    assert 'wiki-spoiler-banner' in js
    assert '.wiki-spoiler-banner' in css
    assert 'SPOILER_RE' not in js


def test_acordeon_unico_y_sanitizado():
    js = Path("public/js/app.js").read_text()
    assert js.count('Procedencia y datos técnicos') == 1
    assert 'Identificador interno' not in js.split('Procedencia y datos técnicos')[0]


def test_nav_y_campos_registro_dentro_del_acordeon():
    js = Path("public/js/app.js").read_text()
    html = Path("public/index.html").read_text()
    css = Path("public/css/wiki.css").read_text()
    assert 'data-nav="guia"' in html
    assert 'data-nav="historia"' in html
    assert "article.category_slug === 'historia'" in js
    assert "grupo.key === 'registro'" in js
    assert 'position: sticky' in css


class PublicAssetsTest(unittest.TestCase):
    """Permite que `unittest` descubra las comprobaciones anteriores."""

    def test_historia_tiene_banner_y_spoiler_marker(self):
        test_historia_tiene_banner_y_spoiler_marker()

    def test_acordeon_unico_y_sanitizado(self):
        test_acordeon_unico_y_sanitizado()

    def test_nav_y_campos_registro_dentro_del_acordeon(self):
        test_nav_y_campos_registro_dentro_del_acordeon()


if __name__ == "__main__":
    unittest.main()
