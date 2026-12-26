"""Synthetic matched state/media trials; no external assets or source claims."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SECTORS={
 "theatre":("Hilo","Ensayo de postura",["Reposo","Saludo","Reverencia"],"#25201f","#f2e3d0","Georgia,serif"),
 "ceramics":("Estrato","Identificar fragmento",["Borde","Cuerpo","Base"],"#e7efed","#17343a","Arial,sans-serif"),
 "sundial":("Meridiano","Comparar sombra",["09:00","12:00","15:00"],"#f2e9d6","#40311c","Georgia,serif")}
VIEWS=[(320,700),(390,844),(600,960),(768,1024),(960,600),(1023,768),(1440,900)]

def page_html(sector,variant):
    brand,title,labels,bg,fg,font=SECTORS[sector]
    options="".join(f'<label><input type="radio" name="choice" value="{i}" {"checked" if i==0 else ""}>{s}</label>' for i,s in enumerate(labels))
    # Local didactic CSS diagrams, not photographs or measurement.
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{brand}</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:{bg};color:{fg};font:16px Arial,sans-serif}}
    header,main{{max-width:1120px;margin:auto;padding:24px 20px}}header{{border-bottom:1px solid currentColor}}
    h1{{font:clamp(32px,5vw,66px)/1.05 {font};margin:0 0 18px}}main{{display:grid;gap:24px;grid-template-columns:1fr 1fr;align-items:start}}
    .media{{min-height:280px;display:grid;place-content:center;gap:16px;text-align:center;border-radius:22px;border:1px solid currentColor;padding:20px}}
    .shape{{width:100px;height:100px;margin:auto;position:relative;border:2px solid currentColor;border-radius:50%}}
    .shape:after{{content:'';position:absolute;left:50%;top:50%;width:45%;height:4px;background:currentColor;transform-origin:left;transform:rotate(var(--angle,45deg))}}
    .theatre .shape{{border-radius:45px 45px 15px 15px;width:80px;height:130px}}.ceramics .shape{{border-radius:12px 12px 60px 60px;width:140px;height:80px}}
    .ceramics .shape:after{{left:12%;width:76%;top:var(--line,20%);transform:none}}
    fieldset{{border:0;padding:0;margin:0 0 20px;display:flex;flex-wrap:wrap;gap:10px}}legend{{margin-bottom:12px}}
    label,button{{min-height:44px;display:inline-flex;align-items:center;gap:8px;padding:8px 12px;border:1px solid currentColor;border-radius:8px;background:transparent;color:inherit;font:inherit;cursor:pointer}}
    label:has(:checked){{outline:2px solid currentColor;outline-offset:2px}}button:focus-visible,input:focus-visible{{outline:3px solid currentColor;outline-offset:3px}}
    .treatment.sundial .media{{border-radius:50% 50% 16px 16px}}.treatment.ceramics .media{{border:0;border-radius:0}}
    .treatment.theatre .media{{border:0;min-height:280px}}
    @media(min-width:701px){{.treatment.theatre main{{grid-template-columns:2fr 3fr}}.treatment.ceramics main{{grid-template-columns:3fr 2fr}}.treatment.ceramics .task{{grid-column:1;grid-row:1}}.treatment.ceramics .media{{grid-column:2;grid-row:1}}.treatment.sundial main{{grid-template-columns:minmax(0,420px);justify-content:center}}}}
    output{{display:block;margin-bottom:18px}}
    @media(max-width:700px){{main{{display:flex;flex-direction:column;align-items:stretch}}.treatment .task{{order:-1}}.control .media{{min-height:380px}}}}
    </style><body class="{variant} {sector}"><header>{brand}</header><main>
    <section class="media" aria-label="Esquema ilustrativo"><div class="shape" aria-hidden="true"></div><span id="visual">{labels[0] if variant=="treatment" else "Referencia estática"}</span></section>
    <section class="task"><h1>{title}</h1><fieldset><legend>Seleccionar</legend>{options}</fieldset>
    <output id="detail" aria-live="polite">{labels[0]}</output><button id="save">Guardar</button> <button id="reset">Restablecer</button>
    <p id="status" role="status"></p></section></main><script>
    const labels={json.dumps(labels,ensure_ascii=False)}, linked={str(variant=="treatment").lower()};
    const choices=[...document.querySelectorAll('input')], detail=document.querySelector('#detail'), visual=document.querySelector('#visual'), shape=document.querySelector('.shape'), status=document.querySelector('#status');
    function update(){{const i=Number(choices.find(x=>x.checked).value);detail.textContent=labels[i];status.textContent='';if(linked){{visual.textContent=labels[i];shape.style.setProperty('--angle',[45,-90,155][i]+'deg');shape.style.setProperty('--line',[20,50,80][i]+'%')}}}}
    choices.forEach(x=>x.addEventListener('change',update));document.querySelector('#reset').onclick=()=>{{choices[0].checked=true;update()}};document.querySelector('#save').onclick=()=>status.textContent='Guardado: '+detail.textContent;update();
    </script></body></html>"""

