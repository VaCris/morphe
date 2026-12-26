"""Matched F4.20/F4.21 decisions and package integrity; synthetic data."""
import copy, json, posixpath, re, sys, unittest, zipfile
from itertools import chain
from pathlib import Path
from test_f419_staged import fixtures,case,DATA,REFS,PAT
from context_drift import audit, drift_plan, FACETS
from relevance_research import relevance_plan,evaluate
import build_f421 as build

def reviewed(r,key):
    return dict(r,access_status="inspected",access_reviewed=True,access_locator=r["locator"],
        context_review=dict(reviewed=True,**{f:dict(value=v,evidence="synthetic reviewed passage")
            for f,v in zip(FACETS,(key[0],r["object"],key[2],r["audience"]))}))

HOLDOUTS=[
("bookbinding","paper-guide","identify-grain","bookbinders","paper-grain","direction","grain-check","choose-grain","binding-detail","paper-grain-direction","compare-grain"),
("herbarium","accession-review","review-accession","herbarium-curators","specimen-label","count","label-review","choose-label","specimen-detail","herbarium-label-review","inspect-label"),
("stained-glass-art","light-comparison","compare-transmission","glass-artists","glass-transmission","percent","light-selector","choose-light","light-result","stained-glass-light","change-light")]

def holdouts():
    for s,p,i,a,o,u,c,t,d,term,phrase in HOLDOUTS:
        for role,state,task,part,ph in [("hero","default",i,"overview","open-overview"),("choice","selected",t,c,phrase),("detail","active",i,d,"inspect-current-result")]:
            for device,view in [("narrow",[390,844]),("tablet",[600,960]),("tablet",[768,1024]),("tablet",[960,600]),("tablet",[1023,768]),("tablet",[768,768]),("wide",[1440,900])]:
                ctx,inv=case((s,p,i),(role,state,None,part),device)
                key=[s,p,i,role,task,state,device,part]
                ctx.update(public_audience=a,approved_audience=a)
                inv[-1].update(viewport=view,public_visual_task=task,approved_discovery_facets=[role,task,state,device],
                    public_measure=[o,u],approved_measure=[o,u],public_search_term=term,approved_search_term=term,
                    approved_search_key=key,public_state_phrase=ph,approved_state_phrase=ph,approved_state_key=key,
                    public_operator_host="example.org",approved_operator_host="example.org",approved_operator_key=key)
                fact=dict(key=key,audience=a,object=o,unit=u,action=task,outcome=i,source_type="operator",
                    first_party=True,reviewed=True,date="2026-12-24",url="https://example.org/fact",locator="fixture",
                    action_evidence="fixture",unit_evidence="fixture",audience_evidence="fixture",medium="text",result="test",limit="synthetic")
                live=dict(fact,medium="interaction",url="https://example.org/interaction",observed_device=device,
                    observed_state=state,viewport=view,viewport_reviewed=True,visual_observation="test",
                    before="a",after="b",trigger="touch",restored="a",observed_component=part,observed_action=task,
                    source_kind="interactive-tool",observation_id="fixture-1")
                yield ctx,inv,key,view,fact,live

