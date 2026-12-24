"""F4.14 offline matched comparisons, scope boundaries and repeatable delivery."""
from pathlib import Path
from copy import deepcopy
import json, sys, unittest, zipfile, posixpath, re
from test_f411_component import case, DATA, REFS, PAT
from semantic_research import semantic_plan, NOTES, check_journeys
from audience_research import audience_plan
from build_f3 import SKILL
import build_f413, build_f414 as build

CASES = [n[:8] for n in NOTES] + [
    ("japanese-tea","sencha-brewing","time-infusion","home-brewers","start-timer","tea-timer","infusion","seconds"),
    ("bouldering","climbing-logbook","log-ascent","indoor-climbers","record-climb","ascent-button","attempt","count"),
    ("pottery","clay-log","weigh-clay","potters","adjust-mass","mass-field","wet-clay","grams")]


def inputs(i=0,device="narrow",summary=False):
    s,p,intent,a,task,component,obj,unit=CASES[i]
    role,state=("hero","default") if summary else ("detail","active")
    if summary:
        task,component=intent,"overview"
    c,inv=case((s,p,intent),(role,state,None,component),device)
    c.update(public_audience=a,approved_audience=a)
    inv[-1].update(public_visual_task=task,approved_discovery_facets=[role,task,state,device],
                   public_measure=[obj,unit],approved_measure=[obj,unit])
    return c,inv


def run(c,inv,reviews=()):
    result=semantic_plan(DATA,REFS,PAT,c,inv,reviews=reviews)
    row=result.pop("semantic_research")["regions"][-1]
    assert result==audience_plan(DATA,REFS,PAT,c,inv,reviews=reviews)
    assert "PRIVATE" not in json.dumps(row)
    return result["component_discovery"]["regions"][-1].get("key"),row


def matrix():
    rows=[]
    for i in range(len(CASES)):
        for device in ("narrow","wide"):
            for summary in (True,False):
                k,r=run(*inputs(i,device,summary))
                assert len(r["queries"])==2 and not r["ranked"]
                assert all(CASES[i][-1].replace("-"," ") in q for q in r["queries"])
                assert bool(r["analogies"])==(i<2 and not summary)
                assert r["visual_gap"] and not r["interaction_verified"]
                rows.append(dict(key=k,**r))
    return rows


class SemanticTests(unittest.TestCase):
    def setUp(self):
        self.c,self.inv=inputs()
        k,_=run(self.c,self.inv)
        self.good=dict(key=k,audience=self.c["public_audience"],object="film-roll",unit="frames",
            outcome=k[2],action=k[4],reviewed=True,first_party=True,source_type="operator",
            audience_evidence="Photographer loading a roll",unit_evidence="remaining shots",
            action_evidence="reads remaining count",result="counter",limit="fixture",
            url="https://example.org/camera",locator="counter",medium="text",date="2026-12-24")

    def test_control(self):
        self.assertEqual(len(matrix()),20)

    def test_recovery_only_when_needed(self):
        _,r=run(self.c,self.inv,[dict(self.good,unit="f-stops")])
        self.assertEqual(r["recovery_query"],'film roll "remaining frames" "frames" count frames')
        self.assertIsNone(run(self.c,self.inv,[self.good])[1]["recovery_query"])
        self.inv[-1].pop("approved_measure")
        self.assertIsNone(run(self.c,self.inv)[1]["recovery_query"])
        c,inv=inputs(1)
        _,r=run(c,inv,[dict(self.good,unit="millimetres",object="stitch-length")])
        self.assertFalse(r["ranked"])
        self.assertIn('"relative level"',r["recovery_query"])

    def test_noise(self):
        for change in [dict(unit="f-stops"),dict(object="aperture"),dict(action="set-aperture"),
                       dict(audience="dealers"),dict(action_evidence=" "),dict(unit_evidence=None),
                       dict(medium="snippet"),dict(locator=""),dict(url="file:///bad"),
                       dict(first_party=False),dict(reviewed=False),dict(date="unknown")]:
            _,r=run(self.c,self.inv,[dict(self.good,**change)])
            self.assertEqual(r["status"],"keep-control")
            self.assertFalse(r["ranked"])

    def test_permission(self):
        for patch in [dict(approved_measure=None),dict(public_measure=["tea","minutes"]),
                      dict(public_measure=["a@b","x"],approved_measure=["a@b","x"])]:
            c,inv=inputs()
            inv[-1].update(patch)
            _,r=run(c,inv,[self.good])
            self.assertFalse(r["queries"] or r["ranked"] or r["analogies"])
        self.c["public_context_confirmed"]=False
        self.assertEqual(run(self.c,self.inv)[1]["status"],"withheld")

    def test_rank_and_scope(self):
        still=dict(self.good,medium="screen",visual_observation="count beside film",
                   observed_state="active",observed_device="narrow",viewport=[390,800],viewport_reviewed=True)
        for patch in [dict(observed_state="open"),dict(observed_device="wide"),dict(viewport=[]),
                      dict(viewport_reviewed=False),dict(visual_observation=""),dict(medium="diagram")]:
            self.assertTrue(run(self.c,self.inv,[dict(still,**patch)])[1]["visual_gap"])
        editorial=dict(self.good,source_type="editorial",url="https://example.org/news")
        _,r=run(self.c,self.inv,[editorial,self.good,still,still])
        self.assertEqual([x["use"] for x in r["ranked"]],["screen","content"])
        self.assertFalse(r["visual_gap"] or r["interaction_verified"])
        action=dict(still,medium="interaction",before="24",trigger="use one",after="23",restored="24")
        self.assertTrue(run(self.c,self.inv,[action])[1]["interaction_verified"])
        self.assertFalse(run(self.c,self.inv,[dict(action,restored="23")])[1]["interaction_verified"])
        self.assertFalse(run(*inputs(device="wide"),[action])[1]["ranked"])

    def test_independent_return(self):
        old={m+"/"+p:dict(result="ok",focus="add",cost=dict(activations=1,travel=2,disclosures=0))
             for m in ("keyboard","pointer") for p in ("choose","correct","return")}
        new=deepcopy(old)
        new["keyboard/return"]["cost"]["travel"]+=1
        new["keyboard/choose"]["cost"]["travel"]-=1
        new["pointer/correct"]["focus"]="wrong"
        self.assertEqual(len(check_journeys(old,new)),2)
        new["pointer/choose"]["cost"]["travel"]=True
        with self.assertRaises(ValueError):
            check_journeys(old,new)

def check(base,out):
    a,b=out/"f414.zip",out/"f414-repeat.zip"
    digest=build.build(base,a)
    assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    old=build_f413.candidate_files(base.read_bytes())
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==37
        assert set(z.namelist())==set(old)|{build.GUIDE}
        assert {k for k in old if z.read(k)!=old[k]}=={"README.md","SOURCE-MAP.md",SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old[k])
            m["version"]="0.1.0-beta.3.14"
            assert m==json.loads(z.read(k))
        assert b"SEMANTIC-RESEARCH.md" in z.read(SKILL) and build.VERSION.encode() in z.read(SKILL)
        assert all(x[8].encode() in z.read(build.GUIDE) for x in NOTES)
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    (out/"f414-discovery.json").write_text(json.dumps(matrix(),indent=2)+"\n")
    print("PASS F4.14",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
