# base comum dos amigos: cabeca, corpo, tecidos, cabelo, acessorios (tudo no esqueleto do jogo)
import sys,os,types; sys.path[:0]=['/home/claude/roinha/am','/home/claude/roinha/dv','/home/claude/roinha']; os.chdir('/home/claude/roinha')
from roupa import *; import trimesh,cv2; from comp import ilhas
import sk2; from sk2 import tubo
F0=MT.lods[0]; tt=F0['idx'].reshape(-1,3); fn=np.cross(F0['pos'][tt[:,1]]-F0['pos'][tt[:,0]],F0['pos'][tt[:,2]]-F0['pos'][tt[:,0]]); SENT=float(np.sign(np.median(np.sign((fn*d8(F0['tz'][tt[:,0]])).sum(1))))); sk2.SENT=SENT
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); pi=np.pi
CFG=dict(
 cau=dict(vaga='Shelly',foto='35a7bf29',nome='Cau Whale',clip=2.6,gordo=1.85,oculos=(.50,2.95,1.80,'fosco'),cabelo='crespo',barba=True),
 gus=dict(vaga='Tough',foto='94e4d532',nome='GusGus',clip=1.2,gordo=0.,oculos=(.80,2.48,1.92,'preto'),cabelo='cacho'),
 caio=dict(vaga='Prep',foto='dcff229a',nome='Caio Limpurb',clip=1.2,gordo=0.,cabelo='curto',sorriso=True),
 novo=dict(vaga='Jock',foto='d30822e3',nome='Toni Troll',clip=1.3,gordo=0.,cabelo='baixo',musc=1.3),
 habo=dict(vaga='-',foto='656200b7',nome='Habo Man',clip=1.6,gordo=1.62,oculos=(.50,2.95,1.80,'fosco'),cabelo='afro',barba=True),
 luis=dict(vaga='Stoner',foto='ea7c6878',nome='Luis Labunda',clip=1.3,gordo=.55,cabelo='baixo'),
 binha=dict(vaga='Head',foto='e82b59da',nome='Son of Binha',clip=1.3,gordo=.0,cabelo='curto'))
def poe_extra(m,n):                                  # ajuste fino do rosto medido em ciclos (rosto_ciclo.py); o Maid Caio fica com o antigo
    f=P+f'am/extra_{n}.npz'
    if os.environ.get('MAID') or not os.path.exists(f): return
    from scipy.interpolate import RBFInterpolator as RB
    z=np.load(f); r=RB(z['c'],z['d'],kernel='linear',smoothing=float(z['s']),neighbors=60); a=m.campo
    def campo(p):
        p=np.asarray(p,float); q=a(p); w=sm(p[:,2],136.5,141.5)*sm(-np.abs(p[:,0]),-13,-10); k=w>0
        if k.any(): q[k]+=r(p[k])*w[k,None]
        return q
    m.campo=campo
def cabeca(n):
    s=open(P+'dv/dcab.py').read().replace("dv/lm_a.npy",f"am/lm_{n}_a.npy").replace("dv/lm_b.npy",f"am/lm_{n}_b.npy"); c=CFG[n]['clip']; s=s.replace('-1.2,1.2)',f'-{c},{c})'); 
    if n in('cau','binha','luis','habo'): s=s.replace('[0,0,-.42]','[0,0,-.55]')
    if n in('gus','caio'): s=s.replace('[0,0,-.42]','[0,0,-.30]')
    m=types.ModuleType('K_'+n); exec(compile(s,'dcab_'+n,'exec'),m.__dict__); m.musc=CFG[n].get('musc',0); poe_extra(m,n); return m
JA={n:i for i,(n,_) in enumerate(MT.bones)}
FI={}
for i,(n,q) in enumerate(MT.bones): FI.setdefault(q,[]).append(i)
def seg(n): 
    i=JA[n]; a=GT[i][:3,3]; pr={'upperarm':'lowerarm','lowerarm':'hand','thigh':'calf','calf':'foot','neck':'head'}; r,l=n.rsplit('_',1); b=GT[JA[pr[r]+'_'+l]][:3,3]; return a,b
