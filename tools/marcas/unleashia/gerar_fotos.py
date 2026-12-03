import json, os
from PIL import Image
import capa
from paginas import LIMPA, LIMPA_EXTRA
P=json.load(open('paginas.json')); D='/home/claude/omg-erp/site/fotos/unleashia'; os.makedirs(D,exist_ok=True)
def jpg(src,dst,lim=None):
    im=Image.open(src).convert('RGB')
    if lim:
        from PIL import ImageDraw; d=ImageDraw.Draw(im); W,H=im.size
        for b in lim: d.rectangle([b[0]*W,b[1]*H,b[2]*W,b[3]*H],fill='white')
    im.thumbnail((1200,1200)); im.save(dst,quality=86)
for p in P:
    h=p['handle'][len('unleashia-'):]; no,g=p['capa']
    capa.capa(f'det/repo/unleashia/p{no}/{g}.png',f'{D}/{h}_capa.jpg',LIMPA_EXTRA.get(no,LIMPA))
    p['f_capa']=f'{h}_capa.jpg'; p['f_extras']=[]
    for i,e in enumerate(p['extras'],1):
        n=f'{h}_{i}.jpg'; jpg(e,f'{D}/{n}',[(0,0,0.2,0.22)]); p['f_extras'].append(n)
    for v in p['versoes']:
        if v['foto']:
            n=f"{h}_{v['sku'].lower()}.jpg"; jpg(v['foto'],f'{D}/{n}',[(0,0,0.2,0.22)]); v['f_foto']=n
        else: v['f_foto']=None
json.dump(P,open('paginas.json','w'),ensure_ascii=False,indent=1)
