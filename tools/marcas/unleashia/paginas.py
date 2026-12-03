import json, re, glob, os
from PIL import Image
import capa
it=json.load(open('itens.json'))
kr={p['no']:p for p in json.load(open('/home/claude/omg-erp/tools/marcas/unleashia/dados/kr_2026-12-03.json'))['produtos']}
TIPO={'Base e cushion':('Base / Pó',['cat:cushions','esp:cushion']),'Acessórios':('Acessório',['cat:acessorios-maquiagem']),
 'Lábios':('Batom / Tinta',[]),'Olhos':('Maquiagem para os Olhos',[]),'Sobrancelhas':('Maquiagem para os Olhos',[]),
 'Blush e iluminador':('Blush / Iluminador',[]),'Limpeza':('Limpeza Facial',[]),'Protetor solar':('Protetor Solar',[]),'Hidratante':('Creme / Loção',[]),'Máscara':('Máscara Facial',[])}
EXTRA={'124':['cat:lip-tints','esp:lip-tint'],'198':['cat:lip-tints','esp:lip-tint'],'253':['cat:lip-tints','esp:lip-tint'],'265':['cat:lip-tints','esp:lip-tint'],'266':['cat:lip-tints','esp:lip-tint'],
 '260':['cat:gloss'],'245':['cat:gloss'],'215':['cat:balsamos-labiais'],'267':['cat:balsamos-labiais'],
 '280':['cat:blush'],'238':['cat:blush'],'264':['cat:blush'],'237':['cat:iluminadores'],'251':['cat:iluminadores'],
 '272':['cat:sabonetes-faciais','cat:esfoliantes-faciais','necessidade:poros'],'274':['cat:protetor-solar-facial'],'286':['cat:cremes-faciais','necessidade:calmante','pele:sensivel'],
 '285':['cat:mascaras-noturnas','necessidade:poros'],'254':['cat:aguas-de-limpeza','cat:demaquilantes','pele:sensivel']}
TIPOFIX={'215':'Lip Care','267':'Lip Care','248':'Lápis Labial','278':'Lápis Labial','260':'Gloss','245':'Gloss'}
# página -> grupos (nos) e chave de texto
pags={}
for x in it:
    k=x['Página']; pags.setdefault(k,[]).append(x)
# capa: (produto, imagem, caixas a limpar)
LIMPA=[(0,0,0.2,0.22),(0.78,0.75,1,1)]
CAPA={'Hey Dew Blue Cushion':('273','g002'),'Bae Bae Blue Cushion':('268','g002'),'Satin Wear Healthy-Green Cushion':('224','g002'),
 "Don't Touch Glass Pink Cushion":('247','g001'),'Babe Skin Baby Blue Cushion':('252','g001'),'Cushion Case':('256','g001'),
 'Sunset Dazzle Gloss Balm':('260','g001'),'Non-Sticky Dazzle Tint':('124','g001'),'Luv Hug Velvet Tint':('198','g001'),'Glacier Vegan Lip Balm':('215','g001'),
 'Oh! Happy Day Lip Pencil':('248','g002'),'Tanghulu Glaze Tint':('265','g003'),'Cloud Kiss Velvet Tint':('266','g002'),'Berry Cool Plumping Lip Balm':('267','g002'),
 'Pillow Kiss Lip Pencil':('278','g002'),'Sisua Berry Shot Lip Tint':('253','g001'),'Sisua Popcorn Syrup Lip Plumper':('245','g003'),'Glitterpedia Eye Palette':('141','g002'),
 'Mood Shower Eye Palette':('244','g001'),'Tap Me Palette Duo':('118','g001'),'Pretty Easy Glitter Stick':('108','g002'),'Moonlight Liquid Glitter':('262','g002'),
 'Easy Glide Flat Eyeliner':('255','g001'),'Non Stop Liquid Eyeliner':('275','g002'),'Lift Lock Fixing Mascara':('277','g002'),'Real Fine 1mm Eyebrow Pencil':('276','g002'),
 'Shaper Defining Eyebrow Pencil':('221','g003'),'Shaper Pomade Eyebrow Fixer':('221','g002'),'Dough Dough Waffle Blush':('280','g001'),'Sisua Butter Waffle Dough Blusher':('238','g002'),
 'Sisua Butter Glow Stick':('237','g001'),'Tinted Drop Jellying Cheek':('264','g002'),'Cotton Candy Face Palette':('263','g002'),'Mood Shower Face Palette (Ballerina)':('251','g001'),
 'ABC Sorbet Facial Cleanser':('272','g001'),'Niacinamide Banana Sun Serum':('274','g001'),'Dr. Obvious Daily Relief Cream':('286','g001'),
 '2-Step Zero Pore Overnight Bubble Mask':('285','g001'),'Reduire Refreshing Time Cleansing Water':('254','g001')}
