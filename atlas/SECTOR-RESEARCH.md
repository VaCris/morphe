# ATLAS — Alpha.17 research protocol (candidate)

Status: research plan, not a new runtime release or a verified design direction. Freeze geometric baseline at fedd3e0. Alpha.17 remains pending.

## Inventory at fedd3e0

31 discovery sources in SOURCES.md are not 31 observed reference pages. There are 12 text reference records, 11 visual observations (six known-viewport screenshots, five unknown-viewport previews) and 11 candidate patterns, across eight sectors and 11 sector/page contexts. Only hospitality marketing-homepage and hospitality product-feature have both wide and narrow visual records. Five contexts have preview-only visual evidence and four have text-only evidence. Only three of the 12 reference records have paired wide/narrow observations. A catalog count does not establish quality, representativeness, availability or UX outcomes.

## S01 — technology-consulting homepages

Research question: how do comparable technology consultancies communicate their offer, credible work and next action, while maintaining distinct identities and responsive usability? Do not treat the sector as a layout template.

Public text inspection on 2026-12-08 (not visual observation):
- https://www.thoughtworks.com/ — existing REF-012; page text emphasizes business transformation and engineering, followed by client results and insights. Sector peer.
- https://www.endava.com/ — page text organizes industry exploration, capabilities, specialized expertise, case studies and insights. Sector peer.
- https://www.netguru.com/ — page text currently emphasizes digital commerce, client work and commerce capabilities. Specialization contrast, not an interchangeable sector peer.

These are content observations, not visual claims. Capture public pages at 1440x900 and 390x844, one opening and one subsequent viewport per case, in separate fresh browser contexts. Record original/final URL, capture time, browser, viewport, geometry and SHA-256. Preserve consent overlays or challenges rather than pretending they are successful visual evidence; review incomplete captures separately. No account, form submission, asset copying, permission bypass or automatic catalog import. The maintainer capture script is a local research helper, not a network sandbox or part of installed agent capabilities.

## Review rubric

For each screenshot: separate visible observation, inferred purpose, proposed adaptation and contraindications. Record page type, user task, visual hierarchy, composition, image role, typography/scale, density, navigation/CTA visibility and responsive changes. Do not infer interactions or conversion from static captures. Document what could not be observed. Assess two real peer directions and one contrast; a contrast is not an exact-context pattern. Prefer meaningful content and evidence over decorative filler. Store private screenshots separately; no reference assets, source code or identifying client claims copied into prototypes.

Only after manual review, add supported text/visual records using existing schemas; preserve exact sector/page/intent matching and missing viewport distinctions. Add candidate patterns only when their observations justify them; distinguish proposed narrow layouts from observed ones. Do not inflate registry counts or force a pattern for every page.

## Next controlled design evaluation (not yet executed)

Predeclare a fictional consultancy with fixed brief, audience, content, assets, task, implementation budget and viewport. Compare identical model/runtime conditions with guidance-only versus guidance-plus-reviewed-context. Keep alternatives materially distinct and identify why a reference principle fits or fails. Inspect actual desktop/mobile renderings; use phase-hidden human review when possible. Assess contextual fit, distinctive art direction, content relevance, task clarity, responsive behavior, accessibility and functional preservation independently. No conversion claims or automatic promotion. Use geometric tools as constraints, not an aesthetic score. Expand to another sector and page type after the first evaluation, rather than universalizing the homepage results.


## S01 initial capture review — 2026-12-08

Private evidence: MORPHE-sector-s01-PAkR1CNp.zip, 2,384,256 bytes, 22 entries, CRC clean. All 12 PNG SHA-256 values and dimensions verified; six individual capture records exactly match manifest cases. All six public navigations returned HTTP 200 on the requested host. Chrome Flatpak 158.0.8127.107 via loopback CDP, Playwright 1.61.0, requested viewports 1440x900 and 390x844, initial scroll 0 and second capture at 765/717 CSS px respectively. Dedicated instance shutdown reported true, sandbox requested without explicit no-sandbox flag; not kernel-level attestation. 33 non-read requests were blocked. No unrestricted live interaction or performance conclusions.

All twelve screenshots include consent UI. Thoughtworks: wide opening uses a light split composition, editorial serif heading, contrasting red/pink accent, explanatory copy and prominent CTA alongside a conceptual image. Next wide capture shows client logos and an outcomes section; mobile stacks the image above text. A bottom consent panel obscures the mobile copy/action and later section. Endava: dark continuous background, large sans-serif statement, highlighted word and oversized curved graphic language extending into the next section; mobile shows the heading and subsequent visual above text, but the large consent dialog obscures much of the content. Netguru: dark product-device-led opening with large green/white type, then image-led commerce work on a light background; modal and dimming obscure the underlying page in both viewports. Netguru is a specialization contrast, not an interchangeable technology-consulting peer.

