# MORPHÉ — S06 · reglas candidatas

Estado: experimental, no promovido. Objetivo: mejorar el generador, no acumular estilos. Los datos compartidos de S05 permanecen constantes; el contenido no representa un sector comercial. No se modifica el repositorio original.

## Contrato de composición
- Elegir la arquitectura de información antes de la portada. Declarar unidad de contenido, modo de acceso, tarea y estado final. La variación de color o geometría por sí sola no cuenta como concepto independiente.
- Una portada puede ser el contenido operativo: índice expandible, escena audiovisual o comparador. No insertar un hero texto/imagen por defecto. No prohibirlo cuando el producto lo requiera.
- Reusar lógica de dominio y componentes accesibles si son adecuados; no exigir duplicación de código para simular diversidad.
- Tipografía: elegir familia y jerarquía en función de la acción; no usar movimiento tipográfico que reduzca legibilidad. Trama usa expansión de espaciado ligada al estado abierto.
- Motion: declarar causa, duración, capas, límite y alternativa. No desplazar controles críticos. Parallax solo para capas decorativas; las preferencias del sistema desactivan movimiento no esencial. Vídeo manual, con pausa e imagen fija.
- Transiciones entre documentos: mejora progresiva con enlaces HTML reales; mismo origen y opt-in CSS. No condicionar navegación a que una animación funcione.
- Controles: preferir elementos semánticos estilizados, no recrear botones con div. Estados accesibles, foco, Escape, retorno de foco; omitir microcopy meta.
- Validar capturas de página completa además del viewport; un elemento visualmente oculto debe permanecer oculto incluso en capturas. Diferenciar estado de foco real de decoración.

## Gate de evidencia
1. Revisar estáticamente enlaces, identificadores, recursos, semántica básica.
2. Probar 320/390/768/1440 con modo normal y reducido; probar tareas, estados vacíos y manejo de error.
3. Revisar capturas; comparar composición y utilidad, no solo cantidad de pruebas.
4. Pruebas reales entre documentos, almacenamiento, lectores de pantalla, navegador alternativo y rendimiento requieren entorno adecuado.
5. No promover reglas por el éxito de un laboratorio abstracto: exigir evaluación humana y evidencia de generalización en productos ya revisados.

Referencias técnicas adaptadas (no diseños copiados): MDN View Transition API https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API/Using ; W3C C39 https://www.w3.org/WAI/WCAG22/Techniques/css/C39 .
