# Maid Caio: tudo modelado no corpo dos monitores e levado no fim para o esqueleto (e tamanho) do Jason
import sys; sys.path[:0]=['/home/claude/roinha/mc','/home/claude/roinha/am']
from roupas import *
C,H,g=corpo_('caio'); gs=lambda t,c,s:np.exp(-((t-c)/s)**2); ZC=99.5; ZH=52.
R=lambda x0,y0,x1,y1:(x0,y0,x1,y1)
BAB=R(.725,.23,.995,.35); COS=R(.005,.68,.60,.80); FIT=R(.62,.68,.98,.72); LAP=R(.62,.74,.79,.86); LAB=R(.82,.74,.995,.86); PUN=R(.435,.46,.705,.54); SAI=R(.005,.005,.995,.42); AVE=R(.005,.44,.42,.86); BAV=R(.44,.44,.99,.505); MEI=R(.005,.87,.42,.995); BOT=(.90,.62)
def gr(P_,U,fecha=False,fora=None): a,b=P_.shape[:2]; u=np.stack(np.broadcast_arrays(U[0]+(U[2]-U[0])*np.linspace(0,1,b)[None],U[1]+(U[3]-U[1])*np.linspace(0,1,a)[:,None]),-1); return grade(P_,u,fecha,fora)
# ---- corpete: regata fechada ate perto do pescoco, as alcas brancas sao pintadas nela
def corpete():
    S=camiseta(C,H,19.2,.35,gola=-40,hem=ZC-1.5); q=S['pos']; S=fatia(S,12.6+6.5*sm(-q[:,2],-127.5,-114.5)-np.abs(q[:,0])); q=S['pos']; y=sm(q[:,1],-7,3); S=fatia(S,np.hypot(q[:,0]/7.6,np.minimum(q[:,2]-140.3,0)/(4.6+3.6*y))-1); q=S['pos']; S=corta(S,q[S['t']].mean(1)[:,2]<143); return fora_de(S,C,.5)
S=corpete(); print('corpete',S['pos'].min(0).round(),S['pos'].max(0).round())
SP=trimesh.Trimesh(S['pos'],S['t'],process=False); CP=trimesh.Trimesh(C['pos'],C['t'],process=False)
def raio(T,o,d):                                    # de fora para dentro: primeiro ponto da superficie
    o,d=np.atleast_2d(o).astype(float),np.atleast_2d(d).astype(float); l,ir,_=T.ray.intersects_location(o,d); r=np.full((len(o),3),np.nan); b=np.full(len(o),1e9)
    for p,i in zip(l,ir):
        v=np.linalg.norm(p-o[i])
        if v<b[i]: b[i]=v; r[i]=p
    return r
def cheio(q):
    for k in range(3): m=np.isnan(q[:,k]); q[m,k]=np.interp(np.where(m)[0],np.where(~m)[0],q[~m,k]) if m.any() else q[m,k]
    return q
# ---- mangas bufantes
def manga():
    t=C['t']; p=C['pos']; pm=p[t].mean(1); d=DOM(C); ok=np.isin(d,[JA[x] for x in('clavicle_l','clavicle_r','upperarm_l','upperarm_r','upperarm_twist_01_l','upperarm_twist_01_r','spine_03','spine_02')])[t].all(1); sel=ok&(np.abs(pm[:,0])>9)&(np.abs(pm[:,0])<33.5)&(pm[:,2]>112)
    def off(q,n): x=np.abs(q[:,0]); s=np.clip((x-11.5)/(31.5-11.5),0,1); az=np.arctan2(n[:,2],n[:,1]); return .45+3.9*np.sin(np.clip(s*1.06,0,1)*pi)**.75+.42*np.sin(az*9)*np.sin(s*pi)
    V=casca(C,sel,off,10); x=np.abs(V['pos'][:,0]); V=fatia(V,31.-x); x=np.abs(V['pos'][:,0]); V=fatia(V,x-11.6); return V
