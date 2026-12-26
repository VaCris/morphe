const params=new URLSearchParams(location.search);let key=Object.hasOwn(Morphe.cases,params.get("sector"))?params.get("sector"):"puppet";let version=params.get("version")==="20"?"20":"21";let state=Morphe.initial(key);
const product=document.querySelector("#product");
function html(){
 const d=Morphe.cases[key]; product.className=key+" v"+version;
 const photo='<figure class="visual"><div class="photo" role="img" aria-label="'+d.photo+'"></div><figcaption>'+d.note+'</figcaption></figure>';
 const dial=key==="sundial"?'<div class="dial" aria-label="Esquema de sombra solar"><div class="dial-face"><span class="mark m0">09</span><span class="mark m1">12</span><span class="mark m2">15</span><span class="shadow"></span><span class="gnomon"></span></div><p>Esquema didáctico</p></div>':"";
 const choices='<section class="work" aria-labelledby="task"><h2 id="task">'+d.label+'</h2><div class="options">'+d.options.map((o,i)=>'<button class="option" data-choice="'+i+'" aria-pressed="false"><span class="index">'+String(i+1).padStart(2,"0")+'</span><span>'+o[0]+'</span><span class="indicator" aria-hidden="true"></span></button>').join("")+'</div><div class="detail" aria-live="polite"><small>'+d.unit+'</small><h3 id="detail-title"></h3><p id="detail-text"></p></div><div class="actions"><button id="save" class="primary">'+d.save+'</button><button id="reset" class="secondary">'+d.reset+'</button></div><p class="status" role="status" id="status"></p></section>';
 const headline='<section class="opening"><p class="sub">'+d.sub+'</p><h1>'+d.title+'</h1><p class="intro">'+d.intro+'</p></section>';
 const brand='<header class="brand"><span>'+d.brand+'</span><span class="brand-sub">'+d.sub+'</span></header>';
 product.innerHTML=brand+'<div class="canvas">'+headline+photo+dial+choices+'</div>';
 product.querySelectorAll("[data-choice]").forEach(b=>b.addEventListener("click",()=>action({type:"select",index:Number(b.dataset.choice)})));
 product.querySelector("#save").addEventListener("click",()=>action({type:"save"}));product.querySelector("#reset").addEventListener("click",()=>action({type:"reset"}));
 update();
 document.querySelectorAll("[data-sector]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.sector===key)));
 document.querySelectorAll("[data-version]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.version===version)));
}
function action(a){state=Morphe.reduce(state,a);update();}
function update(){const d=Morphe.cases[key];const opt=d.options[state.choice];product.querySelectorAll("[data-choice]").forEach(b=>b.setAttribute("aria-pressed",String(Number(b.dataset.choice)===state.choice)));product.querySelector("#detail-title").textContent=opt[1];product.querySelector("#detail-text").textContent=opt[2];product.querySelector("#status").textContent=state.saved===null?"":d.saved+": "+d.options[state.saved][0]; const dial=product.querySelector(".dial");if(dial){dial.dataset.position=String(state.choice);dial.querySelector(".dial-face").style.setProperty("--angle",[-54,0,54][state.choice]+"deg");}}
document.querySelectorAll("[data-sector]").forEach(b=>b.addEventListener("click",()=>{key=b.dataset.sector;state=Morphe.initial(key);html();sync();}));
document.querySelectorAll("[data-version]").forEach(b=>b.addEventListener("click",()=>{version=b.dataset.version;html();sync();}));function sync(){history.replaceState(null,"","?sector="+key+"&version="+version);}html();
