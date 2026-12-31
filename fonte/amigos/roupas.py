from gb import *; from scipy.spatial import ConvexHull
FR=(0.,0.,.42,.66); BK=(.43,.0,.71,.44); MG=(.72,0.,1.,.20); GO=(.72,.21,1.,.28); PT=(0.,.67,.42,.995); SX=(.875,.71,.995,.725)
LX=21.; ZT,ZB=146.,79.5
EC='cone'
def corpo_(n): C=peca(SKM(P+'C/Tough/Meshes/Body/Tough_Body'),0); g=CFG[n]['gordo']; H=Cabeca(n); return aplica(C,g,H.K),H,g
def fora_de(V,R,d,sel=None,it=3):                 # empurra o tecido para fora de R
    kd=cKDTree(R['pos']); q=V['pos'].copy(); m=np.ones(len(q),bool) if sel is None else sel
    for _ in range(it):
        dd,i=kd.query(q[m],k=5); w=1/(dd+.25); w/=w.sum(1,keepdims=True); c=(R['pos'][i]*w[...,None]).sum(1); n=nz((R['n'][i]*w[...,None]).sum(1)); den=((q[m]-c)*n).sum(1); q[m]+=n*np.where(dd[:,0]<7,np.maximum(d-den,0),0)[:,None]
    V=dict(V); V['pos']=q; V['n']=SENT*normais(q,V['t']); return V
DOM=lambda V:np.take_along_axis(V['gb'],V['bw'].argmax(1)[:,None],1)[:,0]
def uv_camisa(V):
    """frente/costas planas, mangas numa pagina propria"""
    t=V['t']; p=V['pos']; mt=p[t].mean(1); mn=V['n'][t].mean(1); mg=np.abs(mt[:,0])>LX+(3 if np.abs(p[p[:,2]<100][:,0]).max()>24 else 0); mg&=mt[:,2]>100; fr=mn[:,1]>0; O=[]
    lx=max(LX,np.abs(p[:,0][p[:,2]<100]).max()+1)
    for s,k in((fr&~mg,0),(~fr&~mg,1),(mg,2)):
        Q=corta(V,s); q=Q['pos']
        if k==0: u=np.c_[FR[0]+(q[:,0]+lx)/(2*lx)*(FR[2]-FR[0]),FR[1]+(ZT-q[:,2])/(ZT-ZB)*(FR[3]-FR[1])]
        elif k==1: u=np.c_[BK[0]+(lx-q[:,0])/(2*lx)*(BK[2]-BK[0]),BK[1]+(ZT-q[:,2])/(ZT-ZB)*(BK[3]-BK[1])]
        else: u=np.c_[MG[0]+(np.abs(q[:,0])-LX+1)/(66-LX)*(MG[2]-MG[0]),MG[1]+(q[:,1]*.9+(q[:,2]-150)*.25+26)/40*(MG[3]-MG[1])]
        O.append(setu(Q,np.clip(u,0,.999)))
    return junta(*[J_(o) for o in O]),lx
def camiseta(C,H,manga,solta=2.4,gola=0.,decote=0.,g=0.,justa=False,hem=ZB,punho=False):
    """manga=|x| onde a manga acaba; decote=quanto a gola desce na frente"""
    t=C['t']; p=C['pos']; pm=p[t].mean(1); d=DOM(C); ok=np.isin(d,[JA[x] for x in('pelvis','spine_01','spine_02','spine_03','clavicle_l','clavicle_r','upperarm_l','upperarm_r','upperarm_twist_01_l','upperarm_twist_01_r','lowerarm_l','lowerarm_r','lowerarm_twist_01_l','lowerarm_twist_01_r','neck_01','thigh_l','thigh_r','thigh_twist_01_l','thigh_twist_01_r','hand_l','hand_r')])[t].all(1)
    sel=ok&(pm[:,2]>hem-6)&(pm[:,2]<146)&(np.abs(pm[:,0])<manga+4)
    def off(q,n):
        x=np.abs(q[:,0]); tor=sm(-x,-24,-18); b=.75+solta*sm(-q[:,2],-128,-100)*(1-.25*sm(-q[:,2],-96,-84)); m=.65+(1.9 if not punho else .9)*sm(x,20,manga)*(0.35 if manga>45 else 1); o=b*tor+m*(1-tor); f=.30*np.sin(q[:,2]*.42+q[:,0]*.33)*sm(-q[:,2],-122,-100)*tor+.22*np.sin(x*.55+q[:,2]*.3)*(1-tor)*(1.5 if manga>45 else .6); return o+f
    V=casca(C,sel,off,12); V=fora_de(V,C,.75); f0=lambda V:manga-np.abs(V['pos'][:,0])
    V=fatia(V,f0(V)); V=fatia(V,V['pos'][:,2]-hem); q=V['pos']; r=np.hypot(q[:,0]/1.05,(q[:,1]+1.6)); pl=140.4-gola-.44*(q[:,1]+1.6)-decote*sm(q[:,1],-1,8); V=fatia(V,np.maximum(pl-q[:,2],r-14.5-1.5*g)); return V
