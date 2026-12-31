# Senhor Davila: geometria completa no esqueleto do Jason 3 (corpo num arquivo, chapeu no lugar da mascara)
from base import *
from scipy.spatial import ConvexHull
import sk2; from sk2 import tubo
F=MT.lods[0]; tt=F['idx'].reshape(-1,3); fn=np.cross(F['pos'][tt[:,1]]-F['pos'][tt[:,0]],F['pos'][tt[:,2]]-F['pos'][tt[:,0]]); SENT=np.sign(np.median(np.sign((fn*d8(F['tz'][tt[:,0]])).sum(1)))); sk2.SENT=SENT
rng=np.random.default_rng(21); sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def tangente(V):                                   # tangente na direcao +u
    p,t,u=V['pos'],V['t'],V['uv'][:,0].astype(float); e1,e2=p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]; d1,d2=u[t[:,1]]-u[t[:,0]],u[t[:,2]]-u[t[:,0]]; r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; r=np.where(np.abs(r)<1e-12,1e-12,r); T=(e1*d2[:,1:2]-e2*d1[:,1:2])*np.sign(r)[:,None]; B=(e2*d1[:,:1]-e1*d2[:,:1])*np.sign(r)[:,None]; o=np.zeros_like(p); b=np.zeros_like(p)
    for k in range(3): np.add.at(o,t[:,k],T); np.add.at(b,t[:,k],B)
    n=V['n']; o=nz(o-n*(o*n).sum(1,keepdims=True)+1e-7); s=((np.cross(n,o)*b).sum(1)); V['tn']=o; V['sg']=np.where(s*REFS>=0,255,0).astype('u1'); return V
def _refs():
    V=peca(MT,1); u=V['uv'][:,0].astype(float); p,t=V['pos'],V['t']; e1,e2=p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]; d1,d2=u[t[:,1]]-u[t[:,0]],u[t[:,2]]-u[t[:,0]]; r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; B=(e2*d1[:,:1]-e1*d2[:,:1])*np.sign(r)[:,None]; i=t[:,0]; s=np.sign((np.cross(V['n'][i],V['tn'][i])*B).sum(1)); return float(np.sign(np.median(s*np.where(V['sg'][i]>127,1,-1))))
REFS=_refs()
def vira(V):                                       # triangulos no sentido do jogo, conforme a normal
    p,t=V['pos'],V['t']; f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); m=(f*V['n'][t].mean(1)).sum(1)*SENT<0; t=t.copy(); t[m]=t[m][:,::-1]; V['t']=t; return V
def cola_peso(V,ref):
    kd=cKDTree(ref['pos']); i=kd.query(V['pos'])[1]; V['gb']=ref['gb'][i].copy(); V['bw']=ref['bw'][i].copy(); return V
def malha_(p,n,t,u): return dict(pos=p,n=nz(n),tn=np.zeros_like(p),sg=np.full(len(p),255,'u1'),uv=np.repeat(np.asarray(u,float)[:,None],2,1),t=t)
def grade(P_,U_,fecha=False,virar=False):          # P_ [i,j,3] superficie; normais por diferenca
    a,b=P_.shape[:2]; di=np.gradient(P_,axis=0); dj=np.gradient(P_,axis=1)
    if fecha: dj=np.roll(P_,-1,1)-np.roll(P_,1,1); dj[:,0]=P_[:,1]-P_[:,-2]; dj[:,-1]=dj[:,0]
    n=np.cross(dj,di)*(-1 if virar else 1); i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij'); k=(i*b+j).ravel(); T=np.r_[np.c_[k,k+1,k+b],np.c_[k+1,k+b+1,k+b]]; return malha_(P_.reshape(-1,3),n.reshape(-1,3),T,U_.reshape(-1,2))
def dupla(V,e=.25):                                # tecido com avesso
    if 'bw' not in V: V=cola_peso(V,refc)
    W={k:v.copy() for k,v in V.items()}; W['n']=-W['n']; W['pos']=W['pos']+W['n']*e; return junta(V,W)