def braco(s,x,rr,larg,U,n=33,amp=0.,k=14):         # argola no braco na posicao x
    a,b=seg('upperarm_'+('l' if seg('upperarm_l')[0][0]*s>0 else 'r')); e=nz((b-a)[None])[0]; t=(x-abs(a[0]))/abs(e[0]); c=a+e*t; u=nz(np.cross(e,[0,1,0.])[None])[0]; v=np.cross(u,e); th=np.linspace(0,2*pi,n); q=C['pos']-c; h=q@e; m=(np.abs(h)<1.5)&(np.linalg.norm(q,axis=1)<9); qq=np.c_[q[m]@u,q[m]@v]; cc=(qq.min(0)+qq.max(0))/2; R0=np.array([((qq-cc)@[np.cos(w),np.sin(w)]).max() for w in th]); L=[]
    for z,o in zip(larg,rr): L.append(c+e*z+u*(cc[0]+np.cos(th)*(R0+o+amp*np.sin(th*k)*(z==larg[-1])))[:,None]+v*(cc[1]+np.sin(th)*(R0+o+amp*np.sin(th*k)*(z==larg[-1])))[:,None])
    return peso(gr(np.stack(L),U,True,c),C),c+u*cc[0]+v*cc[1],e,u,v,R0
def laco(c,ex,ez,ey,r,U,esp=.34,caudas=5.,osso=None):  # laco: duas alcas, no e pontas. ex=lado ez=cima ey=para fora
    L=[]; f=np.linspace(0,2*pi,22)
    for s in(1,-1):
        e=trimesh.creation.icosphere(2,1.); v=np.array(e.vertices); x=(v[:,0]+1)/2; bo=.30+.70*x**.7; q=np.c_[x*r*1.05,v[:,1]*r*.17*bo*(1+.10*np.sin(v[:,2]*7)),v[:,2]*r*.40*bo+.10*r*x*np.sin(x*3)]; pp=c+ey*.35+q@np.stack([ex*s,ey,ez]); uu=np.c_[U[0]+(U[2]-U[0])*(.1+.8*x),U[1]+(U[3]-U[1])*(.5+.4*v[:,2])]; V=vira(malha_(pp,normais(pp,np.array(e.faces))*1.,e.faces,uu)); V['n']*=np.sign((V['n']*(pp-pp.mean(0))).sum()); V=vira(V); L.append(peso(V,C) if osso is None else peso(V,osso=osso))
        t=np.linspace(0,1,7)[:,None]; m=c+ey*.3+ex*s*(.15*r+t*r*.55)-ez*(t*caudas); w=np.linspace(-1,1,3); P_=np.stack([m+ex*(q*r*.17)[...,None] if np.ndim(q) else m+ex*(q*r*.17) for q in w],1); V=gr(P_,U,False,c-ey*50); L.append(dupla(peso(V,C) if osso is None else peso(V,osso=osso),.12))
    e=trimesh.creation.icosphere(1,1.); v=np.array(e.vertices); V=malha_(c+ey*.45+v@np.stack([ex*r*.17,ey*r*.16,ez*r*.20]),v@np.stack([ex,ey,ez]),e.faces,((U[0]+U[2])/2,(U[1]+U[3])/2)); L.append(peso(vira(V),C) if osso is None else peso(vira(V),osso=osso)); return junta(*[J_(x) for x in L])
top=[]; Mg=manga(); lados=[]
for s in(1,-1):
    V,c,e,u,v,R0=braco(s,30.8,(-.15,.55,.62,.50),(-.9,-.6,.5,.8),FIT); top.append(dupla(V,.1)); V2,*_=braco(s,30.8,(.45,.6,1.5),(.7,1.0,2.6),BAB,57,.55); top.append(dupla(V2,.12)); fr=nz(np.array([[s*.25,1.,.15]]))[0]; pt=c+fr*(R0.mean()+.5); top.append(laco(pt,np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]),3.1,LAP,caudas=5.5))