Candidate adaptations (inferences, not established results): connect specific value proposition to credible proof (Thoughtworks); build a coherent graphic vocabulary across sections (Endava); show work relevant to a clear specialization (Netguru). Avoid copying visual assets, claims, identity or exact layout. The three observations do not establish full responsive hierarchy, actual colors behind dimming, motion, CTA behavior, accessibility or conversion. Do not derive clean-page patterns from obstructed content. No catalog mutation at this stage.

Follow-up protocol: preserve the initial archive; a separately authorized capture revision may click only one exact visible enabled optional-cookie rejection button per reviewed main document (Thoughtworks: Decline cookies; Endava: Reject all Cookies; Netguru: Reject All). Capture the initial state, then the opening and next viewport after rejection. No accepting optional cookies, forced clicks, DOM hiding, cookie injection, challenge bypass, or relaxation of existing request restrictions. If a unique rejection control is unavailable, remains visible, or navigation changes unexpectedly, retain incomplete evidence and stop that case. Disappearance of the control is not proof of an unobstructed page; manual review remains required. The capture helper remains local, not an installed skill capability.


## S01 post-rejection visual review — 2026-12-08

Archive MORPHE-sector-s01-reject-iUMB54xr.zip SHA-256 ba5bae8f590f33ecc9b229e5fd28dbf80bbcb9c950eadc9c69fefe77229ff79b, 3,992,377 bytes, 28 entries, CRC clean. All 18 PNG hashes and raster dimensions matched recorded values; all six capture.json records matched manifest cases. Six HTTP 200 responses, six unique visible rejection controls clicked as recorded, 41 blocked non-read requests and zero blocked other-document requests. All 12 post-rejection images visually reviewed: no blocking consent panel remains; Netguru retains a small privacy-preference affordance. Reported document width/visual width 1425 at wide and 390 at narrow, scale 1; not a full responsive, accessibility or network isolation test. Dedicated Chrome Flatpak 158.0.8127.107 via CDP and Playwright 1.61.0, shutdown reported successful.

| Reference | Opening evidence | Continuation SHA-256 (wide / narrow) |
| --- | --- | --- |
| Thoughtworks REF-012 | VIS-012/013 | 37a0aa21919b13f8ab1cb517d3b8778d06875884c285a463c7da632ef2f9f98e / e2a03a8abf10a8e7f450b6c6a8ca3637d9221a841d25dae18ed93eafbe19bfc5 |
| Endava REF-013 | VIS-014/015 | 9e0a9b7283ac149b9cb0097b31f80ed46cb586e03ecbb566b9f5b90b928adc27 / 6c671e165cd41fd24093d4ee4409b54f437213e23054fe79e0ced45eb8577b81 |
| Netguru REF-014 | VIS-016/017 | d2d879fa4c9165b752f565e28d3ff60f3f7cef75fdc740dab86cc1784c7e9610 / 16d0c79da612c00576ac3b047ab46587326045dd765e2360d09c63b77692750a |

Continuation observations: Thoughtworks follows a specific proposition with client marks and claimed outcomes, including explicit published metrics; those claims are not independently verified. Endava continues the dark graphic language into a human/robot hand visual with explanatory copy and a visible next action, reflowing the visual above copy on mobile. Netguru changes from dark specialization-led opening to white image-led project evidence, with staggered desktop images and a single-column mobile sequence, followed by a service heading. No full-page or live interaction conclusions.

Catalog additions: two text records (REF-013/014), six opening observations (VIS-012–017), three candidate hero patterns (PAT-012–014). Thoughtworks and Endava share exact technology-consulting / marketing-homepage / evaluate-services or contact context. Netguru is a distinct digital-commerce-services context. Do not create cross-sector fallback. No screenshots or third-party visual assets are committed; no business claims are imported into synthetic briefs. Catalog total: 14 references, 17 visual observations (12 known-viewport screenshots, 5 unknown-viewport previews), 14 candidate patterns, nine sectors, twelve sector/page contexts. Four contexts now have known wide and narrow evidence, five remain preview-only and three remain text-only. Three added regression tests; existing text-only test moved to interior-design to preserve the abstention check. Expected 356 unique tests, pending maintainer execution. Alpha.17 is a data/taxonomy candidate, not evidence of improved generative design quality. Next stage: controlled design evaluation using a fixed synthetic consultancy brief, same model and budget, guidance-only versus guidance-plus-reviewed-context, no source-identity cloning.
