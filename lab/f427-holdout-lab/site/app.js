const q=new URLSearchParams(location.search),sector=['optic','dock','core'].includes(q.get('sector'))?q.get('sector'):'optic',version=q.get('version')==='26'?26:27;
document.body.dataset.sector=sector;document.body.dataset.version=version;
const names={optic:'PRISMA',dock:'Dársena',core:'VETA'};
const nav=(s,v)=>'?sector='+s+'&version='+v;
document.querySelector('#lab').innerHTML=Object.entries(names).map(([s,n])=>'<a '+(s===sector?'aria-current="page"':'')+' href="'+nav(s,version)+'">'+n+'</a>').join('')+'<span></span>'+[26,27].map(v=>'<a '+(v===version?'aria-current="page"':'')+' href="'+nav(sector,v)+'">3.'+v+'</a>').join('');
const data={
optic:{brand:'PRISMA',tag:'Física de la luz',title:'Gira la luz.',lede:'Cambia el ángulo entre dos polarizadores ideales y observa cuánta luz atraviesa el segundo filtro.',label:'Ángulo del segundo filtro',opts:[['0°','Paralelos'],['45°','Intermedio'],['90°','Cruzados'],['Otro','No disponible']],details:['0° · Ejes paralelos. Transmisión relativa: 100%.','45° · Ejes oblicuos. Transmisión relativa: 50%.','90° · Ejes cruzados. Transmisión relativa: 0%.'],save:'Guardar observación',reset:'Restaurar',detail:'Lectura del experimento'},
dock:{brand:'Dársena',tag:'Patrimonio marítimo',title:'La memoria del muelle.',lede:'Recorre un dique seco histórico y descubre la relación entre la piedra, la madera y el oficio naval.',label:'Elige tu recorrido',opts:[['La grada','35 min · arquitectura'],['El casco','50 min · carpintería'],['Las bombas','25 min · maquinaria'],['Visita nocturna','No disponible']],details:['35 min · Observación desde el borde superior de la grada.','50 min · Interpretación del casco y sus apoyos desde la zona de visita.','25 min · Historia de las bombas y el vaciado del dique.'],save:'Guardar itinerario',reset:'Restaurar',detail:'Tu recorrido'},
core:{brand:'VETA',tag:'Colección geológica',title:'Leer el subsuelo.',lede:'Selecciona un intervalo de la muestra y registra una observación sin alterar la descripción de origen.',label:'Intervalos de la muestra V-018',opts:[['0–30 cm','Arenisca fina'],['30–60 cm','Lutita laminada'],['60–90 cm','Limolita'],['90–120 cm','No disponible']],details:['0–30 cm · Arenisca fina, tonos ocres.','30–60 cm · Lutita gris, laminación visible.','60–90 cm · Limolita de grano fino.'],save:'Guardar observación',reset:'Restaurar',detail:'Descripción original'}
}[sector];
let choice=0;
const el=s=>document.querySelector(s);
const head='<header class="brand"><div>'+data.brand+'</div><small>'+data.tag+'</small></header>';
const intro='<section class="intro"><h1>'+data.title+'</h1><p class="lede">'+data.lede+'</p></section>';
const choices='<section class="choices" aria-label="'+data.label+'"><h2>'+data.label+'</h2><div class="options">'+data.opts.map((o,i)=>'<button class="option" data-choice="'+i+'" aria-pressed="'+(i===0)+'" '+(i===3?'disabled':'')+'><span class="choice-main">'+o[0]+'</span><span class="choice-detail">'+o[1]+'</span><i aria-hidden="true"></i></button>').join('')+'</div></section>';
const result='<section class="detail"><h2>'+data.detail+'</h2><p id="detail" aria-live="polite">'+data.details[0]+'</p>'+(sector==='core'?'<label for="note">Observación</label><textarea id="note" rows="3" placeholder="Describe color, textura o estructura"></textarea><p id="error" role="alert" hidden></p>':'')+'</section>';
const actions='<div class="actions"><button id="save">'+data.save+'</button><button id="reset">'+data.reset+'</button></div><p id="status" role="status"></p>';
const focal=sector==='optic'?'<figure class="focal"><figcaption>Transmisión relativa · modelo ideal</figcaption><canvas id="focal" width="520" height="520" aria-label="Esquema de ejes de los polarizadores y transmisión relativa"></canvas><span id="offset" aria-live="polite">100%</span></figure>':sector==='dock'?'<figure class="focal"><img id="focal" src="assets/dock.jpg" alt="Dique de piedra escalonada y casco de madera sostenido por apoyos"><figcaption>Dique seco y casco · ilustración fotográfica</figcaption></figure>':'';
const core='<div class="core-track" aria-label="Columna de intervalos esquemática"><span data-band="0" class="band b0">0–30 cm</span><span data-band="1" class="band b1">30–60 cm</span><span data-band="2" class="band b2">60–90 cm</span></div>';
el('#app').innerHTML=head+(sector==='optic'?intro+'<div class="optic-work">'+choices+focal+'<div class="task">'+result+actions+'</div></div>':sector==='dock'?intro+'<div class="dock-work">'+focal+'<div class="task">'+choices+result+actions+'</div></div>':intro+'<div class="core-work"><div class="record">'+core+choices+'</div><div class="task">'+result+actions+'</div></div>')+'<footer>'+({optic:'Modelo de dos polarizadores ideales · I/I₀ = cos² θ.',dock:'Itinerario local, sin reserva ni pago.',core:'Muestra ficticia · observaciones separadas de la descripción original.'}[sector])+'</footer>';
const status=el('#status'),note=el('#note'),error=el('#error');
function draw(){
 if(sector==='core'){document.querySelectorAll('.band').forEach((b,i)=>b.classList.toggle('active',i===choice));return}
 if(sector!=='optic')return;
 const c=el('#focal'),ctx=c.getContext('2d'),theta=[0,45,90][choice],intensity=Math.round(Math.cos(theta*Math.PI/180)**2*100);
 ctx.fillStyle='#101f2a';ctx.fillRect(0,0,520,520);
 ctx.strokeStyle='#66858d';ctx.lineWidth=2;ctx.beginPath();ctx.arc(260,260,190,0,Math.PI*2);ctx.stroke();
 ctx.fillStyle='rgba(118,233,213,'+(0.08+intensity/115)+')';ctx.beginPath();ctx.arc(260,260,167,0,Math.PI*2);ctx.fill();
 ctx.setLineDash([8,7]);ctx.strokeStyle='#a4b4c0';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(260,65);ctx.lineTo(260,455);ctx.stroke();ctx.setLineDash([]);
 ctx.save();ctx.translate(260,260);ctx.rotate(theta*Math.PI/180);ctx.strokeStyle='#ffcf85';ctx.lineWidth=8;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(0,-170);ctx.lineTo(0,170);ctx.stroke();ctx.restore();
 ctx.font='18px sans-serif';ctx.fillStyle='#c0d2d4';ctx.fillText('Eje de referencia',22,28);ctx.fillStyle='#ffcf85';ctx.fillText('Segundo eje · '+theta+'°',22,496);
 c.dataset.offset=String(theta);el('#offset').textContent=intensity+'%';
}
function clearError(){if(note){note.removeAttribute('aria-invalid');note.removeAttribute('aria-describedby');error.hidden=true;error.textContent='';}}
function select(i){choice=i;document.querySelectorAll('.option').forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));el('#detail').textContent=data.details[i];status.textContent='';clearError();draw();}
document.querySelectorAll('.option').forEach(b=>b.addEventListener('click',()=>select(Number(b.dataset.choice))));
if(note)note.addEventListener('input',()=>{if(note.value.trim())clearError()});
el('#save').addEventListener('click',()=>{if(note&&!note.value.trim()){error.textContent='Escribe una observación antes de guardar.';error.hidden=false;note.setAttribute('aria-invalid','true');note.setAttribute('aria-describedby','error');status.textContent='';note.focus();return}clearError();status.textContent='Guardado localmente: '+data.opts[choice][0]+(note?' · '+note.value.trim():'');});
el('#reset').addEventListener('click',()=>{if(note)note.value='';select(0);status.textContent='Selección restaurada.'});draw();
window.focusAudit=[];
if(note)note.addEventListener('focus',()=>requestAnimationFrame(()=>{
 if(version===27&&document.activeElement!==note){window.focusAudit.push({decision:'stale'});return}
 const rect=()=>{const r=note.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};const before=rect(),scroll=scrollY,value=note.value,selection=[note.selectionStart,note.selectionEnd];let decision='none';
 if(before[2]>innerWidth||before[3]>innerHeight)decision='oversized';
 else if(before[1]<0||before[1]+before[3]>innerHeight){decision='nearest';note.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});}
 window.focusAudit.push({decision,before,after:rect(),scroll,afterScroll:scrollY,active:document.activeElement===note,unchangedValue:note.value===value,unchangedSelection:JSON.stringify(selection)===JSON.stringify([note.selectionStart,note.selectionEnd])});
}));
