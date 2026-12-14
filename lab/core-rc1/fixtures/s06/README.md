# MORPHÉ Core S06

Tres candidatos experimentales sobre los mismos cuatro elementos de S05. Z: índice tipográfico con cuatro documentos de detalle. AA: escena centrada, vídeo WebM original silencioso de 3 segundos (72 cuadros a 24 FPS), pausa manual, alternativa fija y parallax decorativo. AB: comparación de dos formas, selectores independientes y acción de intercambio. Se comparte deliberadamente la colección accesible y la lógica de datos. El objetivo es aislar diferencias de arquitectura, no competir mediante paletas.

## Ejecutar
Desde esta carpeta, `python3 -m http.server 8080 --bind 127.0.0.1`, abrir `http://127.0.0.1:8080/`.

## Evidencia
- Chromium 144.0.7559.96, 413/413 comprobaciones estáticas y de interacción; 24 configuraciones principales (4 anchos, 2 preferencias, 3 direcciones), más 4 detalles móviles. `evidence/qa.json` y seis capturas reales. Las capturas corresponden al estado de interacción probado en modo reducido.
- 3/3 controles de contrato: aceptación base, rechazo de declaración duplicada, rechazo de fallback ausente. El contrato es declarativo: no detecta por sí mismo plagio, originalidad ni divergencia real del DOM.
- Revisión visual interna: se detectó el enlace de salto visible en captura completa y se corrigió con recorte visual hasta el foco. Se repitió QA.
- Reproducción y pausa del vídeo confirmadas en Chromium embebido; no se comprobó carga por servidor real. La película representa planos orbitales, no una reproducción exacta del SVG estático de S05.
- Limitación: el navegador bloquea HTTP local y navegación a origen simulado. Se usó `set_content` con CSS, JS y medios embebidos. Enlaces verificados estáticamente; transición cross-document y almacenamiento entre recargas sin validar. Tampoco se midieron FPS, compatibilidad multibrowser, contraste exhaustivo ni lector de pantalla. Sin aprobación humana ni cambio del repositorio MORPHÉ.

## Reproducir QA
`python -m pip install playwright beautifulsoup4` y `CHROMIUM=/ruta/chromium python qa.py`. `python core/check_contract.py` ejecuta los controles declarativos.

## Decisiones y riesgos
Trama reduce ruido de portada pero su índice puede esconder información; Lente utiliza un vídeo ilustrativo original y no fuerza reproducción; Contrapunto permite comparar, pero el apilado móvil aumenta distancia entre elementos y no demuestra equivalencia con comparación lado a lado. La identidad visual sigue apoyándose en formas abstractas y fuentes del sistema, no acredita generalización sectorial. Las reglas de `core/` son candidatas, no una instalación ni modificación de la skill vigente. Para integrar, adaptar al repositorio, comprobar compatibilidad y realizar evaluación humana sobre casos ya revisados. Referencias técnicas: MDN View Transition API, W3C C39; no se han inspeccionado referencias visuales externas ni realizado pruebas sobre sitios externos.
