"""F4.11 lab mirror. Offline, additive, no fetching or promotion."""
from adaptive_discovery import adaptive_plan, code, reviewed, research_queries, FIELDS
from contextual_geometry import alias
from itertools import combinations


def terms(*parts):
    return " ".join(dict.fromkeys(" ".join(parts).replace("-", " ").split()))


def searches(key):
    sector, page, intent, role, task, state, device, component = key
    # F4.10 omitted the sector from the second query. The first stays domain-wide.
    guide, constraint = research_queries(key[:7])
    return [guide, terms(sector, component, constraint)]


def valid_view(view, device):
    return (isinstance(view, list) and len(view) == 2
            and all(type(x) is int and x > 0 for x in view)
            and ((device == "narrow" and view[0] <= 480)
                 or (device == "tablet" and 481 <= view[0] <= 1023)
                 or (device == "wide" and view[0] >= 1024)))


def evidence(key, candidates, view):
    """Text can constrain content. Geometry needs a separately reviewed observation."""
    text, visual = {}, {}
    for record in candidates:
        if not isinstance(record, dict):
            continue
        match = reviewed([record], key)
        if not match:
            continue
        item = match[0]
        url = item["url"].rstrip("/")
        if record.get("method") == "text":
            text.setdefault(url, item)
        elif (record.get("method") == "viewport-inspection"
              and valid_view(view, key[6]) and record.get("viewport") == view
              and valid_view(record.get("viewport"), key[6])
              and record.get("observed_state") == key[5]
              and record.get("observed_component") == key[7]
              and all(isinstance(record.get(k), str) and record[k].strip()
                      for k in ("observation", "limitation", "evidence_id"))):
            visual.setdefault(url, dict(url=item["url"], date=item["reviewed_on"],
                viewport=view, observation=record["observation"], limitation=record["limitation"],
                evidence_id=record["evidence_id"], interaction_verified=False))
    return list(text.values()), list(visual.values())


def component_plan(records, references, patterns, context, inventory, *, candidates=()):
    old = adaptive_plan(records, references, patterns, context, inventory)
    scope = tuple(alias(context[k]) for k in FIELDS)
    rows = []
    for item, prior in zip(inventory, old["adaptive_discovery"]["regions"]):
        facets = tuple(item.get(k) for k in ("role", "public_visual_task", "state", "device"))
        component = item.get("public_component")
        row = dict(status="withheld", queries=[], text=[], visual=[], visual_gap=True)
        rows.append(row)
        # Prior matches remain in their own lanes. They never approve a component.
        if (prior["status"] == "withheld" or not all(code(x) for x in scope)
                or not code(component) or context.get("approved_discovery_scope") != list(scope)
                or item.get("approved_discovery_facets") != list(facets)
                or item.get("approved_component") != component):
            continue
        key = (*scope, *facets, component)
        text, visual = evidence(key, candidates, item.get("viewport"))
        queries = searches(key)
        row.update(key=list(key), status="observed" if visual else "text" if text else "uncovered",
                   queries=[] if visual and text else queries[1:] if text else queries[:1] if visual else queries,
                   text=text, visual=visual, visual_gap=not visual)
    # Correct legacy suggestions too. Retain old targets and their exact scope.
    for row in old["adaptive_discovery"]["regions"]:
        if row["queries"]:
            row["queries"][1] = terms(scope[0], row["queries"][1])
    return {**old, "component_discovery": dict(schema="morphe.atlas.component/1", regions=rows)}


DIMENSIONS = ("opening", "order", "control", "detail", "media", "type_pair")


def compare(directions):
    """Review repeated combinations across sectors, including partial template reuse."""
    def norm(x):
        return " ".join(x.casefold().split()) if isinstance(x, str) else ""
    flags = []
    for i, d in enumerate(directions):
        missing = [k for k in ("sector", *DIMENSIONS) if not norm(d.get(k))]
        if missing:
            flags.append(dict(index=i, missing=missing))
    for i, j in combinations(range(len(directions)), 2):
        a, b = directions[i], directions[j]
        if norm(a.get("sector")) == norm(b.get("sector")):
            continue
        same = [k for k in DIMENSIONS if norm(a.get(k)) and norm(a.get(k)) == norm(b.get(k))]
        if len(same) >= 3 or {"opening", "order"} <= set(same) or {"control","detail"} <= set(same):
            flags.append(dict(pair=[i,j], repeated=same, action="review, justify or vary"))
    return flags


def preservation(required, variants):
    return [sorted(set(required) - set(v)) for v in variants]
