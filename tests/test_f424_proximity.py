"""Matched evidence regression and deterministic beta.3.24 package."""
import copy,json,posixpath,re,sys,unittest,zipfile
from itertools import chain
from pathlib import Path
import test_f421_drift as drift
from editorial_balance import editorial_audit
from task_media_proximity import relation_audit,geometry_audit,STATES
import build_f424 as build

def holdouts():
    old=drift.HOLDOUTS
    try:
        drift.HOLDOUTS=[
          ("acoustic-treatment","material-preview","compare-material","studio-owners","absorber-material","type","material-selector","choose-material","material-result","acoustic-panel-material","compare-material"),
          ("aquarium-exhibition","visit-planner","choose-session","aquarium-visitors","exhibit-session","minutes","session-selector","choose-session","visit-detail","aquarium-session","choose-session"),
          ("municipal-collection","pickup-planner","choose-slot","city-residents","pickup-slot","day","slot-selector","choose-slot","pickup-detail","bulky-waste-collection-slot","choose-slot")]
        yield from drift.holdouts()
    finally: drift.HOLDOUTS=old

def matrix():
    rows=[]
    for ctx,inv,key,view,fact,live in chain(drift.fixtures(),drift.holdouts(),holdouts()):
        args=(key,ctx["public_audience"],*inv[-1]["public_measure"])
        live=drift.reviewed(live,key)
        for role,media in (("linked","linked"),("essential","context"),("incidental","context"),("none","none")):
            common=dict(reviewed=True,key=key,observation_id=live["observation_id"])
            e=dict(common,viewport=view,role=role,locator="synthetic",purpose="synthetic",rationale="synthetic",focal_subject="synthetic",focal_visible=True)
            c=dict(common,locator="synthetic",initial="a",selected="b",restored="a",consequence="synthetic",content_value="b",restored_content_value="a",media_role=media,media_locator="synthetic",media_value="b",restored_media_value="a")
            r=dict(common,viewport=view,role=role,control_locator="synthetic control",action=live["observed_action"],rationale="synthetic",media_locator="synthetic media",focal_subject="synthetic",focal_reviewed=True,initial="a",selected="b",restored="a")
            valid=dict(live,editorial_review=e,consequence_review=c,relation_review=r)
            def check(records,lane="interaction"):
                result=relation_audit(args,view,lane,records,media,role)
                assert result["previous"]==editorial_audit(args,view,lane,records,media,role)
                return result["relation"]["reviewed_at_3"]
            assert check([valid])==1 and check([dict(valid,relation_review=None)])==0
            patches=[{"reviewed":False},{"key":["wrong"]},{"viewport":[1,1]},{"observation_id":"wrong"},{"role":"wrong"},{"control_locator":""},{"action":"wrong"},{"rationale":""}]
            if role in ("linked","essential"): patches += [{"media_locator":""},{"focal_subject":""},{"focal_reviewed":False}]
            if role=="linked": patches += [{"initial":"x"},{"selected":"a"},{"restored":"b"}]
            for p in patches: assert check([dict(valid,relation_review=dict(r,**p))])==0,p
            assert check([dict(valid,editorial_review=None)])==0
            assert check([dict(valid,access_status="blocked")])==0
            assert check([valid],"fact")==0
            assert check([valid,valid])==1
            extra=0
            if role=="linked":
                assert check([dict(valid,consequence_review=None)])==0
                assert check([dict(valid,consequence_review=dict(c,media_value="wrong"))])==0
                extra=2
            rows.append(dict(key=key,viewport=view,role=role,prior_preserved=True,qualified=True,rejected=len(patches)+4+extra))
    return rows

class Proximity(unittest.TestCase):
    def test_matrix(self): self.assertEqual(len(matrix()),756)
    def test_geometry(self):
        view=[320,700];b=dict(control_min=1,media_min=.6,max_gap_px=100,focal_area_min=10000)
        good=dict(control=[20,420,280,50],media=[20,240,280,170],focal=[40,250,240,150],focal_reviewed=True)
        states={k:copy.deepcopy(good) for k in STATES}
        assert geometry_audit(view,states,"linked",b)["budget_met"]
        patches=[("control",[20,690,280,50],"control-visibility"),("focal",[30,260,20,20],"focal-footprint"),("focal",[30,100,150,100],"focal-outside-media"),("focal_reviewed",False,"unreviewed-focal-subject"),("focal",None,"missing-focal-geometry"),("control",[20,550,280,50],"control-focal-distance")]
        for state in STATES:
            for field,value,reason in patches:
                bad=copy.deepcopy(states);bad[state][field]=value
                result=geometry_audit(view,bad,"linked",b)
                assert not result["budget_met"] and reason in result["states"][state]["gaps"],(state,reason,result)
        assert geometry_audit(view,{k:dict(control=good["control"],media=None) for k in STATES},"none",{"control_min":1})["budget_met"]
        for invalid in (0,True,float("inf"),-1):
            with self.assertRaises(ValueError): geometry_audit(view,states,"essential",dict(b,focal_area_min=invalid))
        with self.assertRaises(ValueError): geometry_audit(view,{"initial":good},"linked",b)

def pack(base,out):
    a,b=out/"f424.zip",out/"f424-repeat.zip";digest=build.build(base,a)
    assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(base) as old,zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==47 and len(set(z.namelist()))==47
        assert set(z.namelist())==set(old.namelist())|{build.GUIDE}
        assert {k for k in old.namelist() if z.read(k)!=old.read(k)}=={"README.md","SOURCE-MAP.md",build.SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old.read(k));m["version"]=build.VERSION;assert m==json.loads(z.read(k))
        for k in z.namelist():
            assert not k.startswith("/") and ".." not in k.split("/")
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"): assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    rows=matrix();assert len(rows)==756;Proximity().test_geometry()
    (out/"f424-proximity.json").write_text(json.dumps(rows,indent=2)+"\n")
    print("PASS F4.24",len(rows),"combinations",sum(r["rejected"] for r in rows),"negative checks",digest)
if __name__=="__main__":
    if len(sys.argv)==3:pack(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