def laco_gola(V,g):
    t=V['t']; _,w=np.unique(V['pos'].round(2),axis=0,return_inverse=True); w=w.ravel(); T=w[t]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; q=np.sort(e,1); u,c=np.unique(q,axis=0,return_counts=True); b=u[c==1]; P0=np.zeros((w.max()+1,3)); P0[w]=V['pos']; m=P0[np.unique(b)]; m=m[(m[:,2]>124)&(np.abs(m[:,0])<17)]; an=np.arctan2(m[:,0],m[:,1]+1.6); az=np.linspace(-pi,pi,49)[:-1]; o=np.argsort(an); a=np.r_[an[o]-2*pi,an[o],an[o]+2*pi]; mm=np.r_[m[o],m[o],m[o]]; Q=np.stack([np.interp(az,a,mm[:,k]) for k in range(3)],1); 
    for _ in range(3): Q=.5*Q+.25*np.roll(Q,1,0)+.25*np.roll(Q,-1,0)
    return Q
def debrum(V,C,r=.42):
    Q=laco_gola(V,0); v,n,t,u,_=tubo(Q,r*.8,r*1.3,6,True); return peso(vira(malha_(v,n,t,np.c_[GO[0]+.002+u[:,1]*(GO[2]-GO[0]-.004),GO[1]+.045+u[:,0]*.02])),V)
def gola_polo(V,C,H,g):                              # gola dobrada de camisa polo
    Q=laco_gola(V,0); az=np.linspace(-pi,pi,49)[:-1]; ab=np.degrees(np.abs(az)); s=np.sign(az+1e-9); T=[]; kd=cKDTree(V['pos']); L=[]
    for sd in(1,-1):
        A=np.linspace(9,180,34); i=[np.interp(np.radians(A)*sd,az,Q[:,k],period=2*pi) for k in range(3)]; b=np.stack(i,1); fora=nz((b-[0,-1.6,0])*[1,1,0]); alt=b+[0,0,1.5]-fora*.35; pt=np.exp(-((A-20)/16.)**2); lg=4.2+1.9*pt; ext=b+fora*(lg*(.55+.25*sm(A,30,80)-.25*pt))[:,None]-np.stack([0*A,0*A,lg*(.75-.35*sm(A,30,90)+.25*pt)],1); R=[]
        for t in(-.3,0,.12,.35,.6,.8,1.):
            q=(b-[0,0,.6]-fora*.2)*(-t/.3)+alt*(1+t/.3) if t<=0 else alt*(1-t)+ext*t+np.array([0,0,.5])*np.sin(t*pi)
            if t>.2:
                for _ in range(3): d,j=kd.query(q,k=4); w=1/(d+.3); w/=w.sum(1,keepdims=True); c=(V['pos'][j]*w[...,None]).sum(1); n=nz((V['n'][j]*w[...,None]).sum(1)); q=q+n*np.maximum(.55-((q-c)*n).sum(1),0)[:,None]
            R.append(q)
        R=np.array(R); g_=np.stack(np.broadcast_arrays(GO[0]+.004+(A[None]-9)/171*.27,np.linspace(GO[1]+.005,GO[1]+.032,len(R))[:,None]),-1); W=grade(R,g_); k=W['pos'][-34:]-[0,-1.6,150]; W['n']*=np.sign((W['n'][-34:]*(nz(k*[1,1,0])+[0,0,.8])).sum()); L.append(dupla(peso(vira(W),V),.28))
    return junta(*L)
