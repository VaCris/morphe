"""Matched prior/treatment evidence qualification on synthetic fixtures."""
import copy,json,posixpath,re,sys,unittest,zipfile
from itertools import chain
from pathlib import Path
from test_f421_drift import fixtures,holdouts,reviewed
from context_drift import audit
from state_coherence import coherence_audit
import build_f422 as build

def matrix():
    rows=[]
    for ctx,inv,key,view,fact,live in chain(fixtures(),holdouts()):
        args=(key,ctx["public_audience"],*inv[-1]["public_measure"])
        fact,live=reviewed(fact,key),reviewed(live,key)
        for role in ("linked","context","none"):
            review=dict(reviewed=True,key=key,observation_id=live["observation_id"],
                locator="synthetic transition",initial="a",selected="b",restored="a",
                consequence="synthetic consequence",content_value="b",restored_content_value="a",
                media_role=role,media_locator="synthetic visual state",media_value="b",restored_media_value="a")
            valid=dict(live,consequence_review=review)
            def verify(records,lane="interaction"):
                old,metrics=audit(args,view,lane,records)
                r=coherence_audit(args,view,lane,records,role)
                assert r["prior"]==old and r["prior_metrics"]==metrics
                return r["coherence"]
            assert verify([valid])["coherent_at_3"]==1
            assert verify([live])["coherent_at_3"]==0
            patches=[dict(reviewed=False),dict(key=["wrong"]),dict(observation_id="other"),dict(locator=" "),
                dict(consequence=""),dict(selected="a"),dict(restored="b"),dict(initial="c"),
                dict(content_value="a"),dict(restored_content_value="b"),dict(media_role="other")]
            if role=="linked":patches += [dict(media_locator=""),dict(media_value="a"),dict(restored_media_value="b")]
            for patch in patches:
                bad=dict(valid,consequence_review=dict(review,**patch))
                assert verify([bad])["coherent_at_3"]==0,patch
            assert verify([dict(valid,access_status="blocked")])["coherent_at_3"]==0
            assert verify([dict(valid,observed_action="wrong")])["coherent_at_3"]==0
            assert verify([fact],"fact")["coherent_at_3"]==0
            assert verify([valid,valid])["coherent_at_3"]==1
            rows.append(dict(key=key,viewport=view,role=role,prior_preserved=True,
                coherent=True,legacy_gap=True,rejected=len(patches)+5))
    return rows

class Coherence(unittest.TestCase):
    def test_matrix(self):
        self.assertEqual(len(matrix()),378)

def check(base,out):
    a,b=out/"f422.zip",out/"f422-repeat.zip"
    digest=build.build(base,a);assert build.build(base,b)==digest and a.read_bytes()==b.read_bytes()
    with zipfile.ZipFile(base) as old,zipfile.ZipFile(a) as z:
        assert z.testzip() is None and len(z.namelist())==45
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
    rows=matrix()
    (out/"f422-coherence.json").write_text(json.dumps(rows,indent=2)+"\n")
    print("PASS F4.22",len(rows),"context/media combinations",sum(r["rejected"] for r in rows),"negative checks",digest)

if __name__=="__main__":
    if len(sys.argv)==3:check(Path(sys.argv[1]),Path(sys.argv[2]))
    else:unittest.main()
