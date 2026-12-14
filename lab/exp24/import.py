import json,io,hashlib,re,html,subprocess
from pathlib import Path
from urllib.parse import urlencode,urlparse
from urllib.request import Request,urlopen
from PIL import Image,ImageOps
titles={"europe":"James Reese Europe.jpg","dixie":"Original Dixieland Jazz Band from Talking Machine World, January 15, 1921.jpg","oliver":"King Oliver (1915 portrait).jpg","poster":"King Oliver at Boyd's Studio Madison Wisc 1924.jpg","sheet":"JREurope.jpg","castle":"James Reese Europe - Castle House Rag (1914).ogg","one-step":"OriginalDixielandJassBand DixieJassBandOneStep1917.ogg","tiger":"Tiger Rag ODJB.ogg","krooked":"King Oliver's Creole Jazz Band-- \"Krooked Blues\" (1923).ogg"}
def get(url,cap):
    with urlopen(Request(url,headers={"User-Agent":"MORPHE-ArchiveResearch/1.0 (https://github.com/VaCris/morphe)"}),timeout=35) as f:
        assert urlparse(f.geturl()).hostname in {"commons.wikimedia.org","upload.wikimedia.org"}
        b=f.read(cap+1)
    assert len(b)<=cap
    return b
api="https://commons.wikimedia.org/w/api.php?"+urlencode({"action":"query","format":"json","titles":"|".join("File:"+v for v in titles.values()),"prop":"imageinfo","iiprop":"url|extmetadata|size|mime","redirects":1})
pages=json.loads(get(api,4*1024*1024))["query"]["pages"]
out=Path("media");out.mkdir();(out/"originals").mkdir();records=[]
for key,title in titles.items():
    page=next((p for p in pages.values() if p.get("title","").replace("_"," ")=="File:"+title),None)
    if not page or not page.get("imageinfo"): print("missing",key,flush=True);continue
    i=page["imageinfo"][0];m=i["extmetadata"];v=lambda k:html.unescape(re.sub("<[^>]*>","",m.get(k,{}).get("value",""))).strip()
    lic=v("LicenseShortName");author=v("Artist");licurl=v("LicenseUrl");usage=v("UsageTerms")
    if not any(s in (lic+" "+usage).lower() for s in ["public domain","cc0","cc by"]):print("skip license",key,lic,usage,flush=True);continue
    try:
        raw=get(i["url"],20*1024*1024)
        if title.endswith(".ogg"):
            ext="ogg";assert raw.startswith(b"OggS")
            data=raw;mod="Original audio unchanged"
        else:
            im=Image.open(io.BytesIO(raw));im.load();assert im.format=="JPEG"
            im=ImageOps.exif_transpose(im).convert("RGB");im.thumbnail((1500,1500),Image.Resampling.LANCZOS)
            b=io.BytesIO();im.save(b,format="WEBP",quality=89);data=b.getvalue();ext="webp";mod="Resized and encoded WebP"
        (out/"originals"/(key+(".ogg" if ext=="ogg" else ".jpg"))).write_bytes(raw);(out/(key+"."+ext)).write_bytes(data)
        records.append(dict(id=key,title=title,url=i["url"],source=i["descriptionurl"],author=author,license=lic,license_url=licurl,usage=usage,sha256=hashlib.sha256(raw).hexdigest(),processed_sha256=hashlib.sha256(data).hexdigest(),modification=mod,ext=ext))
        print("OK",key,lic,len(raw),flush=True)
    except Exception as e:print("FAILED",key,str(e),flush=True)
(out/"provenance.json").write_text(json.dumps(records,ensure_ascii=False,indent=2));assert {"europe","dixie","oliver","castle","one-step","krooked"} <= {r["id"] for r in records}
