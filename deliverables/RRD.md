# Regulatory Requirements Document (RRD)

| Campo | Valor |
|---|---|
| Entidad | DIAN |
| País | Colombia |
| Fuente | colombia_dian_factura |
| Versiones comparadas | 1.8 -> 1.9 |
| Generado | 2026-07-31 17:30 |


## Requerimientos derivados

Cada requerimiento es trazable a la(s) regla(s) que lo origina y está priorizado por severidad.

### REQ-01 — AAD09e, CAD09e, DAD09e, FAD09e (reemplazan a CAD09c/d, DAD09c/d, FAD09c/d)  ·  prioridad: alta
- **Requerimiento:** Actualizar el catálogo de impuestos para incluir INPP, IBUA, ICUI, ICL, ADV con sus tarifas oficiales, y reemplazar las reglas de validación de tarifa por tributo por la nueva versión (familia *AD09e).
- **Componente del producto:** catálogo de impuestos, validación de factura
- **Acción de ingeniería:** Actualizar el motor de validación de tarifas por código de tributo; agregar los nuevos códigos de tributo (32-36 según numeral 13.2.2) al catálogo interno; remover lógica ligada a reglas *AD09c/d.
- **Origen normativo:** Se eliminan las reglas de validación de tarifas asociadas a códigos de tributo existentes (versión anterior) y se introducen nuevas reglas equivalentes que deben validar las tarifas correctas incluyendo los nuevos tributos INPP, IBUA, ICUI, ICL y ADV, según la tabla 13.3.10.

### REQ-02 — LGC01, LGC02, LGC03 a LGC16, LGC20 (LGC01, LGC02 y LGC16 confirmadas oficialmente; el resto detectadas por diff, mencionadas como 'entre otras' en el changelog)  ·  prioridad: alta
- **Requerimiento:** Implementar validación completa de la tabla 8.6 (reglas LGC01-LGC20) en el módulo de generación/recepción de eventos ApplicationResponse.
- **Componente del producto:** eventos de factura / ApplicationResponse
- **Acción de ingeniería:** Mapear cada regla LGC contra la estructura actual del evento ApplicationResponse en Alegra; construir o actualizar el validador de este documento; realizar pruebas de aceptación/rechazo con la DIAN o el ambiente de habilitación.
- **Origen normativo:** Se incorpora la tabla 8.6 'Registro de Evento: ApplicationResponse' con un conjunto nuevo de reglas lógicas (serie LGC) para validar la estructura y contenido del evento ApplicationResponse (acuse de recibo, aceptación/rechazo de factura por parte del receptor).

### REQ-03 — CAS18, CAX18, DAS18, DAX18, FAS18, FAX18 (eliminadas)  ·  prioridad: media
- **Requerimiento:** Retirar del motor de validación las reglas CAS18/CAX18/DAS18/DAX18/FAS18/FAX18 y confirmar que no rompen la generación de documentos con control cambiario activo.
- **Componente del producto:** validación de factura, control cambiario
- **Acción de ingeniería:** Revisar el módulo de control cambiario y eliminar/ajustar las validaciones ligadas a estos códigos; validar contra los nuevos modos de operación (Compra Divisas, Venta Divisas).
- **Origen normativo:** Se eliminan reglas relacionadas con validaciones previas del bloque de control cambiario (numeral 18.3), en el marco de la modificación de los modos de operación de control cambiario.

### REQ-04 — FADD01, FADD02, FADD03, FADD04, FADD05, DAD15, DAS01b, FAI03, FAS01a, FAS01b, FAZ15  ·  prioridad: media
- **Requerimiento:** Solicitar al equipo de Regulación/Legal el texto completo de estas reglas en el anexo técnico oficial antes de generar RRD, ya que el changelog no las detalla explícitamente.
- **Componente del producto:** validación de factura (componente exacto por determinar)
- **Acción de ingeniería:** No implementar cambios aún; escalar para obtener el detalle textual de cada regla antes de tocar código.
- **Origen normativo:** Reglas nuevas detectadas por el diff pero NO confirmadas explícitamente en el texto del changelog oficial entregado. Posiblemente asociadas a los modos de operación de control cambiario (Compra/Venta Divisas) o a los nuevos servicios web (GetStatusEvent, GetReferenceNotes), pero esto no puede afirmarse con certeza.

