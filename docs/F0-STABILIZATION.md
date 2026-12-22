# F0 — development stabilization / estabilización de desarrollo

Scope: CI and documentation only. No runtime, ATLAS catalogue, installed ChatGPT plugin, release version, main or beta.2 tag/asset changes.

## Baseline

The published beta.2 commit is `3f122d6641af050c6da1ae27fc8a4a40c58b5787`. [Release](https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.2) · [CI evidence](https://github.com/VaCris/morphe/actions/runs/51181543416) · [Machine-readable floor](baselines/beta.2-regression.json).

| Suite | Beta.2 minimum | Default opt-in skips |
| --- | ---: | ---: |
| CORE Python | 339 | 10 |
| CORE Node | 70 | 0 |
| Portable ATLAS & history | 116 | 1 |
| Historical RC1 | 22 | 0 |
| Distinct cases | 547 | 11 covered by browser jobs |

Browser checks run the CORE contract (12) and realization (10) modules and the entire portable suite (116), requiring zero skips plus explicit passes for the known skipped test identities. These overlapping suites must not be added again when counting distinct cases. All prior history hash checks, tarball installation and no-overwrite checks remain.

## Subphases / Subfases

1. F0.1: fast-forward develop only from the published revision; verify ancestry.
2. F0.2: single workflow for pushes to main/develop and pull requests targeting either branch (no path filters); validate the exact event SHA. The aggregate **MORPHÉ regression gate** fails unless CORE, portable, and browser jobs all succeed. No credentials or publishing permissions.
3. F0.3: remove obsolete candidate/history workflow definitions from the development branch only; their checks are preserved in the unified workflow, and release history is retained.
4. F0.4: update bilingual documentation and archive the published coverage floor. The validator rejects incomplete summaries, reduced test counts, changed skips, missing opt-in passes, failures, cancellations and TODOs. Changes to the baseline require explicit reviewed justification; counts alone do not prove semantic or visual quality.
5. F0.5: require a successful PR run, maintainer review and successful post-integration push run. Confirm main, tag and release assets remain unchanged.

## Integration policy / Política de integración

Require the aggregate gate to be successful for the exact proposed revision, then review before merging. The workflow itself does **not** configure GitHub branch protection. Maintainers may configure the gate as a required check on develop after it appears; protect main separately only when authorized. Do not bypass failed or absent checks. No autonomous release or merger.

La barrera es una comprobación de CI, no una regla de protección de ramas. Exigirla en las reglas de GitHub requiere configuración aparte del mantenedor. No se deben fusionar PR con comprobaciones ausentes, fallidas o canceladas. Las pruebas automatizadas no sustituyen evaluación visual humana ni experimentos comparables.

Existing experimental branches remain intact unless explicitly integrated or archived.
