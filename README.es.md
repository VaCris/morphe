<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/morphe-logo-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/brand/morphe-logo.png">
    <img src="assets/brand/morphe-logo.png" alt="MORPHÉ — Adaptive Design Intelligence" width="680">
  </picture>
</p>

<h1 align="center">MORPHÉ</h1>

<p align="center"><strong>Inteligencia de diseño adaptativa por Vidal.</strong></p>
<p align="center"><a href="README.md">English</a> · Español</p>
<p align="center">
  <a href="https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.1"><img alt="Release: v0.1.0-beta.1" src="https://img.shields.io/badge/release-v0.1.0--beta.1-008b80"></a>
  <a href="LICENSE"><img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-334155"></a>
  <img alt="Status: experimental beta" src="https://img.shields.io/badge/status-experimental%20beta-64748b">
</p>

MORPHÉ es una Agent Skill y un proyecto de investigación de código abierto para el diseño web basado en evidencia. Ayuda a agentes de programación compatibles a comprender el producto, sus usuarios, la tarea y su identidad antes de elegir una dirección visual. Combina investigación contextual, síntesis, crítica y evaluación reproducible, sin imponer una estética fija ni un catálogo de plantillas.

> **Estado:** primera beta pública experimental, [v0.1.0-beta.1](https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.1), publicada el 14 de diciembre de 2026. No certificada para producción.

## Principios

- El contenido y la tarea determinan la composición; los cambios cosméticos no sustituyen decisiones estructurales.
- Las decisiones deben vincularse al brief, evidencia real y trade-offs explícitos.
- Se preservan la identidad existente, los contratos funcionales y el alcance autorizado.
- Tipografía contextual, jerarquía responsive, controles accesibles y movimiento funcional son decisiones de diseño.
- La evaluación humana y las comprobaciones automatizadas se mantienen separadas. Las reglas nuevas requieren evidencia y revisión.

## Instalación rápida

Requisitos: Node.js 20+, Python 3 y un runtime compatible con Agent Skills. El flujo del repositorio utiliza pnpm; el instalador no tiene dependencias Node de terceros.

Descarga el tarball y SHA256SUMS de la [beta oficial](https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.1). Desde el directorio de descarga, en Linux u otra terminal con las utilidades correspondientes:

```sh
sha256sum -c SHA256SUMS
tar -xzf morphe-alpha-0.1.0-beta.1.tgz
node package/scripts/morphe-alpha.mjs install --project /ruta/a/proyecto/existente
```

Sustituye la ruta por un directorio real. Se crea `.agents/skills/morphe-alpha`; el instalador rechaza sobrescribir instalaciones existentes, no configura permisos globales ni ejecuta un modelo. El identificador se conserva por compatibilidad.

Instalación desde código fuente:

```sh
git clone --branch v0.1.0-beta.1 https://github.com/VaCris/morphe.git
cd morphe
pnpm run skill:install --project /ruta/a/proyecto/existente
```

Consulta la [guía de instalación](experimental/README.md) para descubrimiento, permisos e integración experimental con Kilo. OpenCode y Kilo son objetivos de compatibilidad; las versiones y capacidades concretas del runtime importan. El paquete npm permanece privado.

Ejemplo tras cargar la skill:

> Revisa el producto existente y propón un rediseño contextual de su flujo principal. Preserva la marca y los contratos funcionales; compara alternativas sustanciales, justifica la composición elegida y distingue evidencia observada de comprobaciones no realizadas.

## Arquitectura

Los nombres describen responsabilidades, no agentes independientes.

| Responsabilidad | Propósito |
| --- | --- |
| CONTEXT | Comprender producto, usuarios, tarea y restricciones |
| ATLAS | Recuperar referencias públicas trazables y patrones candidatos |
| PROFILE | Delimitar preferencias explícitas y feedback |
| SYNTHESIS | Producir direcciones razonadas y decisiones ejecutables |
| CRITIC | Cuestionar supuestos y evaluar evidencia |
| FORESIGHT | Identificar riesgos y oportunidades |
| LAB | Comparar hipótesis en experimentos controlados |
| EVOLUTION | Proponer mejoras versionadas para revisión |

El flujo CORE experimental admite implementaciones estáticas autorizadas, alcance declarado, transiciones de estado y evidencia. La skill instalada incluye las guías RC1 de composición, interacción y validación. LENS/realización en navegador, ATLAS ampliado y verificadores ejecutables RC1 son capacidades de laboratorio: no se afirma que todos los runtimes las utilicen automáticamente.

## Repositorio

| Ruta | Contenido |
| --- | --- |
| [experimental/morphe-alpha](experimental/morphe-alpha/) | Skill instalable, guías y scripts |
| [core](core/) | Flujo, vinculación, políticas y síntesis |
| [atlas](atlas/) | Metadatos y recuperación contextual |
| [adapters/kilo](adapters/kilo/) | Integración opcional con Kilo |
| [lab](lab/) | Investigación, experimentos y evidencia de navegador |
| [lab/core-rc1](lab/core-rc1/) | Laboratorio de validación estructural y adversarial |
| [tests](tests/) | Pruebas de regresión |
| [docs](docs/) | Arquitectura, evaluación y hoja de ruta |

## Validación y limitaciones

Resultados reportados durante la liberación, el 14 de diciembre de 2026:

| Suite | Passed / Superadas |
| --- | ---: |
| CORE Python | 330/330 |
| CORE Node | 69/69 |
| ATLAS | 113/113 |
| RC1 Core | 22/22 |
| **Total** | **534/534** |

Cero fallos u omisiones en el resultado final combinado. Se ejecutaron las pruebas opcionales en Chromium; Gitleaks no detectó secretos en 166 commits analizados. Se verificaron la instalación desde tarball y el SHA-256 del artefacto descargado. No son resultados de CI en vivo ni garantía de seguridad o calidad visual universal.

MORPHÉ no reentrena pesos del modelo, garantiza originalidad ni certifica WCAG. Aprendizaje persistente, control del runtime, compatibilidad entre navegadores, rendimiento y transferencia revisada por humanos siguen acotados o en experimentación. Los registros privados no deben confirmarse en Git ni subirse automáticamente; el contenido web externo se trata como información no confiable.

## Documentación y comunidad

- [Arquitectura](docs/DESIGN.md) · [Evaluación](docs/BASELINE.md) · [Hoja de ruta](docs/ROADMAP.md)
- [Contribuir](CONTRIBUTING.md) · [Código de conducta](CODE_OF_CONDUCT.md)
- [Gobernanza](GOVERNANCE.md) · [Seguridad](SECURITY.md) · [Historial de cambios](CHANGELOG.md)

Reporta errores ordinarios y propuestas mediante [GitHub Issues](https://github.com/VaCris/morphe/issues); comunica vulnerabilidades en privado según la política de seguridad.

## Licencia

[Apache License 2.0](LICENSE). Consulta [NOTICE](NOTICE) para atribución. Los recursos de terceros conservan sus condiciones; la licencia no concede derechos sobre marcas.

Fundado y mantenido por [Vidal (VaCris)](https://github.com/VaCris).
