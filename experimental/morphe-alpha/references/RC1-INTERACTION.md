# Componentes, navegación y motion

## Estado antes que decoración
Por componente declarar: propósito, rol, valor, estado inicial, foco, hover (opcional), pressed/selected, disabled, loading, vacío, error, éxito, cierre y retorno del foco cuando apliquen. No inventar todos los estados si no pertenecen al flujo. Verificar navegación Tab/Shift+Tab, Enter/Space, Escape y flechas en los patrones que corresponden. No reemplazar semántica con div; un button estilizado es válido. Un select nativo visualmente ajeno a la dirección exige revisión, no eliminación automática; si se implementa un selector personalizado, probar nombre, estado, teclas, foco, cierre, selección y valor entregado.

## Diseño de movimiento
Cada movimiento declara estímulo, intención, elemento, propiedad, recorrido máximo, duración/easing, interrupción, fallback y preferencia reducida. Preferir transform/opacity si no degradan la lectura ni causan solapamiento. Mantener controles críticos y su foco estables. No interceptar scroll para simular cinemática. Parallax opcional: capas decorativas con límites, calcular posición base sin retroalimentar transforms, agrupar lecturas y escrituras, detener fuera de vista y desactivar en reduced motion; no es un requisito visual de todas las páginas. Si la experiencia mejora sin motion, conservar alternativa estática.

## Multimedia
No autoplay con sonido; controles claros, pausa, fallback, texto alternativo o equivalente según la función y carga proporcionada. Si media falla, mantener la tarea disponible. Tipografía cinética: texto estable y legible durante la transición, no animar contenido crítico continuamente.

## Continuidad espacial
Usar enlaces reales, historial y URL cuando la navegación lo requiera. Transiciones cross-document solo como mejora progresiva; comprobar navegación atrás/adelante, foco y ausencia de doble ejecución. No condicionar la navegación a View Transition API. Persistencia local: prueba de escritura, lectura posterior, recarga, aislamiento y recuperación de datos corruptos; comprobar fallback cuando está bloqueada.

## QA
Comprobar 320/390/768/1440 como base adaptable, movimiento normal/reducido, touch y teclado, zoom y densidad real. Las metas de tamaño táctil deben adaptarse al patrón y normativa aplicable; 44 px puede ser objetivo interno, no afirmar conformidad completa por ello. Medir rendimiento en el entorno real y registrar hardware, navegador, carga y método; no inventar FPS.
