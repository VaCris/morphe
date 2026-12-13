import json,io,hashlib,re,html
from pathlib import Path
from urllib.parse import urlencode,urlparse
from urllib.request import Request,urlopen
from PIL import Image,ImageOps
titles={"lodge":"Lodge Building, Belton Chalet, US Highway 2, West Glacier, MT - 51608489348.jpg","room":"Hotel Room, Belton Chalet, US Highway 2, West Glacier, MT - 51609218710.jpg","lobby":"Lobby, Belton Chalet, US Highway 2, West Glacier, MT - 51608556143.jpg","cabin":"Clark Cabin, Belton Chalet, US Highway 2, West Glacier, MT.jpg"}
def get(url,cap):
    with urlopen(Request(url,headers={"User-Agent":"MORPHE-PhotoResearch/1.0 (https://github.com/VaCris/morphe)"}),timeout=35) as f:
        assert urlparse(f.geturl()).hostname in {"commons.wikimedia.org","upload.wikimedia.org"}
        b=f.read(cap+1)
    assert len(b)<=cap
    return b
api="https://commons.wikimedia.org/w/api.php?"+urlencode({"action":"query","format":"json","titles":"|".join("File:"+v for v in titles.values()),"prop":"imageinfo","iiprop":"url|extmetadata|size","redirects":1})
pages=json.loads(get(api,2*1024*1024))["query"]["pages"]
out=Path("photos");out.mkdir();(out/"originals").mkdir();records=[]
for key,title in titles.items():
    page=next((p for p in pages.values() if p.get("title","").replace("_"," ")=="File:"+title),None)
    if not page or not page.get("imageinfo"): print("missing",key,flush=True);continue
    i=page["imageinfo"][0];m=i["extmetadata"];v=lambda k:html.unescape(re.sub("<[^>]*>","",m.get(k,{}).get("value",""))).strip()
    lic=v("LicenseShortName");author=v("Artist");licurl=v("LicenseUrl")
    assert lic.startswith(("CC BY","CC0","Public domain")) and author,"license/author missing"
    raw=get(i["url"],18*1024*1024);im=Image.open(io.BytesIO(raw));im.load();assert im.format=="JPEG"
    im=ImageOps.exif_transpose(im).convert("RGB");im.thumbnail((1900,1900),Image.Resampling.LANCZOS)
    b=io.BytesIO();im.save(b,format="WEBP",quality=87);data=b.getvalue()
    (out/"originals"/(key+".jpg")).write_bytes(raw);(out/(key+".webp")).write_bytes(data)
    records.append(dict(id=key,title=title,url=i["url"],source=i["descriptionurl"],author=author,license=lic,license_url=licurl,sha256=hashlib.sha256(raw).hexdigest(),processed_sha256=hashlib.sha256(data).hexdigest(),modification="Resized and encoded WebP"))
    print("OK",key,author,lic,len(raw),flush=True)
(out/"provenance.json").write_text(json.dumps(records,ensure_ascii=False,indent=2));assert len(records)==4
