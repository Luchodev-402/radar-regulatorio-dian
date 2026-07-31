"""
Detector
--------
Responsabilidad única: comparar dos ParsedDocument (baseline vs current) y
devolver un diff ESTRUCTURADO: qué reglas se agregaron, cuáles se eliminaron
y cuáles cambiaron de descripción.

Este diff es la entrada de la capa de interpretación (LLM). Es texto pequeño y
limpio, no el PDF entero: barato de mandar al modelo y fácil de razonar.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .parser import ParsedDocument, Rule


@dataclass
class Change:
    code: str
    kind: str  # "added" | "removed" | "modified"
    before: str = ""
    after: str = ""
    page: int = 0


@dataclass
class Diff:
    source_id: str
    added: list[Change] = field(default_factory=list)
    removed: list[Change] = field(default_factory=list)
    modified: list[Change] = field(default_factory=list)

    @property
    def has_changes(self) -> bool:
        return bool(self.added or self.removed or self.modified)

    @property
    def total(self) -> int:
        return len(self.added) + len(self.removed) + len(self.modified)


def _norm(text: str) -> str:
    """Normaliza para comparar descripciones sin ruido de espacios."""
    return " ".join(text.split()).lower()


def detect(baseline: ParsedDocument, current: ParsedDocument) -> Diff:
    """Compara dos versiones y devuelve el diff estructurado."""
    diff = Diff(source_id=current.source_id)

    base_codes = set(baseline.rules)
    curr_codes = set(current.rules)

    for code in sorted(curr_codes - base_codes):
        r: Rule = current.rules[code]
        diff.added.append(Change(code=code, kind="added", after=r.description, page=r.page))

    for code in sorted(base_codes - curr_codes):
        r = baseline.rules[code]
        diff.removed.append(Change(code=code, kind="removed", before=r.description, page=r.page))

    for code in sorted(base_codes & curr_codes):
        before = baseline.rules[code].description
        after = current.rules[code].description
        if _norm(before) != _norm(after):
            diff.modified.append(
                Change(
                    code=code,
                    kind="modified",
                    before=before,
                    after=after,
                    page=current.rules[code].page,
                )
            )

    print(
        f"[detector] cambios: +{len(diff.added)} "
        f"-{len(diff.removed)} ~{len(diff.modified)}"
    )
    return diff