def J_(V): return {k:V[k] for k in('pos','n','tn','sg','uv','gb','bw','t')}
def fatia(V,f):                                    # corta a malha exatamente em f=0 (fica f>0)
    f=np.asarray(f,float); f=np.where(np.abs(f)<1e-4,1e-4,f); pos=f>0; t=V['t']; c=pos[t].sum(1); T=[t[c==3]]; novo={}; A_,B_,S_=[],[],[]; n0=len(f)
    def e(a,b):
        k=(min(a,b),max(a,b))
        if k not in novo: a,b=k; novo[k]=n0+len(A_); A_.append(a); B_.append(b); S_.append(f[a]/(f[a]-f[b]))
        return novo[k]
    L=[]
    for a in t[(c==1)|(c==2)]:
        p=pos[a]; 
        if p.sum()==1: i=int(np.argmax(p)); x,y,z=a[i],a[(i+1)%3],a[(i+2)%3]; L.append((x,e(x,y),e(x,z)))
        else: i=int(np.argmin(p)); x,y,z=a[i],a[(i+1)%3],a[(i+2)%3]; u,v=e(x,y),e(x,z); L+=[(y,z,u),(z,v,u)]
    o={}
    for k,v in V.items():
        if k=='t': continue
        if not A_: o[k]=v; continue
        s=np.array(S_).reshape((-1,)+(1,)*(v.ndim-1)); a,b=v[A_],v[B_]; w=(a*(1-s)+b*s) if v.dtype.kind=='f' else np.where(s<.5,a,b); o[k]=np.concatenate([v,w.astype(v.dtype)])
    o['n']=nz(o['n']); o['tn']=nz(o['tn']); return corta({**o,'t':np.concatenate(T+[np.array(L).reshape(-1,3).astype(int)])},slice(None))
# ---- pecas de tecido do jogo
SH='Shelly/Meshes/Clothing_Default/Shelly_Clothing_Default'; col=lambda L,t:L['uv'][t,0].mean(1)[:,0]<.048
corpo=pega('Tough/Meshes/Body/Tough_Body',0); eh=np.zeros(1); C0=corpo['pos'].copy(); corpo['pos']=C0+K.campo(C0); mov=corpo['pos']-C0; n0=normais(C0,corpo['t']); n1=normais(corpo['pos'],corpo['t']); corpo['n']=gira(corpo['n'],n0,n1); corpo=leva(corpo)
blusa=leva(pega(SH,1,lambda L,t,c:(c==0)&~col(L,t))); gola=leva(pega(SH,1,lambda L,t,c:(c==0)&col(L,t))); calca=leva(pega(SH,0)); bota=leva(pega('Head/Meshes/Clothing_Default/Head_Clothing_Default',2))
p=corpo['pos']; Zc=GJ[51][2,3]
def raio_casco(pts,z,az,h=2.5,ct=None):            # raio do casco convexo na altura z
    q=pts[np.abs(pts[:,2]-z)<h][:,:2]; H=q[ConvexHull(q).vertices]; ct=np.array([0,0.]) if ct is None else ct; H=H-ct; d=np.c_[np.sin(az),np.cos(az)]; a,b=H,np.roll(H,-1,0); r=np.zeros(len(az))
    for x,y in zip(a,b):
        e=y-x; den=d[:,0]*e[1]-d[:,1]*e[0]; s=np.where(np.abs(den)>1e-9,(x[0]*e[1]-x[1]*e[0])/np.where(np.abs(den)>1e-9,den,1),-1); w=np.where(np.abs(den)>1e-9,(x[0]*d[:,1]-x[1]*d[:,0])/np.where(np.abs(den)>1e-9,den,1),-1); r=np.where((s>0)&(w>=-1e-6)&(w<=1+1e-6),np.maximum(r,s),r)
    return r