EIX={}
for l in 'lr':
    for a,k in(('upperarm',.30),('lowerarm',.24),('thigh',.24),('calf',.20)):
        for x in(a,a+'_twist_01'): EIX[JA[x+'_'+l]]=(*seg(a+'_'+l),k)
TRO=[JA[x] for x in('pelvis','spine_01','spine_02','spine_03','clavicle_l','clavicle_r')]
def bolha(p,c,r): return np.exp(-(((p-np.array(c))/np.array(r))**2).sum(1))
def musculo(V,m):                                   # ombro, braco, peito, costas e trapezio mais fortes (cintura e pernas iguais)
    p=V['pos']; W=V['bw']/np.maximum(V['bw'].sum(1,keepdims=True),1); d=np.zeros_like(p); gs=lambda t,c,s:np.exp(-((t-c)/s)**2)
    for b,(a,c,k) in EIX.items():
        nm=MT.bones[b][0]
        if 'arm' not in nm: continue
        w=(W*(V['gb']==b)).sum(1); i=w>0
        if not i.any(): continue
        e=c-a; t=np.clip(((p[i]-a)@e)/(e@e),0,1); r=p[i]-(a+t[:,None]*e); f=nz(r)[:,1]
        if 'upper' in nm: q=.13+.17*gs(t,.52,.27)+.13*gs(t,.12,.2)+.07*np.maximum(f,0)*gs(t,.55,.2)+.06*np.maximum(-f,0)*gs(t,.42,.22)
        else: q=.10+.17*gs(t,.20,.24)-.05*sm(t,.7,1.)
        d[i]+=r*(q*w[i])[:,None]
    tr=(W*np.isin(V['gb'],TRO+[JA['neck_01']])).sum(1); y=p[:,1]
    for s in(1,-1):
        o=bolha(p,(s*18.5,-4.5,130),(6.5,7.5,6.5)); v=p-np.array([s*14.,-4.5,125.5]); d+=nz(v)*(1.55*o)[:,None]
        d[:,1]+=1.75*bolha(p,(s*8.2,9.5,123.5),(7.2,8,7.2))*sm(y,-1,5)*tr
        x_=bolha(p,(s*15.5,-4,119.5),(6,9,9.5))*tr; d[:,0]+=s*1.7*x_; d[:,1]-=.5*x_
        d[:,1]-=1.15*bolha(p,(s*8.5,-12,125),(6.5,8,10))*sm(-y,0,5)*tr
        tz=bolha(p,(s*8.,-5.5,137.5),(5.2,6,4.2)); d[:,2]+=1.35*tz; d[:,0]+=s*.3*tz
    n_=sm(p[:,2],136,140)*sm(-p[:,2],-147,-142)*sm(-np.abs(p[:,0]),-12,-8); d[:,0]+=.07*p[:,0]*n_
    return d*m
