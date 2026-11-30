"""FICH-01: la plantilla de personajes es única, desde la base y sin canon nuevo."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from character_schema import (  # noqa: E402
    SIN_DATOS, campo_para_etiqueta, campos_de_perfil, limpiar_valor, perfil_personaje,
)


class CharacterSchemaTest(unittest.TestCase):
    def test_alias_históricos_convergen_en_un_campo(self):
        self.assertEqual(campo_para_etiqueta("Padres"), "family")
        self.assertEqual(campo_para_etiqueta("Familiares"), "family")
        self.assertEqual(campo_para_etiqueta("Color de Diálogo"), "dialog_color")
        self.assertEqual(campo_para_etiqueta("color de dialogo"), "dialog_color")
        self.assertEqual(campo_para_etiqueta("ID en Código"), "code_id")
        self.assertEqual(campo_para_etiqueta("Intervencias verificadas"), "interventions")

    def test_mira_y_ysolda_comparten_el_campo_familia(self):
        mira = perfil_personaje({
            "attributes": [
                {"label": "Papel en la historia", "value": "Sanadora"},
                {"label": "Padres", "value": "Aldric (padre · fallecido); Miranda (madre)"},
            ]
        }, "DOCUMENTADO", "La sanadora del grupo")
        ysolda = perfil_personaje({
            "attributes": [
                {"label": "Familiares", "value": "Sin padres ni hermanos de sangre"},
            ]
        }, "DOCUMENTADO", "Sacerdotisa de Luz")

        def valor(perfil, clave):
            return next(f["value"] for g in perfil["groups"]
                        for f in g["fields"] if f["key"] == clave)

        self.assertIn("Aldric", valor(mira, "family"))
        self.assertIn("Sin padres", valor(ysolda, "family"))
        self.assertEqual(valor(mira, "role"), "Sanadora")
        self.assertEqual(valor(ysolda, "role"), "Sacerdotisa de Luz")
        self.assertFalse(next(f["spoiler"] for g in mira["groups"]
                              for f in g["fields"] if f["key"] == "family"))

    def test_campo_sin_respuesta_usa_placeholder_y_opcionales_se_omiten(self):
        perfil = perfil_personaje({"attributes": []}, "PENDIENTE", "")
        claves = {f["key"] for g in perfil["groups"] for f in g["fields"]}
        self.assertEqual(claves, {"role", "record_status", "origin"})
        self.assertTrue(all(f["value"] == SIN_DATOS for g in perfil["groups"]
                            for f in g["fields"] if f["key"] in {"role", "origin"}))
        self.assertNotIn("family", claves)
        self.assertNotIn("dialog_color", claves)

    def test_valores_se_limpian_sin_inventar_canon(self):
        self.assertEqual(limpiar_valor(
            "<span style='color:#fff9c4;font-weight:bold;'>■</span>", "dialog_color"), "#fff9c4")
        self.assertEqual(limpiar_valor("Aldric <br> Miranda"), "Aldric Miranda")

    def test_campos_tienen_group_y_source_para_la_tabla(self):
        perfil = perfil_personaje({"attributes": [
            {"label": "Padres", "value": "Aldric"},
        ]}, "DOCUMENTADO", "Sanadora")
        filas = campos_de_perfil("mira", perfil)
        familia = next(f for f in filas if f["field_key"] == "family")
        self.assertEqual(familia["group_key"], "identidad")
        self.assertEqual(familia["source_label"], "Padres")
        self.assertEqual(familia["missing"], 0)
        self.assertEqual(familia["value"], "Aldric")


if __name__ == "__main__":
    unittest.main()
