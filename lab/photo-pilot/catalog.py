import csv,gzip,io,json,hashlib,re,tarfile,concurrent.futures
from pathlib import Path
from urllib.request import urlopen,Request
from urllib.parse import urlparse
from PIL import Image,ImageDraw,ImageOps
ROOT="https://amazon-berkeley-objects.s3.amazonaws.com/"
OUT=Path("catalog-photo");OUT.mkdir()
def sha(b): return hashlib.sha256(b).hexdigest()
def fetch(path,cap):
    with urlopen(Request(ROOT+path,headers={"User-Agent":"MORPHE-PhotoCatalog/1.0"}),timeout=40) as f:
        if urlparse(f.geturl()).hostname!="amazon-berkeley-objects.s3.amazonaws.com": raise ValueError("unexpected host")
        data=f.read(cap+1)
    if len(data)>cap: raise ValueError("download limit")
    return data
meta=fetch("spins/metadata/spins.csv.gz",64*1024*1024)
by={}
with gzip.GzipFile(fileobj=io.BytesIO(meta)) as z:
    for r in csv.DictReader(io.TextIOWrapper(z,encoding="utf-8-sig")):
        a=int(r["azimuth"])
        if a%3==0: by.setdefault(r["spin_id"],{})[a]=r
complete={k:v for k,v in by.items() if set(v)==set(range(0,72,3))}
del by
archive=fetch("archives/abo-listings.tar",120*1024*1024)
def field(x,k):
    v=x.get(k,[])
    if isinstance(v,str):return v
    if not isinstance(v,list):return ""
    for a in v:
        if isinstance(a,dict) and a.get("language_tag")=="en_US":return str(a.get("value",""))
    for a in v:
        if isinstance(a,dict) and not a.get("language_tag"):return str(a.get("value",""))
    return ""
groups={k:[] for k in ["Sofa","Chair","Table","Storage","Bench","Ottoman"]}
seen=set()
with tarfile.open(fileobj=io.BytesIO(archive),mode="r:*") as t:
    for m in t:
        if not m.isfile() or not re.search(r'listings_\d+\.json\.gz$',m.name):continue
        with gzip.GzipFile(fileobj=t.extractfile(m)) as z:
            for line in z:
                x=json.loads(line)
                spin=x.get("spin_id","")
                if spin not in complete or spin in seen or x.get("domain_name")!="amazon.com":continue
                name=field(x,"item_name"); typ=field(x,"product_type").upper(); brand=field(x,"brand"); node=" ".join(str(a.get("node_name",a.get("path",""))) for a in x.get("node",[]) if isinstance(a,dict)).lower()
                if not name or not brand or not x.get("item_dimensions"):continue
                if "furniture" not in node and typ not in {"SOFA","CHAIR","TABLE","BENCH","OTTOMAN","CABINET","SHELF","DRESSER","BOOKCASE","NIGHTSTAND","STOOL","FURNITURE"}:continue
                nm=name.lower()
                if re.search(r"\b(cover|slipcover|replacement|cushion only|doll|miniature|hardware|parts|protector|outdoor cover|swatch)\b",nm):continue
                g=None
                if x.get("item_id")=="B075X4QMX3":g="Sofa"
                elif typ in {"SOFA","COUCH"}:g="Sofa"
                elif typ=="CHAIR" and not re.search(r"gaming|office|recliner|folding|camping|kids|wheelchair|massage|set of",nm):g="Chair"
                elif typ=="TABLE" and re.search(r"coffee|end table|side table|console|accent table|dining table",nm) and not re.search(r"folding|outdoor|set of",nm):g="Table"
                elif typ in {"CABINET","SHELF","DRESSER","BOOKCASE","NIGHTSTAND"} and not re.search(r"wall shelf|floating|kids",nm):g="Storage"
                elif typ=="BENCH" and not re.search(r"outdoor|workout|weight bench",nm):g="Bench"
                elif typ in {"OTTOMAN","STOOL"} and not re.search(r"step stool|folding|toilet",nm):g="Ottoman"
                if g:
                    seen.add(spin)
                    score=(x.get("item_id")=="B075X4QMX3",brand.lower() in {"stone & beam","rivet","amazon basics","amazonbasics"}, bool(field(x,"material")),bool(field(x,"color")),len(complete[spin][0]["path"]),-len(name))
                    groups[g].append((score,x))
print("candidate counts", {k:len(v) for k,v in groups.items()},flush=True)
for k in groups:groups[k].sort(key=lambda a:(a[0],a[1]["item_id"]),reverse=True)
def frame(spin,a):
    r=complete[spin][a]; assert r["path"]==f"{spin[:2]}/{spin}/{spin}_{a:02d}.jpg"
    raw=fetch("spins/original/"+r["path"],12*1024*1024)
    im=Image.open(io.BytesIO(raw));im.load();assert im.format=="JPEG" and im.size==(int(r["width"]),int(r["height"]))
    im=ImageOps.exif_transpose(im).convert("RGB");im.thumbnail((1000,1000),Image.Resampling.LANCZOS)
    mask=Image.new("L",im.size);mask.putdata([255 if min(p)>=246 and max(p)-min(p)<=8 else 0 for p in im.getdata()])
    padded=Image.new("L",(im.width+2,im.height+2),255);padded.paste(mask,(1,1));ImageDraw.floodfill(padded,(0,0),128,thresh=0)
    alpha=padded.crop((1,1,im.width+1,im.height+1)).point(lambda p:0 if p==128 else 255)
    fraction=alpha.histogram()[0]/(im.width*im.height); assert .05<=fraction<=.95
    im.putalpha(alpha);b=io.BytesIO();im.save(b,format="WEBP",quality=86);data=b.getvalue()
    return raw,data,dict(r,angle=a*5,url=ROOT+"spins/original/"+r["path"],sha256=sha(raw),processed_sha256=sha(data),removed_fraction=fraction)
products=[]; used=set()
for g in groups:
    for _,x in groups[g][:8]:
        spin=x["spin_id"]
        if spin in used:continue
        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:fs=list(ex.map(lambda a:frame(spin,a),range(0,72,3)))
            assert len({r["sha256"] for _,_,r in fs})==24
        except Exception as e:
            print("reject",g,x["item_id"],str(e)[:140],flush=True);continue
        d=OUT/spin;d.mkdir();(d/"originals").mkdir()
        for raw,data,r in fs:
            n=f'{r["angle"]:03}';(d/"originals"/(n+".jpg")).write_bytes(raw);(d/(n+".webp")).write_bytes(data)
        product={"group":g,"id":x["item_id"],"spin":spin,"name":field(x,"item_name"),"brand":field(x,"brand"),"color":field(x,"color"),"material":field(x,"material"),"dimensions":x.get("item_dimensions"),"listing":{k:x.get(k) for k in ("item_id","domain_name","item_name","brand","color","material","item_dimensions","model_number","product_type","spin_id","node")},"frames":[r for _,_,r in fs]}
        products.append(product);used.add(spin); print("selected",g,product["id"],spin,product["name"],flush=True);break
assert len(products)>=4,"insufficient real products"
(OUT/"catalog.json").write_text(json.dumps({"license":"CC BY 4.0","source":ROOT+"index.html","metadata_sha256":sha(meta),"listings_sha256":sha(archive),"products":products},ensure_ascii=False,indent=2))
print("CATALOG_OK",len(products),len(products)*24,flush=True)
