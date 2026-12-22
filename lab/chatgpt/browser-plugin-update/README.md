# Skills-only ChatGPT plugin candidate

This is the reproducible update builder for the skills-only beta.2 plugin, not a release publication or installer. The browser plugin differs from the Node/Python beta installer and from the larger lab candidate. Keep its existing workflows, manifest identity, icons, license, notices, RC1 guides and historical evidence catalog.

Given the extracted original MORPHÉ browser plugin v0.1.0-beta.1 (public ZIP layout or original installed layout with generated manifest), run from the repository root:

```sh
python3 -B lab/chatgpt/browser-plugin-update/build_candidate.py \
  --base /path/to/extracted/original-plugin \
  --output /path/to/new-MORPHE-ChatGPT-candidate
```

The builder refuses an altered baseline, unexpected files, an existing output, or an unsupported version. It only reads the original and creates a separate candidate v0.1.0-beta.2. It generates a Markdown discovery index with all 59 sources, seven primary categories and 35 ordered topics, deriving entries directly from the same validated registry used by CORE. It adds manual discovery lookup to the original skill and explicitly preserves the historical REF/VIS/PAT evidence boundary. No executable scripts, remote services, native tools, private data or automated knowledge writes are added to the candidate plugin.

For upload, ZIP the candidate contents with plugin.json at the root, excluding .codex-plugin/plugin.json if present (generated at install). On 2026-12-22 the beta.2 ZIP import was verified: 17/17 archive files and 10/10 cloud resources matched; three independent synthetic briefs (creative portfolio, restaurant dashboard and mobile app with no exact evidence) retrieved correct contextual leads across all seven categories. Historical REF/VIS/PAT evidence is unchanged. Keep the original package for rollback. External websites, actual product implementations and human aesthetic approval remain outside these checks.
