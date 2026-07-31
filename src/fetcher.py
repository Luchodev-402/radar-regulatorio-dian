"""
Fetcher
-------
Responsabilidad única: traer el documento desde la fuente regulatoria y
dejarlo en cache local. No sabe nada de reglas ni de diffs.

Diseño: cachea por nombre de archivo para no re-descargar en cada corrida
y para poder trabajar offline mientras desarrollas el parser.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import httpx

# User-Agent "de navegador": algunos portales públicos rechazan clientes sin él.
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
    )
}


def _cache_name(url: str) -> str:
    """Nombre de archivo estable derivado de la URL."""
    stem = url.rstrip("/").split("/")[-1] or "document"
    digest = hashlib.sha1(url.encode()).hexdigest()[:8]
    return f"{digest}_{stem}"


def fetch(url: str, cache_dir: str | Path, force: bool = False) -> Path:
    """
    Descarga `url` a `cache_dir` y devuelve la ruta local.
    Si ya está en cache y no se fuerza, no vuelve a bajarlo.
    """
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    dest = cache_dir / _cache_name(url)

    if dest.exists() and not force:
        print(f"[fetcher] cache hit: {dest.name}")
        return dest

    print(f"[fetcher] descargando: {url}")
    with httpx.Client(headers=_HEADERS, follow_redirects=True, timeout=60) as client:
        resp = client.get(url)
        resp.raise_for_status()
        dest.write_bytes(resp.content)

    print(f"[fetcher] guardado en: {dest} ({len(resp.content)} bytes)")
    return dest


if __name__ == "__main__":
    # Prueba rápida: python -m src.fetcher <url>
    import sys

    if len(sys.argv) > 1:
        print(fetch(sys.argv[1], "data/cache"))
