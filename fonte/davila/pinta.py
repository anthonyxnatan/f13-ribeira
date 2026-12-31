from base import *; import numba as nb, cv2; from scipy.interpolate import RBFInterpolator; from tex import Tex
G=pickle.load(open(P+'dv/geo.pkl','rb')); N=2048; rng=np.random.default_rng(5); lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,0)**(1/2.4)-.055); sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
@nb.njit(cache=True)
def _r(uv,tri,at,N,o):
    for t in range(len(tri)):
        a,b,c=tri[t]; x0,y0=uv[a,0]*N,uv[a,1]*N; x1,y1=uv[b,0]*N,uv[b,1]*N; x2,y2=uv[c,0]*N,uv[c,1]*N; d=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(d)<1e-9: continue
        for y in range(max(0,int(min(y0,y1,y2)-2)),min(N,int(max(y0,y1,y2)+3))):
            for x in range(max(0,int(min(x0,x1,x2)-2)),min(N,int(max(x0,x1,x2)+3))):
                px,py=x+.5,y+.5; l=((y1-y2)*(px-x2)+(x2-x1)*(py-y2))/d; m=((y2-y0)*(px-x2)+(x0-x2)*(py-y2))/d; n=1-l-m
                if l>-.03 and m>-.03 and n>-.03:
                    for k in range(at.shape[1]): o[y,x,k]=l*at[a,k]+m*at[b,k]+n*at[c,k]
def rast(uv,tri,at,N=N): o=np.full((N,N,at.shape[1]),np.nan,np.float32); _r(uv.astype(np.float64),tri.astype(np.int64),at.astype(np.float64),N,o); return o
def ru(s,a=1,sy=None): n=cv2.GaussianBlur(rng.standard_normal((N,N)).astype(np.float32),(0,0),s,sigmaY=sy or s); return n/n.std()*a
fbm=lambda:(ru(90)+.8*ru(40)+.6*ru(16)+.4*ru(6))/1.45
trama=lambda:(ru(1.6,1,.6)+ru(.6,1,1.6))*.7
def normal(h,f): h=np.asarray(h,np.float32); gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3); n=np.dstack([-gx*f,-gy*f,np.ones_like(h)]); return n/np.linalg.norm(n,axis=2,keepdims=True)
def borra(im,ok,it=5):
    o=im.astype(np.float32).copy(); m=ok.astype(np.float32)
    for _ in range(it): k=cv2.blur(m,(7,7)); c=cv2.blur(o*m[...,None],(7,7))/np.maximum(k,1e-6)[...,None]; n=(m==0)&(k>0); o[n]=c[n]; m[n]=1
    return o
