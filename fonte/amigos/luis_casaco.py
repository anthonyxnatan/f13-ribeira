# skin "O Gatuno" do Luis: sobretudo longo aberto, boina e jaqueta de ziper
from roupas import *
CB_=(.434,.004,.706,.436)                            # pagina do pano do casaco (metade costas, metade frente)
AB=lambda z:np.interp(z,[24,60,88,104,118,132,142],[7.6,6.0,4.9,4.9,5.6,6.6,7.2])   # meia abertura da frente
def polar(Q,th,cy=.6):
    from scipy.spatial import ConvexHull
    h=Q[ConvexHull(Q).vertices]-[0,cy]; a=np.r_[h,h[:1]]; o=np.zeros(len(th))
    for i,t in enumerate(th):
        d=np.array([np.sin(t),np.cos(t)])
        for u,v in zip(a[:-1],a[1:]):
            M=np.array([d,u-v]).T
            if abs(np.linalg.det(M))<1e-9: continue
            k,s=np.linalg.solve(M,u)
            if k>0 and -1e-6<=s<=1+1e-6: o[i]=max(o[i],k)
    return o
def pesos_(V,W):
    o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True); b=np.floor(w*255).astype(int); b[:,0]+=255-b.sum(1); V['gb']=np.where(b>0,o,0).astype('u1'); V['bw']=b.astype('u1'); return V
def matriz(V): W=np.zeros((len(V['pos']),67)); np.add.at(W,(np.arange(len(W))[:,None],V['gb'].astype(int)),V['bw']/255.); return W
def uv_pano(V):                                      # torso e saia: planta frente/costas; mangas na pagina MG
    p=V['pos']; t=V['t']; mt=p[t].mean(1); mg=(np.abs(mt[:,0])>24)&(mt[:,2]>98); fr=mt[:,1]>.6; O=[]; w=(CB_[2]-CB_[0])/2
    for s,k in((fr&~mg,0),(~fr&~mg,1),(mg,2)):
        if not s.any(): continue
        Q=corta(V,s); q=Q['pos']
        if k<2: u=np.c_[CB_[0]+k*w+.003+(np.clip(np.arctan2(q[:,0],(q[:,1]-.6)*(1 if k==0 else -1)),-1.75,1.75)/1.75+1)/2*(w-.006),CB_[1]+.003+(150-np.clip(q[:,2],20,150))/130*(CB_[3]-CB_[1]-.006)]
        else: u=np.c_[MG[0]+.004+np.clip((np.abs(q[:,0])-20)/44,0,1)*(MG[2]-MG[0]-.008),MG[1]+.004+np.clip((q[:,1]*.9+(q[:,2]-150)*.25+26)/40,0,1)*(MG[3]-MG[1]-.008)]
        O.append(J_(setu(Q,u)))
    return junta(*O)
