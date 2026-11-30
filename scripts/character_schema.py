#!/usr/bin/env python3
"""Esquema único de fichas de personaje, generado desde el infobox de content/.

La Base de datos no almacena las 32 variantes históricas de etiquetas como si
fueran campos distintos: las normaliza a un conjunto cerrado de campos. La
fuente de verdad sigue siendo el Markdown; este módulo solo gobierna la forma
en que se clasifican y se muestran esos datos.

Política de ausencia:
* ``placeholder``: el campo pertenece a la plantilla de todo personaje; si no
  hay dato se muestra «Información aún no disponible». No afirma nada nuevo.
* ``omit``: el campo es contextual o técnico; si no hay dato se omite.

Los spoilers NO se infieren por palabras del texto. Solo se marcan con la
directiva ``<!-- spoiler -->`` inmediatamente antes de un encabezado ``##``.
"""

from __future__ import annotations

import html
import json
import re
import sqlite3
import unicodedata
from collections import OrderedDict
from typing import Any, Dict, Iterable, List, Optional

SCHEMA_VERSION = "character-fields/v1"
SIN_DATOS = "Información aún no disponible"
CAMPOS_COLUMNAS = ("slug", "field_key", "label", "group_key", "group_label", "group_order",
                   "field_order", "value", "missing", "spoiler", "source_label")
CATEGORIAS_PERSONAJE = ("personajes-principales", "personajes-secundarios")

GRUPOS = (
    ("identidad", "Identidad y origen", 1),
    ("poder", "Poder y combate", 2),
    ("registro", "Registro y continuidad", 3),
)

# (clave, etiqueta canónica, grupo, orden, política, alias históricos)
_DEFINICIONES = (
    ("role", "Papel / oficio", "identidad", 1, "placeholder",
     ("Papel en la historia", "Oficio / papel", "Rol", "Papel")),
    ("record_status", "Estado de registro", "identidad", 2, "placeholder", ()),
    ("species", "Especie / raza", "identidad", 3, "omit", ("Raza", "Especie")),
    ("origin", "Origen / procedencia", "identidad", 4, "placeholder",
     ("Lugar de origen", "Origen", "Procedencia", "Origen / vínculo geográfico", "Nacionalidad")),
    ("region", "Región", "identidad", 5, "omit", ("Región",)),
    ("location", "Localización / nodo", "identidad", 6, "omit",
     ("Localización (nodo)", "Nodo de presencia", "Zona")),
    ("age", "Edad", "identidad", 7, "omit", ("Edad",)),
    ("family", "Familia / padres", "identidad", 8, "omit",
     ("Padres", "Familiares", "Familia", "Padres y hermanos")),
    ("narrative_status", "Estatus narrativo", "identidad", 9, "omit",
     ("Estatus", "Estado")),
    ("gift", "Don / afinidad", "poder", 1, "omit",
     ("Don", "Afinidad / Don", "Afinidad")),
    ("history_gift", "Historia con el Don", "poder", 2, "omit",
     ("Historia con el Don",)),
    ("weapon", "Arma / estilo", "poder", 3, "omit",
     ("Arma", "Arma / estilo", "Arma / Combate")),
    ("stats", "Atributos destacados", "poder", 4, "omit",
     ("Atributos que más suben (1–100)", "Atributos", "Atributos que mas suben (1-100)")),
    ("archetype", "Tema / arquetipo", "poder", 5, "omit",
     ("Tema / arquetipo", "Arquetipo", "Tema")),
    ("code_id", "Identificador en código", "registro", 1, "omit",
     ("ID interno", "ID de código", "ID en Código", "Nombre en juego")),
    ("block", "Bloque", "registro", 2, "omit", ("Bloque",)),
    ("first_scene", "Primera escena registrada", "registro", 3, "omit",
     ("Primera escena registrada",)),
    ("interventions", "Intervenciones verificadas", "registro", 4, "omit",
     ("Intervencias verificadas", "Intervenciones verificadas")),
    ("dialog_color", "Color de diálogo", "registro", 5, "omit",
     ("Color de Diálogo", "Color de diálogo")),
)

def _normalizar(texto: str) -> str:
    """Normaliza una etiqueta para comparar variantes de caso y tilde."""
    descompuesto = unicodedata.normalize("NFKD", str(texto or ""))
    sin_tildes = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", sin_tildes.lower()).strip()


CAMPOS: "OrderedDict[str, Dict[str, Any]]" = OrderedDict()
_ALIAS: Dict[str, str] = {}

for _clave, _etiqueta, _grupo, _orden, _politica, _alias in _DEFINICIONES:
    CAMPOS[_clave] = {
        "key": _clave,
        "label": _etiqueta,
        "group": _grupo,
        "order": _orden,
        "missing": _politica,
        "aliases": _alias,
    }
    for _texto in (_etiqueta,) + _alias:
        _ALIAS[_normalizar(_texto)] = _clave


def normalizar_etiqueta(texto: str) -> str:
    return _normalizar(texto)


def campo_para_etiqueta(etiqueta: str) -> Optional[str]:
    return _ALIAS.get(_normalizar(etiqueta))


