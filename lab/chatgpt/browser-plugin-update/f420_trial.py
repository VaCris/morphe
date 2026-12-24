"""Synthetic journey parity in three new sectors; not an aesthetic approval."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
import f419_trial as base
b=base.base
b.CASES=[
 ("record","Hive observations",["Activity","Frames","Stores"],["0 / 3","1 / 3","2 / 3"],"multiple-choice"),
 ("inspect","Stamp detail",[],["100%","125%","150%"],"range"),
 ("watch","Glaze finish",["Sage","Amber","Ivory"],["Sage","Amber","Ivory"],"single-choice")]
def main(out):
    out.mkdir(parents=True,exist_ok=True);rows=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for w,h in [(390,844),(600,960),(768,1024),(960,600),(1023,768),(768,768),(1440,900)]:
            for i in range(3):
                paired=[]
                for v in (18,19):
                    record=b.task(browser,w,h,i,v,out)
                    page=browser.new_page(viewport=dict(width=w,height=h),offline=True)
                    page.set_content(b.render(i,v));vals=[]
                    for phase,n in [("choose",1),("correct",2),("return",0)]:
                        target="reset" if not n else "zoom" if i==1 else f"b{n-1 if i==0 else n}"
                        el=page.locator("#"+target)
                        if i==1 and n:
                            r=el.bounding_box();el.click(position=dict(x=r["width"]/2 if n==1 else r["width"]-3,y=r["height"]/2))
                        else:el.click()
                        value=page.locator("output").inner_text()
                        assert value==b.CASES[i][3][n]
                        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                        if not n:assert page.evaluate("document.activeElement.id")==("zoom" if i==1 else "b0")
                        vals.append(value)
                    page.close();record["pointer"]=vals
                    for k in ("edges","masked"):record.pop(k)
                    paired.append(record)
                b.compare_paths(paired[0]["paths"],paired[1]["paths"])
                assert paired[0]["pointer"]==paired[1]["pointer"]
                rows.append(dict(view=[w,h],sector=b.CASES[i][0],control=paired[0],treatment=paired[1]))
        browser.close()
    (out/"results.json").write_text(json.dumps(rows,indent=2))
    print("PASS F4.20: 42 views; 378 keyboard/touch/pointer endpoints")
if __name__=="__main__":main(Path(sys.argv[1]))
