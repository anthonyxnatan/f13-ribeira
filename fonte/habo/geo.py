# Habo Man: regata suja de barra rasgada, bermuda azul rasgada e chinelo de dedo, modelado no corpo dos monitores e levado para o tamanho do Jason
import sys; sys.path[:0]=['/home/claude/roinha/mh','/home/claude/roinha/am']
from roupas import *
C,H,g=corpo_('habo')
# ombro: a dobra entre o pescoco gordo e o braco e alisada (aqui a regata deixa ver)
p0=C['pos'].copy(); w=sm(np.abs(p0[:,0]),7.5,10.5)*sm(-np.abs(p0[:,0]),-36,-28)*sm(p0[:,2],124,130); C=alisa(C,w,60); mv=np.linalg.norm(C['pos']-p0,axis=1)>.02; nn=SENT*normais(C['pos'],C['t']); C['n']=C['n'].copy(); C['n'][mv]=nn[mv]; print('ombro',mv.sum(),np.linalg.norm(C['pos']-p0,axis=1).max().round(2)); rs=np.random.default_rng(8)
def dentes(a,k,semente):                             # rasgo: pontas irregulares em volta do corpo (a em voltas 0..1)
    r=np.random.default_rng(semente); x=np.sort(r.uniform(0,1,k)); y=r.uniform(-1,1,k)*np.where(np.arange(k)%2,1,-1).clip(-.8,1); y=np.where(np.arange(k)%2,np.abs(y),-np.abs(y)*.9); xx=np.r_[x-1,x,x+1]; yy=np.r_[y,y,y]; f=np.interp(np.mod(a,1),xx,yy); return f+.22*np.interp(np.mod(a*3.1,1),xx,yy)
def refina(V,sel,n=2):                               # mais triangulos perto do rasgo, para o corte sair pontudo
    for _ in range(n):
        t=V['t']; k=sel(V['pos'][t].mean(1)); A=corta(V,~k); B=corta(V,k); T=B['t']; p={}; idx=lambda i,j:p.setdefault((min(i,j),max(i,j)),len(p)); n0=len(B['pos']); E=[[idx(a,b),idx(b,c),idx(c,a)] for a,b,c in T.tolist()]; ed=np.array(list(p.keys())); a,b=ed.T; N={}
        for q in B:
            if q=='t': continue
            if q in('gb','bw'): continue
            N[q]=np.r_[B[q],((B[q][a].astype(float)+B[q][b].astype(float))/2).astype(B[q].dtype)]
        N['n']=nz(N['n'].astype(float)); N['gb']=np.r_[B['gb'],B['gb'][a]]; N['bw']=np.r_[B['bw'],B['bw'][a]]; W=np.zeros((len(a),67)); r_=np.arange(len(a))[:,None]; np.add.at(W,(r_,B['gb'][a].astype(int)),B['bw'][a]/510.); np.add.at(W,(r_,B['gb'][b].astype(int)),B['bw'][b]/510.); o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True); bb=np.floor(w*255).astype(int); bb[:,0]+=255-bb.sum(1); nw=B['gb'].shape[1]; gb=np.zeros((len(a),nw),'u1'); bw=gb.copy(); gb[:,:4]=np.where(bb>0,o,0); bw[:,:4]=bb; N['gb'][n0:]=gb; N['bw'][n0:]=bw
        E=np.array(E)+n0; a_,b_,c_=T.T; x,y,z=E.T; N['t']=np.concatenate([np.c_[a_,x,z],np.c_[x,b_,y],np.c_[z,y,c_],np.c_[x,y,z]]); V=junta(J_(A),J_(N))
    return V
