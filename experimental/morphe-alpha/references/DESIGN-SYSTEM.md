# Design system — implementation contract

Experimental guidance, not a visual theme or a validated component library. Derive a system from the selected composition, brand, content, assets and task. For an existing product, preserve its approved tokens, components, routes and states; extend only what the requested scope needs. For a new page, keep the system small and implement it in the existing stack. Do not introduce a framework just to create tokens.

## 1. Resolve the system before writing components

Record these decisions in the working design contract, not as extra visible copy or a new set of project files unless requested:

| Decision | Concrete output |
| --- | --- |
| Identity | Brand character, supplied assets, actual typeface/fallback, semantic surface/text/action colors, and why they suit the audience. |
| Layout | Shared outer gutter, reading measure, content maximum, grid tracks, section spacing and which regions may intentionally reach the viewport edges. |
| Media | For each major image: one rendering mechanism, container, fit, focal point, dimensions, fallback and narrow treatment. |
| Hierarchy | Actual heading/body/control sizes, weights, line heights and wrapping strategy; meaningful hierarchy rather than decorative labels. |
| Components | Primary and secondary actions, fields and navigation with consistent size, spacing, surfaces and applicable focus/disabled/error states. |
| Adaptation | Which layout tracks collapse, what happens to actions and media, and the content widths where the composition stops fitting. |

Choose values that fit the content rather than prescribing a palette, font pair, 8px grid, rounded corners or hero height across products. A dense operational interface may need compact controls and aligned data; a brand homepage may use generous scale and asymmetry. Keep the primary task and existing functional requirements visible in either context.

## 2. Shared geometry

Use one alignment system across the opening, main content and footer; full-bleed sections can have an inner aligned content wrapper. Set box sizing within the relevant scope; use fluid widths and gutters, bounded reading measures and intentional section spacing. Set `min-inline-size: 0` for flex/grid items that must shrink and use `minmax(0, 1fr)` for flexible grid tracks where appropriate. Ensure long labels, URLs and text can wrap. For content images, constrain the rendered width to the containing block and preserve aspect ratio unless a deliberate crop is required. Size media frames separately from image pixels. Do not hide horizontal overflow at the page root as a substitute for correcting the offending element.

For a split composition, establish tracks and content order first; put actual text and media in the corresponding wrappers, then switch to a single-column layout at the width where that content no longer fits. For a form, align labels with their controls, group related fields and apply the same action and focus language as the rest of the page. Keep native behavior and meaningful labels; style form controls explicitly instead of relying on an accidental mix of browser defaults and custom components.

## 3. One image mechanism and explicit layer ownership

Choose one of these for each image role: a decorative CSS background (no duplicate image element for that same role), an in-flow semantic image for narrative content, or a positioned semantic image for meaningful media behind an opening. When a reference suggests an image-led opening, do not assume its original DOM or CSS. Decide from the supplied asset and intended layout. If a portrait asset cannot support a wide crop and readable copy, choose a split or in-flow composition instead.

Example: a bounded layered opening with one image element. This is a structural example; replace the path, copy, dimensions, colors and focal point to suit the actual project. It is not a mandatory hero pattern. If the asset is illustrative, disclose that in the appropriate content/credits. Retain the actual primary action destination.

```html
<section class="opening">
  <img class="opening__media" src="assets/setting.jpg" alt="Illustrative dining interior">
  <div class="opening__content">
    <h1>Contemporary cuisine</h1>
    <a href="#reservation">Reserve a table</a>
  </div>
</section>
```

```css
.opening {
  position: relative;
  isolation: isolate;
  display: grid;
  align-items: end;
  min-block-size: clamp(24rem, 72svh, 48rem);
  padding: clamp(1.25rem, 5vw, 5rem);
  background: #28241f;
  color: #fff;
}
.opening__media {
  position: absolute;
  inset: 0;
  inline-size: 100%;
  block-size: 100%;
  object-fit: cover;
  object-position: center;
  z-index: 0;
  pointer-events: none;
}
.opening::after {
  content: "";
  position: absolute;
  inset: 0;
  background: rgb(0 0 0 / 55%);
  z-index: 1;
  pointer-events: none;
}
.opening__content {
  position: relative;
  z-index: 2;
  min-inline-size: 0;
  max-inline-size: 38rem;
  overflow-wrap: anywhere;
}
.opening__content a { color: inherit; }
```

The positioned image is outside normal layout flow and constrained to the section. The content defines the section's required minimum size and can expand it; the media and scrim follow the section without controlling its intrinsic size. Keep the foreground above the scrim and ensure all interactive foreground elements can receive input. Check actual contrast, focal point, loaded image, fallback and hit testing; the sample opacity is not a verified contrast result. Use a real link target in the full page. When using a decorative CSS background instead, remove the redundant media element and keep the same content and readable fallback principles. For an in-flow image use a bounded wrapper, `max-inline-size: 100%`, `block-size: auto` and appropriate track constraints.

## 4. Implementation and critique sequence

Implement the chosen geometry and semantic tokens once, then reuse them in the actual components. Inspect actual selectors, not just intended names: every wrapper, media class and positioned layer required by the contract must exist and have the needed declarations. Inspect the source for accidental duplicate render mechanisms, unconstrained intrinsic images, missing shrink constraints, missing labels, inconsistent control states and invented or omitted brief content. Correct source defects within scope before moving to browser QA.

Use the existing build and browser when available. Compare the actual wide and narrow render to the contract, including section edges, heading scale, loaded typography, image bounds, horizontal scrolling, overlay hit testing, action prominence, field alignment, contrast, keyboard operation and focus. Repair material in-scope defects and rerun affected checks. If rendering is unavailable, explicitly leave these checks pending. The static HTML QA script does not establish layout correctness. A visually acceptable candidate still needs task and interaction validation.