def botoes(V,zs,x=0.,r=.42,u=SW(2,0)):
    k=V['pos'][:,1]>2; kd=cKDTree(V['pos'][k][:,[0,2]]); e=trimesh.creation.icosphere(1,1.); L=[]
    for z in zs: i=kd.query([x,z],k=4)[1]; y=V['pos'][k][i,1].mean(); L.append(peso(vira(malha_(np.array(e.vertices)*[r,r*.45,r]+[x,y+.12,z],e.vertices,e.faces,u)),V))
    return junta(*L)
def shorts(C,z0,z1,solta,rng_=0):
    t=C['t']; pm=C['pos'][t].mean(1); d=DOM(C); ok=np.isin(d,[JA[x] for x in('pelvis','spine_01','thigh_l','thigh_r','thigh_twist_01_l','thigh_twist_01_r','calf_l','calf_r','calf_twist_01_l','calf_twist_01_r')])[t].all(1); sel=ok&(pm[:,2]<z1+4)&(pm[:,2]>z0-4)
    def off(q,n): m=sm(-np.abs(q[:,0]),-4.5,-1.); return (.7+solta*sm(-q[:,2],-82,-z0-4))*(1-.72*m*(q[:,2]<76))+.3*np.sin(q[:,2]*.38+q[:,0]*.5)*sm(-q[:,2],-76,-60)
    V=casca(C,sel,off,8); V=fora_de(V,C,.65); V=fatia(V,V['pos'][:,2]-z0); V=fatia(V,z1-V['pos'][:,2]); fr=V['n'][V['t']].mean(1)[:,1]>0; O=[]
    lx=np.abs(V['pos'][:,0]).max()+.5
    for s,k in((fr,0),(~fr,1)): Q=corta(V,s); q=Q['pos']; w=(PT[2]-PT[0])/2; setu(Q,np.c_[PT[0]+k*w+.004+(q[:,0]+lx)/(2*lx)*(w-.008),PT[1]+.004+(z1-q[:,2])/(z1-z0)*(PT[3]-PT[1]-.008)]); O.append(J_(Q))
    V=junta(*O); V['orig']=np.zeros((len(V['pos']),2)); return V
SHc='Shelly/Meshes/Clothing_Default/Shelly_Clothing_Default'
def calca(g,cargo=False,solta=0.):
    V=peca(SKM(P+'C/'+SHc),0); V=aplica(V,g); o=V['uv'][:,0].copy(); q=V['pos'].copy(); q[:,2]-=2.6*sm(-q[:,2],-22,-7); V=move(V,q)
    if cargo:
        q=V['pos'].copy(); x=np.abs(q[:,0]); lat=(np.abs(V['n'][:,0])>.72)&(V['n'][:,0]*q[:,0]>0); k=sm(q[:,2],41,43)*sm(-q[:,2],-60.5,-58.5)*lat*sm(-np.abs(q[:,1]+.5),-7,-5.4); q+=V['n']*(1.15*k)[:,None]; V=move(V,q)
    if solta: q=V['pos']+V['n']*(solta*sm(-V['pos'][:,2],-85,-55)*sm(V['pos'][:,2],6,14)*sm(np.abs(V['pos'][:,0]),1.5,4.5))[:,None]; V=move(V,q)
    setu(V,np.c_[PT[0]+(o[:,0]-.025)/.785*(PT[2]-PT[0]),PT[1]+(o[:,1]-.506)/.48*(PT[3]-PT[1]-.003)]); V['orig']=o; return V
def tenis(dx=-.14):
    V,PG=sk2.tenis(); V['uv']=V['uv'].copy(); V['uv'][:,:,0]+=dx; return V,[(a,(x+dx,y)) for a,(x,y) in PG]
def meia(C,z1):
    t=C['t']; pm=C['pos'][t].mean(1); V=casca(C,(pm[:,2]<z1+3)&(pm[:,2]>5),lambda q,n:np.full(len(q),.32),1); V=fatia(V,z1-V['pos'][:,2]); setu(V,np.c_[SX[0]+.005+(np.abs(V['pos'][:,0])%8)/8*.1,SX[1]+.002+(V['pos'][:,2]/z1)*.011]); return V