def maior(V):                                         # so a peca principal, sem retalhos soltos
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _,w=np.unique(V['pos'].round(2),axis=0,return_inverse=True); w=w.ravel(); t=w[V['t']]; e=np.r_[t[:,:2],t[:,1:]]; _,c=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(w.max()+1,)*2),False); k=c[t[:,0]]; return corta(V,k==np.bincount(k).argmax())
# ---- bermuda
VO=lambda p,cx,cy:np.arctan2(p[:,0]-cx,p[:,1]-cy)/(2*pi)+.5
SH=shorts(C,38,93,2.8); SH.pop('orig',None); SH=refina(SH,lambda m:m[:,2]<52,2); p=SH['pos']; s=np.sign(p[:,0]); lim=np.where(s>0,45.5+4.6*dentes(VO(p,11.5,0),17,3),45.5+4.6*dentes(VO(p,-11.5,0),17,5)); SH=fatia(SH,p[:,2]-lim); lx=np.abs(SH['pos'][:,0]).max()+.5
# ---- regata: cobre a barriga e passa do cos, com a barra toda comida
S=camiseta(C,H,36.,.75,gola=-40,hem=72); q=S['pos']; S=fatia(S,11.4+8.*sm(-q[:,2],-127.5,-114.5)+7.5*sm(-q[:,2],-114.5,-104)-np.abs(q[:,0])); q=S['pos']; y=sm(q[:,1],-7,3); S=fatia(S,np.hypot(q[:,0]/7.6,np.minimum(q[:,2]-140.5,0)/(5.+8.*y))-1); q=S['pos']; S=corta(S,(q[S['t']].mean(1)[:,2]<143)); S=fora_de(S,C,.5); S=fora_de(S,SH,.45,S['pos'][:,2]<96)
S=maior(S); S=refina(S,lambda m:m[:,2]<86,2); p=S['pos']; lim=79.5+3.4*dentes(VO(p,0,1.),29,12)-1.5*np.cos(2*pi*VO(p,0,1.)-pi)*0; S=fatia(S,p[:,2]-lim)
bd=[borda(S,lambda m:(np.abs(m[:,0])<8.4)&(m[:,2]>122),(0,1),.28)]+[borda(S,lambda m,s=s:(m[:,0]*s>10.)&(m[:,2]>108),(1,2),.24) for s in(1,-1)]
S,l2=uv_camisa(S); print('regata',S['pos'].min(0).round(1),S['pos'].max(0).round(1),'bermuda',SH['pos'].min(0).round(1))
# ---- chinelo de dedo
def dedo(C):
    ba=chinelos(C); L=[]; k=0
    for s in(1,-1):
        q=C['pos'][(C['pos'][:,0]*s>0)&(C['pos'][:,2]<9)]; b=q[q[:,2]<5][:,:2]; c=b.mean(0); u,_,vt=np.linalg.svd(b-c,full_matrices=False); a=vt[0]*np.sign(vt[0][1]); l=np.array([a[1],-a[0]]); xy=np.c_[(b-c)@l,(b-c)@a]; hh=xy[ConvexHull(xy).vertices]; th=np.linspace(0,2*pi,37); R=np.array([((hh@np.array([np.cos(t),np.sin(t)]))).max() for t in th]); dR=np.gradient(R,th); dR[0]=dR[-1]=(R[1]-R[-2])/(2*(th[1]-th[0])); P2=np.c_[np.cos(th)*R-np.sin(th)*dR,np.sin(th)*R+np.cos(th)*dR]*1.07; ce=P2[:-1].mean(0); mk=lambda k,z:np.c_[c+(ce+(P2-ce)*k)[:,:1]*l+(ce+(P2-ce)*k)[:,1:]*a,np.full(37,z)]
        G=np.stack([mk(.0,.42),mk(.9,.42),mk(1.0,.62),mk(1.05,.45),mk(1.05,-1.1),mk(1.0,-1.45),mk(0,-1.45)]); L.append(peso(grade(G,SW(2,0),True,np.r_[c,-.4]),C)); z0=np.stack([mk(.02,.45),mk(.93,.46)]); W=grade(z0,SW(3,0),True); W['n'][:]=(0,0,1); W['pos'][:,2]+=.03; L.append(peso(vira(W),C))
        T=trimesh.Trimesh(C['pos'],C['t'],process=False); dt=s*np.sign(l[0])      # lado de fora do pe
        topo=lambda x,y:(lambda o:max([.5]+[h[2] for h in T.ray.intersects_location([[*o,14.]],[[0,0,-1.]])[0]]))(c+x*l+y*a)
        for m in(1,-1):
            t=np.linspace(0,1,13); ini=np.array([-dt*1.5,8.6]); fim=np.array([m*4.4,-1.2]); x=ini[0]+(fim[0]-ini[0])*t**1.15+m*.9*np.sin(t*pi); y=ini[1]+(fim[1]-ini[1])*t; z=np.array([topo(i,j)+.35 for i,j in zip(x,y)]); z=np.convolve(np.pad(z,2,'edge'),np.ones(5)/5,'valid'); z=np.maximum(z,[topo(i,j)+.22 for i,j in zip(x,y)]); z[-1]=.6; z[-2]=min(z[-2],2.6); Q=np.c_[c+x[:,None]*l+y[:,None]*a,z]; v,n,t_,u_,_=tubo(Q,.26+.0*t,.62+.35*t,8,cima=np.tile([0,0,1.],(13,1))); L.append(peso(vira(malha_(v,n,t_,SW(1,0))),C))
        x0=np.r_[c+(-dt*1.5)*l+8.6*a]; v,n,t_,u_,_=tubo(np.array([[*x0,.3],[*x0,1.4],[*x0,topo(-dt*1.5,8.6)+.4]]),.24,.24,6,cima=np.tile([*a,0],(3,1))); L.append(peso(vira(malha_(v,n,t_,SW(1,0))),C))
    return junta(*[J_(x) for x in L])
