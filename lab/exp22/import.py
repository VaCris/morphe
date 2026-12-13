import hashlib,io,json
from pathlib import Path
from urllib.request import Request,urlopen
from PIL import Image,ImageOps
ROOT="https://upload.wikimedia.org/wikipedia/commons/"
files=[
("porsche-a","b/b6/Porsche_911_Carrera_RS_2.7_%281973%29_%2853627227909%29.jpg","Charles","CC BY 2.0","https://creativecommons.org/licenses/by/2.0/"),
("porsche-b","e/e0/Porsche_911_Carrera_RS_2.7_%281973%29_%2853618559917%29.jpg","Charles","CC BY 2.0","https://creativecommons.org/licenses/by/2.0/"),
("lancia-a","8/83/1974_Lancia_Stratos_HF_Stradale.jpg","Calreyn88","CC BY-SA 4.0","https://creativecommons.org/licenses/by-sa/4.0/"),
("lancia-b","6/69/1974_Lancia_Stratos_HF_Stradale_%2873284%29.jpg","Calreyn88","CC BY-SA 4.0","https://creativecommons.org/licenses/by-sa/4.0/"),
("bmw-a","9/9b/BMW_2002_tii.jpg","Stephen Hanafin","CC BY-SA 2.0","https://creativecommons.org/licenses/by-sa/2.0/"),
("bmw-b","2/2d/BMW-2002-tii.JPG","Luc106","Public domain (PD-self)","https://commons.wikimedia.org/wiki/Template:PD-self")
]
out=Path("photos");out.mkdir();(out/"originals").mkdir();records=[]
for key,path,author,license,lic_url in files:
    url=ROOT+path
    try:
        with urlopen(Request(url,headers={"User-Agent":"MORPHE-Research/1.0 (https://github.com/VaCris/morphe)"}),timeout=30) as f: raw=f.read(12*1024*1024+1)
        assert len(raw)<=12*1024*1024
        im=Image.open(io.BytesIO(raw));im.load();assert im.format=="JPEG"
        orig=im.size;im=ImageOps.exif_transpose(im).convert("RGB");im.thumbnail((1800,1800),Image.Resampling.LANCZOS)
        b=io.BytesIO();im.save(b,format="WEBP",quality=88);data=b.getvalue()
        (out/"originals"/(key+".jpg")).write_bytes(raw);(out/(key+".webp")).write_bytes(data)
        records.append(dict(id=key,url=url,source="https://commons.wikimedia.org/wiki/File:"+path.split("/")[-1],author=author,license=license,license_url=lic_url,original_size=orig,sha256=hashlib.sha256(raw).hexdigest(),processed_sha256=hashlib.sha256(data).hexdigest(),modification="Resize and WebP encode; derivative photo retains original license."))
        print("OK",key,len(raw),flush=True)
    except Exception as e:print("FAILED",key,str(e),flush=True)
(out/"provenance.json").write_text(json.dumps(records,indent=2))
assert len(records)>=3 and all(any(r["id"].startswith(k) for r in records) for k in ("porsche","lancia","bmw")),"missing car photograph"
