"""F4.12 controls reproduce the three F4.11 gaps with public synthetic facets."""
import sys,unittest,re,posixpath,json,zipfile
from pathlib import Path
from test_f411_component import case, DATA, REFS, PAT, component_plan, SCOPES, REGIONS
from task_research import OBSERVATIONS,task_plan,similarities
from build_f3 import SKILL
import build_f412 as build
import build_f411

CASES=[
 (("curling","end-score","count-points"),"house-diagram","shot-selector","stone-order"),
 (("printing","paper-sizes","compare-formats"),"size-chart","format-picker","sheet-dimensions"),
 (("maritime","signal-flags","identify-letter"),"flag-alphabet","flag-picker","signal-key")]

def inputs(c=0,i=0,d="wide"):
    scope,*names=CASES[c]
    role,state,ctrl,_=REGIONS[i]
    name=names[i]
    ctx,inv=case(scope,(role,state,ctrl,name),d)
    task=[scope[2],"choose-"+name.split("-")[0],"explain-"+name][i]
    inv[-1].update(public_visual_task=task,approved_discovery_facets=[role,task,state,d])
    return ctx,inv

def lookup(ctx,inv,reviews=()):
    old=component_plan(DATA,REFS,PAT,ctx,inv)
    new=task_plan(DATA,REFS,PAT,ctx,inv,reviews=reviews)
    row=new.pop("task_research")["regions"][-1]
    assert old==new and "PRIVATE" not in json.dumps(row)
    return old["component_discovery"]["regions"][-1],row

def matrix():
    rows=[]
    for c in range(3):
        for i in range(3):
            for d in ("narrow","wide"):
                old,new=lookup(*inputs(c,i,d))
                assert new["visual_gap"] and not new["quality_verified"]
                assert len(new["leads"])==int(i==0 or (c==1 and i==1 and d=="wide"))
                assert all(q.startswith(old["key"][0]+" ") for q in new["queries"])
                assert all(old["key"][1].replace("-"," ") in q for q in new["queries"])
                assert old["key"][4].replace("-"," ") in new["queries"][1]
                rows.append(dict(key=old["key"],prior_queries=old["queries"],**new))
    return rows

class ResearchTests(unittest.TestCase):
    def test_paired(self):
        rows=matrix()
        self.assertEqual(sum(bool(r["leads"]) for r in rows),7)
        self.assertEqual(len({l["id"] for r in rows for l in r["leads"]}),4)

    def test_unseen(self):
        for scope in SCOPES:
            old,row=lookup(*case(scope))
            self.assertFalse(row["leads"])
            self.assertTrue(row["queries"] and row["visual_gap"])

    def test_withheld(self):
        ctx,inv=inputs()
        inv[-1]["approved_component"]="other"
        _,row=lookup(ctx,inv)
        self.assertFalse(row["leads"] or row["ranked"] or row["queries"])

    def test_intent(self):
        ctx,inv=inputs(1,1)
        key=lookup(ctx,inv)[0]["key"]
        a=dict(key=key,reviewed=True,first_party=True,url="https://example.org/size",date="2026-12-24",
               source_type="operator",outcome=key[2],action=key[4],result="Compared sheet sizes",limit="fixture")
        b=dict(a,url="https://example.org/chart",source_type="editorial",first_party=False)
        for edit in [dict(outcome="set-printer-defaults"),dict(action="change-printer"),
                     dict(limit=""),dict(result=None),dict(first_party=1),dict(key=key[:-1]+["other"]),
                     dict(reviewed=False),dict(date="bad"),dict(url="file:///local"),dict(url="https://x.org/?private")]:
            self.assertFalse(lookup(ctx,inv,[dict(a,**edit)])[1]["ranked"])
        _,r=lookup(ctx,inv,[b,a,a,dict(a,source_type="editorial")])
        self.assertEqual([x["source_type"] for x in r["ranked"]],["operator","editorial"])
        self.assertTrue(r["visual_gap"])

    def test_similarity(self):
        a=dict(sector="ice",viewport=[390,800],order=["title","image","action","value","help"],control="radio",detail="inline")
        b=dict(a,sector="paper",order=["Title","image","value","action","help"],control="button")
        self.assertTrue(similarities([a,b])[0]["review"])
        c=dict(b,order=["table","rows","summary"])
        self.assertFalse(similarities([a,c])[0]["review"])
        self.assertTrue(similarities([a,dict(c,control="Radio")])[0]["review"])
        self.assertFalse(similarities([a,dict(b,viewport=[320,568])]))
        with self.assertRaises(ValueError):
            similarities([a,dict(b,order=[])])

def check(base,out):
    a,b=out/"f412.zip",out/"f412-repeat.zip"
    digest=build.build(base,a)
    assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    old=build_f411.candidate_files(base.read_bytes())
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==35
        assert set(z.namelist())==set(old)|{build.GUIDE}
        assert {k for k in old if z.read(k)!=old[k]}=={"README.md","SOURCE-MAP.md",SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old[k])
            m["version"]="0.1.0-beta.3.12"
            assert m==json.loads(z.read(k))
        assert b"TASK-RESEARCH.md" in z.read(SKILL) and build.VERSION.encode() in z.read(SKILL)
        for rid,key,url,*_ in OBSERVATIONS: assert url.encode() in z.read(build.GUIDE)
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    report=dict(paired=matrix(),exact_viewport_matches=0,documents=3,desktop_transitions=1)
    (out/"f412-discovery.json").write_text(json.dumps(report,indent=2)+"\n")
    print("PASS F4.12",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
