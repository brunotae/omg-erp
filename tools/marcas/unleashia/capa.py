import sys, numpy as np, cv2
from PIL import Image, ImageFilter
from scipy import ndimage
def recorte(path, tol=14):
    im=np.array(Image.open(path).convert('RGB')).astype(np.int16)
    h,w,_=im.shape
    dist=np.abs(255-im).max(axis=2)            # distância do branco
    fundo=dist<=tol
    lab,n=ndimage.label(fundo)
    borda=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    fora=np.isin(lab,list(borda))
    obj=~fora
    obj=ndimage.binary_opening(obj,iterations=1)
    lab2,n2=ndimage.label(obj)
    if n2==0: return None
    tam=ndimage.sum(obj,lab2,range(1,n2+1)); m=tam.max()
    keep=[i+1 for i,t in enumerate(tam) if t>=0.08*m]
    obj=np.isin(lab2,keep)
    obj=ndimage.binary_fill_holes(obj)
    # alpha suave: borda com transição pela distância do branco
    a=np.clip(dist/40.0,0,1)*255
    a=np.where(obj, np.maximum(a, ndimage.binary_erosion(obj,iterations=2)*255), 0).astype(np.uint8)
    a=cv2.GaussianBlur(a,(3,3),0)
    rgba=np.dstack([im.astype(np.uint8),a])
    ys,xs=np.where(a>8)
    return Image.fromarray(rgba).crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
def capa(path,out,limpa=None):
    im=Image.open(path).convert('RGB')
    if limpa:  # caixas a pintar de branco antes (x0,y0,x1,y1 em fração)
        from PIL import ImageDraw; d=ImageDraw.Draw(im); W,H=im.size
        for b in limpa: d.rectangle([b[0]*W,b[1]*H,b[2]*W,b[3]*H],fill='white')
        im.save('/tmp/_l.png'); path='/tmp/_l.png'
    p=recorte(path)
    S=2000; bx=int(S*0.70); r=min(bx/p.width,bx/p.height); p=p.resize((max(1,int(p.width*r)),max(1,int(p.height*r))),Image.LANCZOS)
    bg=Image.new('RGB',(S,S),(245,245,245))
    cx,cy=S//2,int(S*0.52); x=cx-p.width//2; y=cy-p.height//2
    a=p.split()[-1]
    sh=Image.new('L',(S,S),0); sh.paste(a,(x+18,y+22)); sh=sh.filter(ImageFilter.GaussianBlur(28)).point(lambda v:int(v*0.22))
    bg.paste((200,200,200),(0,0),sh) if False else bg.paste(Image.new('RGB',(S,S),(170,170,170)),(0,0),sh)
    bg.paste(p,(x,y),a)
    bg.resize((1600,1600),Image.LANCZOS).save(out,quality=90)
if __name__=='__main__':
    capa(sys.argv[1],sys.argv[2])