def forma(V,g,K=None):                              # deforma pele e roupa do mesmo jeito (cabeca + gordura)
    p=V['pos']; q=p.copy()
    if K is not None: q=q+K.campo(p)
    if K is not None and getattr(K,'musc',0): q=q+musculo(V,K.musc)
    if g>0:
        W=V['bw']/np.maximum(V['bw'].sum(1,keepdims=True),1); d=np.zeros_like(p)
        for b,(a,c,k) in EIX.items():
            w=(W*(V['gb']==b)).sum(1); i=w>0
            if i.any(): e=c-a; t=np.clip(((p[i]-a)@e)/(e@e),0,1.05); r=p[i]-(a+t[:,None]*e); d[i]+=r*(k*g*w[i])[:,None]
        wt=(W*np.isin(V['gb'],TRO)).sum(1); z=p[:,2]; bar=np.exp(-((z-99)/17.)**2); cen=np.exp(-((z-92)/24.)**2); y=p[:,1]
        d[:,0]+=wt*g*p[:,0]*(.16+.16*cen)*sm(-np.abs(p[:,0]),-26,-15); d[:,1]+=wt*g*(np.where(y>0,y*(.18+.55*bar),y*(.12+.16*cen)))
        s=np.exp(-((z-139)/7.5)**2)*sm(-np.abs(p[:,0]),-15,-10); d[:,0]+=g*.22*p[:,0]*s; d[:,1]+=g*.16*(p[:,1]+1.5)*s
        e=max(g-1.35,0)*2.                           # gordo mesmo: barriga caida, peito, pneus, papada
        if e>0:
            ax_=np.abs(p[:,0]); fr=sm(y,-1,6)
            d[:,1]+=e*wt*fr*(4.6*np.exp(-((z-98)/18.)**2)*np.exp(-(ax_/16.)**2)+2.2*sum(bolha(p,(s_*8.5,9,117.5),(6.5,9,5.5)) for s_ in(1,-1)))
            d[:,0]+=e*wt*np.sign(p[:,0])*2.4*np.exp(-((z-98)/15.)**2)*sm(ax_,5,13)
            d[:,1]-=e*wt*sm(-y,0,5)*2.2*np.exp(-((z-88)/10.)**2)
            pap=np.exp(-((z-140.2)/2.6)**2)*sm(y,-1,5)*sm(-ax_,-8,-3); d[:,1]+=e*1.5*pap; d[:,2]-=e*.6*pap
        q=q+d
        co=np.isin(np.take_along_axis(V['gb'],V['bw'].argmax(1)[:,None],1)[:,0],[JA[k] for k in('thigh_l','thigh_r','thigh_twist_01_l','thigh_twist_01_r')])&(np.abs(p[:,0])>1.); q[co,0]=np.sign(p[co,0])*np.maximum(np.abs(q[co,0]),.4)
        h=sm(-np.abs(z-145.5),-9.5,-3.5)*sm(-np.abs(p[:,0]),-14,-10); q[:,0]+=g*.075*p[:,0]*h; q[:,1]+=g*.02*(p[:,1]+1)*h
    return q
def aplica(V,g,K=None): return move(dict(V),forma(V,g,K))
# ---------- utilitarios de malha
exec(open(P+'dv/corpo.py').read().split("# ---- pecas de tecido do jogo")[0].split("def fatia")[1].join(["def fatia",""]))
def tangente(V):
    p,t,u=V['pos'],V['t'],V['uv'][:,0].astype(float); e1,e2=p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]; d1,d2=u[t[:,1]]-u[t[:,0]],u[t[:,2]]-u[t[:,0]]; r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; s=np.sign(np.where(np.abs(r)<1e-12,1,r))[:,None]; T=(e1*d2[:,1:2]-e2*d1[:,1:2])*s; B=(e2*d1[:,:1]-e1*d2[:,:1])*s; o=np.zeros_like(p); b=np.zeros_like(p)
    for k in range(3): np.add.at(o,t[:,k],T); np.add.at(b,t[:,k],B)
    n=V['n']; o=nz(o-n*(o*n).sum(1,keepdims=True)+1e-7); V['tn']=o; V['sg']=np.where((np.cross(n,o)*b).sum(1)>=0,255,0).astype('u1'); return V
def vira(V):
    p,t=V['pos'],V['t'].copy(); f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); m=(f*V['n'][t].mean(1)).sum(1)*SENT<0; t[m]=t[m][:,::-1]; V['t']=t; return V
def malha_(p,n,t,u): return dict(pos=np.asarray(p,float),n=nz(np.asarray(n,float)),tn=np.zeros((len(p),3)),sg=np.full(len(p),255,'u1'),uv=np.repeat(np.broadcast_to(np.asarray(u,np.float32),(len(p),2))[:,None],2,1).copy(),t=np.asarray(t,int))
def peso(V,ref=None,osso=None):
    if osso is not None: n=len(V['pos']); V['gb']=np.zeros((n,4),'u1'); V['gb'][:,0]=osso; V['bw']=np.zeros((n,4),'u1'); V['bw'][:,0]=255; return V
    i=cKDTree(ref['pos']).query(V['pos'])[1]; V['gb']=ref['gb'][i].copy(); V['bw']=ref['bw'][i].copy(); return V