def fixa(V,u): return setu(V,np.tile(np.float32(u),(len(V['pos']),1)))
def boina(H):                                        # boina italiana: copa baixa puxada para a frente, aba curta
    zl=H.zol; az=np.linspace(-pi,pi,61); f=np.cos(az); zb=zl+5.0*sm(f,-.3,.8)+1.5*(1-sm(f,-.3,.8)); C=np.array([.05,-1.0,zl+2.2]); ne=16; k=np.linspace(0,1,ne)[:,None]
    el0=np.arctan2(zb-C[2],8.8); els=np.stack([el0+(pi/2*.985-el0)*i/(ne-1) for i in range(ne)]); R=np.zeros((ne,61))
    for i in range(ne): D=np.c_[np.sin(az)*np.cos(els[i]),np.cos(az)*np.cos(els[i]),np.sin(els[i])]; q=H.pele(C+D*40,D); R[i]=np.linalg.norm(q-C,axis=1)
    for j in range(61): b=np.isnan(R[:,j]); R[b,j]=np.interp(np.where(b)[0],np.where(~b)[0],R[~b,j]) if b.any() else R[b,j]
    R=np.minimum(R,np.median(R,1)[:,None]*1.10); R=cv2.GaussianBlur(np.concatenate([R[:,:-1]]*3,1).astype(np.float32),(0,0),1.8)[:,60:121]; barra=sm(k,0,.10); fr=sm(f,.05,.95)
    R=R+.65+barra*(.55+1.25*np.sin(np.clip(k*1.25,0,1)*pi)**.8)+fr*3.6*np.sin(np.clip((k-.03)/.62,0,1)*pi)**1.0; D=np.stack([np.sin(az)*np.cos(els),np.cos(az)*np.cos(els),np.sin(els)],-1); P_=C+D*R[...,None]; topo=zl+10.0-.20*(P_[...,1]-0)-.004*P_[...,0]**2; P_[...,2]=np.where(P_[...,2]>topo,topo+(P_[...,2]-topo)*.35,P_[...,2]); P_[...,2]+=.10*np.sin(az*7+k*9)*barra
    U=np.stack(np.broadcast_arrays(UB[0]+(UB[2]-UB[0])*(az[None]+pi)/(2*pi),UB[1]+.16*(1-k)),-1); L=[dupla(peso(grade(P_,U,True,C),osso=JA['head']),.25)]
    a=np.linspace(-.86,.86,23); rim=np.stack([np.interp(a,az,P_[0][:,c]) for c in range(3)],1); s=np.linspace(0,1,8)[:,None]; av=4.9*np.sqrt(np.clip(1-(a/.90)**4,0,1)); Q=rim[None]+np.stack([np.sin(a)*.7*s*np.ones_like(s),av[None]*s+.35,(-.30*s**1.4-(np.abs(a)/.86)**2*1.6*s**.8+.25)*np.ones_like(av)[None]],-1); Q[0]-=np.array([0,.8,0]); V=grade(Q,np.stack(np.broadcast_arrays(UB[0]+(UB[2]-UB[0])*(a[None]+1)/2,UB[1]+.17+.10*s),-1)); V['n']*=np.sign(V['n'][:,2].mean()); L.append(dupla(peso(vira(V),osso=JA['head']),.32))
    e=trimesh.creation.icosphere(1,.5); i=np.argmax(P_[...,2].ravel()); L.append(peso(vira(malha_(np.array(e.vertices)*[1,1,.5]+P_[-1].mean(0)+[0,0,.15],e.vertices,e.faces,(UB[0]+.01,UB[1]+.01))),osso=JA['head'])); return junta(*L)
