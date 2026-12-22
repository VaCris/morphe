"""Portable ATLAS evidence packet for the ChatGPT candidate; read only."""
import argparse
import json
from pathlib import Path

from query import load_records, load_visual_records
from context import assemble
from patterns import SECTIONS, load_patterns, retrieve
from learning import load as load_learning, select as select_learning
from source_router import CATEGORIES, TOPICS, load_sources, route
from section_evidence import load_notes, select_notes
from visual_comparison import load_comparisons, select_comparisons
from evolution import related, cautions, research_plan
import contextual_synthesis

ROOT = Path(__file__).resolve().parent
SOURCE_REVISION = "3960001791af2dd03ec660b6af6919711a10814a"

def bundle(root, sector, page_type, intent, sections, analogies=(), ledger=None, project_key=None, topics=(), query="", categories=(), contextual_transfers=False, transfer_proposal=None):
    if (ledger is None) != (project_key is None):
        raise ValueError("ledger and project key must be supplied together")
    if not sections or any(s not in SECTIONS for s in sections):
        raise ValueError("at least one valid section required")
    sections = tuple(dict.fromkeys(sections))
    refs = load_records(root / "references.jsonl")
    visuals = load_visual_records(root / "visual-observations.jsonl", refs)
    patterns = load_patterns(root / "patterns.jsonl", visuals)
    discovery = route(load_sources(root / "sources.jsonl"), sector, page_type, intent, sections, topics, categories)
    notes = load_notes(root / "section-evidence.jsonl")
    section_evidence = select_notes(notes, sector, page_type, intent, sections)
    visual_comparisons = load_comparisons(root / "visual-comparisons.jsonl", patterns, notes)
    def contextual(s, p, i):
        context = assemble(refs, visuals, s, p, i)
        groups = {section: retrieve(patterns, s, p, i, section) for section in sections}
        return {"context": context, "sections": groups}
    exact = contextual(sector, page_type, intent)
    gaps = []
    if exact["context"]["status"] == "no_matches":
        gaps.append({"kind": "context", "status": "no_matches"})
    for item in exact["context"]["sources"]:
        if item["missing_viewports"]:
            gaps.append({"kind": "viewport", "reference_id": item["reference_id"], "missing": item["missing_viewports"]})
    for section, group in exact["sections"].items():
        if group["status"] == "no_matches":
            gaps.append({"kind": "section", "section": section, "status": "no_matches"})
    requested = (sector, page_type, intent)
    comparisons = []
    for s, p, i in dict.fromkeys(tuple(a) for a in analogies):
        if (s, p, i) == requested:
            raise ValueError("analogy must differ from exact context")
        comparisons.append({"status": "explicit_analogy", **contextual(s, p, i)})
    feedback = []
    if ledger is not None:
        feedback = select_learning(load_learning(ledger, project_key), sector, page_type, intent, sections)
    matched_comparisons = select_comparisons(visual_comparisons, sector, page_type, intent, sections)
    result = {
        "schema": "morphe.atlas.packet/1",
        "source_revision": SOURCE_REVISION,
        "inventory": {"references": len(refs), "visual_observations": len(visuals), "patterns": len(patterns), "sources": discovery["source_count"]},
        "discovery": discovery,
        "section_evidence": {"count": len(notes), "matches": section_evidence},
        "visual_comparisons": {"count": len(visual_comparisons), "matches": matched_comparisons},
        "related_knowledge": {"query": query, "matches": related(query, patterns, notes, sector, page_type, intent, sections), "method": "controlled_bilingual_concepts_and_tokens"},
        "antipattern_review": cautions(exact, section_evidence, matched_comparisons, feedback),
        "research_plan": research_plan(gaps, discovery, sections),
        "exact": exact,
        "analogies": comparisons,
        "research_gaps": gaps,
        "private_feedback": feedback,
        "limits": ["Read-only exact retrieval; no silent fallback or automatic browsing.",
                   "Explicit analogies are hypotheses, not evidence of exact-context fit.",
                   "Private feedback is scoped to the named project; do not publish it.",
                   "Discovery leads are separate from observations and do not resolve evidence gaps.",
                   "Section evidence and explicit candidate transfers do not resolve exact visual-pattern or viewport gaps.",
                   "Visual comparisons describe conditional alternatives; they never close research gaps or establish a winner.",
                   "Related leads are not validated transfers; outside-scope results require a new applicability decision. Research plans are not executed research.",
                   "No design ranking, verified outcome or promotion is performed."]
    }

    if transfer_proposal is not None and not contextual_transfers:
        raise ValueError("transfer proposal requires --contextual-transfers")
    if contextual_transfers:
        state = {"packet": {"context": exact["context"], "patterns": exact["sections"]},
                 "candidates": sorted({p["id"] for group in exact["sections"].values() for p in group["patterns"]})}
        result["contextual_transfer_contract"] = contextual_synthesis.transfer_inventory(state)
        if transfer_proposal is not None:
            # Validate the complete same synthesis shape before the transfer gate.
            # No CORE state, native commands or writes are performed here.
            if not isinstance(transfer_proposal, dict) or "evidence_transfers" not in transfer_proposal:
                raise ValueError("transfer proposal requires evidence_transfers")
            payload = {k: v for k,v in transfer_proposal.items() if k != "evidence_transfers"}
            contextual_synthesis.validate(payload, state["candidates"])
            result["contextual_transfer_review"] = contextual_synthesis.validate_contextual_transfers(
                state, payload["pattern_decisions"], transfer_proposal["evidence_transfers"])
            result["contextual_transfer_runtime_limit"] = (
                "Read-only decision-shape and transfer checks; technical commitments, CORE authorization, "
                "implementation, browser behavior and aesthetic quality are not verified.")
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("sector", "page-type", "intent"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--section", action="append", required=True, choices=SECTIONS)
    parser.add_argument("--analogy", action="append", nargs=3, default=[], metavar=("SECTOR", "PAGE_TYPE", "INTENT"))
    parser.add_argument("--topic", action="append", default=[], choices=TOPICS)
    parser.add_argument("--category", action="append", default=[], choices=CATEGORIES)
    parser.add_argument("--query", default="", help="Optional bilingual design-mechanism search")
    parser.add_argument("--ledger", type=Path)
    parser.add_argument("--project-key")
    parser.add_argument("--contextual-transfers", action="store_true", help="Expose the exact F2 transfer contract without writing state")
    parser.add_argument("--transfer-proposal", type=Path, help="Explicit local synthesis JSON file, read-only; requires --contextual-transfers")
    args = parser.parse_args()
    try:
        if args.transfer_proposal and not args.contextual_transfers:
            raise ValueError("transfer proposal requires --contextual-transfers")
        proposal = json.loads(args.transfer_proposal.read_text(encoding="utf-8")) if args.transfer_proposal else None
        if args.transfer_proposal and proposal is None:
            raise ValueError("transfer proposal must be a JSON object")
        result = bundle(ROOT, args.sector, args.page_type, args.intent, args.section,
                        args.analogy, args.ledger, args.project_key, args.topic, args.query, args.category, args.contextual_transfers, proposal)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
