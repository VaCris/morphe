"""Synthetic evidence qualification and deterministic installer."""
import json,sys,unittest,zipfile,re,posixpath
from pathlib import Path
from itertools import chain
from test_f421_drift import fixtures,holdouts,reviewed
from state_coherence import coherence_audit
from editorial_balance import editorial_audit,layout_audit,visible_fraction
import build_f423 as build

def matrix():
    rows=[]
    for ctx,inv,key,view,fact,live in chain(fixtures(),holdouts()):
        args=(key,ctx["public_audience"],*inv[-1]["public_measure"])
        live=reviewed(live,key)
        for role,media in (("linked","linked"),("essential","context"),("incidental","context"),("none","none")):
            rev=dict(reviewed=True,key=key,viewport=view,observation_id=live["observation_id"],role=role,
                     locator="synthetic focal observation",purpose="synthetic purpose",rationale="synthetic rationale",
                     focal_subject="synthetic subject",focal_visible=True)
            valid=dict(live,editorial_review=rev)
            def check(rs,lane="interaction"):
                result=editorial_audit(args,view,lane,rs,media,role)
                assert result["previous"]==coherence_audit(args,view,lane,rs,media)
                return result["editorial"]["reviewed_at_3"]
            assert check([valid])==1 and check([live])==0
            patches=[dict(reviewed=False),dict(key=["wrong"]),dict(viewport=[1,1]),dict(observation_id="wrong"),
                     dict(role="wrong"),dict(locator=" "),dict(purpose=""),dict(rationale="")]
            if role in {"linked","essential"}: patches += [dict(focal_subject=""),dict(focal_visible=False)]
            for patch in patches: assert check([dict(valid,editorial_review=dict(rev,**patch))])==0
            assert check([dict(valid,access_status="blocked")])==0
            assert check([dict(valid,observed_action="wrong")])==0
            assert check([valid],"fact")==0
            assert check([valid,valid])==1
            rows.append(dict(key=key,viewport=view,role=role,prior_preserved=True,reviewed=True,rejected=len(patches)+4))
    return rows

class Editorial(unittest.TestCase):
    def test_matrix(self): self.assertEqual(len(matrix()),504)
    def test_layout(self):
        view=(320,700); good=[20,500,280,44]; media=[20,320,280,160];b={"control_min":1,"media_min":.6,"max_gap_px":80}
        assert layout_audit(view,good,media,"linked",b,True)["budget_met"]
        assert layout_audit(view,good,media,"essential",b,True)["budget_met"]
        assert layout_audit(view,good,None,"none",b)["budget_met"]
        assert "control-visibility" in layout_audit(view,[20,690,280,44],media,"linked",b,True)["gaps"]
        assert "media-visibility" in layout_audit(view,good,[20,720,280,160],"essential",b,True)["gaps"]
        assert "control-media-distance" in layout_audit(view,good,[20,10,280,160],"linked",b,True)["gaps"]
        assert "unreviewed-focal-subject" in layout_audit(view,good,media,"linked",b)["gaps"]
        assert visible_fraction([0,-20,20,40],view)==.5
        for rect in ([1,1,0,1],[1,1,float("inf"),1],[1,1,True,1]):
            with self.assertRaises(ValueError):visible_fraction(rect,view)
        with self.assertRaises(ValueError):layout_audit(view,good,media,"linked",{"control_min":1,"media_min":.5})
def pack(base,out):
    a,b=out/"f423.zip",out/"f423-repeat.zip"
    digest=build.build(base,a);assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(base) as old,zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==46
        assert set(z.namelist())==set(old.namelist())|{build.GUIDE}
        assert {k for k in old.namelist() if z.read(k)!=old.read(k)}=={"README.md","SOURCE-MAP.md",build.SKILL,build.MANIFEST,"plugin.json"}
        for k in ("plugin.json",build.MANIFEST):
            m=json.loads(old.read(k));m["version"]=build.VERSION;assert m==json.loads(z.read(k))
        assert build.VERSION.encode() in z.read(build.SKILL)
        for k in z.namelist():
            if k.endswith(".md"):
                for link in re.findall(r"\]\(([^)]+\.md)\)",z.read(k).decode()):
                    if "://" not in link and not link.startswith("#"):
                        assert posixpath.normpath(posixpath.join(posixpath.dirname(k),link)) in z.namelist()
    rows=matrix();Editorial().test_layout()
    (out/"f423-editorial.json").write_text(json.dumps(rows,indent=2)+"\n")
    print("PASS F4.23",len(rows),"editorial combinations",sum(r["rejected"] for r in rows),"negative checks",digest)
if __name__=="__main__":
    if len(sys.argv)==3:pack(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
