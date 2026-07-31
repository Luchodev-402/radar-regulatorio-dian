# Gap Analysis

| Campo | Valor |
|---|---|
| Entidad | DIAN |
| País | Colombia |
| Fuente | colombia_dian_factura |
| Versiones comparadas | 1.8 -> 1.9 |
| Generado | 2026-07-31 17:30 |


## Metodología
Por cada cambio se indica qué debe verificarse contra la implementación actual de Alegra para determinar si ya se cumple o si existe una brecha. El estado inicial es *Pendiente de verificar*; el equipo lo actualiza tras revisar el producto.

## Brechas a verificar

| Regla(s) | Componente | Qué verificar del estado actual | Prioridad | Estado |
|---|---|---|---|---|
| AAD09e, CAD09e, DAD09e, FAD09e (reemplazan a CAD09c/d, DAD09c/d, FAD09c/d) | catálogo de impuestos, validación de factura | Verificar si el catálogo de impuestos de Alegra ya contempla INPP, IBUA, ICUI, ICL, ADV y si la validación de tarifa está codificada contra las reglas antiguas *AD09c/d (requiere verificar contra la implementación actual). | alta | Pendiente de verificar |
| LGC01, LGC02, LGC03 a LGC16, LGC20 (LGC01, LGC02 y LGC16 confirmadas oficialmente; el resto detectadas por diff, mencionadas como 'entre otras' en el changelog) | eventos de factura / ApplicationResponse | Verificar si Alegra actualmente genera/valida el evento ApplicationResponse y bajo qué reglas; confirmar el listado completo de las 20 reglas LGC contra el anexo técnico completo, ya que solo LGC01, LGC02 y LGC16 están confirmadas explícitamente en el changelog entregado. | alta | Pendiente de verificar |
| CAS18, CAX18, DAS18, DAX18, FAS18, FAX18 (eliminadas) | validación de factura, control cambiario | Determinar si Alegra factura actualmente operaciones bajo control cambiario y si tiene reglas propias mapeadas a estos códigos (requiere verificar contra la implementación actual, dado que control cambiario podría no ser un caso de uso activo en Alegra). | media | Pendiente de verificar |
| FADD01, FADD02, FADD03, FADD04, FADD05, DAD15, DAS01b, FAI03, FAS01a, FAS01b, FAZ15 | validación de factura (componente exacto por determinar) | No aplica hasta no tener el texto oficial de la regla; se recomienda verificar directamente en el anexo técnico completo (no solo el changelog resumen). | media | Pendiente de verificar |
| FAN03 (nueva, reemplaza FAN03a y FAN03b eliminadas) | validación de factura, numeración/folios | Confirmar en el anexo técnico completo el texto exacto de FAN03 y compararlo contra la implementación actual de FAN03a/FAN03b en Alegra (requiere verificar contra la implementación actual). | media | Pendiente de verificar |
| FAJ43a, FAJ43b, FAJ44a, FAJ44b (confirmadas nuevas) | validación de factura, catálogo de impuestos, identificación de terceros | Verificar si el catálogo de tipos de documento de identificación de Alegra ya incluye el código 48 (PPT) y si el catálogo de tributos incluye los códigos 32-35 (36 no aplica según nota aparte). | media | Pendiente de verificar |
| CAD02a (nueva, confirmada) | generación de XML / AttachedDocument, validación de factura | Revisar el numeral correspondiente en el anexo técnico completo (sección CAD) para entender qué campo valida. | media | Pendiente de verificar |
| CBF03a (nueva, confirmada) | validación de factura (componente exacto por determinar) | No aplica hasta no contar con el texto oficial de la regla. | media | Pendiente de verificar |
| CAK27, DAK27, FAK27, FAJ27, FAG04, FAG05, DAN06, FAN06, DAU16, DAS19, GTIN14 (eliminadas, no confirmadas explícitamente en el extracto del changelog) | catálogos de referencia (GTIN, unidades, códigos), validación de factura | Verificar si Alegra valida GTIN y otros códigos de catálogo con reglas hardcodeadas del anexo técnico y si existe capacidad de actualizar estos catálogos de forma independiente (requiere verificar contra la implementación actual, ya que estas eliminaciones no están confirmadas en el texto oficial entregado, solo inferidas). | media | Pendiente de verificar |
