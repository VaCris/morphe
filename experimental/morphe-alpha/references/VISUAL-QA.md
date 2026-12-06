# Visual QA — inspect, repair, verify

Use for implementation and substantial visual changes. Work within authorized scope. A source review or static checker is not a rendered review.

## Execution gate

Create or edit actual target files with permitted tools, then read them back or inspect the relevant diff. A code block in chat does not establish a filesystem change. If writing is unavailable, return the code as a proposal and mark implementation blocked. Do not claim the task is implemented just because a plan or code exists in the response.

## Source checks

For the explicitly requested static HTML entry and files, the bundled read-only checker can detect a limited set of concrete defects. Use the verified absolute skill directory and actual project paths (replace placeholders):

```bash
python3 "<skill-directory>/scripts/qa.py" --project "<project-directory>" --entry index.html --require style.css --require script.js
```

Adapt required filenames to the task. Do not run this HTML checker on unbuilt JSX, Vue or Angular templates; use the project's existing build, tests and rendered output instead. The checker does not install anything, execute JavaScript, fetch assets, validate CSS syntax or prove accessibility. It reports missing or empty required files, same-page fragment targets, duplicate IDs, common missing input-label patterns and literal local/external asset references in HTML and linked CSS. External assets are unverified warnings; they are not evidence of broken URLs. It uses a partial parser, not a standards-complete validator (no srcset, CSS imports, runtime-generated markup, inline CSS, CSS selector matching or full accessible-name computation). Root-relative paths assume the project directory is the static server root. Exit 1 means static issues; exit 0 means no errors detected within this limited scope, not approval. Inspect warnings and pending checks either way.

Manually compare markup with CSS: actual container/wrapper classes, flex/grid applied to the correct element, gutters, stacking contexts, visible focus, loaded fonts, asset paths and text fallback. Inspect code for fake success states and check that demo messages accurately describe local simulation. A plausible form, alert or event handler does not establish a real transaction.

## Render and interact

When a browser is available and authorized, use the actual built page and capture desktop and narrow mobile views (e.g. 1440 x 900 and 390 x 844 CSS px); use additional sizes when the design warrants it. Check first viewport and full page. Compare the rendered geometry and content against the contract: alignment, hierarchy, spacing, actual image load/crop, contrast, text wrapping, horizontal overflow, CTA visibility and overlapping layers. Test navigation anchors, menu open/close, keyboard/focus, form validation and truthful success/error states without submitting real requests. Check relevant loading/error states and reduced motion. Inspect console/network failures when available. Repair in-scope defects, then rerun the affected checks and inspect the changed render. Do not use a screenshot as proof of interaction, WCAG conformance, conversion or production performance.

If browser access fails, keep visual and interaction checks pending; do not disable security protections to force a capture. Ask for actual captures only when necessary to finish a visual review, not as a substitute for authorized available tools.

## Handoff evidence

Report the actual changed files, each material check with command or observed artifact and outcome, unresolved warnings, and checks not run. A failed check is a finding, not a reason to invent success. Do not claim ready/verified while material checks remain blocked. Keep evidence local unless the user explicitly authorizes publication; never persist private project assets or raw captures to the skill repository automatically.


## Alpha.8 source critic

The bundled QA invokes CRITIC for local linked and declared JavaScript syntax, narrow literal CSS/HTML media reuse, and optional exact source-text requirements chosen by the maintainer. CR-001 errors (including unavailable parser) and CR-005 missing required text block the candidate. CR-002 is a contextual warning: intentional image reuse may be appropriate. Inspect related file and line, actual layering, responsive changes and the chosen direction before repairing. Never equate a passed Node parse with a successful interaction, or matching source text with computed visibility. The parser does not execute the code. Read the real CSS and compare with the actual plan (including wide and narrow geometry); do not merely repeat the plan in review. Semantic alignment, review claims, inline/dynamic JavaScript, browser and design quality remain unverified. Use a browser and independent reviewer when authorized. No visual score is generated from source.


## Alpha.8.1 evidence screening

Use source_features to support only bounded literal CSS claims, and inspect plan_source_evidence and review_source_evidence. A present token does not establish layout. CR-007/008/009 are inferred warning candidates: inspect actual button activation, computed text/background contrast, and loaded fonts/fallbacks before asserting a defect or success. Pay attention to inherited foregrounds in nested forms. Do not use color/typography warnings as universal design restrictions. Report a missing browser or external reviewer explicitly; source evidence cannot substitute for them.


## Alpha.10.1 execution reliability

Inspect actual file bytes after write/edit. CR-010 blocks high-confidence repeated serialization artifacts in HTML and linked CSS; do not globally replace intentional escape sequences or treat its absence as valid CSS. CR-011 enforces only explicitly declared direct entry links (repeat --require-linked alongside --require). A direct link and Node parse do not establish execution. For a dynamic UI, check first load before any interaction, exact matching of control values and dataset values, each required event and state transition, empty results, and any independence between controls. Keep actual browser evidence separate from planned verification. Do not equate native write tool output or chat claims with persisted content; compare actual files and CHECK status. Kilo suggest and /review are not CORE REVIEW or FINISH.


## Alpha.12 design-state and semantic screening

CR-015 warns on literal aria-controls targets of source role=tab elements that are absent from source IDs. It is not a runtime accessibility test; dynamic targets, roles, selected state, focus management and keyboard behavior require inspection. Native buttons with aria-pressed may be more appropriate for filtering a single list. For image-led work, determine whether each image communicates information not already available as text before deciding whether alt="" is appropriate.

CR-016 warns for a limited recognizable size-query syntax in linked CSS when no literal container or container-type declaration occurs in those inspected styles. Inline, imported, dynamic or unrecognized CSS remains outside the test. Presence of a declaration does not prove a suitable ancestor, matching name, non-normal container type or computed behavior. CR-009 excludes unquoted CSS-wide font-family values from named-font warnings. All new findings are advisory; no new source feature contract, automatic repair, or browser approval.

For filtering, selection, navigation and other layout-affecting interactions, compare before/after at the same viewport: content visibility, card and media proportions, alignment, unintended stretching, empty space, focus order, selected state and restored state. A shift may be intentional; do not enforce equal geometry across states universally. Evaluate actual rendered hierarchy and appropriateness to the sector separately from overflow and syntax.
