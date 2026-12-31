# skin do desenho: blusa verde com a bandeira, calca verde, tenis preto listrado, cabelo cacheado dos lados e bigode
from roupa import *; import cabeca as K; from rast import rast; from tex import Tex
rng=np.random.default_rng(7); HEAD=51
m=SKM(P+'C/Shelly/Meshes/Clothing_Default/Shelly_Clothing_Default')
UV={}                                               # paginas do atlas: (u0,v0,u1,v1)
def blusa():
    W=peca(m,1,lambda L,t,c:np.isin(c,[0,3547])&~((L['uv'][t,0].mean(1)[:,0]<.048)))
    p=W['pos'].copy(); fr=(p[:,1]>2)&(np.abs(p[:,0])<2.3)&(p[:,2]<133); rf=(p[:,1]>5)&(np.abs(p[:,0])>2.1)&(np.abs(p[:,0])<4.5); kd=cKDTree(np.c_[p[rf][:,2],p[rf][:,0]*.15]); d,i=kd.query(np.c_[p[fr][:,2],p[fr][:,0]*.15],k=10); w=1/(d+.4)**2; y=(p[rf][i,1]*w).sum(1)/w.sum(1); n=(W['n'][rf][i]*w[...,None]).sum(1); n[:,0]=0
    dy=p[fr,1]-y; low=np.clip((121.5-p[fr,2])/3,0,1); tira=(W['uv'][fr,0,0]>.94); p[np.where(fr)[0],1]=np.where(dy<-.9,p[fr,1],p[fr,1]*(1-low)+low*(y+np.where(tira,.10,.02)))
    k=np.where(fr)[0][dy>=-.9]; N=W['n'].copy(); q=(low[dy>=-.9])[:,None]; N[k]=nz(N[k]*(1-q)+nz(n[dy>=-.9])*q); W['pos']=p; W['n']=N; return W
def vira(p): return normais
def borda(W):
    t=W['t']; _,w=np.unique(W['pos'].round(2),axis=0,return_inverse=True); w=w.ravel(); T=w[t]; e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; q=np.sort(e,1); u,c=np.unique(q,axis=0,return_counts=True); b=u[c==1]; P0=np.zeros((w.max()+1,3)); P0[w]=W['pos']; ad={}
    for i,j in b: ad.setdefault(i,[]).append(j); ad.setdefault(j,[]).append(i)
    vis=set(); best=[]
    for s in ad:
        if s in vis or len(ad[s])!=2: continue
        c=[s]; vis.add(s); x=s
        while True:
            nx=[j for j in ad[x] if j not in vis]
            if not nx: break
            x=nx[0]; vis.add(x); c.append(x)
        q=P0[c]
        if q[:,2].min()>112 and np.ptp(q[:,1])>12 and len(c)>len(best): best=c
    return P0[best]
def tubo(c,ra,rb,sec=6,fecha=False,cima=None):
    n=len(c); tg=np.gradient(c,axis=0) if not fecha else np.roll(c,-1,0)-np.roll(c,1,0); tg=nz(tg); up=np.tile([0,0,1.],(n,1)) if cima is None else cima; a=nz(np.cross(tg,up)+1e-6); b=np.cross(a,tg); an=np.linspace(0,2*np.pi,sec,endpoint=False); ra=np.broadcast_to(ra,n)[:,None,None]; rb=np.broadcast_to(rb,n)[:,None,None]
    o=np.cos(an)[None,:,None]*a[:,None]*ra+np.sin(an)[None,:,None]*b[:,None]*rb; V=c[:,None]+o; nn=nz((np.cos(an)[None,:,None]*a[:,None]/ra+np.sin(an)[None,:,None]*b[:,None]/rb).reshape(-1,3)); i,j=np.meshgrid(np.arange(n if fecha else n-1),np.arange(sec),indexing='ij'); i,j=i.ravel(),j.ravel(); i2=(i+1)%n; j2=(j+1)%sec
    T=np.r_[np.c_[i*sec+j,i*sec+j2,i2*sec+j],np.c_[i*sec+j2,i2*sec+j2,i2*sec+j]]; u=np.c_[np.tile(np.arange(sec)/sec,n),np.repeat(np.arange(n)/n,sec)]; return V.reshape(-1,3),nn,T,u,np.repeat(tg,sec,0)
SENT=None
def pronto(L,pag,gb=None,bw=None):
    P_,N_,T_,U_,G_=[],[],[],[],[]; k=0
    for v,n,t,u,g in L:
        f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); t=np.where((((f*n[t[:,0]]).sum(1)*SENT)<0)[:,None],t[:,::-1],t); P_.append(v);N_.append(n);T_.append(t+k);U_.append(u);G_.append(g);k+=len(v)
    p=np.concatenate(P_); u=np.concatenate(U_); u=np.array(pag[:2])+u*(np.array(pag[2:])-pag[:2]); nv=len(p)
    if gb is None: gb=np.zeros((nv,4),'u1'); gb[:,0]=HEAD; bw=np.zeros((nv,4),'u1'); bw[:,0]=255
    return dict(pos=p,n=np.concatenate(N_),tn=nz(np.concatenate(G_)+1e-6),sg=np.full(nv,255,'u1'),uv=np.repeat(u[:,None],2,1),gb=gb,bw=bw,t=np.concatenate(T_))