def setu(V,u): V['uv']=np.repeat(np.asarray(u,np.float32)[:,None],2,1)
def sv(a,n): Image.fromarray(np.clip(a+.5,0,255).astype('u1')).save(P+'dv/'+n+'.png')
# ================= pagina 1 (torso): colete, saia, faixa, cinto, metal
def torso():
    V=G['colete']; t=V['t']; fr=V['n'][t].mean(1)[:,1]>0; A,B=corta(V,fr),corta(V,~fr)
    for q,u0 in((A,.02),(B,.51)): setu(q,np.c_[u0+(q['pos'][:,0]*(1 if u0<.1 else -1)+28)/56*.47,.02+(175-q['pos'][:,2])/68*.47])
    pcs=dict(frente=A,costas=B,saia=G['saia'],faixa=G['faixa'],cinto=G['cinto'],ferro=G['ferro'],panos=G['panos'])
    d=np.zeros((N,N,3),np.float32); h=np.zeros((N,N),np.float32); r=np.zeros((N,N,3),np.float32); r[:]=(205,0,255); cheio=np.zeros((N,N),bool); AM=np.float32([176,134,60]); RX=np.float32([80,58,74]); F1,F2,T=fbm(),fbm(),trama()
    def amarelo(ok,X,Z,cava=None,barra=None,ab=None):
        c=AM*(1+.10*F1+.07*F2+.05*T)[...,None]; suj=np.clip((F1+.8*F2)*.6-.55,0,1)*.55; 
        if barra is not None: suj=np.maximum(suj,sm(-barra,-5,-.2)*(.55+.25*F2))
        c=c*(1-suj[...,None])+np.float32([104,70,34])*suj[...,None]; hh=T*.35+F2*.3
        for dist in(cava,barra,ab):
            if dist is None: continue
            b=(dist<1.3); c=np.where(b[...,None],c*.72+np.float32([20,10,2]),c); st=(np.abs(dist-1.05)<.13)&(np.mod((X*1.3+Z*1.7),1)<.6); c=np.where(st[...,None],np.float32([92,60,26]),c); hh=hh+np.where(b,1.6,0)-np.where(np.abs(dist-1.35)<.14,2.2,0)
        return c,hh
    for k,q in pcs.items():
        ex=q.get('cava'); M=rast(q['uv'][:,0],q['t'],np.c_[q['pos'],ex if ex is not None else np.zeros(len(q['pos'])),q['uv'][:,0]]); ok=~np.isnan(M[...,0]); M=np.nan_to_num(M); X,Y,Z,CV=[M[...,i] for i in range(4)]; cheio|=ok
        if k in('frente','costas'):
            c,hh=amarelo(ok,X,Z,CV); 
            if k=='frente':
                pl=np.abs(X-.9)<1.9; c=np.where(pl[...,None],c*.62+np.float32([12,5,0]),c); e=np.abs(np.abs(X-.9)-1.55)<.13; c=np.where((e&(np.mod(Z,.9)<.55))[...,None],np.float32([64,40,18]),c); hh=hh+np.where(pl,2.4,0)
                cx=-2.7+.5*np.sin(Z*.45)+.35*F2; lar=1.5+.5*np.sin(Z*.31+1)+.5*F1; s=sm(-(np.abs(X-cx)-lar),-.35,.25)*sm(-Z,-164,-160); go=0
                for gx,gz,gr in((3.6,144,1.3),(4.4,142.2,.5),(3.2,139.5,.9),(-5.2,150,.3),(-5.6,143.5,.45),(4.6,147.8,.3),(3.4,152.5,.35)): go=np.maximum(go,sm(-(np.hypot(X-gx,(Z-gz)*.8)-gr-.65*F2-.3*ru(3)),-.2,.2))
                s=np.clip(np.maximum(s,go)*(.86+.12*F2),0,.96); c=c*(1-s[...,None])+np.float32([88,34,18])*(1+.12*T[...,None])*s[...,None]
                for z in(158.6,152.6,146.6,140.6,135.6): c=c*(1-.55*np.exp(-(np.hypot(X-.9,Z-z)/1.35)**4))[...,None]
        elif k=='saia':
            u,v=M[...,4],M[...,5]; ba=(.70-v)/.10*30; ab=(u-.02)/.5*70; c,hh=amarelo(ok,X,Z,None,ba,ab); hh=hh*1.
        elif k in('faixa','panos'):
            u,v=M[...,4],M[...,5]; c=RX*(1+.11*F1+.06*F2+.07*T)[...,None]; 
            if k=='faixa': c=c*(1+.16*np.sin(v*N*.16+F1*1.5+u*22))[...,None]; hh=T*.4+1.3*np.sin(v*N*.16+F1*1.5+u*22)
            else: c=c*(1+.13*np.sin(u*N*.13+F1))[...,None]*np.clip(1.05-.35*sm(v,.86,.95)*(ru(1.2,1,9)>.2),.5,1.1)[...,None]; hh=T*.4+1.2*np.sin(u*N*.13+F1)+ru(1.2,.5,9)
        elif k=='cinto':
            u,v=M[...,4],M[...,5]; c=np.float32([27,24,24])*(1+.16*F1+.10*F2+.06*ru(2))[...,None]; w=(v-.88)/.07; bd=np.minimum(w,1-w); c=np.where((np.abs(bd-.09)<.012)[...,None],np.float32([58,48,42]),c); hh=F2*.5+ru(2,.35)-np.where(np.abs(bd-.09)<.012,1.5,0); fu=np.hypot((np.mod((u-.02)/.58*30,1)-.5)*(.58/30*N),(w-.5)*.07*N); c=np.where((fu<5.5)[...,None],np.float32([92,72,40]),c); c=np.where((fu<3)[...,None],np.float32([6,5,5]),c); hh=hh+np.where(fu<5.5,1.5,0)-np.where(fu<3,4,0); r[ok]=(125,0,255); r[ok&(fu<5.5)&(fu>=3)]=(90,200,255)
        else: c=np.tile(np.float32([176,132,66]),(N,N,1))*(1+.1*ru(2))[...,None]; hh=ru(2,.4); ok2=np.zeros_like(ok); ok2[1920:1975,1920:1975]=1; ok=ok2; r[ok]=(88,235,255); cheio|=ok
        if k not in('cinto','ferro'): r[ok]=(218,0,255)
        d[ok]=c[ok]; h[ok]=hh[ok]
    n=normal(h,.10); sv(borra(d,cheio),'torso_D'); sv(borra(n*127.5+127.5,cheio),'torso_N'); sv(r,'torso_R'); return junta(*[J_(q) for q in pcs.values()])
