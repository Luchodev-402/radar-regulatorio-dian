"""
Interpreter (capa de IA) — el corazón del reto
----------------------------------------------
Toma los cambios detectados (diff + changelog oficial) y le pide a Claude que
INTERPRETE EL IMPACTO para el producto de Alegra: qué implica, qué componente
toca, severidad, requerimiento accionable y qué verificar.

La salida es un JSON estructurado cuyos campos alimentan directamente los tres
insumos de la Parte 2 del reto:
  - resumen_ejecutivo / severidad / areas_afectadas / implicacion  -> RIA
  - requerimiento                                                  -> RRD
  - gap_a_verificar                                                -> Gap Analysis

`summarize()` queda como fallback determinístico (sin LLM) por si no hay API key
o la llamada falla, para que el pipeline nunca se caiga.
"""
from __future__ import annotations

import json

from .detector import Diff

MODEL = "claude-sonnet-5"

SYSTEM_PROMPT = """Eres analista del equipo de Product Regulation de Alegra, un software de \
facturación electrónica y contabilidad que opera en varios países de Latinoamérica. Tu trabajo \
es traducir cambios normativos de las entidades fiscales (como la DIAN en Colombia) en \
accionables concretos para los equipos de Producto e Ingeniería.

Te entregan los cambios detectados en las reglas de validación del anexo técnico de factura \
electrónica (comparando dos versiones), junto con el changelog oficial del documento.

Tu tarea NO es resumir ni reescribir el texto. Es INTERPRETAR EL IMPACTO: qué implica cada \
cambio para el producto de Alegra, qué componente toca, qué tan urgente es y qué debe hacer \
Ingeniería.

Responde ÚNICAMENTE con un objeto JSON válido: sin texto adicional, sin markdown, sin ```json. \
Estructura exacta:
{
  "resumen_ejecutivo": "2-3 frases sobre el conjunto de cambios y por qué importan",
  "severidad_global": "alta | media | baja",
  "areas_afectadas": ["áreas del producto afectadas"],
  "cambios": [
    {
      "codigo": "código de la regla",
      "tipo": "nueva | eliminada | modificada",
      "que_cambio": "qué exige la regla, en lenguaje claro",
      "implicacion_producto": "qué implica concretamente para el producto de facturación de Alegra",
      "componente": "parte del producto que toca (validación de factura, catálogo de impuestos, generación de XML, etc.)",
      "severidad": "alta | media | baja",
      "requerimiento": "requisito accionable que se deriva (insumo para el RRD)",
      "accion_ingenieria": "qué debe implementar o revisar Ingeniería",
      "gap_a_verificar": "qué verificar del estado actual del producto para saber si ya cumple (insumo para el Gap Analysis)"
    }
  ]
}

Si no tienes certeza sobre un detalle técnico, dilo explícitamente en el campo (ej. "requiere \
verificar contra la implementación actual") en vez de inventar. Nunca inventes el contenido de la norma."""


def _build_payload(source_meta, changelog_text, confirmed_codes, added, removed):
    return f"""FUENTE: {source_meta.get('entity')} — {source_meta.get('country')}
DOCUMENTO: {source_meta.get('description')}

CAMBIOS DETECTADOS POR EL DIFF (comparación de versiones):
- Reglas nuevas: {', '.join(added) if added else 'ninguna'}
- Reglas eliminadas: {', '.join(removed) if removed else 'ninguna'}

REGLAS CONFIRMADAS CONTRA EL CHANGELOG OFICIAL: {', '.join(confirmed_codes) if confirmed_codes else 'ninguna'}

TEXTO DEL CHANGELOG OFICIAL (fuente autoritativa de qué cambió):
\"\"\"
{changelog_text}
\"\"\"

Interpreta el impacto de estos cambios para el producto de Alegra y responde con el JSON especificado."""


def _parse_json(text: str) -> dict:
    """Extrae y parsea el JSON de la respuesta, tolerante a fences o prosa extra."""
    text = text.strip()
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end != -1:
        text = text[start : end + 1]
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        return {"error": f"respuesta no-JSON: {e}", "raw": text[:2000]}


def interpret_with_llm(source_meta, changelog_text, confirmed_codes, added, removed) -> dict:
    """Llama a Claude y devuelve el análisis de impacto estructurado."""
    from anthropic import Anthropic  # import local: no rompe el módulo si falta

    client = Anthropic()  # lee ANTHROPIC_API_KEY del entorno
    payload = _build_payload(source_meta, changelog_text, confirmed_codes, added, removed)
    print(f"[interpreter] llamando a {MODEL}...")
    msg = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": payload}],
    )
    texto = "".join(b.text for b in msg.content if b.type == "text")
    if msg.stop_reason == "max_tokens":
        print("[interpreter] ⚠ respuesta cortada por max_tokens (JSON puede quedar incompleto)")
    analysis = _parse_json(texto)
    n = len(analysis.get("cambios", []))
    if "error" in analysis:
        print(f"[interpreter] ⚠ no se pudo parsear JSON. stop_reason={msg.stop_reason}, "
              f"len={len(texto)}. Revisa 'raw' en el reporte.")
    print(f"[interpreter] análisis recibido: {n} cambios interpretados")
    return analysis


def summarize(diff: Diff, source_meta: dict) -> dict:
    """Fallback determinístico (sin LLM). Lidera con added/removed (señal confiable)."""
    return {
        "source": source_meta.get("id"),
        "country": source_meta.get("country"),
        "entity": source_meta.get("entity"),
        "resumen_ejecutivo": (
            f"Señal confiable: {len(diff.added)} reglas nuevas y {len(diff.removed)} eliminadas. "
            f"{len(diff.modified)} filas con diferencias de texto (posible ruido de extracción)."
        ),
        "severidad_global": "pendiente_analisis_llm",
        "areas_afectadas": [],
        "cambios": [],
    }