def grade(P_,U_,fecha=False,fora=None):
    a,b=P_.shape[:2]; di=np.gradient(P_,axis=0); dj=np.gradient(P_,axis=1)
    if fecha: dj=np.roll(P_,-1,1)-np.roll(P_,1,1); dj[:,0]=P_[:,1]-P_[:,-2]; dj[:,-1]=dj[:,0]
    n=np.cross(dj,di); i,j=np.meshgrid(np.arange(a-1),np.arange(b-1),indexing='ij'); k=(i*b+j).ravel(); T=np.r_[np.c_[k,k+1,k+b],np.c_[k+1,k+b+1,k+b]]; V=malha_(P_.reshape(-1,3),n.reshape(-1,3),T,U_.reshape(-1,2) if np.ndim(U_)>1 else U_)
    if fora is not None: V['n']*=np.sign(((V['pos']-fora)*V['n']).sum())
    return vira(V)
def dupla(V,e=.2): W={k:v.copy() for k,v in V.items()}; W['n']=-W['n']; W['pos']=W['pos']+W['n']*e; W['t']=W['t'][:,::-1]; return junta(V,W)
J_=lambda V:{k:V[k] for k in('pos','n','tn','sg','uv','gb','bw','t')}
def setu(V,u): V['uv']=np.repeat(np.asarray(u,np.float32)[:,None],2,1); return V
def casca(C,sel,off,it=10,uvz=None):                # tecido solto feito em cima do corpo
    t=C['t']; V=corta(C,sel); V=alisa(V,np.ones(len(V['pos'])),it); n=SENT*normais(V['pos'],V['t']); q=V['pos']+n*off(V['pos'],n)[:,None]; V['pos']=q; V['n']=SENT*normais(q,V['t']); return V
SW=lambda i,j:np.array([.885+.03*i,.735+.03*j])    # amostras de cor solida: (0,0)=armacao (1,0)=metal (2,0)=sola/branco (3,0)=mostrador ...
# ---------- cabeca: raio ate a pele
class Cabeca:
    def __init__(s,n):
        s.K=K=cabeca(n); s.g=CFG[n]['gordo']; B=K.B; V=dict(pos=B['pos'].astype(float),gb=B['gb'],bw=B['bw']); s.hp=forma(V,s.g,K); t=B['idx'].reshape(-1,3); s.t=t; m=s.hp[t][:,:,2].mean(1)>136; s.HT=trimesh.Trimesh(s.hp,t[m],process=False); s.C0=np.array([.05,-1.3,152.5]); s.zol=K.C[K.OLHO_E+K.OLHO_D][:,2].mean(); s.topo=s.hp[:,2].max()
    def pele(s,o,d):
        l,ir,_=s.HT.ray.intersects_location(o,-d,multiple_hits=True); pt=np.full((len(o),3),np.nan); best=np.full(len(o),1e9)
        for q,r in zip(l,ir):
            v=np.linalg.norm(q-o[r]); 
            if v<best[r]: best[r]=v; pt[r]=q
        return pt
    def de_fora(s,D): return s.pele(s.C0+D*40,D)
def mechas(S,D,comp,raio,esp,voltas,n,sec,rng,U,puxa=(0,0,.25),caos=.35):
    L=[]
    for s,d,c0,r0,e0 in zip(S,D,comp,raio,esp):
        eixo=nz((d+np.array(puxa)+rng.normal(0,caos,3))[None])[0]; tt=np.linspace(0,1,n); a=nz(np.cross(eixo,[.3,.8,.5])[None])[0]; b=np.cross(eixo,a); f=rng.uniform(0,6.28); vt=rng.uniform(*voltas); rr=r0*np.clip(tt*3,.25,1)
        c=s-d*.2+eixo*c0*tt[:,None]+a*(np.cos(f+tt*vt*6.28)*rr)[:,None]+b*(np.sin(f+tt*vt*6.28)*rr)[:,None]; e=e0*np.clip((1.15-tt)*4,.2,1); v,nn,t,u,g=tubo(c,e,e,sec,cima=np.tile(eixo,(n,1))); L.append((v,nn,t,u,g))
    k=0; P_,N_,T_,U_=[],[],[],[]
    for v,nn,t,u,g in L: P_.append(v);N_.append(nn);T_.append(t+k);U_.append(u);k+=len(v)
    U=np.array(U); return peso(vira(malha_(np.concatenate(P_),np.concatenate(N_),np.concatenate(T_),U[:2]+np.concatenate(U_)*(U[2:]-U[:2]))),osso=JA['head'])
