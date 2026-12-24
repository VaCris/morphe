"""Matched F4.12 controls, counterexamples and deterministic F4.13 delivery."""
from pathlib import Path
import json, sys, unittest, zipfile, posixpath, re
from test_f411_component import case, DATA, REFS, PAT, REGIONS
from task_research import task_plan, rank_sources
from audience_research import audience_plan, LEADS, compare_paths, review_batch
from build_f3 import SKILL
import build_f412, build_f413 as build

PARTS=[("choose-mineral","mineral-selector","scratch-test"),
       ("adjust-gauge","gauge-selector","perforation-count"),
       ("choose-show","show-selector","show-duration"),
       ("select-time","time-picker","session-duration"),
       ("select-service","service-list","service-scope")]


def inputs(i=2,j=0,device="narrow"):
    sector,page,intent,audience,part=LEADS[i][:5]
    role,state,ctrl,_=REGIONS[j]
    pick,selector,details=PARTS[i]
    task=(intent,pick,"show-details")[j]
    ctx,inv=case((sector,page,intent),(role,state,ctrl,(part,selector,details)[j]),device)
    ctx.update(public_audience=audience,approved_audience=audience)
    inv[-1].update(public_visual_task=task,approved_discovery_facets=[role,task,state,device])
    return ctx,inv


def run(ctx,inv,reviews=()):
    new=audience_plan(DATA,REFS,PAT,ctx,inv,reviews=reviews)
    added=new.pop("audience_research")["regions"][-1]
    assert new==task_plan(DATA,REFS,PAT,ctx,inv)
    assert "PRIVATE" not in json.dumps(added)
    return new["component_discovery"]["regions"][-1],added


def matrix():
    rows=[]
    for i,lead in enumerate(LEADS):
        for j in range(3):
            for device in ("narrow","wide"):
                prior,r=run(*inputs(i,j,device))
                assert len(r["queries"])==2 and r["visual_gap"] and not r["ranked"]
                assert len(r["leads"])==int(j==0)
                for q in r["queries"]:
                    assert all(x.replace("-"," ") in q for x in (lead[0],lead[1],lead[3]))
                assert prior["key"][4].replace("-"," ") in r["queries"][1]
                rows.append(dict(key=prior["key"],audience=lead[3],**r))
    return rows


class AudienceTests(unittest.TestCase):
    def test_matrix(self):
        self.assertEqual(len(matrix()),30)

    def test_unknown_sector(self):
        ctx,inv=case(("sailing","club-calendar","pick-race"))
        ctx.update(public_audience="sailors",approved_audience="sailors")
        _,r=run(ctx,inv)
        self.assertTrue(r["queries"] and not r["leads"] and r["visual_gap"])

    def test_withheld(self):
        for changes in [dict(approved_audience=None),dict(public_audience="other"),
                        dict(public_context_confirmed=False),dict(public_audience="person@example.org",
                        approved_audience="person@example.org")]:
            ctx,inv=inputs()
            ctx.update(changes)
            _,r=run(ctx,inv)
            self.assertFalse(r["queries"] or r["leads"] or r["ranked"])
        ctx,inv=inputs()
        inv[-1]["approved_component"]="other"
        self.assertEqual(run(ctx,inv)[1]["status"],"withheld")

    def test_reader_conflict(self):
        ctx,inv=inputs()
        prior,_=run(ctx,inv)
        k=prior["key"]
        good=dict(key=k,source_type="operator",first_party=True,reviewed=True,outcome=k[2],
                  action=k[4],result="Evening programme",limit="text only",date="2026-12-24",
                  url="https://example.org/shows",audience="festival-audience",
                  audience_evidence="Guest entry times")
        wrong=dict(good,audience="dance-students",audience_evidence="Student classes",
                   url="https://example.org/training")
        self.assertTrue(rank_sources(k,[wrong]))
        bad=[wrong,dict(good,audience_evidence=" "),dict(good,reviewed=False),
             dict(good,outcome="teach-class"),dict(good,url="file:///secret"),dict(good,audience=None)]
        self.assertFalse(run(ctx,inv,bad)[1]["ranked"])
        editorial=dict(good,source_type="editorial",url="https://example.org/article")
        _,r=run(ctx,inv,[editorial,wrong,good,good])
        self.assertEqual([x["url"] for x in r["ranked"]],[good["url"],editorial["url"]])
        ctx.update(public_audience="dance-students",approved_audience="dance-students")
        _,r=run(ctx,inv,[good,wrong])
        self.assertEqual([x["url"] for x in r["ranked"]],[wrong["url"]])
        self.assertFalse(r["leads"])

    def test_action_regression(self):
        old={"tap-10-12":1,"return":1,"key":3}
        self.assertEqual(compare_paths(old,dict(old,**{"tap-10-12":2})),[("tap-10-12",1)])
        self.assertFalse(compare_paths(old,old))
        for bad in [{},dict(old,key=True),dict(old,key=-1),dict(old,key=None)]:
            with self.assertRaises(ValueError):
                compare_paths(old,bad)

    def test_repeated_order_without_same_control(self):
        a=dict(sector="a",viewport=[320,568],order=["title","value","result"],control="direct",detail="inline")
        b=dict(a,sector="b",control="stepper")
        r=review_batch([a,b])
        self.assertEqual((r["order_alerts"],r["control_alerts"],r["review"]),(1,0,1))


def check(base,out):
    a,b=out/"f413.zip",out/"f413-repeat.zip"
    digest=build.build(base,a)
    assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    old=build_f412.candidate_files(base.read_bytes())
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==36
        assert set(z.namelist())==set(old)|{build.GUIDE}
        assert {k for k in old if z.read(k)!=old[k]}=={"README.md","SOURCE-MAP.md",SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old[k])
            m["version"]="0.1.0-beta.3.13"
            assert m==json.loads(z.read(k))
        assert b"AUDIENCE-RESEARCH.md" in z.read(SKILL) and build.VERSION.encode() in z.read(SKILL)
        assert all(x[5].encode() in z.read(build.GUIDE) for x in LEADS)
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    (out/"f413-discovery.json").write_text(json.dumps(matrix(),indent=2)+"\n")
    print("PASS F4.13",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