def limpiar_valor(valor: Any, clave: str = "") -> str:
    """Convierte un valor del infobox a texto seguro y legible."""
    texto = "" if valor is None else str(valor)
    if clave == "dialog_color":
        hex_color = re.search(r"#([0-9a-fA-F]{3,8})", texto)
        if hex_color:
            return "#" + hex_color.group(1).lower()
    texto = re.sub(r"<br\s*/?>", " ", texto, flags=re.I)
    texto = re.sub(r"<[^>]+>", "", texto)
    texto = html.unescape(texto)
    return re.sub(r"\s+", " ", texto).strip()


def perfil_personaje(infobox: Any, estado_registro: str = "",
                     subtitulo: str = "") -> Optional[Dict[str, Any]]:
    """Devuelve el perfil canónico de un personaje o ``None`` si no aplica."""
    if not isinstance(infobox, dict):
        return None

    dato_por_campo: Dict[str, Dict[str, str]] = {}
    for atributo in infobox.get("attributes") or []:
        if not isinstance(atributo, dict):
            continue
        clave = campo_para_etiqueta(atributo.get("label", ""))
        if not clave:
            continue
        valor = limpiar_valor(atributo.get("value", ""), clave)
        if not valor:
            continue
        dato_por_campo.setdefault(clave, {"value": valor, "source": atributo.get("label", "")})

    estado = limpiar_valor(estado_registro)
    if not dato_por_campo.get("record_status") and estado:
        dato_por_campo["record_status"] = {"value": estado.upper(), "source": "frontmatter.status"}

    subtitulo_limpio = limpiar_valor(subtitulo)
    if not dato_por_campo.get("role") and subtitulo_limpio:
        dato_por_campo["role"] = {"value": subtitulo_limpio, "source": "frontmatter.subtitle"}

    grupos: List[Dict[str, Any]] = []
    for group_key, group_label, group_order in GRUPOS:
        campos = []
        for clave, definicion in CAMPOS.items():
            if definicion["group"] != group_key:
                continue
            dato = dato_por_campo.get(clave)
            if dato:
                valor, es_placeholder, origen = dato["value"], False, dato["source"]
            elif definicion["missing"] == "placeholder":
                valor, es_placeholder, origen = SIN_DATOS, True, "plantilla"
            else:
                continue
            campos.append({
                "key": clave,
                "label": definicion["label"],
                "value": valor,
                "missing": es_placeholder,
                "spoiler": False,
                "source_label": origen,
                "order": definicion["order"],
            })
        if campos:
            grupos.append({
                "key": group_key,
                "label": group_label,
                "order": group_order,
                "fields": campos,
            })

    if not grupos:
        return None
    return {
        "schema": SCHEMA_VERSION,
        "groups": grupos,
    }


def campos_de_perfil(slug: str, perfil: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Aplana el perfil para la tabla consultable ``character_fields``."""
    filas = []
    for grupo in perfil.get("groups", []):
        for campo in grupo.get("fields", []):
            filas.append({
                "slug": slug,
                "field_key": campo["key"],
                "label": campo["label"],
                "group_key": grupo["key"],
                "group_label": grupo["label"],
                "group_order": grupo["order"],
                "field_order": campo["order"],
                "value": campo["value"],
                "missing": 1 if campo["missing"] else 0,
                "spoiler": 1 if campo["spoiler"] else 0,
                "source_label": campo.get("source_label", ""),
            })
    return filas


def registrar_perfil(con: sqlite3.Connection, slug: str, infobox: Any,
                     estado_registro: str = "", subtitulo: str = "") -> bool:
    """Inserta o actualiza el perfil de un personaje. Devuelve si aplicó."""
    perfil = perfil_personaje(infobox, estado_registro, subtitulo)
    con.execute("DELETE FROM character_profiles WHERE slug=?", (slug,))
    con.execute("DELETE FROM character_fields WHERE slug=?", (slug,))
    if perfil is None:
        return False
    con.execute(
        "INSERT INTO character_profiles(slug,profile_json,updated_at) VALUES (?,?,'generado')",
        (slug, json.dumps(perfil, ensure_ascii=False, sort_keys=True)),
    )
    con.executemany(
        "INSERT INTO character_fields(slug,field_key,label,group_key,group_label,"
        "group_order,field_order,value,missing,spoiler,source_label) "
        "VALUES (:slug,:field_key,:label,:group_key,:group_label,:group_order,"
        ":field_order,:value,:missing,:spoiler,:source_label)",
        campos_de_perfil(slug, perfil),
    )
    return True


def estado_real_perfiles(con: sqlite3.Connection):
    anterior = con.row_factory
    con.row_factory = sqlite3.Row
    perfiles = {
        r["slug"]: json.loads(r["profile_json"])
        for r in con.execute("SELECT slug,profile_json FROM character_profiles")
    }
    campos = {tuple(r[c] for c in CAMPOS_COLUMNAS) for r in con.execute(
        "SELECT " + ",".join(CAMPOS_COLUMNAS) + " FROM character_fields")}
    con.row_factory = anterior
    return perfiles, campos