UC=(.875,.30,.925,.40)
def dirs(rng,n,ok):
    D=[]
    while len(D)<n:
        d=rng.normal(size=3); d/=np.linalg.norm(d)
        if ok(d): D.append(d)
    return np.array(D)
def cabelo(H,tipo):
    rng=np.random.default_rng(11); L=[]
    if tipo=='crespo':                               # black power curto + barba cheia
        zl=H.zol; D=dirs(rng,3200,lambda d:d[2]>-.55); S=H.de_fora(D); x,y,z=S.T; hl=zl+5.0-.055*np.maximum(np.abs(x)-3.0,0)**2; ok=~np.isnan(x)&(((y>1.5)&(z>hl))|((y<=1.5)&(z>zl+1.9))|((y<-2.6)&(z>zl-5.5)))&~((np.abs(x)>7.4)&(y>-3.6)&(y<3)&(z<zl+2.4)); S,D=S[ok][:1650],D[ok][:1650]; m=len(S)
        L.append(mechas(S,D,rng.uniform(.9,1.6,m),rng.uniform(.28,.42,m),np.full(m,.24),(1.,1.7),7,3,rng,UC))
        q,fi=trimesh.sample.sample_surface(H.HT,26000,seed=3); nn=SENT*H.HT.face_normals[fi]; nn*=np.sign((nn*(q-H.C0)).sum(1))[:,None]; x,y,z=q.T; ax=np.abs(x); CC=forma(dict(pos=H.K.C.astype(float),gb=np.zeros((468,1),int)+JA['head'],bw=np.ones((468,1))),H.g,H.K); W=[]
        for l in([127,234,93,132,58,172,136,150,149,176,148,152],[356,454,323,361,288,397,365,379,378,400,377,152]): c=CC[l]; W+=[np.r_[c[i]*(1-t)+c[i+1]*t,(i+t)/11] for i in range(11) for t in(0,.25,.5,.75)]
        W=np.array(W); dd,ii=cKDTree(W[:,:3]).query(q); fr=W[ii,3]; jaw=(dd<np.interp(fr,[0,.2,.55,.8,1],[1.0,1.7,1.9,1.35,1.0]))&~((z>zl-10)&(ax<4.2)&(y>6.5)); S,D=q[jaw][:1050],nn[jaw][:1050]; m=len(S); print('barba',jaw.sum())
        L.append(mechas(S,D,rng.uniform(.6,1.25,m),rng.uniform(.18,.30,m),np.full(m,.13),(.8,1.4),5,3,rng,UC,puxa=(0,.1,-.35),caos=.45))
    if tipo=='afro':                                 # black power redondo (com miolo) + barba cheia e larga
        zl=H.zol
        def reg(S): x,y,z=S.T; hl=zl+5.15-.085*np.maximum(np.abs(x)-2.6,0)**2; d=np.where(y>1.5,z-hl,np.where(y<-2.6,z-(zl-5.8),z-(zl+1.7))); d=np.where((np.abs(x)>7.2)&(y>-3.8)&(y<3),np.minimum(d,z-(zl+2.2)),d); return np.where(np.isnan(x),-9,d)
        vol=lambda S,D,d:1.9*sm(d,-.1,2.8)*(.75+.35*np.clip(D[:,2],0,1)+.25*np.clip(-D[:,1],0,1))
        e=trimesh.creation.icosphere(4,1.); D=np.array(e.vertices); S=H.de_fora(D); d=reg(S); S=np.nan_to_num(S); f=np.array(e.faces); f=f[(d[f]>.55).all(1)]; u,i=np.unique(f,return_inverse=True); f=i.reshape(-1,3); q=S[u]+D[u]*(vol(S,D,d)[u]-.30)[:,None]; L.append(peso(vira(malha_(q,D[u],f,UC[:2])),osso=JA['head']))
        D=dirs(rng,5200,lambda d:d[2]>-.6); S=H.de_fora(D); d=reg(S); ok=d>-.1; S,D,d=S[ok][:1650],D[ok][:1650],d[ok][:1650]; m=len(S); L.append(mechas(S+D*(vol(S,D,d)-.15)[:,None],D,rng.uniform(.75,1.35,m)*(.75+.25*sm(d,0,2)),rng.uniform(.28,.44,m),np.full(m,.27),(1.,1.7),5,3,rng,UC)); print("afro",m)
        q,fi=trimesh.sample.sample_surface(H.HT,32000,seed=3); nn=SENT*H.HT.face_normals[fi]; nn*=np.sign((nn*(q-H.C0)).sum(1))[:,None]; x,y,z=q.T; ax=np.abs(x); CC=forma(dict(pos=H.K.C.astype(float),gb=np.zeros((468,1),int)+JA['head'],bw=np.ones((468,1))),H.g,H.K); W=[]
        for l in([127,234,93,132,58,172,136,150,149,176,148,152],[356,454,323,361,288,397,365,379,378,400,377,152]): c=CC[l]; W+=[np.r_[c[i]*(1-t)+c[i+1]*t,(i+t)/11] for i in range(11) for t in(0,.25,.5,.75)]
        W=np.array(W); dd,ii=cKDTree(W[:,:3]).query(q); fr=W[ii,3]; lim=np.interp(fr,[0,.2,.45,.7,.85,1],[1.3,2.0,2.7,2.9,3.0,2.9]); jaw=(dd<lim*rng.uniform(.82,1.05,len(q)))&~(((ax/5.4)**2+((z-(zl-6.0))/4.3)**2<1)&(y>2.)); S,D=q[jaw][:1200],nn[jaw][:1200]; m=len(S); print('barba',jaw.sum()); k=1-.45*np.clip(dd[jaw][:1200]/lim[jaw][:1200],0,1)
        L.append(mechas(S,D,rng.uniform(.8,1.5,m)*k,rng.uniform(.18,.30,m),np.full(m,.17),(.8,1.4),4,3,rng,UC,puxa=(0,.1,-.35),caos=.45))
    if tipo=='baixo':                                # cabelo bem curto com textura em cima, lados quase raspados
        zl=H.zol; D=dirs(rng,5200,lambda d:d[2]>.1); S=H.de_fora(D); x,y,z=S.T; hl=zl+5.75-.010*x**2; ok=~np.isnan(x)&(z>np.where(y>1.5,hl+.15,zl+3.2+1.5*sm(y,-4,1))); S,D=S[ok][:2500],D[ok][:2500]; m=len(S); c=.12+.7*sm(S[:,2],zl+3.6,zl+7.6)
        L.append(mechas(S,D,c*rng.uniform(.8,1.15,m),rng.uniform(.10,.17,m),np.full(m,.17),(.5,.9),4,3,rng,UC,puxa=(0,.35,.0),caos=.4))
    if tipo=='cacho':                                # cabelo cacheado castanho, volume em cima
        zl=H.zol; D=dirs(rng,2600,lambda d:d[2]>-.45); S=H.de_fora(D); x,y,z=S.T; hl=zl+5.2-.03*x**2; ok=~np.isnan(x)&(((y>2)&(z>hl))|((y<=2)&(z>zl+2.2))|((y<-2.8)&(z>zl-5.8)))&~((np.abs(x)>7.2)&(y>-3.6)&(y<3)&(z<zl+2.6)); S,D=S[ok][:700],D[ok][:700]; m=len(S); cima=sm(S[:,2],zl+2.5,zl+6.5); vol=.9+2.0*cima
        L.append(mechas(S,D,vol*rng.uniform(.8,1.25,m),.30+.42*cima*rng.uniform(.8,1.2,m),.17+.05*cima,(1.,1.7),10,4,rng,UC,puxa=(0,.18,.15),caos=.55))
        e=trimesh.creation.icosphere(1,1.); v=np.array(e.vertices)
        for s,d,o in zip(S[::4],D[::4],vol[::4]):
            if o>2.: L.append(peso(vira(malha_(v*(.62+.20*o+rng.normal(0,.08,(len(v),1)))+s+d*o*.18,v,np.array(e.faces),UC[:2])),osso=JA['head']))
    return junta(*L) if L else None