LIMPA_EXTRA={'254':[(0,0,0.2,0.22),(0.70,0,1,0.72),(0.78,0.75,1,1)],'221':[(0,0,0.2,0.2),(0.78,0.75,1,1)]}
# foto por versão: deslocamento g(i+off) sobre a lista completa de opções KR
OFF={'268':2,'259':2,'252':2,'124':2,'215':2,'265':2,'266':2,'267':2,'278':2,'245':2,'118':2,'108':2,'262':2,'255':2,'275':2,'276':2,'221':2,'264':2,
     '247':1,'253':1,'244':1,'238':1,'251':1,'248':2}
def gal_extra(no):  # fotos extras da galeria sem selo (não g001 com NEW)
    return {'198':['g002','g004','g006','g007'],'286':['g002','g003'],'273':['g003','g010','g016'],'224':['g003'],'225':['g005'],'260':['g002','g005','g007'],
            '141':['g001'],'244':['g002','g003'],'263':['g004','g006'],'272':[],'252':['g002','g004'],'258':['g003']}.get(no,[])
def opc_idx(no):
    return [re.sub(r'\s+',' ',(o['valor'][0] if isinstance(o['valor'],list) else o['valor'])).strip() for o in (kr[no].get('opcoes') or [])]
from textos import T, SOBRE
import html as _h
E=lambda x:_h.escape(str(x or ''),quote=False)
CSS='<style>.omg-sec>summary{list-style:none;display:flex;justify-content:space-between;align-items:center}.omg-sec>summary::-webkit-details-marker{display:none}.omg-sec>summary::after{content:"+";font-size:1.4em;font-weight:400;line-height:1}.omg-sec[open]>summary::after{content:"\\2212"}</style>'
sec=lambda t,c:f'<details class="omg-sec" style="border-top:1px solid rgba(0,0,0,.12)"><summary style="cursor:pointer;font-weight:600;padding:14px 0;">{t}</summary><div style="padding:0 0 14px">{c}</div></details>'
def ul(L,tag='ul'):
    L=[x for x in (L or []) if str(x).strip()]
    return f'<{tag}>\n'+'\n'.join(f'<li>{E(x)}</li>' for x in L)+f'\n</{tag}>' if L else ''
def montar(d,sku,tam):
    h=[CSS,'<div class="omg-desc">',f'<p class="omg-nota"><strong>Descrição</strong><br>{E(d["descricao"])}</p>']
    if tam: h.append(f'<p><strong>Tamanho:</strong> {E(tam)}</p>')
    if d.get('beneficios'): h.append(sec('Benefícios',ul(d['beneficios'])))
    if d.get('indicado'): h.append(sec('Indicado para',f'<p>{E(d["indicado"])}</p>'))
    if d.get('opcoes'): h.append(sec('Opções',f'<p>{E(d["opcoes"])}</p>'))
    if d.get('como_usar'): h.append(sec('Como usar',ul(d['como_usar'],'ol')))
    if d.get('ingredientes'): h.append(sec('Ingredientes',ul(d['ingredientes'])))
    h.append(sec('Detalhes',ul(['Marca: Unleashia','Fabricado em: Coreia do Sul',f'SKU: {sku}' if sku else '','Vegano e cruelty-free (certificação PETA, segundo a marca)'])))
    h.append(sec('Sobre a marca',f'<p>{E(SOBRE)}</p>'))
    h.append('<p style="border-top:1px solid rgba(0,0,0,.12);padding-top:14px"><small>Produto proveniente do exterior. Será importado e será registrada uma Declaração de Importação. Está sujeito à tributação federal e estadual.</small></p>')
    h.append('</div>'); return '\n'.join(h)
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower().replace("'",'')).strip('-')
CUSH={'224':'cushion','225':'refil','247':'cushion','259':'refil','252':'cushion','258':'refil'}
TFIX={'Glitterpedia Eye Palette':'Glitterpedia Eye Palette: paleta de 9 sombras com glitter 6,6 g',
 'Babe Skin Baby Blue Cushion':'Babe Skin Baby Blue Cushion: cushion semi-matte de alta cobertura SPF40 PA++ 15 g',
 'Bae Bae Blue Cushion':'Bae Bae Blue Cushion: mini cushion matte de alta cobertura SPF50+ PA+++ 6 g',
 'Mood Shower Eye Palette':'Mood Shower Eye Palette: paleta de 5 sombras 4 g',
 'Hey Dew Blue Cushion':'Hey Dew Blue Cushion: mini cushion luminoso SPF30 PA++ (26 tons) 6 g'}