# ---- cintura branca (corselete) e no de avental atras
from scipy.spatial import ConvexHull
def casco(Q,zs,na,cen,h=1.2):
    th=np.linspace(-pi,pi,na); O=[]
    for z in zs:
        q=Q[np.abs(Q[:,2]-z)<h][:,:2]-cen; hh=q[ConvexHull(q).vertices]; a=np.r_[hh,hh[:1]]; o=np.zeros(na)
        for i,t in enumerate(th):
            d=np.array([np.sin(t),np.cos(t)]); x,y=a[:-1],a[1:]; e=y-x; den=d[0]*e[:,1]-d[1]*e[:,0]; den=np.where(np.abs(den)<1e-9,1e-9,den); k=(x[:,0]*e[:,1]-x[:,1]*e[:,0])/den; w=(x[:,0]*d[1]-x[:,1]*d[0])/den; m=(k>0)&(w>-1e-6)&(w<1+1e-6); o[i]=k[m].max() if m.any() else 0
        O.append(o)
    O=np.array(O); return th,.25*np.roll(np.c_[O[:,:-1]],1,1)+.5*O[:,:-1]+.25*np.roll(O[:,:-1],-1,1)
cen=np.array([0,1.4]); Q=np.r_[C['pos'],S['pos']]; Q=Q[np.abs(Q[:,0])<19]
zz=np.array([98.6,98.8,101,103.5,106,108.0,108.2]); th,r=casco(Q,zz,97,cen); r=np.c_[r,r[:,:1]]; o=np.array([.05,.65,.6,.55,.6,.65,.05]); hz=1.4*np.cos(th)**2*(np.cos(th)>0); P_=np.stack([np.stack([cen[0]+np.sin(th)*(a+b),cen[1]+np.cos(th)*(a+b),z+hz*(z>104)*(z-104)/4],1) for z,a,b in zip(zz,r,o)]); top.append(peso(gr(P_[::-1],COS,True,np.r_[cen,103]),C))
yb=(P_[3,0,1]); top.append(laco(np.array([0,yb-.4,103.]),np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,-1.,0]),10.5,LAB,caudas=20.))
# ---- babados dos ombros (asas) seguindo a alca, da frente para as costas
def asa(s):
    n=61; a=np.linspace(-.35,pi+.45,n); cx=lambda a:s*(11.6-2.6*np.clip(np.cos(a),0,1)**2-2.8*np.clip(-np.cos(a),0,1)**2); o0=np.c_[cx(a),-3.5+0*a,121.+0*a]; d=np.c_[0*a,np.cos(a),np.sin(a)]; T=trimesh.Trimesh(np.r_[S['pos'],Mg['pos'],C['pos']],np.r_[S['t'],Mg['t']+len(S['pos']),C['t']+len(S['pos'])+len(Mg['pos'])],process=False); b=cheio(raio(SP,o0+d*45,-d)); b2=np.maximum(np.nan_to_num(((b-o0)*d).sum(1)),0); k=np.hanning(9)/np.hanning(9).sum(); b2=np.convolve(np.pad(b2,4,'edge'),k,'valid'); b=o0+d*(b2+.35)[:,None]; t=np.linspace(0,1,n); lg=np.sin(np.clip(t,0.02,.98)*pi)**.55*6.0; P_=[]
    for q in np.linspace(0,1,6): on=(.75*np.sin(t*2*pi*11)+.25*np.sin(t*2*pi*17+1))*q**1.2; P_.append(b+np.array([s,0,0])*(lg*q*.92)[:,None]+d*(lg*(.55*q-.12*q*q)+on)[:,None])
    V=gr(np.stack(P_),BAB,False,np.array([0,-3.5,115])); return dupla(peso(V,S),.14)
top+=[asa(1),asa(-1)]
# ---- renda do decote
def renda():
    n=81; a=np.linspace(-1.,1.,n)*2.2; pts=[]
    for x in np.linspace(-6.6,6.6,n): z=140.3-8.2*np.sqrt(max(0,1-(x/7.6)**2)); pts.append([x,0,z])
    pts=np.array(pts); o=pts+[0,40,0]; b=cheio(raio(SP,o-[0,0,.4],np.tile([0,-1.,0],(n,1)))); b[:,1]+=.12; t=np.linspace(0,1,n); nn=nz(np.c_[pts[:,0]/7.6**2,0*t,(pts[:,2]-140.3)/8.2**2]); P_=[b-nn*-1.1+[0,.12,0]+np.c_[0*t,.25*np.sin(t*2*pi*26),0*t],b+[0,.25,0],b-nn*1.3+np.c_[0*t,.25+.35*np.sin(t*2*pi*26),0*t]]; return dupla(peso(gr(np.stack(P_),BAB,False,np.array([0,-20,130.])),C),.1)
