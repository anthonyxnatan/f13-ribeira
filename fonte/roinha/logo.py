# logo do menu: "Ribeira 13" em pincel com tinta escorrendo (desenho proprio, fonte livre Permanent Marker)
import numpy as np,cv2,os; from PIL import Image,ImageDraw,ImageFont; from tex import Tex
from fontTools.ttLib import TTFont
F='/tmp/f/pm.ttf'; f=TTFont('/tmp/f/fontsource-permanent-marker-6.0.0/package/files/permanent-marker-latin-400-normal.woff2'); f.flavor=None; f.save(F)
rng=np.random.default_rng(13); W,H=2937,1361; OSSO,VERM=(238,226,200),(206,38,24)
def texto(s,tam,W,H,cx,cy,g=-3,esc=1.): 
    im=Image.new('L',(W,H)); d=ImageDraw.Draw(im); d.text((cx,cy),s,font=ImageFont.truetype(F,tam),fill=255,anchor='mm',stroke_width=int(tam*.018)); return np.asarray(im.rotate(-g,Image.BICUBIC,center=(cx,cy))).astype(np.float32)/255
def seco(m,k=.9):                                 # falhas de pincel seco no sentido do traco
    n=rng.standard_normal(m.shape).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),sigmaX=42,sigmaY=1.6); n/=n.std(); lim=cv2.GaussianBlur(rng.standard_normal(m.shape).astype(np.float32),(0,0),120); lim/=lim.std(); return m*np.clip(1-np.clip((n-1.75-lim*.5)*3,0,1)*k,0,1)
def pinga(m,xs,ymin):
    o=m.copy(); ys=np.arange(m.shape[0])
    for x,c,l in xs:
        col=np.where(m[:,x]>.6)[0]; 
        if not len(col): continue
        y=col.max(); 
        for j in range(-20,c+1):
            r=l*(1+.9*np.exp(-max(j,0)/28.)-.25*j/c); 
            if 0<=y+j<m.shape[0]: cv2.circle(o,(x,int(y+j)),max(2,int(r)),1.,-1,cv2.LINE_AA)
        cv2.circle(o,(x,int(min(y+c,m.shape[0]-1))),int(l*1.25),1.,-1,cv2.LINE_AA)
    return o
def logo(W,H,emp=False):
    if emp: a=texto('RIBEIRA',int(W*.205),W,H,W//2,int(H*.27)); b=texto('13',int(W*.48),W,H,W//2,int(H*.62)); base=1.
    else: a=texto('RIBEIRA',int(W*.163),W,H,int(W*.358),int(H*.40)); b=texto('13',int(W*.235),W,H,int(W*.862),int(H*.37)); base=1.
    e=W/2937; b=pinga(b,[(int(W*x),int(c*e*(1.3 if emp else 1)),max(3,int(l*e))) for x,c,l in(([(.36,230,17),(.60,300,20),(.68,150,13)] if emp else [(.80,330,17),(.875,420,20),(.915,210,13)]))],0)
    a=seco(a); b=seco(b,.6); al=np.maximum(a,b); k=(b/np.maximum(a+b,1e-3))[...,None]; c=np.float32(OSSO)*(1-k)+np.float32(VERM)*k
    # respingos
    for _ in range(46): x,y=int(W*(rng.normal(.5,.17) if emp else rng.normal(.85,.07))),int(H*rng.normal(.62 if emp else .4,.16)); r=max(1,int(abs(rng.normal(0,7))*e)); mm=np.zeros((H,W),np.float32); cv2.circle(mm,(x,y),r,1.,-1,cv2.LINE_AA); nv=mm*(al<.05); c=np.where((nv>.01)[...,None],np.float32(VERM),c); al=np.maximum(al,nv)
    return np.dstack([np.clip(c,0,255),al*255]).astype('u1')
if __name__=='__main__':
    L=logo(W,H); Q=logo(2000,2000,True); D='UI/Menu/Textures/'
    for n,im in(('Logo2',L),('Img_Main_Logo_02',np.asarray(Image.fromarray(L).resize((700,324),Image.LANCZOS))),('Logo',Q)):
        t=Tex('CT/'+D+n); k,o,z,w,h=t.m[0]; assert im.shape==(h,w,4),(im.shape,h,w); t.x[o:o+z]=im[...,[2,1,0,3]].tobytes(); t.salva('menu/'+D+n)
    for i,x in enumerate((L,Q)): b=Image.new('RGBA',(x.shape[1],x.shape[0]),(24,22,30,255)); b.alpha_composite(Image.fromarray(x)); b.thumbnail((1000,460)); b.convert('RGB').save(f'/tmp/lg{i}.png')
