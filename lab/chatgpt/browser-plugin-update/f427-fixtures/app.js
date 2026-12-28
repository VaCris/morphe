const q=new URLSearchParams(location.search);let sector=['print','salt','archive'].includes(q.get('sector'))?q.get('sector'):'print',version=q.get('version')==='26'?26:27;
const names={print:'Calce',salt:'Orilla',archive:'Umbral'};
document.body.dataset.sector=sector;document.body.dataset.version=version;
const nav=(s,v)=>'?sector='+s+'&version='+v;
document.querySelector('#lab').innerHTML=Object.entries(names).map(([s,n])=>'<a '+(s===sector?'aria-current="page"':'')+' href="'+nav(s,version)+'">'+n+'</a>').join('')+'<span></span>'+[26,27].map(v=>'<a '+(v===version?'aria-current="page"':'')+' href="'+nav(sector,v)+'">3.'+v+'</a>').join('');
const d={
print:{brand:'CALCE',tag:'TALLER DE ESTAMPA',title:'Dos tintas, un registro.',lede:'Compara la posición de dos bloques antes de preparar una prueba de impresión.',label:'Desplazamiento de la segunda tinta',opts:[['0 mm','Alineado'],['+2 mm','A la derecha'],['−2 mm','A la izquierda'],['+4 mm','No disponible']],details:['Las marcas coinciden.','La segunda tinta se desplaza 2 mm a la derecha.','La segunda tinta se desplaza 2 mm a la izquierda.'],save:'Guardar ajuste',reset:'Restaurar'},
salt:{brand:'Orilla',tag:'PATRIMONIO DE LA SAL',title:'Donde nace la sal.',lede:'Conoce el paisaje, los oficios y el agua que da forma a las salinas.',label:'Elige una experiencia',opts:[['Paseo interpretativo','45 min · paisaje'],['Taller salinero','60 min · oficio'],['Cata de sal','30 min · sabores'],['Visita nocturna','No disponible']],details:['Miradores y memoria del paisaje · 45 min.','Observación del oficio y demostración · 60 min.','Texturas y sabores de la sal · 30 min.'],save:'Guardar itinerario',reset:'Restaurar'},
archive:{brand:'umbral',tag:'ARCHIVO DE MEMORIA ORAL',title:'Las palabras permanecen.',lede:'Conserva el fragmento original y añade una aclaración para su revisión.',label:'Fragmentos de la entrevista',opts:[['00:14','“El primer taller estaba junto al puente.”'],['01:28','“En marzo nos trasladamos a la plaza.”'],['02:41','“Mi abuela lo llamaba el pasaje del río.”'],['03:15','Fragmento restringido']],details:['00:14 · El primer taller estaba junto al puente.','01:28 · En marzo nos trasladamos a la plaza.','02:41 · Mi abuela lo llamaba el pasaje del río.'],save:'Guardar aclaración',reset:'Restaurar'}
}[sector];
let choice=0;
const header='<header class="brand"><div>'+d.brand+'</div><small>'+d.tag+'</small></header>';
const intro='<section class="intro"><h1>'+d.title+'</h1><p class="lede">'+d.lede+'</p></section>';
const choices='<section class="choices" aria-label="'+d.label+'"><h2>'+d.label+'</h2><div class="options">'+d.opts.map((o,i)=>'<button class="option" data-choice="'+i+'" aria-pressed="'+(i===0)+'" '+(i===3?'disabled':'')+'><span class="choice-main">'+o[0]+'</span><span class="choice-detail">'+o[1]+'</span><i aria-hidden="true"></i></button>').join('')+'</div></section>';
const detail='<section class="detail"><h2>'+({print:'Lectura del registro',salt:'Tu experiencia',archive:'Texto original'}[sector])+'</h2><p id="detail" aria-live="polite">'+d.details[0]+'</p>'+(sector==='archive'?'<label for="note">Aclaración</label><textarea id="note" placeholder="Escribe una corrección o nota de contexto" rows="3"></textarea><p id="error" role="alert" hidden></p>':'')+'</section>';
const actions='<div class="actions"><button id="save">'+d.save+'</button><button id="reset">'+d.reset+'</button></div><p id="status" role="status"></p>';
const focal=sector==='print'?'<figure class="focal"><figcaption>Prueba de dos tintas · esquema</figcaption><canvas id="focal" width="520" height="520" aria-label="Vista esquemática de la superposición de dos tintas"></canvas><span id="offset" aria-live="polite">0 mm</span></figure>':sector==='salt'?'<figure class="focal"><img id="focal" src="assets/salt.jpg" alt="Salinero con rastrillo y cobertizo junto a las eras de sal"><figcaption>El oficio y el paisaje de las salinas</figcaption></figure>':'';
document.querySelector('#app').innerHTML=header+(sector==='print'?intro+'<div class="print-work">'+choices+focal+'<div class="task">'+detail+actions+'</div></div>':sector==='salt'?'<div class="salt-work">'+intro+focal+'<div class="task">'+choices+detail+actions+'</div></div>':intro+'<div class="archive-work">'+choices+'<div class="task">'+detail+actions+'</div></div>')+'<footer>'+({print:'Esquema ilustrativo; no sustituye una prueba física.',salt:'Itinerario local, sin reserva ni pago.',archive:'Fragmentos ficticios · la aclaración se conserva separada del original.'}[sector])+'</footer>';
const el=s=>document.querySelector(s),status=el('#status'),note=el('#note'),error=el('#error');
function draw(){if(sector!=='print')return;const c=el('#focal'),x=c.getContext('2d');x.fillStyle='#f9f2df';x.fillRect(0,0,520,520);x.strokeStyle='#665746';x.lineWidth=2;for(let a of [55,465])for(let b of [55,465]){x.beginPath();x.moveTo(a-14,b);x.lineTo(a+14,b);x.moveTo(a,b-14);x.lineTo(a,b+14);x.stroke()}x.fillStyle='#b8412b';x.beginPath();x.ellipse(260,245,112,155,Math.PI/4,0,Math.PI*2);x.fill();x.globalCompositeOperation='multiply';x.fillStyle='#273d52';x.beginPath();x.ellipse(260+[0,24,-24][choice],245,112,155,-Math.PI/4,0,Math.PI*2);x.fill();x.globalCompositeOperation='source-over';x.strokeStyle='#665746';x.strokeRect(80,80,360,360);el('#offset').textContent=d.opts[choice][0];c.dataset.offset=String([0,2,-2][choice]);}
function clearError(){if(note){note.removeAttribute('aria-invalid');note.removeAttribute('aria-describedby');error.hidden=true;error.textContent='';}}
function select(i){choice=i;document.querySelectorAll('.option').forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));el('#detail').textContent=d.details[i];status.textContent='';clearError();draw();}
document.querySelectorAll('.option').forEach(b=>b.addEventListener('click',()=>select(Number(b.dataset.choice))));
if(note)note.addEventListener('input',()=>{if(note.value.trim()){clearError();if(status.textContent.startsWith('Escribe'))status.textContent='';}});
el('#save').addEventListener('click',()=>{if(note&&!note.value.trim()){const msg='Escribe una aclaración antes de guardar.';if(version>=26){error.textContent=msg;error.hidden=false;note.setAttribute('aria-invalid','true');note.setAttribute('aria-describedby','error');status.textContent='';}else{status.textContent=msg;}note.focus();return;}clearError();status.textContent='Guardado localmente: '+d.opts[choice][0]+(note?' · '+note.value.trim():'');});
el('#reset').addEventListener('click',()=>{if(note)note.value='';select(0);status.textContent='Selección restaurada.'});draw();
// F4.26: reveal the complete editing field when native focus leaves it clipped.
// Do not change focus, and only scroll the minimum when the field can fit.
if(version===26&&note)note.addEventListener('focus',()=>requestAnimationFrame(()=>{
 const r=note.getBoundingClientRect();
 if(r.height<=innerHeight&&(r.top<0||r.bottom>innerHeight))
  note.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
}));

window.focusAudit=[];
if(version===27&&note)note.addEventListener('focus',()=>requestAnimationFrame(()=>{
 const rect=()=>{const r=note.getBoundingClientRect();return [r.x,r.y,r.width,r.height]};
 if(document.activeElement!==note){window.focusAudit.push({decision:'stale'});return}
 const before=rect(),scroll=scrollY,value=note.value,selection=[note.selectionStart,note.selectionEnd];
 let decision='none';
 if(before[2]>innerWidth||before[3]>innerHeight)decision='oversized';
 else if(before[1]<0||before[1]+before[3]>innerHeight){decision='nearest';note.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});}
 window.focusAudit.push({decision,before,after:rect(),scroll,afterScroll:scrollY,active:document.activeElement===note,unchangedValue:note.value===value,unchangedSelection:JSON.stringify(selection)===JSON.stringify([note.selectionStart,note.selectionEnd])});
}));