def chinelos(C):
    L=[]
    for s in(1,-1):
        q=C['pos'][(C['pos'][:,0]*s>0)&(C['pos'][:,2]<9)]; b=q[q[:,2]<5][:,:2]; c=b.mean(0); u,_,vt=np.linalg.svd(b-c,full_matrices=False); a=vt[0]*np.sign(vt[0][1]); l=np.array([a[1],-a[0]]); xy=np.c_[(b-c)@l,(b-c)@a]; hh=xy[ConvexHull(xy).vertices]; th=np.linspace(0,2*pi,37); R=np.array([((hh@np.array([np.cos(t),np.sin(t)]))).max() for t in th]); P2=np.c_[np.cos(th)*R,np.sin(th)*R]; dR=np.gradient(R,th); dR[0]=dR[-1]=(R[1]-R[-2])/(2*(th[1]-th[0])); P2=np.c_[np.cos(th)*R-np.sin(th)*dR,np.sin(th)*R+np.cos(th)*dR]*1.07; ce=P2[:-1].mean(0); mk=lambda k,z:np.c_[c+(ce+(P2-ce)*k)[:,:1]*l+(ce+(P2-ce)*k)[:,1:]*a,np.full(37,z)]
        G=np.stack([mk(.0,.42),mk(.9,.42),mk(1.0,.62),mk(1.05,.45),mk(1.05,-1.1),mk(1.0,-1.45),mk(0,-1.45)]); V=grade(G,SW(2,0),True,np.r_[c,-.4]); L.append(peso(V,C))
        z0=np.stack([mk(.02,.45),mk(.93,.46)]); W=grade(z0,SW(3,0),True); W['n'][:]=(0,0,1); W['pos'][:,2]+=.03; L.append(peso(vira(W),C))
        Y=np.linspace(1.0,8.2,9); an=np.radians(np.linspace(-4,184,25)); B=np.zeros((9,25,3)); full=np.c_[(q[:,:2]-c)@l,(q[:,:2]-c)@a,q[:,2]]
        for i,y in enumerate(Y):
            f=full[np.abs(full[:,1]-y)<1.6]; w0,w1=f[:,0].min(),f[:,0].max(); cx=(w0+w1)/2; r=np.array([(((f[:,0]-cx)*np.cos(t)+f[:,2]*np.sin(t))).max() for t in an]); dr=np.gradient(r,an); r=r+.55; X=cx+np.cos(an)*r-np.sin(an)*dr; Z=np.maximum(np.sin(an)*r+np.cos(an)*dr,-.3); yy=y+.7*np.cos(an)*0; B[i]=np.c_[c+X[:,None]*l+np.full((25,1),y)*a,Z]
        for _ in range(2): B[1:-1]=.5*B[1:-1]+.25*B[2:]+.25*B[:-2]
        V=grade(B,np.stack(np.broadcast_arrays(.725+.12*np.linspace(0,1,25)[None],.30+.09*np.linspace(0,1,9)[:,None]),-1),fora=np.r_[c+4.5*a,0]); L.append(dupla(peso(V,C),.35))
    return junta(*L)
def relogio(C,lado='l'):
    V,(c,e,x,y,cc,R)=pulso(C,lado,1.0,.12,SW(1,0)); th=np.linspace(0,2*pi,25); best=max(np.linspace(0,2*pi,24,endpoint=False),key=lambda t:(x*np.cos(t)+y*np.sin(t))[2]*1.0+(x*np.cos(t)+y*np.sin(t))[1]*-.3); d=x*np.cos(best)+y*np.sin(best); k=np.cross(e,d); r=np.interp(best,np.linspace(0,2*pi,29),R); o=c+x*cc[0]+y*cc[1]+d*(r+.1); ring=lambda rr,h:o+np.cos(th)[:,None]*e*rr+np.sin(th)[:,None]*k*rr+d*h; m=grade(np.stack([ring(1.9,0),ring(2.0,.45),ring(1.65,.62)]),SW(1,0),True,o); f=grade(np.stack([ring(1.66,.56),ring(.01,.58)]),SW(4,0),True); f['n'][:]=d; return junta(V,peso(m,C),peso(vira(f),C))
