# Changelog / Historial de cambios

## Unreleased — beta.3 preparation / preparación beta.3

- F0: synchronize the integration branch, consolidate legacy workflows and exercise the same full regression suites on PRs and integration pushes. Add a stable aggregate gate and versioned beta.2 coverage floor, with explicit opt-in browser coverage.
- F0: sincronizar la rama de integración, consolidar workflows anteriores y ejecutar las mismas suites completas en PR y pushes de integración. Añadir una barrera agregada estable y una línea base de cobertura versionada, con navegador opt-in explícito.
- No runtime, source catalog, package version or released artifact changes / Sin cambios en runtime, catálogo, versión del paquete ni artefactos publicados. (F0 only / solo F0).
- F1: add a deterministic, deduplicated research queue for new discovery packets; preserve legacy groups, exact evidence and the source inventory. Contextual topic hints are bounded and unverified.
- F1: añadir una cola determinista de investigación sin duplicados en nuevos paquetes; preservar grupos anteriores, evidencia exacta e inventario. Las sugerencias contextuales son acotadas y no verificadas.
- F2: maintainer opt-in contextual transfer gate for structured synthesis, validating exact section patterns, reference evidence kinds, viewport provenance and explicit gaps. Preserve prior runs and SC01.
- F2: barrera opt-in del mantenedor para transferencias contextuales en síntesis; validar patrones de sección, tipos de evidencia, procedencia de viewport y brechas explícitas. Preservar ejecuciones previas y SC01.

- F3: generate deterministic skills-only candidate from the pinned published ZIP; extend manual contextual discovery and transfer guidance, and expose opt-in read-only transfer validation in the portable packet. No runtime enforcement or installed account update is claimed.
- F3: generar candidato reproducible skills-only desde el ZIP publicado verificado; extender recuperación y síntesis manuales y validación opt-in de solo lectura en el paquete portable. Sin afirmar enforcement ni actualización de la cuenta instalada.

- F4: align development package metadata to beta.3 and verify repeatable npm/ChatGPT packaging, pinned beta.2 assets, exact catalog preservation and fresh rollback installs. No publication; independent account trial and maintainer release decision remain required.
- F4: alinear metadatos del candidato beta.3, verificar empaquetado reproducible, assets beta.2 fijados, catálogos exactos e instalación de reversión. Sin publicación; prueba independiente de cuenta y decisión del mantenedor pendientes.

- F4.5: state-specific advisory retrieval, typed sector/functional guidance, explicit public taxonomy and deterministic ChatGPT beta.3.5 candidate; no canonical or CORE runtime changes.
- F4.5: recuperación consultiva por estado, guía sectorial/funcional tipada, taxonomía pública explícita y candidato reproducible ChatGPT beta.3.5; sin cambios en catálogo canónico o runtime CORE.

## 0.1.0-beta.2 — published 2026-12-22 / publicada 2026-12-22

### Added / Añadido

- 59 unique discovery URLs (+28), seven categories and 35 topics, with canonical JSONL, Markdown and category indexes kept in parity.
- Category/topic retrieval through local installer, CORE packet and optional Kilo native retrieval; exact evidence, research gaps and old runs preserved.
- Skills-only ChatGPT ZIP: manual ATLAS discovery index, no executable runtime or external service. Verified installation, resource integrity and three independent synthetic use cases.
- Branch and main regression CI, physical tarball install and historical RC1 tests. Candidate version metadata aligned; no npm publication.

- 59 URLs únicas (+28), siete categorías y 35 temas; JSONL, Markdown e índices sincronizados.
- Recuperación por categoría/tema en instalador local, CORE y Kilo opcional; evidencia exacta, brechas y ejecuciones previas preservadas.
- ZIP de ChatGPT únicamente de skill: consulta manual del índice ATLAS, sin runtime ejecutable ni servicios externos. Instalación, integridad y tres casos sintéticos independientes verificados.
- CI de regresión en rama y main, instalación desde tarball y pruebas históricas RC1. Metadatos de versión alineados; sin publicación npm.

### Validation / Validación

