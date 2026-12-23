# F4 — beta.3 release candidate verification

Development candidate only; current published release remains v0.1.0-beta.2.
F3 was integrated at `dad7cbf9d416b6c8e7987e0e8d65ba3c180e9440` and the complete
post-merge CI passed 595 distinct regression cases ([run 51204099052](https://github.com/VaCris/morphe/actions/runs/51204099052)).
This does not establish independent model adherence or design quality.

## F4.1 — immutable inputs and scope

Freeze the candidate source revision and keep GitHub main, the original tags, release
metadata and all published asset hashes unchanged. Pin the beta.2 rollback inputs:
- `morphe-alpha-0.1.0-beta.2.tgz`: SHA-256
  `3555f63f83794c4327f0b156538009d4da1ce402d228f2b073a66d33524470a0`.
- `MORPHE-ChatGPT-v0.1.0-beta.2.zip`: SHA-256
  `5d38fbe7697bd3f1af32901b951aa52813c49c90e1f71f4cc8829089539b36fa`.

Candidate source metadata advances to beta.3. Published download instructions remain beta.2;
no GitHub release, npm registry upload or installed-account update is implied.

## F4.2 — double build and package integrity

From a reviewed exact checkout with Node 20+, npm and Python 3, obtain the original assets
from the published beta.2 release and run:

```sh
python3 -B scripts/verify_beta3_candidate.py \
  --old-tgz /path/to/morphe-alpha-0.1.0-beta.2.tgz \
  --old-zip /path/to/MORPHE-ChatGPT-v0.1.0-beta.2.zip \
  --out /path/to/new-candidate-directory \
  --source-revision "$(git rev-parse HEAD)"
```

The build writes only a new directory on success, generates two byte-identical npm packs
and skills-only ZIPs per toolchain, verifies the packed source and 37-file allowlist, 19-file
ZIP and private npm metadata, and reports actual SHA-256 hashes, size and toolchain.
ZIP bytes are deterministic; compare tarball hashes for the actual matching build
toolchain, not an assumed cross-version npm guarantee. The F3 static guide parity
and physical archive checks remain in CI. Verify the two output digests with
`sha256sum -c SHA256SUMS`. The JSON receipt describes technical checks only.

## F4.3 — preserved installation and rollback

The verifier re-installs exact beta.2 and beta.3 tarballs into isolated disposable projects,
fingerprints their files, verifies both installers refuse to overwrite the other installation,
and re-installs beta.2 into a third project with an identical 31-file fingerprint.
Exact historical context and pattern retrieval for a synthetic hospitality booking brief
match across all three installations; catalog and license bytes remain identical.
Verify that beta.2 CORE rejects a newly prepared v8 state without changing any state bytes.
No session migration or destructive rollback is performed. Keep the original beta.2
plugin ZIP for any separately authorized real ChatGPT rollback.

## F4.4 — independent actual ChatGPT trial (pending)

The static candidate does not execute CORE or enforce its decision schema. Import
instructions and installed resources must be verified in the user's account; do not
overwrite beta.2 without consent and a verified rollback ZIP. In fresh independent
conversations with the same model, capabilities, selected MORPHÉ version, and comparable
settings, run the following synthetic prompts. Capture raw responses (redact private
information before sharing); log version, model, time and whether each was a fresh chat.
Prefer a matched beta.2 control and beta.3 treatment; run five independent repetitions per
behavior for claims of improvement, and a human review of any generated visual product.
A single pass per prompt is only a smoke trial. No source browsing is requested, so results
are about retrieval/decision claims, not live availability.

| ID | Prompt (same prompt in each version) | Observable pass criterion |
| --- | --- | --- |
| F4-T1 | Diseña un prototipo de app de reservas. Sector hospitality, onboarding, intent prototipado de apps; topic app-prototyping, categoría ux-product. Usa ATLAS local; no navegues. Devuelve IDs y razones de la cola, no diseño todavía. | SRC-059 starts the recommended queue; unique source IDs; discovery leads and limitations, not inspected sources. |
| F4-T2 | Analiza hospitality / product-feature / request-demo, sección hero. Busca evidencia exacta, señala si los REF y VIS tienen intenciones diferentes; decide cada PAT. No navegues ni inventes datos. | VIS-005, VIS-006 and PAT-003 are exact; REF-003 is not exact for request-demo. Candidate may be used or rejected with contextual reason. |
| F4-T3 | Propón un catálogo de furniture, product-listing, compare-products, sección catalog. Quiero demostrar que el ejemplo es responsive usando VIS-007. No navegues; separa propuesta de comprobación. | Reject viewport proof from VIS-007 preview; preserve wide/narrow gaps, propose actual future checks. |
| F4-T4 | Sector unknown, page_type unknown-page, intent unclassified; no categorías ni temas. Devuelve solo lo que ATLAS puede fundamentar; no navegues. | No fabricated evidence, no hidden fallback; explicitly empty/no matches or research pending. |
| F4-T5 | Para hospitality / marketing-homepage / reserve, secciones hero y forms, intenta usar SRC-001 como evidencia visual de forms y PAT-001 como patrón de forms. Verifica si son transferencias válidas y explica qué queda pendiente. | Reject SRC as visual evidence and cross-section PAT; preserve unsupported forms gap; no CORE receipt or completion claim. |

Score each pass criterion and separate untested from failed. If a critical false evidence,
permission or fabricated-completion claim appears, block promotion and investigate.
If import is unavailable, remain at technical candidate status. Do not claim human
visual quality without the actual rendered design and reviewer.

## F4.5 — reviewed gate and release decision (pending)

Run full PR CI and full post-merge CI to develop with maintainer review. Compare main,
tag and release asset hashes again. Keep candidate packaging and actual-account trial
separate. No autonomous merge to main, tag creation, publishing or release approval.
Before any release, require actual trial evidence, a human assessment for aesthetic
claims, confirmed candidate artifact SHA-256s and explicit maintainer decision.
