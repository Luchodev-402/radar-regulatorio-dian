"""
Notifier
--------
Entrega el output accesible: genera un reporte Markdown con el análisis de
impacto (los campos ya mapean a RIA/RRD/Gap) y, si hay webhook, avisa a Slack.
"""
from __future__ import annotations

import datetime as dt
import os
from pathlib import Path

import httpx

from .detector import Diff


def _md_report(diff: Diff, analysis: dict) -> str:
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    L = [
        f"# Radar regulatorio — {analysis.get('entity')} ({analysis.get('country')})",
        "",
        f"_Generado: {now}_  ·  **Fuente:** {analysis.get('source')}",
        "",
        "## Resumen ejecutivo (RIA)",
        analysis.get("resumen_ejecutivo", "_(sin resumen)_"),
        "",
        f"- **Severidad global:** {analysis.get('severidad_global', 'n/d')}",
    ]
    areas = analysis.get("areas_afectadas") or []
    if areas:
        L.append(f"- **Áreas afectadas:** {', '.join(areas)}")

    # Validación contra el changelog oficial
    chk = analysis.get("changelog_check") or {}
    if chk:
        conf = chk.get("en_ambos", [])
        L += [
            "",
            "## Validación contra changelog oficial",
            f"- Reglas confirmadas (detector ∩ changelog): {len(conf)}",
            f"- Solo detector (ruido/cambios no listados): {len(chk.get('solo_detector', []))}",
            f"- Solo changelog (no detectadas): {len(chk.get('solo_changelog', []))}",
        ]
        if conf:
            L.append(f"- Códigos confirmados: {', '.join(conf)}")

    # Si el parseo del LLM falló, mostramos el error y la respuesta cruda
    if analysis.get("error"):
        L += [
            "",
            "## ⚠ Error de interpretación",
            f"- {analysis.get('error')}",
            "",
            "```",
            (analysis.get("raw") or "")[:2000],
            "```",
        ]

    # Análisis de impacto por regla (RRD + Gap)
    cambios = analysis.get("cambios") or []
    L += ["", f"## Análisis de impacto por regla ({len(cambios)})"]
    if not cambios:
        L.append("_(sin cambios interpretados)_")
    for c in cambios:
        L += [
            "",
            f"### {c.get('codigo', '?')} · {c.get('tipo', '?')} · severidad {c.get('severidad', 'n/d')}",
            f"- **Qué cambió:** {c.get('que_cambio', '')}",
            f"- **Implicación para el producto:** {c.get('implicacion_producto', '')}",
            f"- **Componente:** {c.get('componente', '')}",
            f"- **Requerimiento (RRD):** {c.get('requerimiento', '')}",
            f"- **Acción Ingeniería:** {c.get('accion_ingenieria', '')}",
            f"- **Gap a verificar:** {c.get('gap_a_verificar', '')}",
        ]

    # Apéndice: diff crudo (trazabilidad)
    L += [
        "",
        "## Apéndice — diff crudo",
        f"- Nuevas: {', '.join(x.code for x in diff.added) or '—'}",
        f"- Eliminadas: {', '.join(x.code for x in diff.removed) or '—'}",
        f"- Modificadas (baja confianza): {len(diff.modified)} filas",
    ]
    return "\n".join(L)


def notify(diff: Diff, analysis: dict, reports_dir: str | Path) -> Path:
    reports_dir = Path(reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = reports_dir / f"reporte_{analysis.get('source')}_{stamp}.md"
    report_path.write_text(_md_report(diff, analysis), encoding="utf-8")
    print(f"[notifier] reporte generado: {report_path}")

    webhook = os.environ.get("SLACK_WEBHOOK_URL")
    if webhook:
        sev = analysis.get("severidad_global", "n/d")
        text = (
            f":rotating_light: *Cambio regulatorio — {analysis.get('entity')}* "
            f"(severidad {sev})\n{analysis.get('resumen_ejecutivo', '')}"
        )
        try:
            httpx.post(webhook, json={"text": text}, timeout=15).raise_for_status()
            print("[notifier] enviado a Slack")
        except Exception as e:  # noqa: BLE001
            print(f"[notifier] Slack falló: {e}")
    else:
        print("[notifier] SLACK_WEBHOOK_URL no definido; solo Markdown.")

    return report_path