# colete: feito em cima do corpo, para ficar justo como na foto
t=corpo['t']; pm=p[t].mean(1); dom=np.take_along_axis(corpo['gb'],corpo['bw'].argmax(1)[:,None],1)[:,0]; tr=np.isin(dom,[0,1,2,3,4,5,27,49,52,59,6,28,26,48]); 
k=(pm[:,2]>108)&(pm[:,2]<175)&(np.abs(pm[:,0])<27)&(np.isin(dom,[0,1,2,3,4,5,27,49,50,52,59,6,28,26,48])[t].all(1)); col_=corta(corpo,k)
m=(col_['pos'][:,2]<166).astype(float); col_=alisa(col_,m,16); nn=SENT*normais(col_['pos'],col_['t']); q=col_['pos']+nn*(1.75-.75*sm(col_['pos'][:,2],160,166)+.5*sm(-col_['pos'][:,2],-150,-128))[:,None]; q[:,1]+=.3*np.sin(q[:,2]*.55+np.abs(q[:,0])*.35)*sm(-q[:,2],-150,-135)*(q[:,1]>0); col_=move(col_,q); col_['n']=SENT*normais(q,col_['t'])
cava=lambda z:np.interp(z,[108,138,142,147,152,158,164,172],[27,27,24,19.6,17.2,16.2,16.0,16.0]); borda_=cava(col_['pos'][:,2])-np.abs(col_['pos'][:,0]); col_['cava']=borda_[:,None].astype(float); col_=fatia(col_,borda_)
z=col_['pos'][:,2]; x=np.abs(col_['pos'][:,0]); col_=fatia(col_,np.where(col_['pos'][:,1]>0,np.minimum(164.0+.62*np.maximum(x-1.2,0),167.5),171.5)-z)
# camisa verde: mangas bufantes ate dentro do colete
bt=blusa['pos'][blusa['t']].mean(1); camisa=corta(blusa,np.abs(bt[:,0])>9)
q=camisa['pos'].copy(); w=sm(np.abs(q[:,0]),26,18); ref=cKDTree(col_['pos']); d,i=ref.query(q); den=((q-col_['pos'][i])*col_['n'][i]).sum(1); q-=col_['n'][i]*(np.maximum(den+.55,0)*w*(d<10))[:,None]; camisa=move(camisa,q); cx=np.abs(camisa['pos'][:,0]); cz=camisa['pos'][:,2]; camisa=fatia(camisa,cx-np.where(cz>137,cava(cz)-1.6,24)) if 0 else fatia(camisa,cx-(cava(np.maximum(cz,143))-1.6))
# gola larga e pontuda
q=gola['pos'].copy(); c=np.array([0,-1.5]); fr=sm(q[:,1],2,9); q[:,0]*=1-.10*fr; ant=q.copy(); baixa=sm(-q[:,2],-170,-160)*sm(q[:,1],3,9); q[:,2]-=baixa*2.2; q[:,0]+=np.sign(q[:,0])*baixa*1.3; d,i=ref.query(q); den=((q-col_['pos'][i])*col_['n'][i]).sum(1); f=np.maximum(.75-den,0)*(d<6); q+=col_['n'][i]*f[:,None]; gola=move(gola,q); gola=fatia(gola,gola['pos'][:,2]-161.5+np.where(gola['pos'][:,1]<3,9,0)+1.1*np.maximum(np.abs(gola['pos'][:,0])-11,0))
def colar():
    alto=junta(J_(col_),J_(camisa)); kd=cKDTree(alto['pos']); G=np.array([[13,2.6,9.4,166.2,7.8,14.5,151.5],[24,4.2,9.0,167.2,12.2,13.5,154.5],[42,6.2,7.4,169.0,15.6,10.5,161.0],[70,7.6,3.6,171.0,16.6,4.5,168.0],[110,7.8,-3.5,173.2,14.5,-5.5,171.0],[150,4.8,-8.2,174.0,8.2,-13.0,167.5],[180,0,-9.4,174.2,0,-15.0,166.0]]); az=np.linspace(13,180,40); I=np.array([np.interp(az,G[:,0],G[:,k]) for k in range(1,7)]).T; ker=np.ones(5)/5; J=I.copy()
    for k in range(6): J[:,k]=np.convolve(np.pad(I[:,k],2,'edge'),ker,'valid')
    J[:3]=I[:3]; a,b=J[:,:3],J[:,3:]; tt=np.r_[-.25,0,np.linspace(.2,1,9)]; P_=[]
    for t in tt:
        if t<=0: q=a+[0,0,1.0*(t+.25)/.25-2.6*(-t)/.25]; 
        else: q=a*(1-t)+b*t+np.array([0,0,1.])*(1.0*(1-t))
        if t>.1:
            for _ in range(3): d,i=kd.query(q,k=4); w=1/(d+.3); w/=w.sum(1,keepdims=True); c=(alto['pos'][i]*w[...,None]).sum(1); n=nz((alto['n'][i]*w[...,None]).sum(1)); den=((q-c)*n).sum(1); q=q+n*(np.maximum(.75-den,0) if t<.7 else np.maximum(.8-den,-.5))[:,None]
        P_.append(q)
    P_=np.array(P_); kk=np.hanning(9)[1:-1]; kk/=kk.sum(); P_[2:]=np.stack([np.stack([np.convolve(np.pad(P_[i,:,c],3,'edge'),kk,'valid') for c in range(3)],1) for i in range(2,len(P_))]); L=[]
    for s in(1,-1):
        Q=P_*np.array([s,1,1]); g=np.stack(np.broadcast_arrays((az[None]-13)/167*.96+.02 if s>0 else (az[None]-13)/167*.96+.02,np.clip(tt,-.25,1)[:,None]*.36+.1+(0 if s>0 else .5)),-1); V=grade(Q,g); ref_=np.array([0,-1.5,150]); V['n']*=np.sign((V['n'][-len(az):]*(np.array([0,0.0,1.])+nz(V['pos'][-len(az):]-ref_))).sum()); L.append(dupla(cola_peso(vira(V),alto),.22))
    return junta(*L)
