# Skills-only ChatGPT plugin candidate

This is a draft update builder, not a published release or a live ChatGPT plugin installation. The browser plugin differs from the Node/Python beta installer and from the larger lab candidate. Keep its existing workflows, manifest identity, icons, license, notices, RC1 guides and historical evidence catalog.

Given the extracted original MORPHÉ browser plugin v0.1.0-beta.1 (with both manifests at the package root), run from the repository root:

```sh
python3 -B lab/chatgpt/browser-plugin-update/build_candidate.py \
  --base /path/to/extracted/original-plugin \
  --output /path/to/new-MORPHE-ChatGPT-candidate
```

The builder refuses an altered baseline, unexpected files, an existing output, or an unsupported version. It only reads the original and creates a separate candidate v0.1.0-beta.2. It generates a Markdown discovery index with all 59 sources, seven primary categories and 35 ordered topics, deriving entries directly from the same validated registry used by CORE. It adds manual discovery lookup to the original skill and explicitly preserves the historical REF/VIS/PAT evidence boundary. No executable scripts, remote services, native tools, private data or automated knowledge writes are added to the candidate plugin.

For a proposed plugin upload, use only the candidate package contents, preserving the root manifests and resource paths. Verify import and actual account behavior separately: test a product dashboard, a dark/minimal site, a mobile app flow and a case with no exact evidence. Confirm source IDs, category/topic selection, evidence gaps, preservation of existing functionality and no invented runtime tools. Keep the original package for rollback. Do not publish or replace the current installation before review.