def caneta(V,x,z):
    k=V['pos'][:,1]>2; i=cKDTree(V['pos'][k][:,[0,2]]).query([x,z],k=4)[1]; y=V['pos'][k][i,1].mean()+.35; a=np.linspace(0,1,7)[:,None]; v,n,t,u,_=tubo(np.array([x,y,z-1.2])+a*np.array([-.5,.15,5.2]),.24,.24,6,cima=np.tile([0,1.,0],(7,1))); A=peso(vira(malha_(v,n,t,SW(5,0))),V); v,n,t,u,_=tubo(np.array([x-.12,y+.32,z+1.3])+a*np.array([-.3,.1,2.6]),.09,.09,4,cima=np.tile([0,1.,0],(7,1))); return junta(A,peso(vira(malha_(v,n,t,SW(1,0))),V))
def cos_(C,V,z0,z1):                                 # cos elastico da calca + cordao
    from scipy.spatial import ConvexHull; th=np.linspace(-pi,pi,65); L=[]; R0=[]
    Q=np.r_[C['pos'],V['pos']]; Q=Q[(np.abs(Q[:,0])<19)]
    def raio(z): q=Q[np.abs(Q[:,2]-z)<1.1][:,:2]; return q[ConvexHull(q).vertices]-[0,.6]
    def pol(h):                                      # raio do contorno em cada angulo
        a=np.r_[h,h[:1]]; o=np.zeros(65)
        for i,t in enumerate(th):
            d=np.array([np.sin(t),np.cos(t)])
            for u,v in zip(a[:-1],a[1:]):
                M=np.array([d,u-v]).T; 
                if abs(np.linalg.det(M))<1e-9: continue
                k,s=np.linalg.solve(M,u)
                if k>0 and -1e-6<=s<=1+1e-6: o[i]=max(o[i],k)
        return o
    zz=np.linspace(z0,z1,7); rr=np.array([pol(raio(z)) for z in zz]); rr=.25*np.roll(rr[:,:-1],1,1)+.5*rr[:,:-1]+.25*np.roll(rr[:,:-1],-1,1); rr=np.c_[rr,rr[:,:1]]; rr=np.maximum(rr,rr.mean(0)-.2); inf=np.array([.10,.42,.55,.58,.55,.42,.05]); P_=np.stack([np.stack([np.sin(th)*(r+o),.6+np.cos(th)*(r+o),np.full(65,z)],1) for z,r,o in zip(zz,rr,inf)])
    U_=np.stack(np.broadcast_arrays(FR[0]+.004+(th[None]+pi)/(2*pi)*(FR[2]-FR[0]-.008),FR[1]+.01+(1-np.linspace(0,1,7)[:,None])*.05),-1); B=peso(grade(P_,U_,True,np.array([0,.6,(z0+z1)/2])),C)
    y=P_[3,32,1]+.12; zc=(z0+z1)/2; cor=[]
    for s in(1,-1):
        q=np.array([[s*.15,y,zc],[s*.75,y+.35,zc+.2],[s*1.75,y+.25,zc-.15],[s*2.0,y+.15,zc-1.0],[s*1.2,y+.3,zc-1.0],[s*.2,y+.4,zc-.15]]); q2=np.array([[s*.1,y+.35,zc-.1],[s*.45,y+.5,zc-1.5],[s*.75,y+.55,zc-3.4],[s*.85,y+.6,zc-5.6]])
        for w in(q,q2):
            t=np.linspace(0,1,len(w)); f=np.linspace(0,1,15); from scipy.interpolate import CubicSpline; c=CubicSpline(t,w)(f); v,n,t_,u,_=tubo(c,.17,.17,6,cima=np.tile([0,1.,.01],(15,1))); cor.append(malha_(v,n,t_,SW(5,0)))
    e=trimesh.creation.icosphere(1,.34); cor.append(malha_(np.array(e.vertices)+[0,y+.42,zc-.1],e.vertices,e.faces,SW(5,0))); return B,junta(*[peso(vira(w),C) for w in cor])
