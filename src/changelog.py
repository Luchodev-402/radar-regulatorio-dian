"""
Changelog extractor
--------------------
El anexo de la DIAN trae su PROPIO changelog (sección 2.1 "Cambios incorporados
en la presente versión" y Suplemento G "Histórico de control de cambios"), donde
enumera reglas eliminadas / nuevas / ajustadas.

Lo usamos como:
  1. GROUND TRUTH para validar el detector (diff).
  2. INPUT DE ALTA SEÑAL para la capa de interpretación (LLM).

Dos bugs corregidos respecto a la primera versión:
  - El header "Cambios incorporados..." también aparece en la TABLA DE CONTENIDOS
    (al inicio del PDF), y .find() devolvía esa primera aparición -> fragmento sin
    códigos. Solución: probamos TODAS las apariciones de TODOS los marcadores y nos
    quedamos con la ventana que contiene MÁS códigos de regla.
  - Normalización de acentos con NFKD cambiaba la longitud del texto y desalineaba
    los índices. Solución: normalización 1:1 (length-preserving) con translate.
"""
from __future__ import annotations

import re

_CODE = re.compile(r"\b([A-Z]{2,4}\d{2}[a-z]?)\b")

# Frases que anclan la sección de cambios. "reglas eliminadas/nuevas" son las más
# fiables porque NO aparecen en la tabla de contenidos.
_MARKERS = [
    "reglas eliminadas",
    "reglas nuevas",
    "cambios incorporados en la presente",
    "control de cambios",
]

# Mapa 1:1 de acentos -> sin acento (preserva longitud, no desalinea índices).
_ACCENTS = str.maketrans("áéíóúüñÁÉÍÓÚÜÑ", "aeiouunAEIOUUN")


def _norm(text: str) -> str:
    return text.translate(_ACCENTS).lower()


def _all_positions(haystack: str, needle: str) -> list[int]:
    positions, start = [], 0
    while True:
        idx = haystack.find(needle, start)
        if idx == -1:
            return positions
        positions.append(idx)
        start = idx + 1


def extract_changelog(raw_text: str, window: int = 3500) -> dict:
    """
    Devuelve {'text': <mejor fragmento>, 'codes': [...]}.
    Recorre todas las apariciones de los marcadores y elige la ventana con más
    códigos de regla (así evita la tabla de contenidos).
    """
    norm = _norm(raw_text)  # misma longitud que raw_text -> índices alineados
    best = {"text": "", "codes": []}

    for marker in _MARKERS:
        for pos in _all_positions(norm, marker):
            fragment = raw_text[pos : pos + window]
            codes = sorted(set(_CODE.findall(fragment)))
            if len(codes) > len(best["codes"]):
                best = {"text": fragment, "codes": codes}

    return best


def cross_check(detected_codes: set[str], changelog_codes: list[str]) -> dict:
    """Compara lo detectado por el diff contra lo que el changelog menciona."""
    changelog = set(changelog_codes)
    return {
        "en_ambos": sorted(detected_codes & changelog),
        "solo_detector": sorted(detected_codes - changelog),
        "solo_changelog": sorted(changelog - detected_codes),
    }
