import numpy as np,cv2,numba
from PIL import Image
from scipy.interpolate import RBFInterpolator
import cabeca as K
from tex import Tex
P='/home/claude/roinha/'; N=2048; rng=np.random.default_rng(7)
@numba.njit
def rast(uv,tri,at,N):
    o=np.full((N,N,at.shape[1]),np.nan,np.float32)
    for t in range(len(tri)):
        a,b,c=tri[t]; x0,y0=uv[a]*N; x1,y1=uv[b]*N; x2,y2=uv[c]*N; d=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(d)<1e-9: continue
        for y in range(max(0,int(min(y0,y1,y2)-1)),min(N,int(max(y0,y1,y2)+2))):
            for x in range(max(0,int(min(x0,x1,x2)-1)),min(N,int(max(x0,x1,x2)+2))):
                px,py=x+.5,y+.5; l=((y1-y2)*(px-x2)+(x2-x1)*(py-y2))/d; m=((y2-y0)*(px-x2)+(x0-x2)*(py-y2))/d; n=1-l-m
                if l>-.02 and m>-.02 and n>-.02: o[y,x]=l*at[a]+m*at[b]+n*at[c]
    return o
def tan2(b): return b.astype(np.float64)/127.5-1
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,0)**(1/2.4)-.055)
B=K.B; uv=B['uv'][:,0].astype(np.float64)%1; tri=B['idx'].reshape(-1,3); at=np.c_[B['pos'],tan2(B['tz'][:,:3])].astype(np.float64)
M=rast(uv,tri,at,N); X,Y,Z=M[...,0],M[...,1],M[...,2]; ny,nx=M[...,4],M[...,3]; ok=~np.isnan(X); cab=ok&(Z>136)&(np.abs(X)<11); X,Y,Z,nx,ny=[np.nan_to_num(q) for q in(X,Y,Z,nx,ny)]
ref=np.asarray(Image.open('/mnt/user-data/uploads/66150d4e-image.png').convert('RGB'))/255.
# --- foto -> UV, guiada pelos 468 pontos
pts=np.c_[K.C[:,0],K.C[:,2]]; _,u=np.unique(pts.round(2),axis=0,return_index=True)
f=RBFInterpolator(pts[u],K.ref[u][:,:2],kernel='thin_plate_spline',smoothing=3,degree=1); f2=RBFInterpolator(pts[u],K.r34[u][:,:2],kernel='thin_plate_spline',smoothing=3,degree=1)
fr=cab&(ny>.15)&(Z>139)
q=np.c_[X[fr],Z[fr]]; px=f(q); 
# foto sem iluminacao: divide pela luz de baixa frequencia
L=lin(ref); 
pele_m=((ref[...,0]>ref[...,2]+.07)&(ref.sum(2)>.45)).astype(np.float32); pele_m[:, :391]=0
s=38; bl=np.stack([cv2.GaussianBlur((L[...,i]*pele_m).astype(np.float32),(0,0),s) for i in range(3)],-1)/np.maximum(cv2.GaussianBlur(pele_m,(0,0),s),.02)[...,None]
rat=np.clip(L/np.maximum(bl,.01),.02,2.2).astype(np.float32)
def am(im,p):
    mx=np.zeros((N,N),np.float32); my=mx.copy(); mx[fr]=p[:,0]; my[fr]=p[:,1]
    return cv2.remap(im,mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)[fr]
