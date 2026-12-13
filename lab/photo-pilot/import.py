import csv,gzip,io,json,hashlib,base64,concurrent.futures
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.parse import quote
from PIL import Image,ImageDraw,ImageOps
ROOT="https://amazon-berkeley-objects.s3.amazonaws.com/"
SPIN="9d2d6634"
OUT=Path("photo-pilot")
def sha(b): return hashlib.sha256(b).hexdigest()
def fetch(url,cap):
    with urlopen(Request(url,headers={"User-Agent":"MORPHE-PhotoPilot/1.0"}),timeout=30) as f:
        data=f.read(cap+1)
    if len(data)>cap: raise ValueError("download limit")
    return data
meta=fetch(ROOT+"spins/metadata/spins.csv.gz",64*1024*1024)
with gzip.GzipFile(fileobj=io.BytesIO(meta)) as gz:
    rows=[r for r in csv.DictReader(io.TextIOWrapper(gz,encoding="utf-8-sig")) if r["spin_id"]==SPIN]
by={int(r["azimuth"]):r for r in rows}
assert len(by)==len(rows) and set(by) in (set(range(72)),set(range(0,72,3))),"incomplete orbit"
print("Verified metadata orbit:",len(rows),flush=True)
def get_frame(a):
    r=by[a]
    assert r["path"]==f"9d/{SPIN}/{SPIN}_{a:02d}.jpg"
    url=ROOT+"spins/original/"+r["path"]
    try: raw=fetch(url,12*1024*1024)
    except Exception:
        url="https://m.media-amazon.com/images/I/"+quote(r["image_id"],safe="")+".jpg"
        raw=fetch(url,12*1024*1024)
    im=Image.open(io.BytesIO(raw)); im.load()
    assert im.format=="JPEG" and im.size==(int(r["width"]),int(r["height"]))
    im=ImageOps.exif_transpose(im).convert("RGB")
    im.thumbnail((1100,1100),Image.Resampling.LANCZOS)
    mask=Image.new("L",im.size)
    mask.putdata([255 if min(p)>=246 and max(p)-min(p)<=8 else 0 for p in im.getdata()])
    padded=Image.new("L",(im.width+2,im.height+2),255); padded.paste(mask,(1,1))
    ImageDraw.floodfill(padded,(0,0),128,thresh=0)
    alpha=padded.crop((1,1,im.width+1,im.height+1)).point(lambda p:0 if p==128 else 255)
    fraction=alpha.histogram()[0]/(im.width*im.height)
    transparent=.05<=fraction<=.95
    if transparent: im.putalpha(alpha)
    b=io.BytesIO();im.save(b,format="WEBP",quality=88)
    data=b.getvalue()
    return raw,data,dict(r,url=url,angle=a*5,sha256=sha(raw),processed_sha256=sha(data),transparent_provisional=transparent,removed_fraction=fraction)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e: frames=list(e.map(get_frame,range(0,72,3)))
