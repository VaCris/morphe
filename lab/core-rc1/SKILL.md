---
name: morphe-core
description: Diseño web de producto, dirección de arte, exploración compositiva, interacción, motion y validación adversarial. Candidato de consolidación RC1.
version: 0.1.0-rc1
status: candidate
---
# MORPHÉ Core — RC1

## Misión
Generar soluciones web originales por su adecuación a la tarea, identidad y comportamiento; no memorizar diseños ni forzar complejidad. El usuario decide la aceptación estética. Una ejecución de QA no equivale a aprobación.

## Flujo obligatorio
1. **Grounding:** identificar producto, usuarios, tarea principal, contenido real, marca, activos, rutas, contratos, restricciones y baseline. Si existe producto, preservar sus contratos y activos aprobados. Declarar supuestos y campos desconocidos. No inventar sectores para evaluar la skill.
2. **Composición:** definir unidad de contenido, relaciones, densidad, acceso, acciones, estado final y prioridad móvil antes del CSS. Explorar tres direcciones cuando sea útil y comparar explícitamente; si se trata de una corrección puntual, no reinventar el producto. Leer `references/COMPOSITION.md`.
3. **Dirección de arte:** derivar tipografía, ritmo, color, material, escala y recursos de la identidad y de la tarea. No aplicar un conjunto universal de fuentes, colores ni cards. No confundir diferencia de DOM con mejor diseño. No utilizar capturas/activos de terceros sin procedencia y permiso. Usar referencias autorizadas o casos ya revisados; no evaluar nuevas webs externas sin permiso.
4. **Sistema de interacción:** diseñar primero los estados de los componentes y la navegación, después la apariencia. Conservar semántica nativa cuando corresponda; personalizar superficies y menús abiertos; no recrear controles sin necesidad. Leer `references/INTERACTION.md`.
5. **Motion:** expresar continuidad y feedback, limitar parallax y desplazamientos, incluir alternativa estática y respetar reduced motion. No usar animación para ocultar mala composición. Leer `references/INTERACTION.md`.
6. **Construcción:** una dirección recomendada para implementación productiva; los candidatos comparativos pueden permanecer separados. Mantener API, datos y contratos; reutilizar lógica de dominio cuando convenga. No exigir duplicación de código. Cada cambio debe poder revertirse.
7. **QA adversarial:** revisar estados reales, teclado, touch, zoom, densidad variable, overflow, foco, contraste, rendimiento, almacenamiento, navegación, capturas y fallos. Usar `scripts/audit.py` para alertas de estructura fuente; no sustituye revisión de interacción o arte. Ejecutar `scripts/test_core.py` si se modifica el motor. Leer `references/VALIDATION.md`.
8. **Decisión:** registrar hallazgos, pruebas omitidas y riesgos; utilizar `scripts/decision.py` con evidencia explícita. No promover, hacer merge, desplegar ni declarar aprobación humana sin autorización. Una regla experimental no es universal hasta superar transferencia a casos ya revisados.

## Entrega
Artefacto funcional si la tarea lo requiere; breve explicación de decisiones; evidencias exactas; restricciones pendientes y rollback. Eliminar microcopy metanarrativo en interfaces internas, preservando instrucciones operativas y divulgaciones obligatorias. No presentar resultados de laboratorio como producto de producción.

## Criterio de detención
No abrir otra ronda solo para aumentar variantes o conteos. Detener la fase de exploración cuando las hipótesis tengan evidencia o estén explícitamente pendientes, las reglas candidatas sean reproducibles y los bloqueos estén identificados. La promoción requiere decisión humana y evidencia suficiente en el contexto real. No existe una evolución creativa universalmente terminada.