det=np.ones((N,N,3),np.float32); det[fr]=am(rat,px)
# --- mascara: usa a foto so onde nao ha oculos, sobrancelha nem borda do rosto
C=K.C; g=lambda i:C[i]
def suave(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
zol=C[K.OLHO_E+K.OLHO_D][:,2].mean(); znar=C[2,2]
narina=np.exp(-((X-.05)/1.75)**4)                                      # miolo do nariz pode subir mais
topo_ok=suave(-(Z),-(zol-2.75),-(zol-3.6)); w=np.maximum(topo_ok,narina*suave(-Z,-(zol-.55),-(zol-1.35)))
testa=suave(Z,zol+2.75,zol+3.5)*suave(-Z,-(zol+7.4),-(zol+6.0))*.55
w=np.maximum(w,testa)*suave(ny,.30,.62)*suave(-np.abs(X),-5.4,-3.9)*suave(Z,141.0,142.6)
from scipy.spatial import cKDTree
perto=np.zeros((N,N)); perto[fr]=1-suave(cKDTree(K.C).query(np.c_[X[fr],Y[fr],Z[fr]])[0],.9,1.7)
w=np.where(fr,w*perto*suave(Y,2.2,4),0).astype(np.float32); w=cv2.GaussianBlur(w,(0,0),5)[...,None]
# --- base do jogo
tF=Tex(P+'C/Tough/Textures/T_Tough_Guy_Face_D'); tB=Tex(P+'C/Tough/Textures/Body/T_Counselor_Male_Tough_Body_D')
iF,iB=tF.img().astype(float)/255,tB.img().astype(float)/255; bF,bB=lin(iF[...,:3]),lin(iB[...,:3])
amo=cab&(ny>.6)&(np.abs(X)<5)&(Z>zol+3)&(Z<zol+5); med=np.median(bF[amo],0); alvo=lin(np.array([184,130,97])/255.)
ganho=alvo/med; print('pele base',(srgb(med)*255).round(),'ganho',ganho.round(2))
def tom(b,m=ok):
    b=np.clip(b*ganho,0,1); k=m.astype(np.float32); d=np.maximum(cv2.GaussianBlur(k,(0,0),40),.01)[...,None]; lo=np.stack([cv2.GaussianBlur((b[...,i]*k).astype(np.float32),(0,0),40) for i in range(3)],-1)/d
    return np.clip(b*(alvo/np.maximum(lo,.02))**.7,0,1)
# couro cabeludo e rosto: tira o cabelo pintado
lum=bF.mean(2); 
cranio=suave(Z,zol+4.4,zol+6.0); atras=suave(-Y,-3.2,-1.2)*suave(Z,143.2,145.2); cr=np.where(cab,np.maximum(cranio,atras),0)
pint=(lum<med.mean()*.72)&cab&((Z>zol+2.6)|((Y<4.8)&(Z>141)));  cr=np.maximum(cr,cv2.dilate(pint.astype(np.float32),np.ones((25,25))))
eh_or=np.zeros((N,N),bool); 
cr=(cv2.GaussianBlur((cr*cab).astype(np.float32),(0,0),9)/np.maximum(cv2.GaussianBlur(cab.astype(np.float32),(0,0),9),.05)*cab)[...,None]
def ruido(s,a): n=cv2.GaussianBlur(rng.standard_normal((N,N)).astype(np.float32),(0,0),s); return n/n.std()*a
fold=ruido(30,.035)+ruido(6,.02)+ruido(1.1,.035)
lisa=alvo*(1+fold[...,None]*np.array([.8,1,1.1]))
# baixa frequencia do rosto base (vermelho de nariz/bochecha), sem barba do Adam
col=tom(bF); col=col*(1-cr)+lisa*cr
mk=cab.astype(np.float32); lo=np.stack([cv2.GaussianBlur((col[...,i]*mk).astype(np.float32),(0,0),45) for i in range(3)],-1)/np.maximum(cv2.GaussianBlur(mk,(0,0),45),.01)[...,None]
lo=.35*lo+.65*alvo; foto=np.clip(lo*det,0,1)
# regiao dos olhos: base do jogo, mais uniforme
col=np.where(cab[...,None],col*.8+.2*lisa,col); rosto=col*(1-w)+foto*w
# sombra bem leve de cabelo raspado
hl=zol+6.1-.030*X**2; linha=suave(Z,hl-.5,hl+.7); lado=suave(-Y,-4.4,-3.2)*suave(Z,zol-1.2,zol+.6); nuca=suave(-Y,-.2,1.2)*suave(Z,145.0,147.0); rasp=np.where(cab,np.maximum.reduce([linha,lado,nuca]),0).astype(np.float32); rasp=cv2.GaussianBlur(rasp,(0,0),8)/np.maximum(cv2.GaussianBlur(cab.astype(np.float32),(0,0),8),.05)
pont=(rng.random((N,N))<.16).astype(np.float32); pont=cv2.GaussianBlur(pont,(0,0),.75); pont/=pont.max()
rosto=rosto*(1-(rasp*(.07+.20*pont))[...,None]*np.array([1,.97,.9]))
# sobrancelhas: fio a fio, seguindo os pontos
BR=[(107,55),(66,65),(105,52),(63,53),(70,46)]; Z2=cv2.resize
def uvde(x,z):
    r=(np.abs(X-x)<.3)&(np.abs(Z-z)<.3)&fr
    if not r.any(): return None
    yy,xx=np.where(r); k=np.argmin((X[r]-x)**2+(Z[r]-z)**2); return np.array([xx[k],yy[k]],float)
SS=2; tinta=np.zeros((N*SS//2,N*SS),np.float32)   # so a metade de cima da textura (rosto)
for lado in(1,-1):
    top=np.array([[C[a,0],C[a,2]] for a,_ in BR]); bot=np.array([[C[b,0],C[b,2]] for _,b in BR])
    if lado<0: top[:,0]=.1-top[:,0]; bot[:,0]=.1-bot[:,0]
    top[:,1]+=.34; bot[:,1]-=.10; tt=np.linspace(0,1,24); I=lambda a,t:np.array([np.interp(t,np.linspace(0,1,5),a[:,0]),np.interp(t,np.linspace(0,1,5),a[:,1])])
    gu=np.array([[uvde(*(I(bot,t)*(1-h)+I(top,t)*h)) for h in(0,.5,1)] for t in tt],float)   # t,h -> uv
    def pos(t,h):
        i=np.clip(t*23,0,22.999); a=int(i); fz=i-a; j=np.clip(h*2,0,1.999); b=int(j); fh=j-b
        return (gu[a,b]*(1-fz)+gu[a+1,b]*fz)*(1-fh)+(gu[a,b+1]*(1-fz)+gu[a+1,b+1]*fz)*fh
    for _ in range(1500):
        t=rng.random()**.9; esp=min(1,.62+t*2.2) if t<.6 else 1-(t-.6)/.4*.8; h=.5+(rng.random()-.5)*esp; 
        inc=.045+.03*rng.random(); dh=(.34*(1-t)-.10*t)*(1.1-h*.4); p0,p1=pos(t,h),pos(min(1,t+inc),np.clip(h+dh,0,1)); pm=(p0+p1)/2+rng.normal(0,.8,2)
        c=np.array([p0,pm,p1])*SS; cv2.polylines(tinta,[np.round(c*8).astype(np.int32)],False,float(.55+.45*rng.random()),1,cv2.LINE_AA,3)
tinta=cv2.resize(tinta,(N,N//2),interpolation=cv2.INTER_AREA); so=np.zeros((N,N),np.float32); so[:N//2]=np.clip(tinta*.95,0,1); so=np.clip(so*1.05+.62*cv2.GaussianBlur(so,(0,0),2.5),0,.975)[...,None]
rosto=rosto*(1-so)+lin(np.array([25,14,10])/255.)*so
def grava(b,t,nome,orig):
    im=np.dstack([np.clip(srgb(b),0,1),orig[...,3]]); im=(im*255+.5).astype('u1'); Image.fromarray(im[...,:3]).save(P+'out/'+nome+'.png'); return im
import os; os.makedirs(P+'out',exist_ok=True)
fora=~cab
dentes=np.zeros((N,N),bool); dentes[int(.66*N):, :]=1; dentes&=~(ok&(Z>156))     # boca, lingua, olhos: nao mexe
def final(b): r=np.where(cab[...,None]&~dentes[...,None],rosto,np.where((ok&~dentes)[...,None],tom(b),b)); return r
aro=lambda b:b
def borda(im):                                             # espalha a cor alem das ilhas (evita costura)
    im=im.astype(np.float32); m=(ok|dentes).astype(np.float32); o=im.copy(); mm=m.copy()
    for _ in range(4):
        k=cv2.blur(mm,(7,7)); c=cv2.blur(o*mm[...,None],(7,7))/np.maximum(k,1e-6)[...,None]; n=(mm==0)&(k>0); o[n]=c[n]; mm[n]=1
    return o
FD=grava(borda(final(bF)),tF,'face_D',iF); BD=grava(borda(final(bB)),tB,'body_D',iB); np.save(P+'out/face.npy',FD); np.save(P+'out/body.npy',BD)
nm=Tex(P+'C/Tough/Textures/T_Tough_Guy_Body_N').img(); z=nm.astype(np.float32); bl=cv2.GaussianBlur(z,(0,0),14); k=np.clip(cr*(rasp[...,None]>.3),0,1); k=cv2.GaussianBlur(k.astype(np.float32),(0,0),6).reshape(N,N,1); z=z*(1-k)+bl*k
Image.fromarray(np.clip(z,0,255).astype('u1')[...,:3]).save(P+'out/body_N.png')
Image.fromarray((np.concatenate([w,cr,rasp[...,None]],2)*255).astype('u1')[:800,:1100]).save('/tmp/m.png'); Image.fromarray(FD[:760,:1090,:3]).save('/tmp/f.png')
