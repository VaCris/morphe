# MORPHÉ v0.1.0-beta.2 — release preparation / preparación

**Experimental prerelease.** This document records the proposed release content; it does not publish a tag or release.

## Summary / Resumen

- ATLAS: 59 unique source URLs (28 new), seven categories, 35 topics; traceable metadata and deterministic editorial ordering.
- CORE and Kilo: discovery packets distinct from exact contextual REF/VIS/PAT evidence; legacy runs remain unchanged.
- Local package: private `morphe-alpha` identifier preserved, installer refuses overwrites; beta.2 version aligned.
- ChatGPT: separate skills-only ZIP. Verified import of 17 archive files, 10 accessible skill resources and three synthetic briefs across all seven categories. No new executable, remote service or local runtime.
- 59 URLs únicas (28 nuevas), siete categorías, 35 temas y recuperación contextual; se preservan patrones y observaciones históricas.
- Sin certificación de producción ni garantía de calidad visual, comportamiento de proveedores externos o accesibilidad. Las fuentes son pistas de investigación, no diseños validados.

## Distribution / Distribución

Create artifacts from the exact reviewed merge commit on main (not a moving checkout). Do not overwrite old releases or publish to npm.

1. Run the [ATLAS retrieval regression workflow](https://github.com/VaCris/morphe/actions/workflows/atlas-retrieval-regression.yml) for the exact source and merge commits, including complete Python, Node, portable ATLAS browser-enabled and historical RC1 unit suites.
2. From that checkout, run `npm pack --ignore-scripts` to produce `morphe-alpha-0.1.0-beta.2.tgz`. Install the extracted package into a fresh disposable project; verify the license/NOTICE, registry, topic routes and refusal to overwrite existing skills.
3. The ChatGPT plugin is `MORPHE-ChatGPT-v0.1.0-beta.2.zip`, not the tarball. Rebuild from the original beta.1 ZIP with the [browser update builder](../lab/chatgpt/browser-plugin-update/README.md). Verify the original beta.1 archive SHA-256 `ed85d6e169fea9510931de30c57b18039e523f2a46f435012df5b004423c13a6`. The builder validates all 16 public baseline files. Use root plugin.json, omit generated .codex-plugin/plugin.json, and verify ZIP integrity and contents. The previously imported beta.2 ZIP has SHA-256 `5d38fbe7697bd3f1af32901b951aa52813c49c90e1f71f4cc8829089539b36fa`; compare the 17 uncompressed files byte-for-byte if ZIP metadata differs.
4. Generate `SHA256SUMS` for both artifacts and retain the exact merge SHA and CI evidence. Attach the artifacts to the draft prerelease, then publish only by explicit maintainer decision.

## Rollback / Reversión

Retain the published [v0.1.0-beta.1](https://github.com/VaCris/morphe/releases/tag/v0.1.0-beta.1) artifacts and prior installed skill. Test beta.2 in a new project; never overwrite an existing run or weaken permissions. If the browser plugin needs rollback, use the original beta.1 ZIP. Do not force-push or rewrite release history.
