# Contributing / Contribuir

[English](#english) · [Español](#español)

## English

MORPHÉ welcomes reproducible design research, accessibility findings, reference metadata, documentation, tests and implementation contributions.

1. Open an issue for substantial changes; describe problem, scope, evidence and measurable acceptance criteria.
2. Start from a current maintainer-approved base. Target the synchronized integration branch when available; coordinate documentation and release changes targeting `main`.
3. Use focused `feat/`, `fix/`, `docs/`, `lab/` or `evolution/` branches. Keep changes reversible and scoped.
4. Open a PR explaining decisions, trade-offs, evidence, tests and limitations. Behavioral changes require matched control/treatment evidence; executable changes require regressions.
5. Wait for maintainer review; do not self-merge, force-push shared branches or bypass checks.

### Local checks

From the repository root with Node.js 20+ and Python 3:

```sh
python3 -B -m unittest discover -s tests -v
node --test tests/test_*.mjs
(cd lab/chatgpt/v0.3.0-atlas-integration/morphe && python3 -B -m unittest discover -s tests -v)
```

RC1 requires the dependencies in [lab/core-rc1/requirements.txt](lab/core-rc1/requirements.txt); run `python3 -B lab/core-rc1/scripts/test_core.py` in an isolated environment. Browser tests are opt-in and require Playwright/Chromium and applicable dependencies. Explicitly disclose skipped checks.

Provide reference URL, access date, observed pattern, viewport if known and limits. Experiments include hypothesis, control, variant, metric, method, results and uncertainty. Do not treat aesthetic opinions as measured usability. Share only authorized material and remove private data, credentials and assets without redistribution rights.

By contributing, you agree to license contributions under Apache-2.0. Follow [conduct](CODE_OF_CONDUCT.md), [governance](GOVERNANCE.md) and [security](SECURITY.md).

## Español

MORPHÉ recibe aportes de investigación reproducible, accesibilidad, metadatos de referencias, documentación, pruebas e implementación.

1. Abre un issue para cambios sustanciales; describe problema, alcance, evidencia y criterios medibles.
2. Parte de una base actual aprobada por el mantenedor. Dirige el PR a la rama de integración sincronizada cuando esté disponible; coordina cambios documentales y de release dirigidos a `main`.
3. Utiliza ramas acotadas `feat/`, `fix/`, `docs/`, `lab/` o `evolution/`. Mantén cambios reversibles y relacionados.
4. Abre un PR explicando decisiones, compromisos, evidencia, pruebas y límites. Los cambios de comportamiento requieren control/tratamiento comparables; los ejecutables, regresiones.
5. Espera la revisión del mantenedor; no fusiones tus PR, fuerces ramas compartidas ni omitas controles.

### Comprobaciones locales

Desde la raíz con Node.js 20+ y Python 3:

```sh
python3 -B -m unittest discover -s tests -v
node --test tests/test_*.mjs
(cd lab/chatgpt/v0.3.0-atlas-integration/morphe && python3 -B -m unittest discover -s tests -v)
```

RC1 requiere las dependencias de [lab/core-rc1/requirements.txt](lab/core-rc1/requirements.txt); ejecuta `python3 -B lab/core-rc1/scripts/test_core.py` en un entorno aislado. Las pruebas opcionales de navegador necesitan Playwright/Chromium y las dependencias pertinentes. Declara las omisiones.

Incluye URL, fecha de acceso, patrón observado, viewport conocido y límites. Los experimentos incluyen hipótesis, control, variante, métrica, método, resultados e incertidumbre. No confundas opinión estética con usabilidad medida. Comparte solo material autorizado y retira datos privados, credenciales y recursos sin derecho de redistribución.

Al contribuir, aceptas licenciar tus aportes bajo Apache-2.0. Sigue [conducta](CODE_OF_CONDUCT.md), [gobernanza](GOVERNANCE.md) y [seguridad](SECURITY.md).