gola=colar(); gola=vira(gola)
# calca cargo por dentro do cano da bota
q=calca['pos'].copy(); lad=np.sign(q[:,0]); qx=np.abs(q[:,0]); aj=1.4*sm(q[:,2],50,58)*sm(-q[:,2],-88,-84)*sm(qx,17.5,19.5); q[:,0]+=lad*aj*1.0; q+=calca['n']*(.35*np.sin(q[:,2]*.5+q[:,1]*.4)*sm(-q[:,2],-75,-50))[:,None]; calca=move(calca,q); calca=corta(calca,calca['pos'][calca['t']][:,:,2].min(1)>33)
corpo_q=np.r_[calca['pos'],col_['pos']]
def anel(zf,off,az0,az1,na,nz_,U,ref,pts=None,fecha=False,ct=None):
    az=np.linspace(az0,az1,na); t=np.linspace(0,1,nz_); P_=np.zeros((nz_,na,3)); pts=corpo_q if pts is None else pts; zs={}
    Z=np.array([zf(az,x) for x in t]); lo,hi=Z.min(),Z.max(); zz=np.arange(lo-1,hi+2,1.); R=np.array([raio_casco(pts,z,az,3,ct) for z in zz]); R=np.array([np.convolve(np.pad(r,6,'wrap' if fecha else 'edge'),np.hanning(9)/np.hanning(9).sum(),'same')[6:-6] for r in R]); cc=np.zeros(2) if ct is None else ct
    for a in range(nz_):
        x=(Z[a]-zz[0]); i=np.clip(x.astype(int),0,len(zz)-2); f=x-i; r=R[i,np.arange(na)]*(1-f)+R[i+1,np.arange(na)]*f+off(az,t[a]); P_[a]=np.c_[cc[0]+np.sin(az)*r,cc[1]+np.cos(az)*r,Z[a]]
    u=np.linspace(0,1,na); g=np.stack(np.broadcast_arrays(U[0]+(U[2]-U[0])*u[None],U[1]+(U[3]-U[1])*t[:,None]),-1); V=grade(P_,g,fecha); cen=np.r_[cc,0]; s=np.sign(((V['pos']-cen)[:,:2]*V['n'][:,:2]).sum()); V['n']*=s; return cola_peso(V,ref)