def casaco(C,H,g,dentro,pt):
    S=camiseta(C,H,59.6,2.7,gola=.2,decote=.2,g=g,hem=87.6); S=fora_de(S,dentro,1.15); S=suave(S,118,5); q=S['pos']
    S=fatia(S,np.maximum(np.abs(q[:,0])-AB(q[:,2]),.5-q[:,1])); q=S['pos']
    # saia: continua do anel da cintura ate a canela
    zz=np.linspace(88.2,24,20); n=57; u=np.linspace(0,1,n); T=junta(J_(pt),J_(corta(C,C['pos'][C['t']].mean(1)[:,2]<45))); tr=np.abs(q[:,0])<24; ring=q[(np.abs(q[:,2]-88.4)<1.0)&tr][:,:2]; P_=[]; TH=[]; Rb=None
    base=T['pos'][(np.abs(T['pos'][:,0])<30)]; R=[]
    thf=np.linspace(-pi,pi,121)
    for z in zz: R.append(polar(base[np.abs(base[:,2]-z)<2.6][:,:2],thf))
    R=np.array(R); ra=np.arctan2(ring[:,0],ring[:,1]-.6); rr_=np.hypot(ring[:,0],ring[:,1]-.6); oo=np.argsort(ra); r0=np.interp(thf,ra[oo],rr_[oo],period=2*pi); r0=np.convolve(np.r_[r0[-4:-1],r0,r0[1:4]],np.ones(5)/5,'same')[3:-3]; t=((88.2-zz)/64.2)[:,None]; R=np.maximum.accumulate(np.maximum(R,R.max(0)*.86),0)+1.2; R=r0*(1-sm(t,0,.22))+np.maximum(R+1.0+7.0*t**1.25*(1+.18*np.cos(thf*2+pi)),r0+1.5*t)*sm(t,0,.22); R=np.array([np.convolve(np.r_[x[-9:-1],x,x[1:9]],np.ones(9)/9,'same')[8:-8] for x in R]); R[0]=r0; R+= .55*t*np.cos(thf*9+.6)+.35*t*np.cos(thf*14)
    for z,r in zip(zz,R):
        w=AB(z)*1.02; th0=np.arcsin(np.clip(w/np.interp(0.25,thf,r),-1,1)); th=th0+(2*pi-2*th0)*u; th=np.where(th>pi,th-2*pi,th); rr=np.interp(th,thf,r); P_.append(np.c_[np.sin(th)*rr,.6+np.cos(th)*rr,np.full(n,z)])
    P_=np.array(P_); V=grade(P_,(0.5,.2)); c=V['pos']-[0,.6,0]; V['n']*=np.sign((V['n'][:,:2]*c[:,:2]).sum()); V=vira(V); p=V['pos']; W=np.zeros((len(p),67)); a=.78*sm(-p[:,2],-86,-58); l=sm(p[:,0]*np.sign(seg('thigh_l')[0][0]),-13,13); cf=.38*sm(-p[:,2],-52,-30); W[:,JA['pelvis']]=1-a
    for s,x in(('l',l),('r',1-l)): W[:,JA['thigh_'+s]]+=a*x*(1-cf); W[:,JA['calf_'+s]]+=a*x*cf
    WS=matriz(S); i=cKDTree(S['pos']).query(p)[1]; m=sm(p[:,2],80,88)[:,None]; V=pesos_(V,W*(1-m)+WS[i]*m); saia=V
    kd=cKDTree(S['pos']); ps,ns=S['pos'],S['n']; L=[]
    def sobre(x,z,d,s):                              # ponto na frente do casaco, d cm acima do pano
        o=np.c_[x,np.full(len(x),30.),z]; fr=ns[:,1]>.05; kk=cKDTree(ps[fr][:,[0,2]]); dd,j=kk.query(np.c_[x,z],k=6); w_=1/(dd+.3); w_/=w_.sum(1,keepdims=True); return np.c_[x,(ps[fr][j,1]*w_).sum(1)+d,z]
    for s in(1,-1):                                  # lapelas largas com bico
        z=np.linspace(101,139.5,24); e=AB(z)-.25; lg=np.interp(z,[101,106,114,124,129.5,130.2,133,139.5],[.4,2.6,5.6,7.6,8.6,5.6,6.6,5.2]); v=np.linspace(0,1,7); G=[]
        for i,zz_ in enumerate(z): x=s*(e[i]+lg[i]*v); G.append(sobre(x,np.full(7,zz_)+.9*v*(zz_>128),.55+.55*np.sin(v*pi*.9)+.25*(1-v),s))
        G=np.array(G); W_=grade(G,(.5,.2)); W_['n']*=np.sign(W_['n'][:,1].sum()); W_=vira(W_); W_=pesos_(W_,matriz(S)[kd.query(W_['pos'],k=1)[1]]); L.append(dupla(W_,-.45))
    # gola levantada em volta da nuca
    ab=laco_gola(S,0) if 0 else None; A=np.linspace(np.radians(38),np.radians(322),41); top=[]; kk=cKDTree(np.c_[ps[:,0],ps[:,1],ps[:,2]]); alt=ps[(ps[:,2]>130)&(np.hypot(ps[:,0],ps[:,1]+1.6)<17)]; an=np.arctan2(alt[:,0],alt[:,1]+1.6)
    B_=[]
    for a_ in A:
        x=(a_+pi)%(2*pi)-pi; m=np.abs((an-x+pi)%(2*pi)-pi)<.16; q_=alt[m]; r=np.hypot(q_[:,0],q_[:,1]+1.6); j=np.argsort(r)[:4]; B_.append(q_[j].mean(0) if m.any() else [np.nan]*3)
    B_=np.array(B_); 
    for c_ in range(3): b=np.isnan(B_[:,c_]); B_[b,c_]=np.interp(np.where(b)[0],np.where(~b)[0],B_[~b,c_]) if b.any() else B_[b,c_]
    for _ in range(4): B_[1:-1]=.5*B_[1:-1]+.25*B_[2:]+.25*B_[:-2]
    fo=nz((B_-[0,-1.6,0])*[1,1,0]); pt_=np.exp(-((np.degrees(np.minimum(A,2*pi-A))-42)/16.)**2)[:,None]; up=np.array([0,0,1.]); G=[]
    for r_,h_ in((-.6,-.8),(-.2,1.6),(.1,3.6),(.7,5.0),(1.7,5.3),(2.5,4.4),(3.2,2.6),(3.7,.8)): G.append(B_+fo*(r_+1.1*pt_*max(h_,0)/5)+up*(h_*(1-.18*pt_)))
    W_=grade(np.array(G),(.5,.2)); c0=np.array([0,-1.6,140.]); 
    base_n=W_['n'].reshape(8,41,3); s_=np.sign((base_n[-1]*fo).sum()); W_['n']*=s_; W_=vira(W_); W_=pesos_(W_,matriz(S)[kd.query(W_['pos'])[1]]); L.append(dupla(W_,-.35))
    ai=np.radians(np.linspace(118,242,25)); zz_=np.linspace(85.9,90.3,6); rr=np.interp((ai+pi)%(2*pi)-pi,thf,r0); of=np.array([.15,.75,.85,.85,.75,.15]); G=np.array([np.c_[np.sin(ai)*(rr+o_+(.30 if z_<87.5 else 0)),.6+np.cos(ai)*(rr+o_+(.30 if z_<87.5 else 0)),np.full(25,z_)] for z_,o_ in zip(zz_,of)]); W_=grade(G,(.5,.2)); c=W_['pos']-[0,.6,0]; W_['n']*=np.sign((W_['n'][:,:2]*c[:,:2]).sum()); W_=vira(W_); W_=pesos_(W_,matriz(S)[kd.query(W_['pos'])[1]]); L.append(dupla(W_,-.3)); mb=[G[2:4,j].mean(0) for j in(2,22)]
    bt=[]                                            # botoes
    e_=trimesh.creation.icosphere(1,1.)
    for z_ in(97,89):
        for s in(1,-1): y=sobre(np.array([s*8.6]),np.array([float(z_)]),.35,1)[0]; bt.append(peso(vira(malha_(np.array(e_.vertices)*[.85,.35,.85]+y,e_.vertices,e_.faces,SW(4,0))),S))
    for y in mb: d_=nz((y-[0,.6,y[2]])[None])[0]; bt.append(peso(vira(malha_(np.array(e_.vertices)*[.8,.8,.8]*(1-.55*np.abs(d_))+y+d_*.12,e_.vertices,e_.faces,SW(4,0))),S))
    pano=junta(*[J_(x) for x in(dupla(S,-.35),dupla(saia,-.35),*L)]); return uv_pano(pano),junta(*bt)