top.append(renda()); y=raio(SP,[[0,40,131.4]],[[0,-1.,0]])[0,1]; top.append(laco(np.array([0,y+.45,131.8]),np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]),2.6,LAP,caudas=2.6))
# ---- gargantilha
def anel_pescoco(zs,off,U,amp,na=73):
    th=np.linspace(-pi,pi,na); P_=[]
    for z,o,am in zip(zs,off,amp): zc=z-1.9*np.cos(th); d=np.c_[np.sin(th),np.cos(th),0*th]; q=cheio(raio(CP,np.c_[0*th,-2.6+0*th,zc]+d*30,-d)); rr=np.linalg.norm((q-np.c_[0*th,-2.6+0*th,zc])[:,:2],axis=1); rr=np.convolve(np.pad(rr[:-1],3,'wrap'),np.ones(7)/7,'valid'); rr=np.minimum(np.r_[rr,rr[0]],8.6); P_.append(np.c_[0*th,-2.6+0*th,zc]+d*(rr+o+am*np.sin(th*17))[:,None])
    return peso(gr(np.stack(P_),U,True,np.array([0,-2.6,zs[0]])),C),P_
V,_=anel_pescoco((143.1,142.6,142.0),(1.05,.6,.3),BAB,(.35,.1,0)); top.append(dupla(V,.1)); V,_=anel_pescoco((139.6,140.2,140.8),(1.3,.65,.3),BAB,(.35,.1,0)); top.append(dupla(V,.1)); V,Pp=anel_pescoco((142.4,142.3,140.6,140.5),(.1,.48,.48,.1),FIT,(0,0,0,0)); top.append(V); f=Pp[1][36]*.5+Pp[2][36]*.5; top.append(laco(f+[0,.1,0],np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,1.,0]),2.9,LAP,caudas=3.4))
# ---- punhos brancos com botao preto
for l in 'lr':
    V,(c,e,x,y_,cc,R_)=pulso(C,l,2.1,.42,(PUN[0]+.05,PUN[1]+.03),.90); setu(V,np.c_[PUN[0]+.01+((V['pos']-c)@e/2.2+1)/2*.10,np.full(len(V['pos']),PUN[1]+.04)]); top.append(J_(V)); k=8; w=np.linspace(0,2*pi,29)[k]; e_=trimesh.creation.icosphere(1,.55); top.append(peso(vira(malha_(np.array(e_.vertices)+c+x*(cc[0]+np.cos(w)*(R_[k]+.15))+y_*(cc[1]+np.sin(w)*(R_[k]+.15)),e_.vertices,e_.faces,((LAP[0]+LAP[2])/2,(LAP[1]+LAP[3])/2))),C))
# ---- saia rodada, com forro, e avental por cima
def peso_saia(V):
    p=V['pos']; t=np.clip((ZC-p[:,2])/(ZC-ZH),0,1); s=sm(p[:,0],-9,9); k=.72*t**.8; W=np.c_[1-k,k*s,k*(1-s)]; W=np.round(W*255).astype(int); W[:,0]+=255-W.sum(1); L='l' if seg('thigh_l')[0][0]>0 else 'r'; O='r' if L=='l' else 'l'; V['gb']=np.zeros((len(p),4),'u1'); V['bw']=np.zeros((len(p),4),'u1'); V['gb'][:,:3]=[JA['pelvis'],JA['thigh_'+L],JA['thigh_'+O]]; V['bw'][:,:3]=W; return V
