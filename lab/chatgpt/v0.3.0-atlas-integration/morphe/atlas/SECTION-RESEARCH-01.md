# ATL-02B — section evidence batch 01

Observed on 2026-12-13. Scope: architecture/interior practice, editorial sections, reservation constraints and empty-result recovery. These are original analytical summaries and scoped candidate adaptations, not a validated design library. Public metadata is proposed in the existing draft PR for maintainer review. No raw screenshot, external code, account data, private project feedback or fonts are bundled.

## Research record
| Record | Observed source and evidence | Open limitations |
|---|---|---|
| SEC-001 | Studioilse homepage, public text | No rendering or image composition inspected |
| SEC-002 | Norm Architects architecture index, public text | No responsive layout or filter behavior verified |
| SEC-003 | Norm Architects about page, public text | No visual background or typography verified |
| SEC-004 | Unsection (SRC-025), Make-Ready About section; gallery preview opened and visually inspected; original homepage text consulted | Original viewport, exact current layout and interaction unknown |
| SEC-005 | Tock public guest reservation search page, cached text | Not real-time availability; no guest action or submission |
| SEC-006 | SevenRooms historical vendor case study, documented recovery at Brotzeit | No present-day widget or outcome verified |

Pageflows (SRC-004) access failed through the available research tool. Mobbin and the remaining source registry were not inspected in this batch. Tock operator documentation and its data-model page were also read for context; their staff/API constraints were not promoted into guest-facing rules. Unsection's public terms page was reviewed; the repository contains links and original commentary only, not third-party screenshots.

## Use
Run the normal packet for hospitality/marketing-homepage/reserve/forms or interior-design/portfolio-homepage/browse-projects/gallery and editorial. Existing visual-pattern and viewport gaps remain visible. These records do not automatically become PAT rules, do not prove quality, and do not select the design. A future observed capture at known viewports can extend the original visual catalog separately.

## Verification
The new section_evidence.py loader and selection logic were tested locally (three unittest methods, including negative subcases) with synthetic fixtures. The published loader must match Git blob 418b6f519c31b2b45609d7b6a71a4aaa6698b142. The integration test and full suite require a real checkout and remain pending at publication. No human validation is claimed.