J_=lambda V:{k:V[k] for k in('pos','n','tn','sg','uv','gb','bw','t')}
# ================= pagina 2: camisa, gola, calca, botas
def pernas():
    C,O,K_,B,S=[G[k] for k in('camisa','gola','calca','bota','canos')]; oC,oK,oB=C['uv'][:,0].copy(),K_['uv'][:,0].copy(),B['uv'][:,0].copy()
    setu(C,np.c_[np.where(oC[:,0]>.87,.656+(oC[:,0]-.87)*.15,oC[:,0]*.755),oC[:,1]]); setu(O,np.c_[.685+O['uv'][:,0,0]*.30,.34+O['uv'][:,0,1]*.13]); setu(B,np.c_[.675+(oB[:,0]-.525)/.471*.32,.50+(oB[:,1]-.446)/.546*.49])
    s='CT/Characters/Counselors/Shelly/Textures/Clothing_Default/T_Shelly_Counselor_Clothing_Default_'; sN=Tex(s+'N').img()[...,:3].astype(np.float32)/127.5-1; H='png/T_Head_Counselor_Clothes_'; hD,hN,hR=[np.asarray(Image.open(P+H+x+'.png').convert('RGB')).astype(np.float32) for x in('D','N','RMA')]; hN=hN/127.5-1
    am=lambda im,u:cv2.remap(im,(u[...,0]*im.shape[1]-.5).astype(np.float32),(u[...,1]*im.shape[0]-.5).astype(np.float32),cv2.INTER_LINEAR)
    d=np.zeros((N,N,3),np.float32); n=np.zeros((N,N,3),np.float32); n[...,2]=1; r=np.zeros((N,N,3),np.float32); r[:]=(218,0,255); cheio=np.zeros((N,N),bool); F1,F2,T=fbm(),fbm(),trama(); VD=np.float32([58,86,70]); mi=normal(T*.4+F2*.3,.10)
    for k,V,o in(('camisa',C,oC),('gola',O,O['uv'][:,0]),('calca',K_,oK),('bota',B,oB),('canos',S,S['uv'][:,0])):
        M=rast(V['uv'][:,0],V['t'],np.c_[o,V['pos']]); ok=~np.isnan(M[...,0]); M=np.nan_to_num(M); X,Y,Z=M[...,2],M[...,3],M[...,4]; cheio|=ok
        if k in('camisa','gola'):
            c=VD*(1+.11*F1+.08*F2+.07*T)[...,None]; cl=np.clip(F1*.5-.35,0,1)*.4; c=c*(1-cl[...,None])+np.float32([104,128,104])*cl[...,None]; nn=mi
            if k=='camisa': q=am(sN,M[...,:2]); q=q*np.float32([.8,.8,1]); nn=q+mi*np.float32([1,1,0]); pu=sm(np.abs(X),68.2,68.5); c=c*(1-.18*pu)[...,None]
            else: v=np.mod(M[...,1]-.34-.013-.0,.065*1.)/.13; w=(M[...,1]-.34)/.13; w=np.where(w>.5,w-.5,w); bd=.46-w; st=(np.abs(bd-.035)<.006); c=np.where(st[...,None],c*.6,c)
        elif k=='calca':
            c=np.float32([58,38,28])*(1+.14*F1+.10*F2+.08*T)[...,None]; q=am(sN,M[...,:2]); nn=q*np.float32([.8,.8,1])+mi*np.float32([1,1,0]); la=np.abs(X)>15.2
            for z,e in((60,.35),(86,.35),(80.5,.3)): l=la&(np.abs(Z-z)<e); c=np.where(l[...,None],c*.68,c)
            for y in(-6.5,6.5): l=la&(np.abs(Y-y)<.3)&(Z>60)&(Z<86); c=np.where(l[...,None],c*.68,c)
        elif k=='bota':
            D=am(hD,M[...,:2]); g=D.mean(2,keepdims=True); c=np.float32([42,31,25])*np.clip(.55+g/140,.4,1.5)*(1+.12*F1)[...,None]; nn=am(hN,M[...,:2]); r[ok]=(150,0,235)
        else:
            c=np.float32([47,37,32])*(1+.15*F1+.12*F2+.05*ru(2))[...,None]; nn=normal(F2*.8+ru(2,.5)+ru(7,.6),.10); r[ok]=(165,0,245); v=M[...,1]; l=(np.abs(v-.310)<.0022)|(np.abs(v-.232)<.0018); c=np.where(l[...,None],np.float32([86,62,40]),c); po=np.clip(F1*.6-.3,0,1)[...,None]*.3; c=c*(1-po)+np.float32([80,64,50])*po
        d[ok]=c[ok]; n[ok]=np.broadcast_to(nn,n.shape)[ok]
    n/=np.maximum(1e-3,np.linalg.norm(n,axis=2,keepdims=True)); sv(borra(d,cheio),'pernas_D'); sv(borra(n*127.5+127.5,cheio),'pernas_N'); sv(r,'pernas_R'); return junta(*[J_(q) for q in(C,O,K_,B,S)])