na=145; tt=np.linspace(0,1,17); th,r0=casco(Q,[ZC],na,cen); r0=np.r_[r0[0],r0[0,0]]; BZ=C['pos'][(np.abs(C['pos'][:,0])<24)]
def raio_saia(t,az,extra=0.): dob=(np.sin(az*13)+.45*np.sin(az*21+1.3)); return np.interp(az,th,r0)+.5+19.5*t**.78+1.35*t*dob+extra
P_=[np.stack([cen[0]+np.sin(th)*raio_saia(t,th),cen[1]+np.cos(th)*raio_saia(t,th),ZC-(ZC-ZH)*t+1.2*t*np.sin(th*13)*.4],1) for t in tt]; sa=gr(np.stack(P_),SAI,True,np.r_[cen,75]); sa=dupla(peso_saia(sa),.5); low=[sa]
# anagua branca aparecendo um pouco na barra
P2=[np.stack([cen[0]+np.sin(th)*(raio_saia(t,th)-1.6+a*np.sin(th*36)),cen[1]+np.cos(th)*(raio_saia(t,th)-1.6+a*np.sin(th*36)),np.full(na,ZC-(ZC-ZH)*t)],1) for t,a in((.86,0),(.95,.4),(1.055,.95))]; low.append(dupla(peso_saia(gr(np.stack(P2),BAV,True,np.r_[cen,55])),.2))
ab=np.linspace(-1.28,1.28,65); comp=.76-.17*(np.abs(ab)/1.28)**3; tv=np.linspace(0,1,15); P_=np.stack([np.stack([cen[0]+np.sin(ab)*raio_saia(q*comp,ab,.85),cen[1]+np.cos(ab)*raio_saia(q*comp,ab,.85),ZC+.2-(ZC-ZH)*q*comp],1) for q in tv]); av=gr(P_,AVE,False,np.r_[cen,75]); low.append(dupla(peso_saia(av),.18))
# babado em volta do avental: lado, barra, lado
L0=[P_[i,0] for i in range(4,15)]; L1=[P_[14,j] for j in range(1,64)]; L2=[P_[i,64] for i in range(14,3,-1)]; B=np.array(L0+L1+L2); B=np.stack([np.interp(np.linspace(0,len(B)-1,181),np.arange(len(B)),B[:,k]) for k in range(3)],1); T_=nz(np.gradient(B,axis=0)); rad=nz((B-np.r_[cen,0])*[1,1,0]); rad=nz(rad+[0,0,.35]); Fo=nz(np.cross(T_,rad)); Fo*=np.sign((Fo*np.array([0,0,-1.])).sum(1).mean()); s_=np.linspace(0,1,181); P3=[B+rad*.15-Fo*.4]+[B+Fo*(4.8*q)+rad*(.25+q*.55+(.72*np.sin(s_*2*pi*34)*q))[:,None] for q in(.2,.45,.7,1.)]; bv=gr(np.stack(P3),BAV,False,np.r_[cen,75]); low.append(dupla(peso_saia(bv),.16))
# ---- meias brancas + short preto por baixo, numa casca so
t=C['t']; pm=C['pos'][t].mean(1); M=casca(C,(pm[:,2]<100)&(pm[:,2]>4.)&(np.abs(pm[:,0])<26),lambda q,n:np.full(len(q),.42),2); setu(M,np.c_[MEI[0]+.005+(M['pos'][:,0]+26)/52*(MEI[2]-MEI[0]-.01),MEI[1]+.003+np.clip((100-M['pos'][:,2])/98,0,1)*(MEI[3]-MEI[1]-.006)]); low.append(J_(M)); te,PG=tenis(); low.append(J_(te))
# ---- corpo visivel: so cabeca, pescoco, peito alto e bracos
bt=C['pos'][t].mean(1); ax=np.abs(bt[:,0]); keep=(bt[:,2]>127)&(ax<11.5)|(ax>25)&(bt[:,2]>85)|(bt[:,2]>138); CB=corta(C,keep); cab=cabelo(H,'baixo'); cab=corta(cab,cab['t'].max(1)<12*1500); uv=cab['uv'].copy(); u=(uv-np.array(UC[:2]))/(np.array(UC[2:])-np.array(UC[:2])); cab['uv']=(np.array([.875,.165])+u*np.array([.04,.04])).astype(np.float32); pele_=junta(J_(CB),J_(cab))
F=SKM(P+'C/Tough/Meshes/Body/Tough_Face'); L=F.lods[0]; Hh=GT[51]; s=[s for s in L['sec'] if s['mat']==5][0]; q=slice(s['v0'],s['v0']+s['nv']); E=dict(pos=L['pos'][q].astype(float)@Hh[:3,:3].T+Hh[:3,3],n=d8(L['tz'][q])@Hh[:3,:3].T,tn=d8(L['tx'][q])@Hh[:3,:3].T,sg=L['tz'][q][:,3].copy(),uv=(np.clip(L['uv'][q],0,1)*.12+np.array([.862,.02])).astype(np.float32),t=L['idx'][s['i0']:s['i0']+3*s['nt']].reshape(-1,3)-s['v0']); print('olho uv',L['uv'][q].min((0,1)),L['uv'][q].max((0,1))); E=peso(E,osso=JA['head'])
# ---- tiara de babado: vai no lugar da mascara (cai quando o Jason perde a mascara)
def tiara():
    HM=trimesh.Trimesh(np.r_[H.HT.vertices],H.HT.faces,process=False); n=73; a=np.linspace(-1.32,1.32,n); c=np.array([.05,-.6,H.zol+.8]); up=nz(np.array([[0,.30,1.]]))[0]; d=np.sin(a)[:,None]*np.array([1.,0,0])+np.cos(a)[:,None]*up; q=cheio(raio(HM,c+d*30,-d)); r=((q-c)*d).sum(1); k=np.hanning(9)/np.hanning(9).sum(); r=np.convolve(np.pad(r,4,'edge'),k,'valid')+.75; ba=c+d*r[:,None]; fr=nz(np.cross(np.array([[1.,0,0]]),up[None]))[0]; fr=fr*np.sign(fr[1]); t=np.linspace(0,1,n); hh=4.4*np.sin(np.clip(t,.03,.97)*pi)**.5; L=[]
    P1=np.stack([ba+fr*z+d*o for z,o in((-1.2,-.35),(-1.15,.25),(1.15,.25),(1.2,-.35))]); L.append(gr(P1,(.02,.02,.98,.12),False,c)); on=np.sin(t*2*pi*13); on2=np.sin(t*2*pi*13+pi/2); P2=np.stack([ba+d*(.2+hh*w)[:,None]+fr*(.55*w+(.62*on*w))[:,None]+(np.cos(a)[:,None]*np.array([1.,0,0])-np.sin(a)[:,None]*up)*(.38*on2*w)[:,None] for w in np.linspace(0,1,6)]); f=gr(P2,(.02,.15,.98,.55),False,c-fr*60); L+= [f]
    out=[dupla(peso(x,osso=JA['head']),.14) for x in L]; out+=[laco(ba[i]+d[i]*.4,fr*1.,nz((up)[None])[0],d[i],2.7,(.05,.62,.35,.90),caudas=5.,osso=JA['head']) for i in(2,-3)]; return junta(*[J_(x) for x in out])
TI=tiara()
S,lx=uv_camisa(S); Mu=setu(Mg,np.c_[MG[0]+.005+(np.abs(Mg['pos'][:,0])-11)/21*(MG[2]-MG[0]-.01),MG[1]+.005+np.clip((Mg['pos'][:,1]+24)/42,0,1)*(MG[3]-MG[1]-.01)]); top=[S,Mu]+top
G=dict(pele=pele_,olho=J_(E),cima=junta(*[J_(x) for x in top]),baixo=junta(*[J_(x) for x in low]),tiara=TI); G['partes']=dict(corpete=S,manga=Mu); G['PG']=PG; G['lx']=lx; G['C']=C; pickle.dump(G,open(P+'mc/geo.pkl','wb')); print({k:(len(G[k]['pos']),len(G[k]['t'])) for k in('pele','olho','cima','baixo','tiara')},'nan',{k:int(np.isnan(G[k]['pos']).sum()) for k in('cima','baixo','tiara')},lx)