def oculos(H,e,LW,LH):
    s=open(P+'oculos.py').read().split("pickle.dump")[0].replace("import cabeca as K","from __main__ import _K as K") ; import __main__; __main__._K=H.K; s=s.replace("LW,LH,CX,CZ=2.86,1.90,3.46,zo-.34",f"LW,LH,CX,CZ={LW},{LH},{LW+.56},zo-.30").replace("e=.52",f"e={e}"); s=s.replace("p=K.pos+K.campo(K.pos)","p=_P"); d={'_P':H.hp}; s=s.replace("np.where(v>0,.30,.20)","np.where(v>0,.23,.18)") if e>.6 else s; exec(compile(s,'oc','exec'),d); L=[]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for V,u in((d['A'],SW(0,0)),(d['M'],SW(1,0))):
        p,t=V['pos'],V['t'].copy(); ed=np.r_[t[:,[0,1]],t[:,[1,2]]]; _,c=connected_components(coo_matrix((np.ones(len(ed)),(ed[:,0],ed[:,1])),shape=(len(p),)*2),False); f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
        for k in np.unique(c):
            m=c[t[:,0]]==k; 
            if (p[t[m,0]]*f[m]).sum()<0: t[m]=t[m][:,::-1]
        f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); n=np.zeros_like(p)
        for k in range(3): np.add.at(n,t[:,k],f)
        L.append(peso(vira(malha_(p,n,t,u)),osso=JA['head']))
    return junta(*L)