- [Retrieval CI 51176639684](https://github.com/VaCris/morphe/actions/runs/51176639684): 524 distinct cases passed. The published revision passed 547 distinct cases in [CI run 51181543416](https://github.com/VaCris/morphe/actions/runs/51181543416); all opt-in browser skips were resolved.
- ChatGPT package: 17/17 archive files matched; all 10 skill resources accessible; 59/59 sources, 7/7 categories, 35/35 topics, exact historical 14 REF, 17 VIS, 14 PAT preserved. Three independent brief-level tests passed.
- Experimental only; no certification, live provider behavior, universal originality, performance or human aesthetic approval inferred. Published as an experimental pre-release; no npm publication.

### Documentation / Documentación

- Add complete English and Spanish READMEs, transparent project logo, bilingual community policies and attribution; align documentation with the public beta.
- Añadir README completos en inglés y español, logo transparente, políticas comunitarias bilingües y atribución; alinear documentación con la beta pública.

## 0.1.0-beta.1 — 2026-12-14

[First Public Beta / Primera beta pública](https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.1)

### Added / Añadido

- Integrated CORE workflow and local skill installer.
- Included ATLAS visual research and synthesis candidates.
- Added contextual composition, interaction and motion guides.
- Included RC1 structural and adversarial validation laboratory.
- Extended installer and package resource allowlists.

- Flujo CORE e instalador local integrados.
- Investigación visual ATLAS y candidatos de síntesis incorporados.
- Guías contextuales de composición, interacción y motion.
- Laboratorio RC1 de validación estructural y adversarial.
- Listas de recursos del instalador y paquete ampliadas.

### Validation / Validación

| Suite | Passed / Superadas |
| --- | ---: |
| CORE Python | 330/330 |
| CORE Node | 69/69 |
| ATLAS | 113/113 |
| RC1 Core | 22/22 |
| **Total** | **534/534** |

Pre-versioning: 523 passes, 11 skips, zero failures. Final browser-enabled runs closed the 11 skips; combined result: zero failures and skips. RC1 integrity, local and tarball installation, downloaded artifact hash verified. Gitleaks reported no leaks in 166 scanned commits.

Antes del versionado: 523 superadas, 11 omitidas y cero fallos. Las ejecuciones finales con navegador cerraron las 11 omisiones; resultado combinado: cero fallos y omisiones. Integridad RC1, instalación local y desde tarball, y hash del artefacto descargado verificados. Gitleaks no detectó secretos en 166 commits analizados.

### Limitations / Limitaciones

- Experimental beta; no production certification or demonstrated universal design quality.
- Laboratory candidates are not automatically promoted into runtime.
- Cross-browser compatibility, performance, accessibility and human-reviewed product transfer require further validation.
- Existing `morphe-alpha` identifier retained; no npm registry publication.

- Beta experimental; sin certificación de producción ni calidad universal demostrada.
- Los candidatos de laboratorio no se promueven automáticamente al runtime.
- Compatibilidad entre navegadores, rendimiento, accesibilidad y transferencia revisada por humanos requieren más validación.
- Se conserva `morphe-alpha`; sin publicación en npm.

## Foundation / Fundación

- Defined eight conceptual capabilities and modular local-first architecture.
- Added baseline evaluation scenarios and an open-source contribution policy.
- Established separation of public knowledge and private user learning.
- No production skill, automated capture, or benchmark results at that foundational stage.

- Definición de ocho capacidades conceptuales y arquitectura modular local-first.
- Escenarios de evaluación y política de contribución abierta.
- Separación entre conocimiento público y aprendizaje privado.
- En esa etapa fundacional no había skill de producción, captura automatizada ni resultados de benchmark.

### F4.6 browser candidate (experimental, not published)

- Added six opt-in identity and section text routes to the skills-only adaptation; state and legacy lanes remain unchanged.
- Added structural direction comparison and a fresh four-typology browser fixture with a contextual first-content visibility check.
- Added deterministic beta.3.6 ZIP packaging and full regression checks. Independent installed-model and human visual review still pending.
