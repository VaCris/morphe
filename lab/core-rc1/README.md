# MORPHÉ Core — Release Candidate 1

Cierre de la fase de exploración S04–S06 y consolidación de reglas experimentales en una skill portable. No es una modificación del repositorio original ni una instalación de runtime. No hay aprobación estética humana, promoción o despliegue.

## Contenido
- `SKILL.md`: instrucciones de la skill candidata.
- `references/`: composición, interacción, motion, validación y criterios de detención.
- `scripts/audit.py`: comparación de huellas semánticas de HTML y alertas de fuente; devuelve 2 si requiere revisión, 0 si no detecta alertas estructurales. No certifica accesibilidad ni originalidad.
- `scripts/decision.py`: evaluación de un registro explícito de evidencia; no promociona automáticamente.
- `scripts/test_core.py`: 22 casos unitarios (incluyen subcasos adversariales).
- `fixtures/s04`, `fixtures/s05`, `fixtures/s06`: candidatos históricos, código y capturas existentes; S06 contiene evidencia regenerada por QA embebido.
- `evidence/`: informes de auditoría, regresión y decisión de liberación.

## Reproducir
Desde la raíz, en Linux:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/test_core.py
python scripts/audit.py fixtures/s06 z.html aa.html ab.html --output evidence/s06-audit.json
python scripts/decision.py evidence/release-evidence.json
# Chromium instalado localmente; ajustar la ruta si difiere
CHROMIUM=/usr/bin/chromium python fixtures/s06/qa.py
```

Para revisar los prototipos desde un entorno que permita navegación local:

```sh
cd fixtures/s06
python3 -m http.server 8080 --bind 127.0.0.1
```

Abrir `http://127.0.0.1:8080/`. El servidor es solo para revisión local. Ver los README históricos para S04 y S05. Las dependencias se declaran como rangos, no se garantiza reproducibilidad bit a bit en otros entornos.

## Resultados de esta entrega
- 22/22 casos unitarios del nuevo motor; 413/413 comprobaciones de la regresión embebida S06 ejecutada de nuevo.
- S04: tres pares de portada con huella idéntica (100%). S05: media 44.4%. S06: media 39.6%. Es una métrica de coincidencia de secuencias semánticas, no un indicador estético. El umbral 0.85 es heurístico y no está calibrado con muestras externas. Cambiar CSS/layout o comportamiento sin alterar HTML puede ser una diferencia real que esta métrica no detecta; también puede ser el caso inverso.
- Las 160 comprobaciones de S04 y las 201 de S05 son registros previos, no se volvieron a ejecutar en RC1.
- Siete criterios pendientes: canon real, revisión visual humana, navegación HTTP, persistencia real, accesibilidad exhaustiva, rendimiento y transferencia a productos revisados. El gate de decisión opera sobre declaraciones de evidencia y no autentica firmas ni verifica que las referencias existan.

## Integración posterior
Inspeccionar el repositorio original, su versión y rutas reales, mantener una rama/worktree aislado, comparar instrucciones existentes antes de fusionar, trasladar únicamente reglas compatibles, ejecutar regresiones propias del repositorio y conservar rollback mediante Git. No reemplazar una skill vigente directamente por este candidato. No se ha ejecutado ninguna acción en el repositorio remoto o local del usuario. No se han probado webs externas nuevas ni añadido prototipos sectoriales.

La fase de exploración y empaquetado se cierra aquí; la promoción queda pendiente de evidencia y decisión humana. La creatividad no tiene un estado universal de finalización.