UB=(.875,.42,.995,.70)
def bone(H):                                         # bone de aba curva
    zl=H.zol; az=np.linspace(-pi,pi,49); f=np.cos(az); zb=zl+4.6*sm(f,-.2,.75)+1.2*(1-sm(f,-.2,.75)); C=np.array([.05,-1.0,zl+2.2]); P_=[]
    ne=14
    R=np.zeros((ne,49)); el0=np.arctan2(zb-C[2],8.8); els=np.stack([el0+(pi/2*.985-el0)*k/(ne-1) for k in range(ne)])
    for k in range(ne): D=np.c_[np.sin(az)*np.cos(els[k]),np.cos(az)*np.cos(els[k]),np.sin(els[k])]; q=H.pele(C+D*40,D); R[k]=np.linalg.norm(q-C,axis=1)
    for j in range(49): 
        b=np.isnan(R[:,j]); R[b,j]=np.interp(np.where(b)[0],np.where(~b)[0],R[~b,j]) if b.any() else R[b,j]
    R=np.minimum(R,np.median(R,1)[:,None]*1.10); R=cv2.GaussianBlur(np.concatenate([R[:,:-1]]*3,1).astype(np.float32),(0,0),1.6)[:,48:97]; k=np.linspace(0,1,ne)[:,None]; R=R+.75+.75*np.sin(k*pi*.9)
    D=np.stack([np.sin(az)*np.cos(els),np.cos(az)*np.cos(els),np.sin(els)],-1); P_=C+D*R[...,None]; U=np.stack(np.broadcast_arrays(UB[0]+(UB[2]-UB[0])*(az[None]+pi)/(2*pi),UB[1]+.16*(1-k)),-1); dome=grade(P_,U,True,C); L=[dupla(peso(dome,osso=JA['head']),.25)]
    a=np.linspace(-.98,.98,25); rim=np.stack([np.interp(a,az,P_[0][:,c]) for c in range(3)],1); s=np.linspace(0,1,9)[:,None]; av=7.4*np.sqrt(np.clip(1-(a/1.02)**4,0,1)); Q=rim[None]+np.stack([np.sin(a)*1.0*s*np.ones_like(s),av[None]*s,(-.55*s**1.5-(np.abs(a)/.98)**2*3.3*s**.8+.35*np.sin(s*pi))*(av[None]/7.4)],-1); Q[0]-=np.array([0,.5,0]); V=grade(Q,np.stack(np.broadcast_arrays(UB[0]+(UB[2]-UB[0])*(a[None]+1)/2,UB[1]+.17+.10*s),-1)); V['n']*=np.sign(V['n'][:,2].mean()); L.append(dupla(peso(vira(V),osso=JA['head']),.32))
    c=Q[-1]; v,n,t,u,_=tubo(c-[0,.05,.12],.22,.22,5); L.append(peso(vira(malha_(v,n,t,(UB[0]+.02,UB[1]+.26))),osso=JA['head'])); e=trimesh.creation.icosphere(1,.55); L.append(peso(vira(malha_(np.array(e.vertices)*[1,1,.6]+P_[-1].mean(0)+[0,0,.12],e.vertices,e.faces,(UB[0]+.01,UB[1]+.01))),osso=JA['head']))
    return junta(*L)
