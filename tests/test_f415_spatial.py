"""F4.15 offline matched comparisons, scope boundaries and repeatable delivery."""
from pathlib import Path
from copy import deepcopy
import json, sys, unittest, zipfile, posixpath, re
from test_f411_component import case, DATA, REFS, PAT
from semantic_research import semantic_plan
from spatial_research import spatial_plan,OBS,compare,silhouette,direction
from build_f3 import SKILL
import build_f414, build_f415 as build

scopes=[
 ('modular-origami','sonobe-planner','count-modules','paper-folders','sonobe-unit','modules','paper-size','sheets','shape-picker','choose-shape','module-count'),
 ('model-railways','scale-calculator','convert-length','railway-modellers','model-length','millimetres','track-gauge','inches','scale-selector','choose-scale','model-size'),
 ('tenpin-bowling','spare-practice','record-leave','bowlers','standing-pins','pins','game-score','points','pin-deck','select-pins','remaining-pins')]

def matrix():
 rows=[]
 for i,(s,p,intent,a,obj,u,bad,wrong,ctrl,act,det) in enumerate(scopes):
  for role,state,t,part in [('hero','default',intent,'overview'),('choice','selected',act,ctrl),('detail','active',intent,det)]:
   for device in ('narrow','wide'):
    ctx,inv=case((s,p,intent),(role,state,None,part),device)
    ctx.update(public_audience=a,approved_audience=a)
    inv[-1].update(public_visual_task=t,approved_discovery_facets=[role,t,state,device],public_measure=[obj,u],approved_measure=[obj,u])
    plan=spatial_plan(DATA,REFS,PAT,ctx,inv)
    row=plan.pop("spatial_research")["regions"][-1]
    assert plan==semantic_plan(DATA,REFS,PAT,ctx,inv)
    key=plan["component_discovery"]["regions"][-1]["key"]
    old=plan["semantic_research"]["regions"][-1]
    if row["observation"]:
        assert (s,role,device)==("model-railways","detail","wide")
        assert row["observation"]==OBS
    else:
        for q in (row["query"],row["retry"]):
            assert all(v.replace("-"," ") in q for v in (s,obj,part,u,t))
            assert "PRIVATE" not in q
        assert state in row["query"]
    for change in (dict(approved_measure=[bad,wrong]),dict(approved_discovery_facets=[]),dict(public_component="PRIVATE")):
        copy=deepcopy(inv)
        copy[-1].update(change)
        blocked=spatial_plan(DATA,REFS,PAT,ctx,copy)["spatial_research"]["regions"][-1]
        assert blocked["status"]=="withheld",change
    rows.append(dict(key=key,control=old["recovery_query"],candidate=row))
 return rows


class Spatial(unittest.TestCase):
    def test_matched(self):
        rows=matrix()
        self.assertEqual(len(rows),18)
        self.assertEqual(sum(bool(r["candidate"]["observation"]) for r in rows),1)

    def test_media(self):
        self.assertEqual(direction("recognize-material",True),"photo")
        self.assertNotEqual(direction("recognize-material","yes"),"photo")
        self.assertEqual(list(map(direction,["explain-form","locate","compare-values","?"])),
                         ["illustration","diagram","typography","review"])

    def test_geometry(self):
        a=silhouette(100,100,{"a":[[0,0,20,20]],"b":[[0,20,20,10]]})
        self.assertTrue(compare(a,a)["review"])
        b=silhouette(100,100,{"a":[[80,80,20,10]],"b":[[80,50,20,30]]})
        self.assertFalse(compare(a,b)["review"])
        self.assertFalse(compare(a,b)["same_lead"])
        with self.assertRaises(ValueError):compare(a,dict(b,view=[10,10]))
        with self.assertRaises(ValueError):silhouette(100,100,{"a":[[99,0,2,2]]})

def check(base,out):
    a,b=out/"f415.zip",out/"f415-repeat.zip"
    digest=build.build(base,a)
    assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    old=build_f414.candidate_files(base.read_bytes())
    with zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==38
        assert set(z.namelist())==set(old)|{build.GUIDE}
        assert {k for k in old if z.read(k)!=old[k]}=={"README.md","SOURCE-MAP.md",SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old[k])
            m["version"]="0.1.0-beta.3.15"
            assert m==json.loads(z.read(k))
        assert b"SPATIAL-RESEARCH.md" in z.read(SKILL) and build.VERSION.encode() in z.read(SKILL)
        assert OBS["url"].encode() in z.read(build.GUIDE)
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    (out/"f415-discovery.json").write_text(json.dumps(matrix(),indent=2)+"\n")
    print("PASS F4.15",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