### REQ-05 — FAN03 (nueva, reemplaza FAN03a y FAN03b eliminadas)  ·  prioridad: media
- **Requerimiento:** Actualizar la lógica de validación que hoy referencia FAN03a/FAN03b para consolidarla en la nueva regla FAN03.
- **Componente del producto:** validación de factura, numeración/folios
- **Acción de ingeniería:** Refactorizar el validador para unificar ambas validaciones en una sola función acorde a la nueva regla FAN03; eliminar referencias a las reglas obsoletas.
- **Origen normativo:** Se consolidan dos reglas previas (FAN03a, FAN03b) en una sola regla FAN03, según confirma el changelog oficial.

### REQ-06 — FAJ43a, FAJ43b, FAJ44a, FAJ44b (confirmadas nuevas)  ·  prioridad: media
- **Requerimiento:** Obtener el texto íntegro de estas 4 reglas del anexo técnico para dimensionar el cambio real en el motor de validación.
- **Componente del producto:** validación de factura, catálogo de impuestos, identificación de terceros
- **Acción de ingeniería:** Escalar solicitud de detalle técnico antes de codificar; preparar el catálogo de impuestos y de tipos de identificación para los nuevos códigos mencionados en 13.2.1 y 13.2.2 mientras se confirma el detalle.
- **Origen normativo:** Reglas nuevas confirmadas por el changelog oficial, sin detalle textual explícito en el extracto entregado, pero coinciden temporalmente con la inclusión de nuevos tributos (códigos 32-36) y el nuevo tipo de identificador PPT (numeral 13.2.1 y 13.2.2).

### REQ-07 — CAD02a (nueva, confirmada)  ·  prioridad: media
- **Requerimiento:** Solicitar detalle textual completo de la regla CAD02a antes de definir el requerimiento final para Ingeniería.
- **Componente del producto:** generación de XML / AttachedDocument, validación de factura
- **Acción de ingeniería:** No implementar hasta confirmar alcance; incluir en backlog de investigación técnica.
- **Origen normativo:** Nueva regla de validación cuyo detalle textual no se incluye en el extracto del changelog, pero por su nomenclatura (CAD02) probablemente esté asociada a validación de datos del emisor/adquiriente en cabecera del documento (AttachedDocument).

### REQ-08 — CBF03a (nueva, confirmada)  ·  prioridad: media
- **Requerimiento:** Solicitar el texto oficial completo de CBF03a al equipo de Regulación antes de generar RRD.
- **Componente del producto:** validación de factura (componente exacto por determinar)
- **Acción de ingeniería:** Registrar como pendiente de análisis técnico; no asumir implementación sin confirmar contenido.
- **Origen normativo:** Nueva regla de validación cuyo detalle textual no está en el extracto entregado; por nomenclatura podría estar relacionada con validaciones de facturación electrónica de venta con validación previa (bloque 'BF').

### REQ-09 — CAK27, DAK27, FAK27, FAJ27, FAG04, FAG05, DAN06, FAN06, DAU16, DAS19, GTIN14 (eliminadas, no confirmadas explícitamente en el extracto del changelog)  ·  prioridad: media
- **Requerimiento:** Confirmar con el anexo técnico completo si estas reglas fueron efectivamente eliminadas y, de ser así, migrar la fuente de verdad de estos catálogos a las tablas independientes de la Caja de Herramientas V1.9.
- **Componente del producto:** catálogos de referencia (GTIN, unidades, códigos), validación de factura
- **Acción de ingeniería:** Auditar el código que referencia estas reglas (especialmente GTIN14) y desacoplarlo del anexo técnico embebido, apuntando a un catálogo externo actualizable.
- **Origen normativo:** Estas reglas no aparecen listadas explícitamente en el texto del changelog entregado como eliminadas, pero coinciden con la nota del changelog: 'Los listados de códigos, nombres y referencias se sacan del anexo técnico y se dejan de manera independiente' en la Caja de herramientas V1.9. Es probable que estas reglas se hayan retirado del anexo por estar ligadas a catálogos (ej. GTIN) que ahora se gestionan en tablas externas.
