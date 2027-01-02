"""Cada semana mira si los vídeos de las listas siguen pudiéndose ver y apunta los que no en canales.json: la app los deja de enseñar sola."""
import json,re,time,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
d=json.load(open('canales.json')); viejos=d.get('malos',[])
UA={'Cookie':'SOCS=CAI','User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36','Accept-Language':'ar'}
def lista(l):
    for i in range(3):
        try:
            h=urllib.request.urlopen(urllib.request.Request('https://www.youtube.com/playlist?list='+l+'&hl=ar',headers=UA),timeout=25).read().decode('utf8','ignore')
            m=re.search(r'ytInitialData = (\{.*?\});</script>',h,re.S)
            return re.findall(r'"(?:videoId|contentId)":"([\w-]{11})"',m.group(1)) if m else []
        except Exception: time.sleep(2+i*3)
    return []
def sigue(v):
    for i in range(3):
        try:
            urllib.request.urlopen('https://www.youtube.com/oembed?format=json&url=https%3A%2F%2Fwww.youtube.com%2Fwatch%3Fv%3D'+v,timeout=15).read(); return v,200
        except urllib.error.HTTPError as e:
            if e.code in (400,401,403,404): return v,e.code
            time.sleep(1+i*3)
        except Exception: time.sleep(1+i*2)
    return v,0
# Prueba de que el repaso ve de verdad: un vídeo inventado tiene que salir como malo.
control=sigue('AAAAAAAAAAA')[1]; print('::notice::control',control); assert control in (400,401,403,404)
with ThreadPoolExecutor(4) as x: ids=list(dict.fromkeys(v for l in x.map(lista,[e[5] for e in d['estantes']]) for v in l))+viejos
ids=list(dict.fromkeys(ids))
with ThreadPoolExecutor(12) as x: r=dict(x.map(sigue,ids))
malos=sorted(v for v,c in r.items() if c in (400,401,403,404) or c==0 and v in viejos)
print('::notice::%d vídeos, %d no se pueden ver, %d sin respuesta'%(len(ids),len(malos),sum(c==0 for c in r.values())))
if len(ids)>500 and len(malos)<.15*len(ids) and malos!=viejos:
    d['malos']=malos; json.dump(d,open('canales.json','w'),ensure_ascii=False,indent=0)