# ================= chapeu
def chapeu():
    V=G['chapeu']; F1,F2,T=fbm(),fbm(),trama(); c=np.float32([48,34,26])*(1+.16*F1+.10*F2+.12*ru(1))[...,None]; v=np.mgrid[0:N,0:N][0]/N; u=np.mgrid[0:N,0:N][1]/N; pel=np.zeros((N,N),np.float32)
    for a,b in((.02,.36),(.38,.70)): w=(v-a)/(b-a); pel=np.maximum(pel,((w>=0)&(w<=1))*(sm(-w,-.16,0)*.8+sm(w,.90,1)*.5+sm(np.abs(u-.5),.36,.48)*.5))
    k=np.clip(pel*(.45+.30*F2+.2*ru(2)),0,.8)[...,None]; c=c*(1-k)+np.float32([104,74,48])*k; esc=((v>.70)&(v<.96)); c=np.where(esc[...,None],c*.5,c); c=np.where((v>.962)[...,None],np.float32([96,64,40])*(1+.2*T+.15*np.sin((u*2+v)*N*.35))[...,None],c)
    l=(np.abs(v-.052)<.0016)|(np.abs(v-.40)<.0016); c=np.where(l[...,None],np.float32([24,16,12]),c); h=ru(1.1,.7)+F2*.5-np.where(l,1.5,0); sv(c,'chapeu_D'); sv(normal(h,.10)*127.5+127.5,'chapeu_N'); r=np.zeros((N,N,3),np.float32); r[:]=(225,0,255); sv(r,'chapeu_R'); return J_(V)
