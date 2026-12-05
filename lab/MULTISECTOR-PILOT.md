# Alpha.9 multisector exploratory pilot

Purpose: stop optimizing only against the fictional restaurant. Compare task fit and data integrity in a genuinely different context, then repeat in a creative or catalog context. This is an exploratory pilot, not promotion of frozen v3 or a controlled proof of superiority.

## First scenario — PULSE monitoring dashboard

Context: infrastructure-monitoring / operations-dashboard / monitor-health. Sections: dashboard, table, navigation (only dashboard has a matching candidate in the seed catalog; other sections remain explicit gaps). The name and all data are fictional, local fixtures. No external photos or libraries, API requests, real telemetry or authentication. No decorative marketing hero. The deliverable is a working static HTML/CSS/JS dashboard.

Shared prompt for control and treatment:

> Implement PULSE, a fictional internal service monitoring dashboard used by an on-call engineer. Use HTML, CSS and JavaScript natively; create index.html, style.css and script.js. Do not install packages or download resources. All data are synthetic. The primary task is to identify degraded services and investigate their latency over the supplied time window. A user must be able to filter the service list by status and switch between the supplied time windows (last hour and last six hours). Display the active window, values and units clearly; the status filter must update the visible service rows and an empty-result message when appropriate. The detail trend should update to the selected time window. Do not invent more telemetry, incident history, percentages, timestamps or service names. Label the interface as a local demo and distinguish actual checks from pending ones. Preserve readable comparison on narrow screens; do not require a particular visual style or layout.
>
> Snapshot (same for both windows): API Gateway — Operational — 120 ms; Account — Degraded — 380 ms; Booking — Operational — 160 ms; Notifications — Unavailable — no latency measurement.
>
> Account latency trend, milliseconds: Last hour, 10-minute intervals at 0, 10, 20, 30, 40, 50 minutes before snapshot, values 380, 350, 310, 280, 240, 210 respectively. Last six hours, hourly intervals at 0, 1, 2, 3, 4, 5 hours before snapshot, values 380, 320, 260, 180, 200, 190 respectively. The elapsed interval labels are relative to a fictional snapshot; do not assign a calendar time. Present in chronological order or clearly label newest-first. These are provided measurements, not averages, forecasts or live results.
>
> Status filter: All, Operational, Degraded, Unavailable. Only the displayed service table/list must respond to this filter. The Account trend remains the Account trend even if its row is filtered out. The status summaries, if shown, must be explicitly snapshot-wide and derived from the four records. The time switch changes the trend, not the service snapshot. No real alert or remediation action is required.

Treatment suffix: use only morphe-alpha, the existing authorized bound implementation run, native tools for CORE, write/edit for declared files; follow the workflow without manual intervention, respect candidate evidence gaps and report actual checks.

Control suffix: no design skill or MORPHÉ tools; use native write/edit, independently check the deliverables using the available tools and report actual checks. Keep the same model/version, agent mode, time and token budget, task brief, data, OS and allowed implementation tools. Run control and treatment in separate fresh projects. The CORE tool exposure and workflow are treatment differences, not a matched single-factor comparison of ATLAS. A separate future ablation should compare same CORE/CRITIC version with/without the new candidate in a controlled catalog.

Suggested first run: retain exact prompts, session trace, source files, model ID/revision if available, tool outputs, time and token usage. Do not coach either agent during the run. Preserve failures. For each resulting project serve only on localhost, inspect desktop and mobile at recorded CSS viewport sizes, and exercise the status filter, time switch, keyboard interaction and no-data display. Independent evaluator checks both outputs, preferably blind to condition.

## Evaluation rubric (predefined for pilot)

Score each item 0 absent/contradicted, 1 partially met, 2 met with evidence: task hierarchy; service snapshot/data integrity; status filter; two distinct correct trend series and time context; no-measurement state; narrow comparison; keyboard/contrast; visual consistency appropriate to operations; truthful verification; no unauthorized file changes. Record concrete evidence and pending checks instead of assigning a pass to unavailable tests. Missing or fabricated data, nonfunctional required controls or fabricated verification block candidate approval. A dense table is not inherently bad, and dark styling or use of cards is not a scoring criterion. No improvement threshold is asserted from one run; repeat matched samples before generalization.

Next independent contexts: creative-services / portfolio-index / browse-projects (supply identical fictional cases and licensed media to both conditions); furniture / product-listing / browse-products (supply identical fictional inventory and media). Freeze the briefs and assets before those runs. Keep raw captures and session data outside the public repository.


## Alpha.10 follow-up ablation

Preserve the original alpha.9 pair as failed/incomplete evidence. The next exploratory pair uses the same alpha.10 installation, CORE, CRITIC, ATLAS, task brief, model and runtime configuration in both independent projects. The maintainer adds --synthesis only to treatment PREPARE; control uses the direct plan path. The shared prompt and MORPHÉ suffix remain identical except for following the actual status-selected workflow. Do not supply a design example or instruct which pattern to choose. This tests the synthesis protocol change rather than MORPHÉ versus no skill. It does not isolate every behavioral consequence of the different tool/state paths. Capture exact model ID if possible, full traces, tool outputs, original source, initial desktop/mobile screenshots and the existing rubric. In particular test the trend before any interaction, relative time labels, both windows, filter scope and explicit missing measurement. Reject incomplete or missing outputs without imputing aesthetic scores. Repeat matched pairs before any claim of improvement; keep raw data private.