out=[]
os.makedirs('fotos',exist_ok=True)
for pg,rows in pags.items():
    no0=rows[0]['no']; key='221f' if pg=='Shaper Pomade Eyebrow Fixer' else no0
    d=T[key]
    t=rows[0]['Título OMG proposto']; c=rows[0]['Cor / opção (EN)']
    if c and t.endswith(' · '+c): t=t[:-len(' · '+c)]
    t=t.replace(' · Cushion','').replace('SPF50+ PA+++','SPF50+ PA++++').replace('(blush e iluminador)','(sombra e iluminador)')
    t=TFIX.get(pg,t).replace('SPF','FPS ').replace('FPS 30','FPS 30').replace('FPS  ','FPS ')
    cat=rows[0]['Categoria'].split('› ')[1]; tipo,ct=TIPO[cat]; tipo=TIPOFIX.get(no0,tipo)
    sk='Skincare' in rows[0]['Categoria']
    tags=['coreano','Unleashia','vegano',('cat-rosto' if sk else 'cat-maquiagem'),('Skincare' if sk else 'Maquiagem'),tipo,f'Unleashia | {tipo}','novidade-2026-12']+ct+EXTRA.get(no0,[])
    if no0=='274': tags=['coreano','Unleashia','vegano','cat-protetor-solar','cat-rosto','Skincare',tipo,f'Unleashia | {tipo}','novidade-2026-12','cat:protetor-solar-facial']
    multi=len(rows)>1
    vs=[]
    for x in rows:
        no=x['no']; ops=opc_idx(no); ckr=re.sub(r'\s+',' ',x.get('Cor (KR)') or '').strip()
        i=ops.index(ckr) if ckr in ops else None
        foto=None
        if no in OFF and i is not None:
            f=f'det/repo/unleashia/p{no}/g{i+OFF[no]:03d}.png'
            if os.path.exists(f): foto=f
        nome=x['Cor / opção (EN)'] or ''
        if no in CUSH: nome=f'{nome} ({CUSH[no]})'
        vs.append(dict(sku=x['SKU MB (proposto)'],nome=nome,preco=float(x['Mercadoria R$']),peso_g=int(x['Peso g (est.)']),foto=foto,no=no,
                       nome_en=f"Unleashia {x['Produto (EN)']}"+(f" {x['Cor / opção (EN)']}" if x['Cor / opção (EN)'] else ''),nome_kr=x.get('Nome KR (Master List)')))
    cno,cg=CAPA[pg]
    extras=[f'det/repo/unleashia/p{cno}/{g}.png' for g in gal_extra(cno)]
    for no in {v['no'] for v in vs}-{cno}:
        extras+= [f'det/repo/unleashia/p{no}/{g}.png' for g in gal_extra(no)]
    out.append(dict(pagina=pg,titulo=t,handle='unleashia-'+slug(pg.replace(' (Ballerina)','')),tipo=tipo,tags=tags,
        html=montar(d,'' if multi else vs[0]['sku'],rows[0]['Tamanho']),capa=(cno,cg),extras=extras,versoes=vs,multi=multi))
json.dump(out,open('paginas.json','w'),ensure_ascii=False,indent=1)
print(len(out),'páginas',sum(len(p['versoes']) for p in out),'SKUs',sum(1 for p in out for v in p['versoes'] if v['foto']),'com foto de versão')
for p in out: print(p['handle'],p['tipo'],len(p['versoes']),p['titulo'][:70])
