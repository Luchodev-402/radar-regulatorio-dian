# Radar regulatorio — DIAN (reto Product Regulation)

Vigila una fuente regulatoria real (anexo técnico de factura electrónica de la
DIAN), detecta cambios entre dos versiones e interpreta qué implican para el
producto. Config-driven para poder escalar a otros países.

## Pipeline

```
config.yaml → fetcher → parser → detector → interpreter → notifier
```

- **fetcher** — descarga y cachea los PDFs del anexo.
- **parser** — extrae las reglas de validación como `{código → descripción}`.
- **detector** — diff estructurado: reglas nuevas, eliminadas y modificadas.
- **interpreter** — capa de IA: qué implica el cambio para el producto (se
  desarrolla en el siguiente paso; hoy corre un resumen determinístico).
- **notifier** — genera reporte Markdown y avisa a Slack (opcional).

## Correr en local (VS Code)

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

python -m src.main            # corre el pipeline con las fuentes de config.yaml
python -m src.main --force    # ignora cache y vuelve a descargar
```

El reporte queda en `reports/`. Para probar módulos sueltos:

```bash
python -m src.fetcher <url>   # baja un documento a data/cache
python -m src.parser <ruta.pdf>   # ver las primeras reglas detectadas
```

> Ajusta `rule_code_pattern` en `config.yaml` después de mirar el PDF real:
> corre el parser sobre el anexo descargado y revisa que los códigos que
> captura sean reglas de verdad (LGC01, FAB01, etc.) y no ruido.

## Variables de entorno

La capa de interpretación usa la API de Claude (modelo `claude-sonnet-5`) y lee
la key de la variable `ANTHROPIC_API_KEY`. Dos formas de configurarla:

**Opción A — archivo `.env` (recomendada, no se re-pone cada vez):**
copia `.env.example` como `.env` y pon tu key. El pipeline lo carga solo al
arrancar. `.env` está en `.gitignore`, así que nunca se sube a GitHub.

```
ANTHROPIC_API_KEY=sk-ant-api03-...
SLACK_WEBHOOK_URL=...      # opcional; si no, solo se genera el Markdown
```

**Opción B — variable de entorno de la terminal (temporal, se borra al cerrarla):**

```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-api03-..."
```

Si no hay key, el pipeline no se cae: usa un resumen determinístico como fallback.

## Desplegado y corriendo (lo que entregas)

`.github/workflows/radar.yml` ejecuta el radar en cron diario y publica el
reporte como artefacto de la corrida — sin tu máquina prendida. Para activarlo:

1. Sube el repo a GitHub.
2. En `Settings > Secrets and variables > Actions` agrega `ANTHROPIC_API_KEY`
   y `SLACK_WEBHOOK_URL`.
3. En la pestaña **Actions**, corre `radar-regulatorio` con "Run workflow".

El link que entregas es el repo + la corrida de Actions (con su reporte
descargable). Opcional: un dashboard mínimo (Streamlit/Render) que liste los
reportes para un link "clickeable".

## Escalar a otros países

Agregar un país = agregar una entrada en `sources:` de `config.yaml`. La lógica
de detección e interpretación no cambia. Lo que suele romperse primero es el
**parser**: cada entidad (SAT, SUNAT, DGII) publica en formatos distintos, así
que cada fuente puede necesitar su propia función de parseo. Ese es el punto de
extensión natural del diseño.
