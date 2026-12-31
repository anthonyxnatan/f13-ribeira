import numpy as np,pickle
import cabeca as K
P='/home/claude/roinha/'; p=K.pos+K.campo(K.pos); zo=K.C[K.OLHO_E+K.OLHO_D][:,2].mean(); XC=.05
def lat(y,z): q=p[(np.abs(p[:,1]-y)<.8)&(np.abs(p[:,2]-z)<.7)&(np.abs(p[:,0])<8.2)]; return np.abs(q[:,0]-XC).max()
def tubo(c,la,lb,sec=8,fecha=True):
    """c caminho; la,lb meio-eixos (vetores por ponto): secao retangular arredondada"""
    a=np.linspace(0,2*np.pi,sec,endpoint=False)+np.pi/sec; f=lambda v:np.sign(v)*np.abs(v)**.55; V=c[:,None]+f(np.cos(a))[None,:,None]*la[:,None]+f(np.sin(a))[None,:,None]*lb[:,None]
    n=len(c); T=[]
    for i in range(n if fecha else n-1):
        for j in range(sec): A,B=i*sec+j,i*sec+(j+1)%sec; C,D=((i+1)%n)*sec+j,((i+1)%n)*sec+(j+1)%sec; T+=[(A,B,C),(B,D,C)]
    if not fecha:
        for b in(0,(n-1)*sec): T+=[(b,b+k,b+k+1) if b==0 else (b,b+k+1,b+k) for k in range(1,sec-1)]
    return V.reshape(-1,3),np.array(T)
def plano(x): return 8.75-.030*(x-XC)**2                                     # curvatura da frente
LW,LH,CX,CZ=2.86,1.90,3.46,zo-.34
def aro(s,k=1,n=48):
    t=np.linspace(0,2*np.pi,n,endpoint=False); e=.52; cx,sx=np.cos(t),np.sin(t); u=np.sign(cx)*np.abs(cx)**e*LW*k; v=np.sign(sx)*np.abs(sx)**e*LH*k; v=np.where(v<0,v*(1),v); u=u*(1+.045*v/LH); x=XC+s*(CX+u); z=CZ+v+.10*u/LW; return np.c_[x,plano(x),z],u,v
fr=[];
for s in(1,-1):
    c,u,v=aro(s); rad=np.c_[s*u/LW,np.zeros(len(u)),v/LH]; rad/=np.linalg.norm(rad,axis=1,keepdims=True); esp=np.where(v>0,.30,.20)[:,None]
    fr.append(tubo(c,rad*esp,np.tile([0,.21,0],(len(c),1))))
x=np.linspace(-.78,.78,9)+XC; c=np.c_[x,plano(x)+.12,CZ+.62+.34*(1-((x-XC)/.78)**2)]; fr.append(tubo(c,np.tile([0,0,.27],(9,1)),np.tile([0,.16,0],(9,1)),fecha=False))
reb=[]
for s in(1,-1):
    x0=CX+LW+.10; ys=np.array([plano(XC+x0)+.02,7.55,6.6,5,3,1,-.6,-1.7,-2.5]); zt=CZ+LH*.62+np.array([0,.0,0,-.02,-.05,-.1,-.2,-.75,-1.6]); l=np.array([x0+.12]+[0]*8)
    for i in range(1,9): l[i]=max(lat(min(ys[i],6.2),zt[min(i,6)])+.19,0 if i>2 else x0+.22-.05*(i-1))
    l[1:]=np.maximum(l[1:],np.convolve(np.r_[l[1],l[1:],l[-1]],[.25,.5,.25],'valid')); c=np.c_[XC+s*l,ys,zt]; fr.append(tubo(c,np.tile([0,0,.31],(9,1)),np.tile([s*.13,0,0],(9,1)),fecha=False))
    cx=XC+s*(x0-.12); reb.append((np.array([[cx-.16,plano(cx)+.19,zt[0]+.02],[cx+.16,plano(cx)+.19,zt[0]+.02],[cx+.16,plano(cx)+.19,zt[0]+.13],[cx-.16,plano(cx)+.19,zt[0]+.13]]),np.array([(0,1,2),(0,2,3),(0,2,1),(0,3,2)])))
def une(L): 
    n=0;V=[];T=[]
    for v,t in L: V.append(v);T.append(t+n);n+=len(v)
    return np.concatenate(V),np.concatenate(T)
from roupa import normais
def pronto(L,uv,orienta=True):
    out=[]
    for v,t in L:
        if orienta:                       # normais para fora (convencao da malha do jogo)
            pass
        out.append((v,t))
    v,t=une(out); return dict(pos=v,t=t,uv=np.tile(np.array(uv,float),(len(v),1)))
A=pronto(fr,(.75,.75)); M=pronto(reb,(.75,.75)); le=[]
for s in(1,-1):
    c,_,_=aro(s,.97); m=c.mean(0); m[1]+=.02; le.append((np.r_[m[None],c],np.array([(0,i+1,(i+1)%48+1) for i in range(48)])))
Lt,Tt=une(le); LE=dict(pos=Lt,t=Tt,uv=np.c_[(Lt[:,0]+7)/14,(Lt[:,2]-CZ+3)/6])
pickle.dump([A,M,LE],open(P+'out/oculos_full.pkl','wb')); pickle.dump([A,M],open(P+'out/oculos.pkl','wb')); print('oculos tri',len(A['t']),'vert',len(A['pos']),'lente',len(Tt),'larg',np.ptp(A['pos'][:,0]))