def run(out):
    out.mkdir(parents=True,exist_ok=False);rows=[]
    with sync_playwright() as p:
        b=p.chromium.launch()
        for sector,(_,_,labels,*_) in SECTORS.items():
            for width,height in VIEWS:
                for variant in ("control","treatment"):
                    for mode in ("pointer","keyboard","touch"):
                        c=b.new_context(viewport={"width":width,"height":height},has_touch=mode=="touch")
                        page=c.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                        page.set_content(page_html(sector,variant))
                        task=page.locator("fieldset");box=task.bounding_box()
                        assert box and page.locator("h1").is_visible()
                        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                        initial_geometry=page.locator(".shape").evaluate("(el)=>getComputedStyle(el, '::after')."+("top" if sector=="ceramics" else "transform"))
                        radio=page.get_by_role("radio",name=labels[1])
                        if mode=="keyboard":radio.focus();page.keyboard.press("Space")
                        elif mode=="touch":radio.tap()
                        else:radio.click()
                        assert radio.is_checked() and page.locator("#detail").inner_text()==labels[1]
                        expected=labels[1] if variant=="treatment" else "Referencia estática"
                        assert page.locator("#visual").inner_text()==expected
                        selected_geometry=page.locator(".shape").evaluate("(el)=>getComputedStyle(el, '::after')."+("top" if sector=="ceramics" else "transform"))
                        assert (selected_geometry!=initial_geometry)==(variant=="treatment")
                        def act(name):
                            button=page.get_by_role("button",name=name)
                            if mode=="keyboard":button.focus();page.keyboard.press("Enter")
                            elif mode=="touch":button.tap()
                            else:button.click()
                        act("Guardar");assert page.locator("#status").inner_text()=="Guardado: "+labels[1]
                        if mode=="pointer":page.screenshot(path=str(out/f"{sector}-{variant}-{width}x{height}.png"),full_page=True)
                        act("Restablecer")
                        assert page.get_by_role("radio",name=labels[0]).is_checked()
                        assert page.locator("#detail").inner_text()==labels[0]
                        assert page.locator("#visual").inner_text()==(labels[0] if variant=="treatment" else expected)
                        assert page.locator("#status").inner_text()=="" and not errors
                        assert page.locator(".shape").evaluate("(el)=>getComputedStyle(el, '::after')."+("top" if sector=="ceramics" else "transform"))==initial_geometry
                        rows.append(dict(sector=sector,variant=variant,viewport=[width,height],mode=mode,
                            task_y=box["y"],linked=variant=="treatment",endpoints=3))
                        c.close()
        b.close()
    for row in rows:
        if row["variant"]=="treatment" and row["viewport"][0]<=700:
            old=next(r for r in rows if r["sector"]==row["sector"] and r["viewport"]==row["viewport"] and r["mode"]==row["mode"] and r["variant"]=="control")
            assert row["task_y"]<old["task_y"]
    assert len(rows)==126
    (out/"results.json").write_text(json.dumps(rows,indent=2)+"\n")
    print("PASS F4.22 browser",len(rows),"journeys",sum(r["endpoints"] for r in rows),"endpoints")

if __name__=="__main__":run(Path(sys.argv[1]))