def matrix():
    rows=[]
    for ctx,inv,key,view,fact,live in chain(fixtures(),holdouts()):
        idx=len(inv)-1; args=(key,ctx["public_audience"],*inv[-1]["public_measure"])
        fact,live=reviewed(fact,key),reviewed(live,key)
        def go(b=None,reviews=()):
            old=relevance_plan(DATA,REFS,PAT,ctx,inv,reviews=reviews)
            result=drift_plan(DATA,REFS,PAT,ctx,inv,reviews=reviews,rounds={idx:b} if b is not None else None)
            row=result.pop("context_drift")["regions"][-1]
            assert result==old
            return row
        def batch(row,hits):return dict(row["pending"],reviews=hits)
        bad=[]
        for facet in FACETS:
            r=copy.deepcopy(live);r["context_review"][facet]["value"]="wrong-context"
            bad.append(r)
            assert audit(args,view,"interaction",[r])[1]["ranks"][0]["reason"]=="drift-"+facet
        missing=copy.deepcopy(live);missing.pop("context_review");bad.append(missing)
        no_evidence=copy.deepcopy(live);no_evidence["context_review"]["sector"]["evidence"]=" "
        bad.append(no_evidence)
        for record in bad:
            assert not audit(args,view,"interaction",[record])[0]
        alias=dict(live,url="https://EXAMPLE.org/interaction/")
        mirror=dict(live,url="https://example.net/mirror",mirror_review=dict(reviewed=True,
            observed_url="https://example.net/mirror",primary_url=live["url"],evidence="synthetic verified mirror"))
        hits=[bad[0],live,alias,mirror]
        accepted,m=audit(args,view,"interaction",hits)
        _,control=evaluate(args,view,"interaction",hits)
        assert len(accepted)==1 and m["relevant_at_3"]==1 and m["first_relevant"]==2
        assert m["denominator"]==3 and m["ranks"][2]["reason"]==m["ranks"][3]["reason"]=="duplicate"
        assert control["relevant_at_3"]==2
        distinct=dict(live,url="https://example.org/Interaction")
        assert len(audit(args,view,"interaction",[live,distinct])[0])==2
        unverified=dict(mirror,mirror_review=dict(mirror["mirror_review"],reviewed=False))
        assert len(audit(args,view,"interaction",[live,unverified])[0])==2
        a=go();f=batch(a,[fact]);b=go([f]);assert b["best"]["use"]=="content"
        c=go([f,batch(b,bad)]);assert c["pending"]["lane"]=="interaction-retry"
        query=c["pending"]["query"]
        assert all(word in query for word in (key[0].split("-")[0],ctx["public_audience"].split("-")[0]))
        assert "site:" not in query
        d=go([f,batch(b,bad),batch(c,[live])]);assert d["interaction"] and not d["pending"]
        e=go([f,batch(b,bad),dict(batch(c,[live]),query="unapproved")])
        assert e["status"]=="invalid-rounds" and e["best"] is None and e["incumbent_review"]=="legacy"
        old=go(reviews=[fact]);assert old["pending"]["lane"]=="interaction"
        assert go([batch(old,bad)],reviews=[fact])["best"]["url"]==fact["url"]
        assert not audit(args,view,"interaction",[dict(live,access_status="blocked")])[0]
        assert audit(args,view,"interaction",[dict(live,observed_action="wrong")])[1]["relevant_at_3"]==0
        # Valid content remains available when an interaction query produces only facts.
        weak,metrics=audit(args,view,"interaction",[fact])
        assert weak[0]["use"]=="content" and metrics["relevant_at_3"]==0
        editorial=dict(mirror,source_type="editorial",first_party=False)
        unique,_=audit(args,view,"interaction",[editorial,live])
        assert len(unique)==1 and unique[0]["source_type"]=="operator"
        rows.append(dict(key=key,view=view,control=control,treatment=m,rejected=len(bad),retry=query))
    return rows

class Drift(unittest.TestCase):
    def test_matrix(self):
        self.assertEqual(len(matrix()),126)

def check(base,out):
    a,b=out/"f421.zip",out/"f421-repeat.zip"
    digest=build.build(base,a);assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(base) as old, zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==44
        assert set(z.namelist())==set(old.namelist())|{build.GUIDE}
        assert {k for k in old.namelist() if z.read(k)!=old.read(k)}=={"README.md","SOURCE-MAP.md",build.SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old.read(k));m["version"]=build.VERSION;assert m==json.loads(z.read(k))
        assert z.read("LICENSE")==old.read("LICENSE") and z.read("NOTICE")==old.read("NOTICE")
        assert build.VERSION.encode() in z.read(build.SKILL)
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    rows=matrix()
    (out/"f421-drift.json").write_text(json.dumps(rows,indent=2)+"\n")
    print("PASS F4.21",len(rows),"contexts",sum(r["rejected"] for r in rows),"negative facet cases",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
