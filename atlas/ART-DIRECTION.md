# ATLAS — Contextual art direction and content discipline

Status: candidate research and visual evaluation guide, not production instructions. No reference-specific observations or measured UX outcomes are asserted here.

## Route by sector AND page intent

A sector is not a layout. Classify the business model, audience, primary task, page type, brand character, available assets, existing UI and implementation constraints before selecting a composition. A restaurant marketing homepage, its booking flow and its staff dashboard require different solutions even though they belong to the same business. Do not extrapolate a preference from one context to another.

| Context (illustrative) | Candidate direction | Counterexample / condition |
| --- | --- | --- |
| Hospitality or destination marketing | Immersive full-bleed photography, editorial hierarchy, concise copy, clear booking path | A reservation flow needs immediate controls, not a repeated immersive hero |
| Architecture or property marketing | Spatial photography, editorial typography, selective property details | A listing search needs filters and visible results first |
| Creative portfolio | Work-led composition, expressive typography, distinct project rhythm | A project case study must still explain the relevant problem and outcome |
| SaaS acquisition | Product demonstration, concrete value, concise next action | A specialized product may benefit more from an example or guided demo than a large image |
| Operational dashboard | Visible task controls, comparable data, useful empty/error states | Do not add a marketing hero to an operational workspace |
| Commerce | Product-led imagery, navigation and discovery | A campaign landing and a category listing have different first-screen requirements |
| Editorial | Story hierarchy, intentional imagery, readable text | A long-form article may need substantial relevant text, not forced minimalism |

These are hypotheses for research, not industry defaults or observed findings.

## Hero as a composition decision

For a marketing entry page, consider an immersive, full-bleed hero (including full-viewport height when justified), an editorial split, a product-led composition, or a compact opening. For a task-first page, consider no hero at all. Select the composition based on the visitor's intent, assets, brand, available viewport and next action. Do not default to a two-column hero with eyebrow, paragraph, two buttons and decorative cards. Do not force a full-viewport image either.

When using a background image, establish its narrative purpose, subject, focal point, crop at narrow and wide viewports, safe area for readable text, and rights or provenance. Select image treatment from the actual asset; avoid arbitrary gradients or overlays. Preserve legibility, loading performance, relevant alternatives for meaningful images, and primary action access. Consider mobile viewport behavior and avoid forcing users to scroll past an opening to reach a time-critical task. Distinguish real, licensed, supplied and generated assets; never present invented imagery as evidence of a real product, location or customer.

## Editorial relevance

Do not add copy merely to fill a composition. For each visible element, ask whether it helps the visitor understand the offer, complete the task, navigate, evaluate credible evidence, avoid a mistake or experience a deliberate brand expression. If it does not, omit it or keep it only as an explicitly justified design choice. Review redundant eyebrows, badges, generic claims, repeated headings, duplicate CTAs, unsupported statistics, decorative labels and filler paragraphs. Do not invent facts to populate a section.

Minimal content is not the same as minimal information. Preserve required labels, accessible names, error and status messages, legal disclosures, prices, terms, product details and instructions when they are relevant. Do not hide them solely to obtain a cleaner screenshot. Use actual approved content when available; label missing content and prototype placeholders.

## Reference investigation and synthesis

1. Identify the page type and specific design question. Inspect the existing product first if there is one.
2. For substantial direction work, start with contrasting real sector peers and a relevant ATLAS gallery. Inspect the specific page, not merely the gallery homepage. Search outside the sector only when it solves a clearly identified design problem.
3. Record source URL, date, page type, viewport, observed composition, image treatment, hierarchy, typography, content density, interaction and limits. Keep observation separate from inference and proposed adaptation. If visual inspection is unavailable, state it rather than inferring composition from text snippets.
4. Compare materially different compositions when the choice is uncertain, including one faithful to the existing brand when redesigning. Explain why each relevant principle fits or fails. Avoid copying the reference's identity, assets, code or exact composition.
5. Synthesize a direction from the brief and the evidence, rather than assembling unrelated gallery sections. Define a visual through-line across the opening, supporting content and ending. For local edits preserve the rest of the product.

## Visual lab proposal

Use two contrasting synthetic briefs initially: (A) a premium hospitality marketing homepage with authorized imagery, and (B) a task-first operational page for the same business. Then add a different sector and an editorial page requiring substantive copy. Compare a base-agent implementation against a MORPHÉ-assisted implementation with the same content, assets, stack, viewport and budget. If isolating the contribution of ATLAS, include a guidance-only treatment and a guidance-plus-reference treatment. Predeclare the evaluation before viewing treatment outcomes.

Inspect actual renders at desktop and mobile sizes, not textual promises. Review contextual fit, visual coherence and distinction, content relevance, primary-task clarity, functional preservation, accessibility, responsive behavior and performance where measured. Record concrete evidence, uncertainty and regressions. Use phase-hidden human review where practical; a gallery appearance or subjective score does not establish conversion improvement. Preserve privacy, licenses and existing scope. No visual evaluation has been executed by this document.

## Preference scope

A preference for full-bleed image heroes and less filler copy can be a candidate preference for appropriate brand and marketing contexts; it is not a universal rule and must not override the brief, user task or meaningful content. Ask or infer conservatively when the current project differs. Private user-specific preference records belong outside the public checkout and require authorization. This guide contains generalized design hypotheses only.


## From observed composition to alternatives (alpha.12 candidate)

Use the evidence included with retrieved patterns to distinguish visible facts from proposed recipes. For a work index, for example, a historical category-index crop can establish visible grouping and media sequence but not the original viewport, actual filter behavior, font metrics or suitability for a small set of individual projects. A category-first index, a direct work sequence and a compact comparison may serve different tasks; do not assume all are appropriate, or invent external references to justify them.

Describe competing directions as relationships between content regions, not aesthetic labels: first focal point, hierarchy and scale, repeated versus featured content, media framing, reading path and narrow-state reorganization. Explain why the selected relationship is appropriate to the actual assets and task, and which evidence is missing. Review the implemented relationship in actual rendered states. This is decision guidance, not a new observation or measured outcome; no new visual reference is claimed by this section.