# ================= pele: rosto projetado da imagem de referencia
def rosto():
    V=G['corpo']; u=V['uv'][:,0].astype(float); t=V['t']; uc=u[t].mean(1); cab=(uc[:,0]<.535)&(uc[:,1]<.36); mao=(uc[:,0]>.09)&(uc[:,0]<.46)&(uc[:,1]>.335)&(uc[:,1]<.565)&(np.abs(V['pos'][t][:,:,0]).mean(1)>60); pe=~cab&~mao&(np.abs(V['pos'][t][:,:,0]).max(1)<13)&(V['pos'][t][:,:,2].min(1)>146)&(uc[:,0]>.44)&(uc[:,1]>.28)&(uc[:,1]<.45); A,B=corta(V,cab),corta(V,mao); PE=corta(V,pe); PE['pos']=PE['pos']-PE['n']*(1.7*sm(-PE['pos'][:,2],-162.5,-157))[:,None]; oP=PE['uv'][:,0].astype(float); print('peito',len(PE['t']),oP.min(0),oP.max(0)); oA,oB=A['uv'][:,0].astype(float),B['uv'][:,0].astype(float); setu(A,oA*1.875); setu(B,np.c_[.02+(oB[:,0]-.09)*1.33,.695+(oB[:,1]-.335)*1.33]); PB=B; B=junta(J_(B),J_(PE)); oB=np.r_[oB,oP]; setu(B,np.r_[np.c_[.02+(oB[:len(PB['pos']),0]-.09)*1.33,.695+(oB[:len(PB['pos']),1]-.335)*1.33],np.c_[.51+(oP[:,0]-.44)*.86,.70+(oP[:,1]-.28)*1.0]]); print('uv',A['uv'].max((0,1)),B['uv'].max((0,1)),len(t),cab.sum(),mao.sum())
    bF=lin(Tex(P+'C/Tough/Textures/T_Tough_Guy_Face_D').img()[...,:3].astype(float)/255).astype(np.float32); bN=Tex(P+'C/Tough/Textures/T_Tough_Guy_Body_N').img()[...,:3].astype(np.float32); am=lambda im,m:cv2.remap(im,(m[...,0]*im.shape[1]-.5).astype(np.float32),(m[...,1]*im.shape[0]-.5).astype(np.float32),cv2.INTER_CUBIC)
    MA=rast(A['uv'][:,0],A['t'],np.c_[oA,A['nu'],A['n'],A['orig']]); MB=rast(B['uv'][:,0],B['t'],np.c_[oB,B['pos']]); ok=~np.isnan(MA[...,0]); okb=~np.isnan(MB[...,0]); MA,MB=np.nan_to_num(MA),np.nan_to_num(MB); X,Y,Z,nx,ny,nz_=[MA[...,i] for i in range(2,8)]; Xo,Yo,Zo=[MA[...,i] for i in range(8,11)]
    ref=np.asarray(Image.open('/mnt/user-data/uploads/f2c3c474-image.png').convert('RGB')).astype(np.float32)/255; L=lin(ref).astype(np.float32); alvo=lin(np.array([126,80,54])/255.)
    def tom(b,m): k=m.astype(np.float32); lo=np.stack([cv2.GaussianBlur(b[...,i]*k,(0,0),45) for i in range(3)],-1)/np.maximum(cv2.GaussianBlur(k,(0,0),45),.01)[...,None]; return np.clip(alvo*(b/np.maximum(lo,.01))**.8*(lo/np.maximum(np.median(lo[m],0),.01))**.35,0,1)
    base=np.where(ok[...,None],am(bF,MA[...,:2]),am(bF,MB[...,:2])).astype(np.float32); pele=np.zeros((N,N,3)); pele[ok]=0
    lisa=alvo*(1+(ru(30,.05)+ru(5,.03)+ru(1.1,.05))[...,None]*np.array([.8,1,1.1])); mao_=tom(base,okb); palma=0; col=lisa.copy(); col[okb]=mao_[okb]
    zol=K.C[K.OLHO_E+K.OLHO_D][:,2].mean(); C=K.C+0; pts=np.c_[C[:,0],C[:,2]]; _,i=np.unique(pts.round(2),axis=0,return_index=True)
    def proj(lm):                                  # foto -> frente do rosto, com luz achatada
        f=RBFInterpolator(pts[i],lm[i][:,:2],kernel='thin_plate_spline',smoothing=1.,degree=1); fr=ok&(ny>.05)&(Z>zol-9.5)&(Z<zol+7)&(np.abs(X)<9); return f,fr
    f,fr=proj(K.ref); pm=((ref[...,0]>ref[...,2]+.05)&(ref[...,0]>.16)).astype(np.float32); hull=np.zeros(ref.shape[:2],np.uint8); cv2.fillConvexPoly(hull,cv2.convexHull(K.ref[:,:2].astype(np.float32)).astype(np.int32),1); hull=cv2.dilate(hull,np.ones((9,9))); pm*=hull; s=26; bl=np.stack([cv2.GaussianBlur(L[...,k]*pm,(0,0),s) for k in range(3)],-1)/np.maximum(cv2.GaussianBlur(pm,(0,0),s),.03)[...,None]
    rat=np.clip(L/np.maximum(bl,.004),.01,2.4).astype(np.float32); glo=np.median(L[pm>0],0); rat=rat*(np.clip(bl/glo,.3,2.2)**.18).astype(np.float32)
    big=cv2.resize(rat,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); big=np.clip(big+1.0*(big-cv2.GaussianBlur(big,(0,0),3.2)),.01,2.6)
    def pega_(sx):
        q=f(np.c_[sx*X[fr]+(0 if sx>0 else .1),Z[fr]]); mx=np.zeros((N,N),np.float32); my=mx.copy(); mx[fr]=q[:,0]*3+1; my[fr]=q[:,1]*3+1; return cv2.remap(big,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    a,b=pega_(1),pega_(-1); wx=sm(X,-3.4,-.6)[...,None]; wq=wx; det=np.zeros((N,N,3),np.float32); det[fr]=a[fr]*wx[fr]+b[fr]*(1-wx[fr]) if a.shape[0]==N else 0; det=det[fr]; DT=np.ones((N,N,3),np.float32); DT[fr]=det; lu=DT.mean(2,keepdims=True); esc=1-sm(lu,.34,.74); vz=cv2.GaussianBlur((esc[...,0]*fr).astype(np.float32),(0,0),7)[...,None]; DT=DT*(1-esc*.60*sm(vz,.16,.42)); DT=np.where((vz<.16)&(DT<.8),DT*.35+.8*.65,DT).astype(np.float32); perto=np.zeros((N,N),np.float32); perto[fr]=1-sm(cKDTree(K.C).query(np.c_[Xo[fr],Yo[fr],Zo[fr]])[0],1.0,2.0)
    w=perto*sm(ny,.12,.45)*sm(-Z,-(zol+5.6),-(zol+4.2))*sm(Z,zol-8.6,zol-7.4)*sm(-np.abs(X),-7.0,-5.4); w=cv2.GaussianBlur((w*fr).astype(np.float32),(0,0),4)[...,None]; foto=np.clip(alvo*DT*1.02,0,1); col=col*(1-w)+foto*w
    # cabelo bem curto e cacheado (aparece se o chapeu cair)
    hl=zol+5.7-.018*X**2; topo=sm(Z,hl-.25,hl+.35)*(Y>0)+sm(Z,zol+2.,zol+3.2)*(Y<=0); lado=sm(-Y,-3.8,-3.1)*sm(Z,zol-.9+np.clip(Y,0,9)*.0,zol+.4); nuca=sm(-Y,-.6,.6)*sm(Z,zol-6.4,zol-5.0); ore=(np.abs(Xo)>7.0)&(Yo>-4.2)&(Yo<3)&(Z<zol+2.6)&(Z>zol-5.5); cab_=np.clip(np.maximum.reduce([topo,lado,nuca]),0,1)*ok*~ore; cab_=cv2.GaussianBlur(cab_.astype(np.float32),(0,0),3); cr=ru(3.0)+.8*ru(1.6)+.4*ru(.8); dens=np.clip(cab_*1.35+cr*.10*(cab_<.95),0,1)[...,None]*(cab_>.02)[...,None]; hc=lin(np.array([24,18,16])/255.)*(1+.55*np.clip(cr,-1.4,2.4))[...,None]; col=col*(1-dens)+np.clip(hc,.0015,1)*dens
    n=np.where(ok[...,None],am(bN,MA[...,:2]),am(bN,MB[...,:2])).astype(np.float32)/127.5-1; liso=cv2.GaussianBlur(n,(0,0),14); n=n*(1-dens)+(liso+normal(cr.astype(np.float32),.5)*np.float32([1,1,0]))*dens; n/=np.maximum(1e-3,np.linalg.norm(n,axis=2,keepdims=True))
    m=ok|okb; sv(borra(srgb(np.clip(col,0,1))*255,m),'pele_D'); sv(borra(n*127.5+127.5,m),'pele_N'); r=np.zeros((N,N,3),np.float32); r[...,0]=150+50*dens[...,0]; r[...,2]=255; r[okb]=(160,0,255); sv(r,'pele_R'); return junta(J_(A),J_(B))
if __name__=='__main__':
    sl=[rosto(),torso(),pernas(),J_(G['olhos'])]; pickle.dump((sl,chapeu()),open(P+'dv/pronto.pkl','wb')); print([len(x['pos']) for x in sl])