pi=np.pi; refc=junta(J_(calca),J_(col_))
# saia do colete: longa do lado esquerdo dele, aberta na frente
hem=lambda az:np.interp(az,[-.10,.05,.9,1.6,2.6,3.6,4.6,5.6,6.10],[84.5,84,84,85.5,90,96,101,104,106])
saia=anel(lambda az,t:119+(hem(az)-119)*t,lambda az,t:.9+2.6*t*t*(1-.85*sm(az,2.9,3.8))+.55*np.sin(az*9+1)*t+.3*np.sin(az*17)*t,.02,5.9,110,16,(.02,.52,.60,.70),refc); saia=dupla(saia)
# faixa roxa
baix=lambda az:np.interp(np.mod(az+pi,2*pi)-pi,[-pi,-2.2,-1.3,-.5,-.1,.4,1,2,pi],[108,103,99.5,103,108,111.5,112.5,112,108])
rug=lambda az,t:.42*np.sin(t*21+az*1.6+1.2*np.sin(az*2.3))+.22*np.sin(t*43-az*2.6)
faixa=anel(lambda az,t:134.2+.8*np.sin(az*2)+(baix(az)-134.2)*t,lambda az,t:2.6+rug(az,t)-1.9*(np.abs(t-.5)*2)**8,-pi,pi,150,30,(.02,.72,.60,.86),refc,fecha=True)
cinto=anel(lambda az,t:129.2-.9*np.cos(az)*0-11*t,lambda az,t:3.75-0*t-.55*(np.abs(t-.5)*2)**10,-pi,pi,120,8,(.02,.88,.60,.95),refc,fecha=True)
for V in(faixa,cinto): pass
# fivela, tachas e botoes
def caixa(c,ax,ay,az_,U):
    s=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],float); fs=[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; P_,N_,T=[],[],[]
    for f in fs:
        q=c+s[list(f)]@np.array([ax,ay,az_]); n=q.mean(0)-c; b=len(P_)*4; P_.append(q); N_.append(np.tile(n/np.linalg.norm(n),(4,1))); T+=[(b,b+1,b+2),(b,b+2,b+3)]
    P_=np.concatenate(P_); return malha_(P_,np.concatenate(N_),np.array(T),np.tile(np.array(U),(len(P_),1)))
MET=(.95,.95); cp=cinto['pos']; 
def noc(x,z,e):                                    # ponto na superficie do cinto/colete, frente
    q=e['pos']; m=q[:,1]>0; k=cKDTree(q[m][:,[0,2]]); i=k.query([x,z],k=4)[1]; return q[m][i,1].mean(),nz(e['n'][m][i].mean(0)[None])[0]
bx=4.2; y,n=noc(bx,123.7,cinto); ex=nz(np.cross([0,0,1.],n)[None])[0]*-1; ez=np.array([0,0,1.]); c=np.array([bx,y+.95,123.9]); fv=[]
for a,b,la,lb in((-3.7,0,.8,6.9),(3.7,0,.8,6.9),(0,6.3,4.5,.8),(0,-6.3,4.5,.8)): fv.append(caixa(c+ex*a+ez*b,ex*la,n*.55,ez*lb,MET))
fv.append(caixa(c+ex*-1.6+n*.35,ex*2.2,n*.28,ez*.34,MET))
import trimesh; es=trimesh.creation.icosphere(1,1.)
def bola(c,r,U,ach=None,n=None): 
    v=np.array(es.vertices)*r; 
    if ach is not None: v=v-(v@n)[:,None]*n*(1-ach)
    return malha_(v+c,np.array(es.vertices),np.array(es.faces),np.tile(np.array(U,float),(len(v),1)))
for z in(158.6,152.6,146.6,140.6,135.6): y,n=noc(.9,z,col_); fv.append(bola(np.array([.9,y+.15,z]),.82,MET,.55,n))
fv=[cola_peso(vira(V),refc) for V in fv]; ferro=junta(*fv)
# no e pontas da faixa
def fita(c,larg,U,on=.5,fase=0.,esp=.35):          # fita caindo pelo caminho c
    m,k=len(c),13; s=np.linspace(-1,1,k); tt=np.linspace(0,1,m); L=np.interp(tt,np.linspace(0,1,len(larg)),larg); P_=np.zeros((m,k,3))
    for i in range(m): P_[i]=c[i]+np.c_[s*L[i],on*np.cos(s*7+fase+tt[i]*2.2)*(.5+tt[i])+.2*np.sin(s*15+fase),np.zeros(k)]
    P_[-1,:,2]+=rng.uniform(-1.6,.5,k); P_[-1,::2,2]-=1.0
    g=np.stack(np.broadcast_arrays(U[0]+(U[2]-U[0])*(s[None]+1)/2,U[1]+(U[3]-U[1])*tt[:,None]),-1); V=grade(P_,g); V['n']*=np.sign(V['n'][:,1].mean()); return dupla(V,esp)
def cam(x0,x1,z0,z1,folga,m=22):
    z=np.linspace(z0,z1,m); x=np.linspace(x0,x1,m)+.6*np.sin(np.linspace(0,5,m)); y=[]
    for a,b in zip(x,z): q=corpo_q[(np.abs(corpo_q[:,2]-b)<2.5)&(np.abs(corpo_q[:,0]-a)<4)]; y.append(q[:,1].max())
    y=np.maximum.accumulate(np.array(y)[::-1])[::-1]; y=np.convolve(np.pad(y,3,'edge'),np.ones(7)/7,'valid'); return np.c_[x,y+folga,z]
nx=-3.6; pt=[fita(cam(nx-.6,nx-5.4,111,74,3.6),[2.0,3.0,3.9,4.3],(.62,.52,.74,.95),.55,.3),fita(cam(nx+1.0,nx+1.6,111,67.5,4.6),[1.8,2.8,3.6,3.9],(.76,.52,.88,.95),.5,1.7)]
yk=pt[0]['pos'][:,1].max(); yk=noc(nx,112.5,faixa)[0]; no=[]
for (dx,dz),r,sc in(((0,0),3.1,(1.0,.72,1.05)),((-2.6,1.6),2.2,(1.4,.7,.8)),((2.6,1.7),2.1,(1.4,.7,.8))):
    e=trimesh.creation.icosphere(3,1.); v=np.array(e.vertices); v=v*(1+.06*np.sin(v[:,0]*9+v[:,2]*5)+.05*np.sin(v[:,2]*13))[:,None]*r*np.array(sc)+np.array([nx+dx,yk+1.6,112.3+dz]); no.append(malha_(v,normais(v,np.array(e.faces)),np.array(e.faces),np.c_[.63+.10*(np.array(e.vertices)[:,0]+1)/2,.56+.10*(np.array(e.vertices)[:,2]+1)/2]))
panos=[cola_peso(vira(V),refc) for V in pt+no]
# canos e dobras das botas
cal=calca['pos']; canos=[]
for s in(1,-1):
    pl=corpo['pos'][(corpo['pos'][:,0]*s>0)&(corpo['pos'][:,2]<60)]; pa=np.r_[pl,cal[(cal[:,0]*s>0)&(cal[:,2]<60)]]
    bt_=bota['pos'][(bota['pos'][:,0]*s>0)&(bota['pos'][:,2]>16)]
    def rg(z0,z1,off,U,na,nn_,rp,pts):
        zs=np.linspace(z0,z1,nn_); az=np.linspace(0,2*pi,na); P_=np.zeros((nn_,na,3))
        for i,z in enumerate(zs):
            q=pts[np.abs(pts[:,2]-z)<3][:,:2]; ct=(q.min(0)+q.max(0))/2; r=raio_casco(pts,z,az,3,ct); r=np.convolve(np.pad(r[:-1],8,'wrap'),np.hanning(11)/np.hanning(11).sum(),'same')[8:-8]; r=np.r_[r,r[0]]; r=r+off(az,i/(nn_-1)); P_[i]=np.c_[ct[0]+np.sin(az)*r,ct[1]+np.cos(az)*r,np.full(na,z)]
        P_=np.array([np.convolve(P_[:,j,0],[1],'same') for j in range(na)]) if 0 else P_
        u=np.linspace(0,1,na); g=np.stack(np.broadcast_arrays(U[0]+(U[2]-U[0])*u[None],U[1]+(U[3]-U[1])*np.linspace(0,1,nn_)[:,None]),-1); V=grade(P_,g,True); cen=np.r_[P_[...,:2].reshape(-1,2).mean(0),0]; V['n']*=np.sign(((V['pos']-cen)[:,:2]*V['n'][:,:2]).sum()); return cola_peso(vira(V),rp)
    so=np.r_[pl,bt_]; ux=.0 if s>0 else .16
    canos.append(rg(44,18,lambda az,t:1.15+.45*np.sin(t*17+az*1.3+s)*np.sin(t*3.1)+.25*np.sin(t*31-az*2),(.68+ux,.02,.82+ux,.20),44,22,junta(J_(corpo)),so))
    ex_=rg(47.5,33.5,lambda az,t:2.7+1.6*t+.25*np.sin(az*3+s)*t,(.68+ux,.22,.82+ux,.32),44,8,junta(J_(calca)),pa); inn=rg(33.6,47.4,lambda az,t:2.2+1.3*(1-t)+.25*np.sin(az*3+s)*(1-t),(.68+ux,.22,.82+ux,.32),44,8,junta(J_(calca)),pa); inn['n']*=-1; inn=vira(inn); topo=rg(47.5,47.2,lambda az,t:2.75-2.6*t,(.68+ux,.22,.82+ux,.235),44,3,junta(J_(calca)),pa); topo['n'][:]=(0,0,1); topo=vira(topo); canos+=[ex_,inn,topo]
# ---- chapeu
Q0=np.array([0,-1.2,193.0]); 
def chapeu(na=57,m=20,leve=False):
    W,PK=22.5,6.2; x=np.linspace(-W,W,na); ax=np.abs(x)/W; zb=Q0[2]+.6-6.6*ax**1.7; yf=13.6*(1-ax**2.2)**.75; yb=-15.2*(1-ax**2.2)**.75; pk=Q0[2]+14.6
    rid=np.where(np.abs(x)>PK,zb+(pk-zb)*np.clip((W-np.abs(x))/(W-PK),0,1)**.93,pk); frente=np.where(np.abs(x)<PK,pk-3.0*np.clip(np.cos(np.clip(x/PK,-1,1)*pi/2),0,1)**.8,rid); R2=10.2; tras=np.where(np.abs(x)<R2,np.minimum(rid,Q0[2]+6.4+7.8*np.clip(np.abs(x)/R2,0,1)**3.2),rid)
    yr=2.2-2.0*ax; tt=np.linspace(0,1,m); P1=np.zeros((m,na,3)); P2=P1.copy()
    for i,t in enumerate(tt):
        bo=np.sin(t*pi)*1.7*(1-ax**3); P1[i]=np.c_[x*(1-.02*t),yf*(1-t)+(yr+2.6*(1-ax))*t+bo,zb*(1-t)+frente*t]; P2[i]=np.c_[x*(1-.02*t),yb*(1-t)+(np.where(np.abs(x)<R2,-9.5*(1-(np.abs(x)/R2)**3),0)+yr-1.0*(1-ax))*t-bo,zb*(1-t)+tras*t]
    g=lambda U:np.stack(np.broadcast_arrays(U[0]+(U[2]-U[0])*(x[None]/W+1)/2,U[3]+(U[1]-U[3])*tt[:,None]),-1); f=grade(P1,g((.02,.02,.98,.36))); f['n']*=np.sign(f['n'][:,1].mean()); b=grade(P2,g((.02,.38,.98,.70))); b['n']*=-np.sign(b['n'][:,1].mean()); L=[f,b]
    for V in(f,b): w={k:v.copy() for k,v in V.items()}; w['n']=-w['n']; w['pos']=w['pos']+w['n']*.55; w['uv'][:,:,1]=.99-(w['uv'][:,:,1]%.36)*.6; L.append(w)
    # aba por baixo ate a cabeca
    k=len(x); az=np.r_[np.c_[x,yf,zb],np.c_[x,yb,zb][::-1][1:-1]]; az=np.r_[az,az[:1]]; an=np.arctan2(az[:,0],az[:,1]-Q0[1]); inn=np.c_[np.sin(an)*10.0,Q0[1]+np.cos(an)*12.0,np.full(len(an),Q0[2]-.2)]; P3=np.stack([az*(1-s)+inn*s for s in np.linspace(0,1,8 if not leve else 3)]); U3=np.stack(np.broadcast_arrays(np.linspace(.02,.98,len(an))[None],np.linspace(.72,.80,8 if not leve else 3)[:,None]),-1); u=grade(P3,U3,True); u['n']*=-np.sign(u['n'][:,2].mean()); L.append(u)
    e=trimesh.creation.icosphere(2 if leve else 3,1.); v=np.array(e.vertices)*np.array([10.8,12.6,13.0])+Q0+[0,0,-.5]; c=malha_(v,np.array(e.vertices),np.array(e.faces),np.c_[.3+.2*np.array(e.vertices)[:,0],.9+.05*np.array(e.vertices)[:,1]]); fc=v[c['t']][:,:,2].min(1)>Q0[2]-1.2; c=corta(c,fc); L.append(c)
    # debrum grosso nas bordas
    r1=np.c_[P1[-1]]; r2=P2[-1]; bx_=np.c_[x,yf,zb]
    for q,r in((r1,.62),(r2,.62),(bx_,.5),(np.c_[x,yb,zb],.5)):
        v,n,t,uu,g_=tubo(q,r,r,4 if leve else 6); L.append(malha_(v,n,t,np.c_[.02+.96*uu[:,1],.965+.02*uu[:,0]]))
    H=junta(*[{**vira(V),'gb':np.tile(np.array([[HEAD_,0,0,0]],'u1'),(len(V['pos']),1)),'bw':np.tile(np.array([[255,0,0,0]],'u1'),(len(V['pos']),1))} for V in L]); return tangente(H)
HEAD_=51
EY=SKM(P+'C/Tough/Meshes/Body/Tough_Face'); ie=[i for i,x in enumerate(EY.mats) if 'eye_inst' in x[0].lower()]; print([x[0] for x in EY.mats],ie)
def olhos():
    L=EY.lods[0]; s=[s for s in L['sec'] if s['mat'] in ie][0]; q=slice(s['v0'],s['v0']+s['nv']); H=GT[51]; R,T=H[:3,:3],H[:3,3]; V=dict(pos=L['pos'][q].astype(float)@R.T+T,n=d8(L['tz'][q])@R.T,tn=d8(L['tx'][q])@R.T,sg=L['tz'][q][:,3].copy(),uv=L['uv'][q].copy(),t=L['idx'][s['i0']:s['i0']+3*s['nt']].reshape(-1,3)-s['v0']); n=len(V['pos']); V['gb']=np.tile(np.array([[51,0,0,0]],'u1'),(n,1)); V['bw']=np.tile(np.array([[255,0,0,0]],'u1'),(n,1)); return leva(V)
if __name__=='__main__':
    out=dict(corpo=corpo,colete=col_,camisa=camisa,gola=gola,calca=calca,bota=bota,saia=saia,faixa=vira(faixa),cinto=vira(cinto),ferro=ferro,panos=junta(*panos),canos=junta(*canos),mov=mov); bp=corpo['pos'][corpo['t']].mean(1); out['corpo']=corta({**corpo,'orig':C0,'nu':C0+mov},((bp[:,2]>np.where(bp[:,1]>1,155,167))&(np.abs(bp[:,0])<11.5)&~((bp[:,2]<163.5)&(np.abs(bp[:,0])>8)))|(np.abs(bp[:,0])>70)); del out['mov']; out['saia']=vira(out['saia']); out['chapeu']=chapeu(); out['prop']=chapeu(41,11,True); out['olhos']=olhos(); pickle.dump(out,open(P+'dv/geo.pkl','wb')); print({k:(len(v['pos']),len(v['t'])) for k,v in out.items()},'REFS',REFS,SENT)
