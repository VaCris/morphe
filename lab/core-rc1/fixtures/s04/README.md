# MORPHÉ Core — Síntesis 04

Candidato independiente para estudiar navegación, componentes y transiciones. No sustituye ni modifica MORPHÉ/ATLAS.

- T / Umbral: navegación superior oblicua, geometría diagonal.
- U / Intervalo: índice lateral tipográfico, formas curvas y selector escalonado.
- V / Bisagra: navegación inferior flotante, planos plegados, selector en cuadrícula.

Cada dirección tiene Inicio, Explorar y Selección. Guardado local por variante, eliminación, estado vacío y feedback. Menús personalizados con botones semánticos, Escape y devolución de foco. Transición entre documentos mediante CSS View Transitions cuando el navegador la soporta; navegación normal en otros. Parallax limitado al objeto visual, no a controles. Reduced motion desactiva movimiento.

## Ejecutar

Desde la carpeta extraída: `python3 -m http.server 8080 --bind 127.0.0.1`. Abrir `http://127.0.0.1:8080/`.

## QA

`evidence/static-qa.json`: comprobaciones estáticas ejecutadas. `node --check app.js`: sintaxis válida. Pruebas en Chromium bloqueadas por política del entorno (ERR_BLOCKED_BY_ADMINISTRATOR); sin capturas ni resultados visuales/funcionales verificados. Para reproducir: instalar Playwright en un entorno de pruebas, `python -m playwright install chromium`, `python qa_browser.py`. El script genera capturas y resultados con anchos 1440, 390 y 320 px; no ejecutado con éxito aquí. La evaluación humana sigue pendiente.

## Límites

Estructura compartida de HTML y flujo común; no se ha demostrado independencia compositiva completa. Sin comparación directa con la fuente de Síntesis 03, no disponible en el entorno. No se integran multimedia externa, nuevas fuentes ni sitios sectoriales. No se ha actualizado el repositorio de la skill. La revisión estética, contraste efectivo, funcionamiento de motion sin reduced-motion y compatibilidad multiplataforma quedan pendientes.