import trimesh
hp=K.pos+K.campo(K.pos); ht=K.B['idx'].reshape(-1,3); sel=(hp[ht][:,:,2].mean(1)>140); HT=trimesh.Trimesh(hp,ht[sel],process=False)
def pele_em(o,d):                                  # raio de fora para dentro: ponto e normal da pele
    l,ir,it=HT.ray.intersects_location(o,-d,multiple_hits=True); pt=np.full((len(o),3),np.nan); best=np.full(len(o),1e9)
    for q,r in zip(l,ir):
        s=np.linalg.norm(q-o[r]); 
        if s<best[r]: best[r]=s; pt[r]=q
    return pt
C0=np.array([.05,-1.5,152.5])
def cabelo():
    L=[]; topo=hp[:,2].max(); print('topo',topo)
    # regiao do cabelo: laterais (tufos enormes) e faixa atras; careca no meio
    pts=[]
    while len(pts)<500:
        az=rng.uniform(-np.pi,np.pi); el=rng.uniform(-.35,1.05); d=np.array([np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)])   # az=0 frente
        lado=abs(d[0]); atras=d[1]<-.25
        ok=(lado>.60 and d[1]<.52 and d[2]<.80 and (d[2]>-.12 or d[1]<-.05) and not(d[2]<.10 and d[1]>.02)) or (atras and -.30<d[2]<.42)
        if ok: pts.append(d)
    D=np.array(pts); S0=pele_em(C0+D*40,D); g=~np.isnan(S0[:,0]); D,S0=D[g],S0[g]
    vol=.9+3.3*np.clip((np.abs(D[:,0])-.45)/.4,0,1)*np.clip((D[:,2]+.45)/.5,.45,1)      # quanto sai da cabeca
    for d,s,v in zip(D,S0,vol):
        eixo=nz((d*np.array([1.25,.9,.75])+np.array([0,0,.30])+rng.normal(0,.35,3))[None])[0]; comp=v*rng.uniform(.75,1.2)+.8; r=rng.uniform(.42,.72); vt=rng.uniform(1.2,1.9); n=11; tt=np.linspace(0,1,n); a=nz(np.cross(eixo,[.3,.8,.5])[None])[0]; b=np.cross(eixo,a); f=rng.uniform(0,6.28); rr=r*np.clip(tt*3,.25,1)
        c=s-d*.25+eixo*comp*tt[:,None]+a*(np.cos(f+tt*vt*6.28)*rr)[:,None]+b*(np.sin(f+tt*vt*6.28)*rr)[:,None]; e=.27*np.clip((1.12-tt)*4,.12,1); L.append(tubo(c,e,e,4,cima=np.tile(eixo,(n,1))))
    # miolo escuro para nao aparecer pele entre os cachos
    for s,d,v in zip(S0[::4],D[::4],vol[::4]):
        for k in(.12,.5): 
            c=s+d*v*k; e=trimesh.creation.icosphere(1,.80+.12*v); L.append((e.vertices*(1+rng.normal(0,.12,(len(e.vertices),1)))+c,np.array(e.vertex_normals),np.array(e.faces),np.tile([.02,.02],(len(e.vertices),1)),np.tile([1.,0,0],(len(e.vertices),1))))
    return pronto(L,UV['cab'])
def raspado():                                     # cabelo nascendo no meio da cabeca raspada
    L=[]; k=0; D=[]
    while len(D)<4200:
        d=rng.normal(size=3); d/=np.linalg.norm(d)
        if d[2]>.42 and d[1]<.72 and abs(d[0])<.80: D.append(d)
    D=np.array(D); s=pele_em(C0+D*40,D); g=~np.isnan(s[:,0]); s,D=s[g],D[g]; lim=s[:,1]<6.2-(155.5-np.minimum(s[:,2],155.5))*0; s,D=s[lim],D[lim]; n=len(s); a=nz(np.cross(D,rng.normal(size=(n,3)))); e=nz(D*.5+np.array([0,.5,0])+rng.normal(0,.3,(n,3))); V=np.stack([s-a*.05-D*.02,s+a*.05-D*.02,s+e*.19],1).reshape(-1,3); T=np.arange(3*n).reshape(-1,3); T=np.r_[T,T[:,::-1]]
    r=pronto([],UV['cab']) if 0 else dict(pos=V,n=np.repeat(D,3,0),tn=np.repeat(a,3,0),sg=np.full(3*n,255,'u1'),uv=np.tile(np.array([UV['cab'][0]+.003,UV['cab'][1]+.003]),(3*n,2,1)),t=T); r['gb']=np.zeros((3*n,4),'u1'); r['gb'][:,0]=HEAD; r['bw']=np.zeros((3*n,4),'u1'); r['bw'][:,0]=255; return r
