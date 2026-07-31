# Gap Analysis — enriquecido con el estado actual de Alegra

| Campo | Valor |
|---|---|
| Entidad | DIAN |
| País | Colombia |
| Fuente normativa | Anexo técnico factura electrónica de venta |
| Versiones comparadas | 1.8 → 1.9 (Resolución 000165 de 2023) |
| Fuente del "estado actual" | Centro de ayuda y páginas de producto de Alegra |

## Metodología y nivel de confianza

El Gap Analysis base (generado por la herramienta) deja todos los ítems como
*Pendiente de verificar*. Esta versión enriquecida agrega un **indicio del estado
actual** obtenido del centro de ayuda de Alegra, con su **nivel de confianza**:

- **Alta:** hay artículos del centro de ayuda de Alegra que describen la
  funcionalidad de forma explícita.
- **Media:** hay evidencia en páginas de producto o portal de Alegra, pero no un
  artículo de ayuda con el detalle exacto.
- **Baja / sin dato:** no se encontró evidencia; queda para verificación directa.

En todos los casos, el cierre definitivo de la brecha lo hace el equipo de
Product Regulation contra el producto real. Los indicios reorientan el trabajo:
en varios cambios la brecha **no es construir**, sino **verificar cobertura**.

## Brechas priorizadas

### 1. Nuevos tributos: INPP, IBUA, ICUI (+ ICL, ADV) — severidad alta
- **Indicio de estado actual (confianza media):** Alegra Contabilidad permite
  configurar impuestos y emite facturas que cumplen la normativa DIAN. Los
  impuestos saludables entraron en vigencia en 2023, en paralelo al anexo 1.9,
  por lo que es muy probable que el producto ya los soporte.
- **Gap refinado:** No se trata de construir la funcionalidad de impuestos
  saludables (ya existe), sino de **verificar que el catálogo mapee los códigos
  de tributo de la v1.9** y que **ICL (Consumo de Licores) y ADV (Ad Valorem)**
  —menos comunes— estén cubiertos.
- **Prioridad:** alta · **Estado:** verificar mapeo de códigos.

### 2. Reglas LGC01–LGC20 / evento ApplicationResponse — severidad alta
- **Indicio de estado actual (confianza alta):** Alegra ya tiene módulo de
  eventos. Desde el buzón electrónico se generan acuse de recibo, recepción del
  bien/servicio y aceptación o rechazo ante la DIAN, y hay soporte para RADIAN.
- **Gap refinado:** El módulo **existe**; la brecha es **verificar que la
  generación/validación del ApplicationResponse cumpla las nuevas reglas
  LGC01–LGC20** introducidas en la v1.9, no construir el módulo desde cero.
- **Prioridad:** alta · **Estado:** verificar conformidad con las nuevas reglas.

### 3. Reglas de ítem FAJ43a/b, FAJ44a/b — severidad alta
- **Indicio de estado actual (confianza baja):** posible relación con la
  validación a nivel de línea de los nuevos tributos. No hay artículo específico.
- **Gap refinado:** Obtener el texto de estas reglas en el anexo v1.9 y verificar
  si la validación de línea de factura (InvoiceLine) las contempla.
- **Prioridad:** alta · **Estado:** pendiente de verificar (requiere texto de la regla).

### 4. Tipo de documento 48 — PPT (Permiso por Protección Temporal) — severidad media
- **Indicio de estado actual (sin dato):** no se encontró artículo de Alegra que
  confirme el código 48. El PPT es tipo de identificación oficial desde la
  Resolución 2289 de 2021 de Migración Colombia.
- **Gap refinado:** Verificar en el maestro de contactos si el tipo de
  identificación 48-PPT está disponible y mapeado al schemeName del XML UBL.
- **Prioridad:** media · **Estado:** pendiente de verificar.

### 5. Reglas de AttachedDocument / AAD09e — severidad media
- **Indicio de estado actual (confianza media):** Alegra maneja Documento Soporte
  Electrónico, que se relaciona con documentos adjuntos.
- **Gap refinado:** Verificar que la nueva validación AAD09e esté cubierta en la
  generación del documento adjunto/soporte.
- **Prioridad:** media · **Estado:** pendiente de verificar.

### 6. Reglas eliminadas S18/X18 y consolidaciones 09c/09d → 09e — severidad media
- **Indicio de estado actual (sin dato):** requiere inspección del motor de
  validación interno.
- **Gap refinado:** Ubicar en el motor de validación la lógica de las reglas
  eliminadas/consolidadas y ajustarla para no arrojar rechazos obsoletos.
- **Prioridad:** media · **Estado:** pendiente de verificar.

## Fuentes consultadas (estado actual)

- Buzón de comprobantes y generación de eventos (acuse, recepción, aceptación/rechazo): centro de ayuda de Alegra.
- RADIAN y registro de eventos: centro de ayuda de Alegra.
- Configuración de impuestos y cumplimiento DIAN: páginas de producto de Alegra.
- Documento Soporte Electrónico y sector salud: centro de ayuda de Alegra.

_Los indicios provienen de material de ayuda/marketing y orientan la verificación;
el estado definitivo lo confirma el equipo contra el producto._