assert len({sha(f[0]) for f in frames})==24
OUT.mkdir();(OUT/"originales").mkdir()
for raw,data,r in frames: (OUT/"originales"/f'{r["angle"]:03}.jpg').write_bytes(raw)
sheet=Image.new("RGB",(1200,900),"#e5ddd0")
draw=ImageDraw.Draw(sheet)
for i,(_,data,r) in enumerate(frames):
    im=Image.open(io.BytesIO(data)).convert("RGBA");im.thumbnail((190,198))
    x=i%6*200+(200-im.width)//2;y=i//6*225+(200-im.height)//2
    sheet.paste(im,(x,y),im);draw.text((i%6*200+12,i//6*225+205),str(r["angle"])+" degrees",fill="#263247")
sheet.save(OUT/"contact-sheet.jpg",quality=90)
sources=["data:image/webp;base64,"+base64.b64encode(data).decode() for _,data,_ in frames]
page="""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ENSAMBLE — Westport</title><style>:root{color-scheme:light;font-family:Arial,sans-serif;background:#f2f0e9;color:#192d68}*{box-sizing:border-box}body{margin:0;background:#f2f0e9;color:#192d68}header,footer{padding:24px 5%;border-bottom:1px solid #b9c0ce}header{font-size:24px;font-weight:700}main{max-width:1440px;margin:auto;display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:5vw;padding:5vw}figure{margin:0;min-width:0}img{width:100%;height:clamp(240px,46vw,560px);display:block;object-fit:contain;cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-drag:none}img:active{cursor:grabbing}img:focus-visible{outline:3px solid #192d68}figcaption{display:flex;justify-content:space-between;border-top:1px solid #b9c0ce;padding:16px 0;font-size:14px}h1{font-size:clamp(36px,4vw,64px);line-height:1.05;letter-spacing:-.04em;margin:0 0 24px}p{line-height:1.6}dl div{border-top:1px solid #b9c0ce;padding:14px 0;display:flex;justify-content:space-between}dd{margin:0}a{color:inherit}@media(max-width:760px){main{grid-template-columns:1fr;gap:24px}img{height:270px}}</style><body><header>ENSAMBLE</header><main><figure><img id="orbit" tabindex="0" draggable="false" aria-describedby="help" alt="Sofá Westport"><figcaption><span id="help">Arrastra para girar · Flechas del teclado</span><output id="angle">0°</output></figcaption></figure><article><h1>Westport.</h1><p>Sofá Stone &amp; Beam. Tapizado en mezcla de algodón y lino, con base de madera y detalles metálicos.</p><dl><div><dt>Ancho</dt><dd>221 cm</dd></div><div><dt>Profundidad</dt><dd>96 cm</dd></div><div><dt>Alto</dt><dd>84 cm</dd></div><div><dt>Acabado</dt><dd>Marfil</dd></div></dl><p>24 perspectivas fotográficas del mismo producto. Recorte de fondo provisional, pendiente de revisión visual.</p></article></main><footer>Fotografías: Amazon.com, <a href="https://amazon-berkeley-objects.s3.amazonaws.com/index.html">Amazon Berkeley Objects</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Créditos del dataset: Guillaumin, Dideriksen, Deng, Arora, Dhua, Zhang, Yago-Vicente, Collins, Goel y Malik. Imágenes reducidas, convertidas a WebP y con recorte provisional cuando aplicable. Producto de referencia, no oferta comercial.</footer><script>
const frames=__FRAMES__,img=document.querySelector('#orbit'),out=document.querySelector('#angle');let index=0,active=null,start=0,x=0,y=0,axis=null;function set(n){index=(n%frames.length+frames.length)%frames.length;img.src=frames[index];out.value=index*15+'°';img.alt='Westport, perspectiva '+index*15+' grados'}set(0);frames.forEach(s=>{const i=new Image();i.src=s});img.addEventListener('pointerdown',e=>{if(active!==null||!e.isPrimary||(e.pointerType==='mouse'&&e.button!==0))return;active=e.pointerId;x=e.clientX;y=e.clientY;start=index;axis=null;img.setPointerCapture(active)});img.addEventListener('pointermove',e=>{if(active!==e.pointerId)return;let dx=e.clientX-x,dy=e.clientY-y;if(!axis&&Math.max(Math.abs(dx),Math.abs(dy))>=6)axis=Math.abs(dx)>=Math.abs(dy)?'x':'y';if(axis==='x')set(start+Math.round(dx/Math.max(8,img.clientWidth/24)))});function end(e){if(active===e.pointerId){active=null;axis=null;if(img.hasPointerCapture(e.pointerId))img.releasePointerCapture(e.pointerId)}}['pointerup','pointercancel','lostpointercapture'].forEach(t=>img.addEventListener(t,end));img.addEventListener('keydown',e=>{if(['ArrowLeft','ArrowRight','Home'].includes(e.key)){e.preventDefault();set(e.key==='Home'?0:index+(e.key==='ArrowRight'?1:-1))}});img.addEventListener('dragstart',e=>e.preventDefault());
</script></body></html>""".replace("__FRAMES__",json.dumps(sources))
(OUT/"ENSAMBLE-360.html").write_text(page,encoding="utf-8")
manifest={"status":"downloaded_pending_visual_review","item_id":"B075X4QMX3","spin_id":SPIN,"license":"CC BY 4.0","source":ROOT+"index.html","metadata_sha256":sha(meta),"html_sha256":sha(page.encode()),"frames":[r for _,_,r in frames]}
(OUT/"provenance.json").write_text(json.dumps(manifest,indent=2))
print("PHOTO_PILOT_OK frames=24 provisional_transparent="+str(sum(r["transparent_provisional"] for _,_,r in frames)),flush=True)
