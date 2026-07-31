# Regulatory Impact Assessment (RIA)

| Campo | Valor |
|---|---|
| Entidad | DIAN |
| País | Colombia |
| Fuente | colombia_dian_factura |
| Versiones comparadas | 1.8 -> 1.9 |
| Generado | 2026-07-31 17:30 |


## 1. Resumen ejecutivo
La nueva versión del anexo técnico (Resolución 000165) introduce cambios estructurales importantes: incorporación de nuevos tributos (INPP, IBUA, ICUI, ICL, ADV) con sus tarifas, un nuevo tipo de documento de identificación (PPT - Permiso Protección Temporal), reglas lógicas nuevas para el evento ApplicationResponse (tabla 8.6, serie LGC), y la externalización de catálogos de códigos a un anexo de tablas independiente. Esto obliga a actualizar el catálogo de impuestos, el motor de validación de XML/UBL, el manejo de identificadores fiscales y la lógica de eventos/acuses de recibo, con alto riesgo de rechazo de documentos si no se actualiza a tiempo.

**Severidad global:** alta

**Áreas del producto afectadas:**

- catálogo de impuestos y tarifas
- generación y validación de XML UBL
- gestión de identificación de terceros/clientes
- eventos de factura (ApplicationResponse / acuse de recibo)
- control cambiario
- catálogos de referencia (códigos, tributos, tarifas)
- servicios web de consulta (GetStatusEvent, GetReferenceNotes)

## 2. Validación de la detección
Se compararon dos versiones del anexo y se cruzó el resultado contra el changelog oficial del propio documento (ground truth). De las reglas que el changelog declara como cambiadas, la herramienta confirmó **28** con **100% de cobertura** (0 reglas del changelog quedaron sin detectar). El detector señaló además otras diferencias atribuibles a ruido de extracción o a cambios acumulados entre versiones no incluidos en el changelog.

## 3. Impacto por cambio (priorizado por severidad)

| Regla(s) | Tipo | Severidad | Implicación para el producto |
|---|---|---|---|
| AAD09e, CAD09e, DAD09e, FAD09e (reemplazan a CAD09c/d, DAD09c/d, FAD09c/d) | modificada | alta | El catálogo de impuestos de Alegra Colombia debe soportar estos 5 nuevos tributos con sus tarifas específicas, y la lógica de validación de tarifa por tributo (antes basada en reglas *AD09c/d) debe migrar a la nueva lógica *AD09e. |
| LGC01, LGC02, LGC03 a LGC16, LGC20 (LGC01, LGC02 y LGC16 confirmadas oficialmente; el resto detectadas por diff, mencionadas como 'entre otras' en el changelog) | nueva | alta | Alegra debe asegurar que el módulo que genera y/o valida eventos ApplicationResponse (aceptación tácita/expresa, rechazo, acuse de recibo) cumpla con todas las reglas lógicas nuevas de esta tabla. Esto afecta tanto a emisores como a receptores de factura electrónica dentro de la plataforma. |
| CAS18, CAX18, DAS18, DAX18, FAS18, FAX18 (eliminadas) | eliminada | media | Si Alegra tiene lógica de validación basada en estas reglas para operaciones de control cambiario, debe removerse o ajustarse porque ya no aplica en su forma anterior. |
| FADD01, FADD02, FADD03, FADD04, FADD05, DAD15, DAS01b, FAI03, FAS01a, FAS01b, FAZ15 | nueva | media | Impacto incierto hasta confirmar el contenido exacto de estas reglas contra el anexo técnico completo; podrían afectar validación de campos adicionales o control cambiario. |
| FAN03 (nueva, reemplaza FAN03a y FAN03b eliminadas) | modificada | media | Simplificación de una validación existente; probablemente relacionada con numeración/rangos de facturación, pero se requiere confirmar el detalle textual exacto de la nueva regla. |
| FAJ43a, FAJ43b, FAJ44a, FAJ44b (confirmadas nuevas) | nueva | media | Probable validación cruzada entre nuevos códigos de tributo/identificador y otros campos del documento (ej. tipo de persona, régimen). Debe confirmarse contra el anexo completo. |
| CAD02a (nueva, confirmada) | nueva | media | Posible nueva validación sobre campos de cabecera relacionados con datos adicionales del documento; impacto exacto por confirmar. |
| CBF03a (nueva, confirmada) | nueva | media | Impacto no determinable sin el texto completo de la regla; podría afectar validaciones de negocio de facturación (montos, referencias, etc.). |
| CAK27, DAK27, FAK27, FAJ27, FAG04, FAG05, DAN06, FAN06, DAU16, DAS19, GTIN14 (eliminadas, no confirmadas explícitamente en el extracto del changelog) | eliminada | media | Si Alegra tiene lógica de validación embebida basada en estas reglas (ej. validación de GTIN, referencias de producto, códigos de unidad), debe migrar esa validación para consumir las nuevas tablas de referencia independientes en lugar de las reglas del anexo técnico. |

## 4. Riesgo de no actuar
No implementar los cambios de severidad alta a tiempo puede provocar que la autoridad rechace documentos electrónicos, que ciertos contribuyentes no puedan facturar conforme a la norma vigente, y exponer a la compañía y a sus usuarios a incumplimientos regulatorios.

## 5. Prioridad recomendada
Atender primero los **2** cambios de severidad alta (AAD09e, CAD09e, DAD09e, FAD09e (reemplazan a CAD09c/d, DAD09c/d, FAD09c/d), LGC01, LGC02, LGC03 a LGC16, LGC20 (LGC01, LGC02 y LGC16 confirmadas oficialmente; el resto detectadas por diff, mencionadas como 'entre otras' en el changelog)), por su impacto directo en la validación y generación de documentos.