def borda(V,sel,eixo,r=.24):                         # debrum fechado numa borda aberta; eixo = as 2 coordenadas do angulo
    t=V['t']; _,w=np.unique(V['pos'].round(2),axis=0,return_inverse=True); w=w.ravel(); T=w[t]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]; e=np.sort(np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]],1); u,c=np.unique(e,axis=0,return_counts=True); P0=np.zeros((w.max()+1,3)); P0[w]=V['pos']; m=P0[np.unique(u[c==1])]; m=m[sel(m)]
    c=(m.min(0)+m.max(0))/2; an=np.arctan2(m[:,eixo[0]]-c[eixo[0]],m[:,eixo[1]]-c[eixo[1]]); i=np.argsort(an); az=np.linspace(-pi,pi,49)[:-1]; Q=np.stack([np.interp(az,an[i],m[i,k],period=2*pi) for k in range(3)],1)
    for _ in range(2): Q=.5*Q+.25*np.roll(Q,1,0)+.25*np.roll(Q,-1,0)
    v,n,t_,u_,_=tubo(Q,r,r*1.7,6,True); return peso(vira(malha_(v,n,t_,np.c_[GO[0]+.002+u_[:,1]*(GO[2]-GO[0]-.004),GO[1]+.045+u_[:,0]*.02])),V)
def regata(C,H):
    S=camiseta(C,H,19.2,1.1,gola=-40,hem=80)
    q=S['pos']; S=fatia(S,10.9+8.*sm(-q[:,2],-127.5,-114.5)-np.abs(q[:,0]))
    q=S['pos']; y=sm(q[:,1],-7,3); fundo=5.+7.*y; S=fatia(S,np.hypot(q[:,0]/7.3,np.minimum(q[:,2]-140.5,0)/fundo)-1)
    q=S['pos']; S=corta(S,(q[S['t']].mean(1)[:,2]<143)); S=fora_de(S,C,.5)
    return S,[borda(S,lambda m:(np.abs(m[:,0])<8.)&(m[:,2]>122),(0,1),.26)]+[borda(S,lambda m,s=s:(m[:,0]*s>10.)&(m[:,2]>108),(1,2)) for s in(1,-1)]
def macacao(C,g):                                    # peca unica, da gola ao tornozelo
    t=C['t']; p=C['pos']; pm=p[t].mean(1); d=DOM(C); fora_=[JA[x] for x in JA if any(k in x for k in('hand','index','middle','ring','pinky','thumb','foot','ball','head','neck_02','weapon'))]; ok=~np.isin(d,fora_)[t].any(1)|((pm[:,2]<13)&(pm[:,2]>5.5)); sel=ok&(pm[:,2]>5.5)&(pm[:,2]<146)&(np.abs(pm[:,0])<62)
    def off(q,n):
        x=np.abs(q[:,0]); z=q[:,2]; br=sm(x,27,33)*(z>95); per=sm(-z,-84,-72); m=sm(-x,-5,-1.5)*per; o=.9+.8*(1-br)+1.0*br*(.6+.4*np.sin(x*.5))+1.3*per*(1-.8*m); return o+.32*np.sin(z*.42+q[:,0]*.33)*(1-br)+.35*np.sin(x*.7+z*.2)*br+.45*np.sin(z*.55)*sm(-z,-30,-12)
    V=casca(C,sel,off,10); V=fora_de(V,C,.6); V=fatia(V,58.6-np.abs(V['pos'][:,0])); V=fatia(V,V['pos'][:,2]-8.6); q=V['pos']; r=np.hypot(q[:,0]/1.05,q[:,1]+1.6); V=fatia(V,np.maximum(140.8-.44*(q[:,1]+1.6)-.6*sm(q[:,1],-1,8)-q[:,2],r-14.5-1.5*g))
    return uv_mac(fatia(V,V['pos'][:,2]-79.6),fatia(V,79.6-V['pos'][:,2]))