ch=dedo(C)
# ---- pele visivel, cabelo, barba, olhos; os oculos vao no lugar da mascara (caem quando ele perde a mascara)
t=C['t']; bt=C['pos'][t].mean(1); ax=np.abs(bt[:,0]); lim_=11.4+8.*sm(-bt[:,2],-127.5,-114.5)+7.5*sm(-bt[:,2],-114.5,-104); go_=np.hypot(bt[:,0]/7.6,np.minimum(bt[:,2]-140.5,0)/(5.+8.*sm(bt[:,1],-7,3))); keep=~((ax<lim_-1.9)&(go_>1.2)&(bt[:,2]>54))|(bt[:,2]>139)|(bt[:,2]>132.5)&(ax>5.5); CB=corta(C,keep); cab=cabelo(H,'afro'); uv=cab['uv'].copy(); u=(uv-np.array(UC[:2]))/(np.array(UC[2:])-np.array(UC[:2])); cab['uv']=(np.array([.805,.91])+u*np.array([.04,.04])).astype(np.float32); pele_=junta(J_(CB),J_(cab))
F=SKM(P+'C/Tough/Meshes/Body/Tough_Face'); L=F.lods[0]; Hh=GT[51]; s=[s for s in L['sec'] if s['mat']==5][0]; q=slice(s['v0'],s['v0']+s['nv']); E=dict(pos=L['pos'][q].astype(float)@Hh[:3,:3].T+Hh[:3,3],n=d8(L['tz'][q])@Hh[:3,:3].T,tn=d8(L['tx'][q])@Hh[:3,:3].T,sg=L['tz'][q][:,3].copy(),uv=(np.clip(L['uv'][q],0,1)*.12+np.array([.872,.872])).astype(np.float32),t=L['idx'][s['i0']:s['i0']+3*s['nt']].reshape(-1,3)-s['v0']); E=peso(E,osso=JA['head'])
OC=oculos(H,*CFG['habo']['oculos'][:3])
G=dict(pele=pele_,olho=J_(E),cima=junta(J_(S),*[J_(x) for x in bd]),baixo=junta(J_(SH),J_(ch)),tiara=J_(OC),partes=dict(regata=S,bermuda=SH),lx=l2,C=C)
pickle.dump(G,open(P+'mh/geo.pkl','wb')); print({k:(len(G[k]['pos']),len(G[k]['t']),int(np.isnan(G[k]['pos']).sum())) for k in('pele','olho','cima','baixo','tiara')})
