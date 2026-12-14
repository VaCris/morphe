# MORPHÉ Core — Síntesis 05

Candidato experimental. Se mantiene la tarea común de explorar y guardar cuatro formas, sin inventar un producto sectorial. Comparación con el ZIP S04 disponible: aquel repetía la estructura de portada, exploración y selección. Aquí cambia el modelo de interacción, no solo la piel.

| Dirección | Arquitectura | Acción | Cierre |
|---|---|---|---|
| W Sedimento | Recorrido editorial vertical | Guardar desde cada escena | Colección al final del recorrido |
| X Campo | Mapa espacial y panel de detalle | Elegir nodos con clic o flechas | Archivo modal, Escape y retorno de foco |
| Y Secuencia | Visor con transporte y línea temporal | Avanzar, retroceder o seleccionar una escena | Colección desplegable |

Cada página contiene HTML, CSS y JS autocontenidos. Las figuras son SVG originales; no hay fuentes externas ni material audiovisual. El código común de persistencia y parallax se replica para permitir páginas autónomas. Parallax limitado a capas gráficas, no desplaza acciones. Movimiento reducido mediante media query y comprobación JS. No hay navegación real entre documentos de una dirección: son flujos de una página. La portada enlaza a cada candidato.

## Ejecución
Descomprimir. Desde la carpeta `morphe-s05`, ejecutar:

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```
Abrir http://127.0.0.1:8080/ en un navegador local.

## Evidencia
`evidence/qa.json` contiene 201/201 comprobaciones superadas mediante Chromium 144 y Playwright, con anchos 1440, 390 y 320 y preferencias de movimiento reducida y normal. Se prueban anchura, acciones de guardado sin duplicados, eliminación, excepciones JS, flujos de teclado pertinentes y estados vacíos. Las capturas de escritorio y móvil provienen de Chromium con movimiento reducido.

**Alcance:** navegación HTTP/file bloqueada por el entorno. Las páginas se cargaron con `page.set_content`, por lo que la persistencia real entre recargas no se verificó; sí se ejercitó la ruta de almacenamiento no disponible. No se ejecutaron auditorías completas de contraste, lector de pantalla, zoom, Firefox/Safari o medición de FPS. No se han utilizado referencias externas en esta ronda. La revisión visual es interna, sin valoración humana. El repositorio original no se modificó.

Para reproducir el QA embebido: instalar Playwright Python y Chromium, ejecutar `CHROMIUM=/ruta/chromium python qa.py`. No equivale a una prueba HTTP de producción.

## Hipótesis para incorporar a la skill (no promovidas)
1. Antes de generar CSS, fijar el modelo de interacción, las regiones semánticas y la forma de cierre. Si dos direcciones comparten todos estos aspectos, tratarlas como variantes, no como conceptos distintos.
2. Probar el mismo objetivo y datos para aislar la variable de composición. Mantener la lógica de dominio estable; no exigir DOM diferente cuando un patrón común sea mejor para el usuario.
3. El motion debe responder a una causa observable y no bloquear acciones. Probar modo reducido por separado y medir continuidad y rendimiento en ejecución normal antes de aprobarlo.
4. En móvil, hacer que la acción y su resultado estén próximos o conectados por navegación explícita. Revisar capturas completas y no solo ausencia de overflow.
5. No confundir comprobaciones funcionales con aprobación estética. Mantener una etapa de evaluación humana y pruebas fuera de muestra antes de promover una regla general.

## Riesgos de diseño pendientes
W: portada todavía usa una composición texto/figura bastante reconocible y el recorrido es largo. X: los nodos espaciales pueden ser menos eficientes que una lista cuando aumenta el número de elementos. Y: el visor oculta parte de la colección y requiere desplazarse en móvil. Las formas abstractas permiten comparar arquitectura pero no demuestran adaptación a dominios reales. No se han implementado multimedia ni continuidad entre documentos; permanecen como hipótesis separadas.