def gola_jaqueta(S,C,H):                             # gola de pe da jaqueta, fechada quase ate em cima
    Q=laco_gola(S,0); fo=nz((Q-[0,-1.6,0])*[1,1,0]); az=np.linspace(-pi,pi,49)[:-1]; L=[]; G=[]; ab=np.degrees(np.abs(az)); alt=np.interp(ab,[0,8,40,180],[2.7,3.3,3.9,4.1])[:,None]; dt=np.array([0,0,1.])
    for r,h in((.25,-.7),(.30,.2),(.05,.5),(-.15,.8),(-.30,1.0),(-.62,1.0),(-.70,.6),(-.6,.0)): G.append(Q+fo*(r+.35)+dt*(alt*h if h>0 else h))
    G=np.array(G); G=np.concatenate([G,G[:,:1]],1); a=np.linspace(0,1,49); U=np.stack(np.broadcast_arrays(GO[0]+.004+a[None]*.27,np.linspace(GO[1]+.005,GO[1]+.062,8)[:,None]),-1); V=grade(G,U,True); n=V['n'].reshape(8,49,3); V['n']*=np.sign((n[2,:-1]*fo).sum()); return peso(vira(V),S)
def traje_gatuno(C,H,g,R):
    pt=calca(g*.45,solta=1.1); J=camiseta(C,H,58,1.3,gola=.6,decote=.4,g=g,hem=80.5); J=fora_de(J,pt,.7,J['pos'][:,2]<98); J=suave(J); cs,bt=casaco(C,H,g,J,pt); gj=gola_jaqueta(J,C,H)
    F,R['lx']=uv_camisa(J); q=F['pos'][F['t']].mean(1); F=corta(F,(np.abs(q[:,0])<17)&(F['uv'][F['t'][:,0],0,0]<.425)&(F['uv'][F['t'][:,0],0,1]<.665)); R['camisa']=junta(J_(F),J_(cs)); R['pt']=pt; R['ac']=[J_(gj),bt,boina(H)]; R['te'],R['pg']=tenis(); R['pele']=dict(manga=58.4); return R