def corrente(H,C):                                   # corrente fina no pescoco
    az=np.linspace(-pi,pi,57)[:-1]; o=np.c_[np.sin(az)*30,-1.5+np.cos(az)*30,140.3-3.0*sm(np.cos(az),-.4,1)+.9*sm(-np.cos(az),.2,1)]; d=np.c_[np.sin(az),np.cos(az),0*az]; q=np.full((56,3),np.nan); T=trimesh.Trimesh(C['pos'],C['t'],process=False); l,ir,_=T.ray.intersects_location(o,-d); b=np.full(56,1e9)
    for a,r in zip(l,ir):
        v=np.linalg.norm(a-o[r]); 
        if v<b[r]: b[r]=v; q[r]=a
    q=q[~np.isnan(q[:,0])]; q=.5*q+.25*np.roll(q,1,0)+.25*np.roll(q,-1,0); dd=nz((q-[0,-1.5,0])*[1,1,0]); q=q+dd*.22; v,n,t,u,_=tubo(q+np.c_[0*q[:,0],0*q[:,0],.10*(-1.)**np.arange(len(q))],.115,.155,5,True); return peso(vira(malha_(v,n,t,SW(1,0))),C)
def pulso(C,lado,larg,r,u,frac=.94):                 # argola no punho (relogio, pulseira)
    a,b=seg('lowerarm_'+lado); c=a+(b-a)*frac; e=nz((b-a)[None])[0]; x=nz(np.cross(e,[0,1,0.])[None])[0]; y=np.cross(x,e); q=C['pos']-c; h=q@e; k=(np.abs(h)<1.6)&(np.linalg.norm(q-h[:,None]*e,axis=1)<9); th=np.linspace(0,2*pi,29); qa=np.c_[q[k]@x,q[k]@y]; from scipy.spatial import ConvexHull; Hh=qa[ConvexHull(qa).vertices]; cc=Hh.mean(0); R=[]
    for t in th: d=np.array([np.cos(t),np.sin(t)]); R.append(((Hh-cc)@d).max())
    R=np.array(R)+r; P_=np.stack([c+e*s*larg+x*(cc[0]+np.cos(th)*(R+o))[:,None]+y*(cc[1]+np.sin(th)*(R+o))[:,None] for s,o in((-1,-.2),(-.9,.12),(.9,.12),(1,-.2))]); V=peso(grade(P_,np.asarray(u,np.float32),True,c),C); return V,(c,e,x,y,cc,R)