def bigode():
    # labio superior/nariz: acha pela ponta do nariz
    f=hp[(np.abs(hp[:,0])<.6)&(hp[:,1]>6)&(hp[:,2]>143)&(hp[:,2]<156)]; nariz=f[np.argmax(f[:,1])]; print('nariz',nariz); L=[]
    for s in(1,-1):
        for j in range(7):
            n=26; t=np.linspace(0,1,n); x=s*(.25+4.1*t); z=nariz[2]-1.45-.15*j*0+(j-3)*.13*(1-.6*t)-1.55*t**1.5+.28*np.sin(t*15+j*.35)*np.clip(t*4,0,1)*(1-.3*t); o=np.c_[x+.05,np.full(n,30.),z]; q=pele_em(o,np.tile([0,1.,0],(n,1))); y=q[:,1]; y=np.where(np.isnan(y),np.nanmin(y),y); y=np.convolve(np.pad(y,2,'edge'),np.ones(5)/5,'valid'); c=np.c_[o[:,0],y+.10+.10*np.sin(j*1.3)**2+.05*np.sin(t*15),z]; r=.24*np.clip((1.04-t)*3.2,.12,1)*np.clip(.6+t*3,0,1); L.append(tubo(c,r,r*.9,6,cima=np.tile([0,1.,0],(n,1))))
    return pronto(L,UV['cab'])
def tenis():
    V=peca(MT,2); u=V['uv'][:,0]; c=u[V['t']].mean(1); out=np.full(len(u),-1); PG=[((.78,.03,1.001,.2),(.575,.515)),((.49,.49,.72,.66),(.785,.515)),((.29,.70,.47,.82),(.575,.67)),((.75,.89,.935,1.001),(.79,.67)),((.29,.81,.445,.88),(.575,.80)),((.35,.87,.5,.94),(.74,.80)),((.14,.10,.21,.16),(.575,.88)),((.40,.09,.48,.155),(.66,.88))]; nu=u.copy()
    for k,((a,b,e,d),(x,y)) in enumerate(PG): w=(u[:,0]>=a)&(u[:,0]<=e)&(u[:,1]>=b)&(u[:,1]<=d)&(out<0); out[w]=k; nu[w]=u[w]-np.float32([a,b])+np.float32([x,y])
    print('tenis sem pagina',(out<0).sum(),u[out<0][:3]); V['uv']=np.repeat(nu[:,None],2,1); V['orig']=u; return V,PG
def cru(k=1): return {a:b for a,b in k.items() if a!='orig'}
def tudo():
    global SENT
    F=MT.lods[0]; tt=F['idx'].reshape(-1,3); fn=np.cross(F['pos'][tt[:,1]]-F['pos'][tt[:,0]],F['pos'][tt[:,2]]-F['pos'][tt[:,0]]); SENT=np.sign(np.median(np.sign((fn*d8(F['tz'][tt[:,0]])).sum(1))))
    UV['cab']=(.92,.90,.99,.985); UV['gola']=(.84,.90,.90,.985)
    W=blusa(); laco=borda(peca(m,1,lambda L,t,c:(c==0)&~((L['uv'][t,0].mean(1)[:,0]<.048)))); print('gola',len(laco),laco.min(0),laco.max(0)); c=laco.copy()
    for _ in range(2): c=.5*c+.25*(np.roll(c,1,0)+np.roll(c,-1,0))
    v=tubo(c,.42,.42,6,True); kd=cKDTree(W['pos']); i=kd.query(v[0])[1]; G=pronto([v],UV['gola'],W['gb'][i].copy(),W['bw'][i].copy())
    # frente da blusa ganha pagina propria (projecao plana) para a estampa ficar nitida
    t=W['t']; ff=(W['pos'][t][:,:,1].min(1)>2.5)&(np.abs(W['pos'][t][:,:,0]).max(1)<15)&(W['n'][t].mean(1)[:,1]>.25)&(W['pos'][t][:,:,2].max(1)<133); A_=corta({**W,'orig':W['uv'][:,0].copy()},ff); B_=corta({**W,'orig':W['uv'][:,0].copy()},~ff); q=A_['pos']; A_['uv']=np.repeat(np.c_[.005+(q[:,0]+15)/30*.345,.505+(133-q[:,2])/52*.49][:,None],2,1)
    PT=peca(m,0); PT['orig']=PT['uv'][:,0].copy(); PT['uv']=np.repeat(np.c_[.36+PT['orig'][:,0]/.81*.20,.505+(PT['orig'][:,1]-.505)*1.0][:,None],2,1); 
    T,PG=tenis(); return A_,B_,G,PT,T,cabelo(),raspado(),bigode(),PG
if __name__=='__main__':
    R=tudo(); pickle.dump(R,open(P+'out/skin2.pkl','wb')); print([(len(x['pos']),len(x['t'])) for x in R[:8]])