PB=(0.,.675,.87,.995)
def uv_mac(A,B):                                     # abre em volta do corpo, dos bracos e das pernas (sem esticar dos lados)
    t=A['t']; arm=np.isin(DOM(A),[JA[x+l] for x in('upperarm_','lowerarm_','upperarm_twist_01_','lowerarm_twist_01_','hand_') for l in 'lr'])[t].sum(1)>=2; mt=A['pos'][t].mean(1); O=[]; h=np.pi/2*1.22
    yc=lambda z:np.interp(z,[79,99,120,141],[.5,3.,-.5,-2.]); fr=mt[:,1]>yc(mt[:,2])
    for s,k in((fr&~arm,FR),(~fr&~arm,BK)): Q=corta(A,s); q=Q['pos']; y=q[:,1]-yc(q[:,2]); f=np.arctan2(q[:,0],y if k is FR else -y); f=f if k is FR else -f; O.append(setu(Q,np.c_[k[0]+.004+(np.clip(f,-h,h)/h+1)/2*(k[2]-k[0]-.008),k[1]+.004+(ZT-q[:,2])/(ZT-79.)*(k[3]-k[1]-.008)]))
    ex=np.array([[*seg('upperarm_l')[0]],[*seg('upperarm_l')[1]],[*seg('lowerarm_l')[1]]]); ax=np.abs(ex[:,0]); cy=lambda x:np.interp(x,ax,ex[:,1]); cz=lambda x:np.interp(x,ax,ex[:,2]); x=np.abs(mt[:,0]); up=mt[:,2]>cz(x)
    for s,k in((up&arm,0),(~up&arm,1)): Q=corta(A,s); q=Q['pos']; x=np.abs(q[:,0]); z=q[:,2]-cz(x); f=np.arctan2(q[:,1]-cy(x),z if k==0 else -z); H_=(MG[3]-MG[1])/2; O.append(setu(Q,np.c_[MG[0]+.004+np.clip((x-9)/50.5,0,1)*(MG[2]-MG[0]-.008),MG[1]+k*H_+.003+(np.clip(f,-h,h)/h+1)/2*(H_-.006)]))
    t=B['t']; mt=B['pos'][t].mean(1); L=[]; cx=lambda z:np.interp(z,[8,45,80],[17.3,13.2,10.]); cy=lambda z:np.interp(z,[8,45,80],[-4.2,.5,1.]); w=(PB[2]-PB[0])/4; i=0
    for s in(1,-1):
        for f_ in(1,-1):
            Q=corta(B,(mt[:,0]*s>0)&((mt[:,1]-cy(mt[:,2]))*f_>0)); q=Q['pos']; f=np.arctan2(q[:,0]-s*cx(q[:,2]),(q[:,1]-cy(q[:,2]))*f_); L.append(J_(setu(Q,np.c_[PB[0]+i*w+.004+(np.clip(f,-h,h)/h+1)/2*(w-.008),PB[1]+.004+(80.-q[:,2])/72.*(PB[3]-PB[1]-.008)]))); i+=1
    B=junta(*L); B['orig']=np.zeros((len(B['pos']),2)); return junta(*[J_(o) for o in O]),B
def suave(V,z=122,it=4):                             # pesos lisos em volta da gola: sem bico quando o tronco mexe
    p=V['pos']; W=np.zeros((len(p),67)); np.add.at(W,(np.arange(len(p))[:,None],V['gb'].astype(int)),V['bw']/255.); d,i=cKDTree(p).query(p,k=24); g=np.exp(-(d/2.2)**2); g/=g.sum(1,keepdims=True); k=(sm(p[:,2],z,z+7)*sm(-np.abs(p[:,0]),-17,-11))[:,None]
    for _ in range(it): W=W*(1-k)+(W[i]*g[...,None]).sum(1)*k
    o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True); b=np.floor(w*255).astype(int); b[:,0]+=255-b.sum(1); V=dict(V); V['gb']=np.where(b>0,o,0).astype('u1'); V['bw']=b.astype('u1'); return V
