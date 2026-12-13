# Delivery and quality

## Existing product: preservation contract
Before editing, identify routes, content, components, state, API contracts, authentication, critical interactions, responsive behavior and design tokens relevant to scope. Mark each as preserve, change with request, or unknown. Avoid unrelated dependency migrations, breaking API changes, and removal of features to simplify the mockup. If source is inaccessible, describe proposed changes and state that implementation is unverified.

## Implementation
Use the existing stack if supplied. For standalone prototypes, choose the simplest runnable format meeting the request. Use semantic HTML and native controls when suitable, appropriate labels, visible focus and consistent spacing. Implement interactions that the deliverable promises; label mock data and integrations. Handle loading, empty, error and disabled states as applicable. Do not expose secrets or use real personal data in examples. Do not perform external mutations or publishing merely to demonstrate a design.

## QA matrix
| Area | Checks |
|---|---|
| Brief | Requested scope, primary task, content and output format |
| Visual | Alignment, hierarchy, text wrapping, real content, clipping, image crops |
| Responsive | Representative narrow / medium / wide widths; horizontal overflow; reflow; touch targets |
| Accessibility | Semantic structure, accessible names, keyboard, focus, contrast, reduced motion; distinguish manual checks from automated ones |
| Functionality | Navigation, primary action, forms, relevant failure states and state persistence |
| Regression | Previously working flows, preserved routes, API contracts and accepted design decisions |

Use WCAG 2.2 AA as a target where applicable; don't claim compliance from a small subset of checks. Example test widths: 320, 768, 1440 CSS px; choose additional widths based on the actual product. Test keyboard order, focus visibility and dialogs when relevant. Record viewport, tool/command, result and limitations. Without a browser, mark visual and interactive checks not run; static inspection is still useful.

## Critique and evolution
Prioritize blockers, high impact friction, and polish. Describe observation, consequence, recommendation and verification. Record user critique as project-specific unless repeated evidence warrants a general rule. For a proposed skill change, identify the affected instruction, failing evaluation, expected improvement, and regression cases. Keep prior versions; only publish after explicit approval and actual comparison.


For new concepts and substantial redesigns, apply the transfer gates in `transfer.md` before handoff. Keep human ratings separate from technical results, and preserve missing ratings as missing.
