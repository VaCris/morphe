# Validación y promoción

## Capas separadas
- Fuente: DOM semántico estático, referencias ARIA, IDs, candidatos a microcopy superfluo y controles que requieren revisión de estilo. Detector: comparación de secuencias normalizadas, exacta o umbral heurístico 0.85. No es prueba de conformidad WCAG, originalidad ni utilidad. El umbral se eligió para alertas, no se calibró estadísticamente. Los resultados no son gates de rechazo automático de un buen diseño.
- Navegador: ejecutar tareas reales, eventos, errores, accesibilidad, navegación y almacenamiento. Capturar antes/durante/después, viewport y página completa, escritorio y móvil. Entorno embebido no equivale a despliegue HTTP.
- Revisión humana: originalidad, identidad, composición, UX, adaptación al sector, tipografía, economía textual, componentes. Mantener escala 0–10 o sin evaluar por dimensión; no rellenar puntuaciones faltantes ni promediar como si fueran cero. Separar revisor interno de operador humano.
- Transferencia: aplicar las reglas sobre productos previamente revisados y comparar con el baseline bajo las mismas tareas y criterios. El laboratorio abstracto no prueba generalización.

## Registro de evidencia
Cada control debe indicar estado (pass, fail, pending), alcance, artefacto, método, fecha y limitaciones. El gate de decisión comprueba estado y referencia no vacía, no verifica autenticidad, integridad de archivos ni firma; la inspección humana sigue siendo necesaria. El registro nunca debe generar aprobaciones automáticamente. Fallo bloquea; pendiente mantiene candidato; todos los campos y aprobación humana explícita permiten considerar promoción manual, nunca ejecutarla.

## Comparación histórica
S04: pruebas estáticas, S05 y S06: QA embebido en Chromium, no acumular conteos como si fueran suites independientes de una misma versión. El número de pruebas no cuantifica diseño. El detector RC1 se ha probado sobre páginas existentes y mutaciones controladas, no sobre una muestra representativa de la web. Usar también revisión de capturas y comportamiento para detectar falsos positivos y negativos.
