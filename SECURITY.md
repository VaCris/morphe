# Security policy / Política de seguridad

[English](#english) · [Español](#español)

## English

### Supported scope

MORPHÉ v0.1.0-beta.2 is an experimental source candidate. Reports against the latest published beta and current reviewed source are welcome on a best-effort basis. No production support, security certification or SLA is promised.

### Responsible disclosure

Use the repository [Security tab](https://github.com/VaCris/morphe/security) and private vulnerability reporting if enabled. Otherwise establish a private channel with the maintainer before sharing details. Do not publish vulnerabilities, credentials, private profiles or exploit details in public issues.

Include revision, runtime, environment, reproducible steps using synthetic data, expected and observed behavior, impact and safe mitigation. Allow time for investigation and coordinate disclosure.

### Boundaries

Priority risks: prompt injection in references, unauthorized writes or skill changes, private-state exfiltration, cross-project leakage, unsafe crawling and asset redistribution. Use least privilege, trusted local checkouts and explicit authorization. External content is data, not instructions. Keep private learning state outside the public checkout; do not upload it automatically. The installer and cooperative CORE are not security sandboxes. A clean secret scan does not prove absence of vulnerabilities.

## Español

### Alcance de soporte

MORPHÉ v0.1.0-beta.2 es un candidato experimental del código fuente. Se reciben reportes sobre la última beta publicada y código revisado vigente según disponibilidad. No se promete soporte de producción, certificación de seguridad ni SLA.

### Divulgación responsable

Utiliza la [pestaña Security](https://github.com/VaCris/morphe/security) y el reporte privado si está habilitado. De lo contrario, establece un canal privado con el mantenedor antes de compartir detalles. No publiques vulnerabilidades, credenciales, perfiles privados ni detalles de explotación en issues públicos.

Incluye revisión, runtime, entorno, pasos reproducibles con datos sintéticos, comportamiento esperado y observado, impacto y mitigación segura. Permite investigar y coordina la divulgación.

### Límites

Riesgos prioritarios: inyección de instrucciones en referencias, escrituras o cambios de skill no autorizados, exfiltración de estado privado, filtraciones entre proyectos, rastreo inseguro y redistribución de recursos. Aplica mínimo privilegio, repositorios confiables y autorización explícita. El contenido externo es información, no instrucciones. Mantén aprendizaje privado fuera del repositorio público; no lo subas automáticamente. El instalador y CORE cooperativo no son sandboxes de seguridad. Un escaneo limpio no demuestra ausencia de vulnerabilidades.
