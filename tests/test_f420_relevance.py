"""F4.20: matched qualification, false access and alternate-host controls."""
import json,unittest,sys,zipfile
from pathlib import Path
from test_f419_staged import fixtures,DATA,REFS,PAT
from adaptive_precision import staged_plan
from relevance_research import relevance_plan
import build_f420 as build,build_f419
from build_f3 import SKILL

def matrix():
    rows=[]
    for ctx,inv,key,view,fact,live in fixtures():
        i=len(inv)-1; part=inv[-1]
        def go(b=None,reviews=()):
            prior=staged_plan(DATA,REFS,PAT,ctx,inv,reviews=reviews)
            r=relevance_plan(DATA,REFS,PAT,ctx,inv,reviews=reviews,rounds={i:b} if b is not None else None)
            result=r.pop("relevance_research")["regions"][-1]
            assert r==prior
            return result
        def access(r):return dict(r,access_status="inspected",access_reviewed=True,access_locator=r["locator"])
        def batch(r,hits):return dict(r["pending"],reviews=hits)
        a=go();f=batch(a,[dict(access(fact),access_status="blocked"),access(fact),access(fact)])
        b=go([f]);assert b["best"]["use"]=="content" and b["completed"][0]["relevant_at_3"]==1
        assert b["completed"][0]["first_relevant"]==2 and b["completed"][0]["denominator"]==3
        assert b["pending"]["lane"]=="interaction"
        bad=[dict(access(live),access_status="blocked"),dict(access(live),access_reviewed=False),
             dict(access(live),access_locator="wrong"),dict(access(live),observed_action="wrong"),
             dict(access(live),source_kind="listing"),dict(access(live),reviewed=False),live]
        if key[6]=="tablet":
            bad.append(dict(access(live),viewport=[960,600] if view[1]>=view[0] else [600,960]))
        # Every wrong observation alone must be rejected for interaction.
        for hit in bad:
            r=go([f,batch(b,[hit])]);assert not r["interaction"] and r["best"]["url"]==fact["url"]
            assert r["completed"][1]["relevant_at_3"]==0
        c=go([f,batch(b,bad)])
        assert c["pending"]["lane"]=="interaction-retry" and "site:" not in c["pending"]["query"]
        d=go([f,batch(b,bad),batch(c,[access(live)])]);assert d["interaction"] and d["pending"] is None
        empty=go([f,batch(b,[]),batch(c,[])]);assert empty["best"]["url"]==fact["url"]
        assert go([f,batch(b,bad),dict(batch(c,[access(live)]),query="unapproved")])["best"] is None
        part.update(public_alternate_host="example.net",approved_alternate_host="example.net",approved_alternate_key=key)
        alt=go([f,batch(b,[])])
        assert alt["pending"]["query"].endswith("site:example.net")
        for badhost in ("example.org site:evil.org","https://example.net","example.local"):
            part.update(public_alternate_host=badhost,approved_alternate_host=badhost)
            assert "site:" not in go([f,batch(b,[])])["pending"]["query"]
        part.update(public_alternate_host="example.net",approved_alternate_host="example.net",approved_alternate_key=[])
        assert "site:" not in go([f,batch(b,[])])["pending"]["query"]
        # Even if a fact is advertised as interactive, only content is retained.
        assert go([batch(a,[access(live)])])["best"]["use"]=="content"
        for field in ("approved_state_key","approved_state_phrase","approved_search_term","approved_measure","approved_component"):
            val=part.pop(field);assert go()["pending"] is None;part[field]=val
        rows.append(dict(key=key,viewport=view,rejected=len(bad),valid=True,retained=True,alternate=True,
                         relevance=b["completed"][0],retry=c["pending"]["query"]))
    return rows

class Relevance(unittest.TestCase):
    def test_matrix(self):
        self.assertEqual(len(matrix()),63)

def check(base,out):
    a,b=out/"f420.zip",out/"f420-repeat.zip"
    digest=build.build(base,a);assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    old=build_f419.candidate_files(base.read_bytes())
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==43
        assert set(z.namelist())==set(old)|{build.GUIDE}
        assert {k for k in old if z.read(k)!=old[k]}=={"README.md","SOURCE-MAP.md",SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old[k]);m["version"]=build.VERSION;assert m==json.loads(z.read(k))
        assert build.VERSION.encode() in z.read(SKILL) and b"RELEVANCE-RESEARCH.md" in z.read(SKILL)
        assert z.read("LICENSE")==old["LICENSE"] and z.read("NOTICE")==old["NOTICE"]
    results=matrix()
    (out/"f420-relevance.json").write_text(json.dumps(results,indent=2)+"\n")
    print("PASS F4.20",len(results),"contexts",sum(r["rejected"] for r in results),"negative observations",digest)
if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
