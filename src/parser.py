"""
Parser
------
Convierte un PDF del anexo técnico en una estructura comparable:
{código_de_regla -> descripción}.

Aprendizaje del PDF real (anexo v1.9, 753 páginas):
- Los códigos viven en la columna `ID` de las tablas, al INICIO de la fila.
- Formato real: 2-4 letras + 2 dígitos + letra minúscula opcional.
  Ejemplos: FAB01, FAD09c, FAJ44b, LGC01, VLR01, CBF03a.
- Si NO anclamos a inicio de línea, capturamos códigos incrustados en XPaths,
  literales y ruido -> por eso salían 1574. Con el ancla, el ruido cae.

Señal robusta vs. ruidosa:
- added / removed (diferencia de conjuntos de códigos) = MUY confiable.
- modified (cambio de texto de la descripción) = ruidoso, porque la extracción
  de PDF fragmenta columnas. Para "modified" conviene apoyarse en el changelog
  del propio documento (ver src/changelog.py) en vez de confiar 100% en el texto.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import pdfplumber


@dataclass
class Rule:
    code: str
    description: str
    page: int
    is_validation: bool = False  # True si la fila menciona Rechazo/Notificación


@dataclass
class ParsedDocument:
    source_id: str
    rules: dict[str, Rule] = field(default_factory=dict)
    raw_text: str = ""

    def __len__(self) -> int:
        return len(self.rules)


# Código de regla anclado al inicio de la fila (columna ID).
# Ajusta aquí si al inspeccionar ves un formato distinto.
_CODE_AT_LINE_START = re.compile(r"^\s*([A-Z]{2,4}\d{2}[a-z]?)\b")


def parse(
    pdf_path: str | Path,
    source_id: str,
    rule_code_pattern: str | None = None,  # se ignora; ver nota abajo
    page_range: tuple[int, int] | None = None,
) -> ParsedDocument:
    """
    Lee el PDF y devuelve un ParsedDocument.

    page_range: (inicio, fin) 1-indexed para limitar el parseo (más rápido y
    preciso). Ej: la sección de reglas de validación arranca ~pág. 373.
    Si es None, recorre todo el documento.
    """
    doc = ParsedDocument(source_id=source_id)
    text_chunks: list[str] = []

    print(f"[parser] abriendo: {Path(pdf_path).name}")
    with pdfplumber.open(pdf_path) as pdf:
        pages = pdf.pages
        if page_range:
            lo, hi = page_range
            pages = pdf.pages[lo - 1 : hi]
            offset = lo
        else:
            offset = 1

        for i, page in enumerate(pages):
            page_num = offset + i
            text = page.extract_text() or ""
            text_chunks.append(text)

            for line in text.splitlines():
                m = _CODE_AT_LINE_START.match(line)
                if not m:
                    continue
                code = m.group(1)
                description = line[m.end():].strip(" .:-\t")
                is_val = ("Rechazo" in line) or ("Notificación" in line)
                # Nos quedamos con la aparición más "rica" (descripción más larga).
                if code not in doc.rules or len(description) > len(doc.rules[code].description):
                    doc.rules[code] = Rule(
                        code=code, description=description, page=page_num, is_validation=is_val
                    )

    doc.raw_text = "\n".join(text_chunks)
    n_val = sum(1 for r in doc.rules.values() if r.is_validation)
    print(f"[parser] {len(doc.rules)} códigos ({n_val} con marca de validación) en {source_id}")
    return doc


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        parsed = parse(sys.argv[1], "test")
        print("\n--- muestra de códigos detectados ---")
        for i, (code, rule) in enumerate(parsed.rules.items()):
            if i >= 20:
                break
            flag = "[VAL]" if rule.is_validation else "     "
            print(f"  {flag} {code}: {rule.description[:70]}")