def traje(n,skin=0):
    C,H,g=corpo_(n); R=dict(C=C,H=H,g=g,pg=None); LX_=LX
    if n=='cau' and skin: S,R['pt']=macacao(C,g); R['ac']=[debrum(S,C,.5),cabelo(H,'crespo'),oculos(H,*CFG[n]['oculos'][:3]),chinelos(C)]; R['pele']=dict(manga=57.,pe=0,perna=10.); R['lx']=27.; R['camisa']=dupla(S,.16); return R
    if n=='cau': S=camiseta(C,H,38,3.0,decote=.6,g=g,hem=77.5); R['pt']=shorts(C,40,93,3.6); R['ac']=[debrum(S,C),cabelo(H,'crespo'),oculos(H,*CFG[n]['oculos'][:3]),chinelos(C)]; R['pele']=dict(manga=36.5,pe=0,perna=41.5)
    if n=='gus': S=camiseta(C,H,35,3.2,decote=5.5,gola=.9,hem=78.5); R['ac']=[debrum(S,C,.36),cabelo(H,'cacho'),oculos(H,*CFG[n]['oculos'][:3])]; R['pt']=calca(0,solta=1.5); R['te'],R['pg']=tenis(); R['pele']=dict(manga=33.5)
    if n=='caio' and not skin: S=camiseta(C,H,60.5,1.7,gola=1.1,decote=1.0,punho=True,hem=80); R['ac']=[debrum(S,C),bone(H),corrente(H,C),relogio(C,'l' if seg('hand_l' if 0 else 'lowerarm_l')[1][0]>0 else 'r')]; R['pt']=calca(0,True); R['te'],R['pg']=tenis(); R['pele']=dict(manga=59)
    if n=='caio' and skin: S=camiseta(C,H,36,3.2,gola=1.1,decote=1.0,hem=78); R['ac']=[debrum(S,C),bone(H),corrente(H,C),relogio(C,'l' if seg('lowerarm_l')[1][0]>0 else 'r')]; R['pt']=shorts(C,44,90,3.2); R['ac'].append(meia(C,23)); R['te'],R['pg']=tenis(); R['pele']=dict(manga=34.5,pe=21,perna=45.5)
    if n=='binha' and not skin: S=camiseta(C,H,35,1.7,decote=.3,hem=80); R['ac']=[gola_polo(S,C,H,g),botoes(S,(137.2,132.6)),pulso(C,'l' if seg('lowerarm_l')[1][0]>0 else 'r',.18,.12,SW(1,0))[0]]; R['pt']=calca(0,True); R['te'],R['pg']=tenis(); R['pele']=dict(manga=33.5)
    if n=='binha' and skin: S=camiseta(C,H,35,2.2,decote=.3,hem=79); R['ac']=[gola_polo(S,C,H,g),botoes(S,(137.2,132.8,128.4)),caneta(S,8.2,122.5)]; R['pt']=shorts(C,45,90,2.8); R['ac'].append(meia(C,22)); R['te'],R['pg']=tenis(); R['pele']=dict(manga=33.5,pe=20,perna=46.5)
    if n=='luis' and skin: from luis_casaco import traje_gatuno; return traje_gatuno(C,H,g,R)
    if n=='luis': S=camiseta(C,H,37,2.4,gola=.7,decote=1.0,g=g,hem=80.5); S=suave(S); R['pt']=shorts(C,41,92,3.4); R['ac']=[debrum(S,C),cabelo(H,'baixo')]; R['pele']=dict(manga=35.5,pe=-2,perna=42.5)
    if n=='novo' and skin:                           # regata de academia
        pt=calca(0,solta=1.3); S,bd=regata(C,H); R['pt']=pt; R['ac']=[junta(*bd),cabelo(H,'baixo')]; R['te'],R['pg']=tenis(); R['pele']=dict(manga=0)
    if n=='novo' and not skin:
        pt=calca(0,solta=1.3); q=pt['pos'].copy(); k=sm(q[:,2],77,89); q[:,0]*=1-.14*k; q[:,1]=.6+(q[:,1]-.6)*(1-.12*k); pt=move(pt,q); pt=fatia(pt,89.4-pt['pos'][:,2]); pt=fora_de(pt,C,.45,pt['pos'][:,2]>70); B,fio=cos_(C,pt,88.2,91.6); R['pt']=pt; R['camisa']=B; R['lx']=21.; R['ac']=[fio,cabelo(H,'baixo')]; R['te'],R['pg']=tenis(); R['pele']=dict(manga=0); return R
    S=fora_de(S,R['pt'],.7,(S['pos'][:,2]<98)); S,R['lx']=uv_camisa(S); R['camisa']=dupla(S,.16); return R
if __name__=='__main__':
    for n,k in(('cau',0),('gus',0),('caio',0),('caio',1),('binha',0),('binha',1),('novo',0),('novo',1),('cau',1),('luis',0),('luis',1)):
        if len(sys.argv)>1 and n+str(k) not in sys.argv[1:]: continue
        R=traje(n,k); H=R.pop('H'); R['zol']=H.zol; R['hp']=H.hp; R['ht']=H.t; pickle.dump(R,open(P+f'am/tr_{n}{k}.pkl','wb')); print(n,k,'camisa',len(R['camisa']['pos']),'pt',len(R['pt']['pos']),'ac',[len(a['pos']) for a in R['ac']],'lx',round(R['lx'],1))
