"""
main — Orquestador
------------------
Conecta el pipeline completo:

  config -> fetcher -> parser -> detector -> interpreter -> notifier

Uso:
    python -m src.main                # corre todas las fuentes de config.yaml
    python -m src.main --force        # ignora cache y vuelve a descargar
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import yaml

from . import fetcher, parser, detector, interpreter, notifier, changelog, documents


def load_config(path: str = "config.yaml") -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def load_dotenv(path: str = ".env") -> None:
    """Carga variables desde un archivo .env (si existe) al entorno.

    Así puedes guardar ANTHROPIC_API_KEY una sola vez en .env (protegido por
    .gitignore) y no re-ponerla en cada terminal. No sobrescribe variables ya
    definidas en el entorno.
    """
    p = Path(path)
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def run_source(source: dict, settings: dict, force: bool) -> None:
    print(f"\n=== Fuente: {source['id']} ({source['entity']}, {source['country']}) ===")

    # 1. Fetch de las dos versiones a comparar
    base_pdf = fetcher.fetch(source["baseline_url"], settings["cache_dir"], force=force)
    curr_pdf = fetcher.fetch(source["current_url"], settings["cache_dir"], force=force)

    # 2. Parse a estructura comparable
    pattern = source["rule_code_pattern"]
    baseline = parser.parse(base_pdf, source["id"], pattern)
    current = parser.parse(curr_pdf, source["id"], pattern)

    # 3. Detección de cambios
    diff = detector.detect(baseline, current)
    if not diff.has_changes:
        print("[main] sin cambios; no se genera reporte.")
        return

    # 3b. Validación contra el changelog del propio documento (ground truth)
    detected = {c.code for c in diff.added + diff.removed + diff.modified}
    cl = changelog.extract_changelog(current.raw_text)
    check = changelog.cross_check(detected, cl["codes"])
    print(
        f"[main] cross-check changelog: {len(check['en_ambos'])} confirmados, "
        f"{len(check['solo_detector'])} solo-detector, "
        f"{len(check['solo_changelog'])} solo-changelog"
    )

    # 4. Interpretación — LLM si hay API key, fallback determinístico si no
    added = [c.code for c in diff.added]
    removed = [c.code for c in diff.removed]
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            analysis = interpreter.interpret_with_llm(
                source, cl["text"], check["en_ambos"], added, removed
            )
        except Exception as e:  # noqa: BLE001
            print(f"[main] LLM falló ({e}); uso resumen determinístico.")
            analysis = interpreter.summarize(diff, source)
    else:
        print("[main] sin ANTHROPIC_API_KEY; uso resumen determinístico.")
        analysis = interpreter.summarize(diff, source)

    # Enriquecemos con metadatos de la fuente y el cross-check para el reporte
    analysis.setdefault("source", source["id"])
    analysis.setdefault("country", source["country"])
    analysis.setdefault("entity", source["entity"])
    analysis["changelog_check"] = check

    # 5. Entrega del output
    notifier.notify(diff, analysis, settings["reports_dir"])

    # 6. Insumos de la Parte 2 (RIA / RRD / Gap Analysis) generados por la herramienta
    documents.generate_deliverables(analysis, "deliverables")


def main() -> None:
    load_dotenv()  # carga ANTHROPIC_API_KEY desde .env si existe
    ap = argparse.ArgumentParser(description="Radar regulatorio")
    ap.add_argument("--config", default="config.yaml")
    ap.add_argument("--force", action="store_true", help="Ignora cache y re-descarga")
    args = ap.parse_args()

    cfg = load_config(args.config)
    settings = cfg["settings"]

    for source in cfg["sources"]:
        try:
            run_source(source, settings, force=args.force)
        except Exception as e:  # noqa: BLE001
            print(f"[main] ERROR en {source['id']}: {e}")


if __name__ == "__main__":
    main()
