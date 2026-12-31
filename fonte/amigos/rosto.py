from gb import *; import numba as nb; from scipy.interpolate import RBFInterpolator; from tex import Tex
exec(open(P+'dv/pinta.py').read().split("lin=lambda")[0].split("N=2048;")[0].split("G=pickle")[0].replace("from base import *;","")) if 0 else None
N=2048; rng=np.random.default_rng(5); lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,0)**(1/2.4)-.055)
src=open(P+'dv/pinta.py').read(); a=src.index("@nb.njit"); b=src.index("# ================= pagina 1"); exec(src[a:b].replace("(cache=True)",""))
ARM=dict(habo=dict(l=[([(258,111),(264,106),(280,105),(300,107),(306,112),(305,125),(300,139),(284,143),(261,140),(256,120),(258,111)],5),([(322,114),(327,107),(350,105),(371,109),(374,117),(372,137),(355,144),(334,142),(327,135),(322,124),(322,114)],5)],p=[[(303,104),(325,104),(325,119),(317,115),(311,115),(303,119)],[(247,105),(259,105),(258,121),(247,123)],[(369,106),(383,108),(391,126),(380,121),(373,121)],[(339,108),(350,108),(349,142),(339,142)]]),
 cau=dict(l=[([(463,180),(478,177),(520,175),(560,177),(590,177),(625,174),(660,176),(690,181)],10),([(479,182),(477,200),(480,222),(488,232),(505,236),(540,235),(553,226),(560,205),(563,184)],9),([(586,184),(589,208),(597,228),(612,237),(640,238),(665,235),(675,222),(678,200),(677,182)],9)],p=[[(460,176),(481,176),(480,204),(462,204)],[(676,176),(694,180),(694,204),(678,200)],[(554,176),(592,176),(588,192),(576,184),(562,192)],[(604,203),(622,203),(623,236),(600,230)],[(482,184),(502,184),(499,226),(484,222)]]),
 gus=dict(l=[([(871,120),(880,113),(900,110),(920,114),(933,122),(938,133),(934,148),(922,160),(905,167),(888,163),(875,152),(870,135),(871,120)],7),([(866,112),(836,172)],9),([(938,127),(948,125),(958,131)],8),([(958,133),(970,128),(985,127),(1005,133),(1018,143),(1020,158),(1016,172),(1005,184),(990,187),(973,181),(962,168),(957,150),(958,133)],7)],p=[[(860,107),(874,110),(870,128),(860,124)],[(1014,138),(1036,144),(1034,158),(1020,156)]]))
MAID=bool(os.environ.get('MAID'))
def rosto(n):
    c=CFG[n]; H=Cabeca(n); K=H.K; B=K.B; uv=B['uv'][:,0].astype(float)%1; tri=B['idx'].reshape(-1,3); M=rast(uv,tri,np.c_[B['pos'],d8(B['tz']),H.hp]); X,Y,Z,nx,ny=[M[...,i] for i in(0,1,2,3,4)]; ok=~np.isnan(X); cab=ok&(Z>136)&(np.abs(X)<11); X,Y,Z,nx,ny=[np.nan_to_num(q) for q in(X,Y,Z,nx,ny)]; pc=B['pos']; Xc,Yc,Zc=[np.nan_to_num(M[...,i]) for i in(6,7,8)]
    ref=np.asarray(Image.open(f"/mnt/user-data/uploads/{c['foto']}-image.png").convert('RGB')).copy(); lm=K.ref; zol=H.zol
    pol=lambda ids:lm[ids][:,:2].astype(np.int32); hull=np.zeros(ref.shape[:2],np.uint8); cv2.fillConvexPoly(hull,cv2.convexHull(lm[:,:2].astype(np.float32)).astype(np.int32),1); olho=np.zeros_like(hull); [cv2.fillPoly(olho,[pol(i)],1) for i in([33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7],[362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382])]
    R_=ref.astype(np.float32); sat=R_[...,0]-R_[...,2]; lum=R_.mean(2); fac=np.linalg.norm(lm[454,:2]-lm[234,:2])
    if 'oculos' in c:
        g=np.zeros_like(hull); T_=ARM[n]
        for pts_,w in T_['l']: cv2.polylines(g,[np.array(pts_,np.int32)],False,1,w)
        for pts_ in T_['p']: cv2.fillPoly(g,[np.array(pts_,np.int32)],1)
        g[cv2.dilate(olho,np.ones((2,2),np.uint8))>0]=0; ref=cv2.inpaint(ref,g*255,4,cv2.INPAINT_TELEA); Image.fromarray(ref).crop(tuple(int(v) for v in(lm[:,0].min()-30,lm[:,1].min()-30,lm[:,0].max()+30,lm[:,1].max()+30))).resize((400,500)).save(f'/tmp/of_{n}.png')
    NOVO_=n=='caio' and not MAID                      # sorriso de verdade: os dentes sao do modelo, a foto so pinta os labios
    if NOVO_:
        big_b=None; po=[61,185,40,39,37,0,267,269,270,409,291,322,326,2,97,92]; bg_=np.zeros(ref.shape[:2],np.uint8); cv2.fillPoly(bg_,[cv2.convexHull(np.concatenate([pol(po),pol([57,287,186,410])]))],1); cv2.fillPoly(bg_,[pol([61,185,40,39,37,0,267,269,270,409,291,308,415,310,311,312,13,82,81,80,191,78])],0); rf_=ref.astype(np.float32); pelo=sm(-(rf_[...,0]-rf_[...,2]),-78,-48)*cv2.GaussianBlur(bg_.astype(np.float32),(0,0),1.6); pelo=.9*cv2.GaussianBlur(pelo.astype(np.float32),(0,0),.8)[...,None]; g_=rf_.mean(2,keepdims=True); ref=np.clip(rf_*(1-pelo)+(g_*.74*np.float32([1.16,.98,.82]))*pelo,0,255).astype(np.uint8)
    if NOVO_: ba_=cv2.dilate(olho,np.ones((7,2),np.uint8),anchor=(0,6)); ref=cv2.inpaint(ref,np.maximum(ba_,cv2.dilate(olho,np.ones((3,3),np.uint8)))*255,3,cv2.INPAINT_TELEA)
    if c.get('sorriso') and not NOVO_:
        bo=np.zeros_like(hull); ids=[78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95]; cv2.fillPoly(bo,[pol(ids)],1); bo=cv2.dilate(bo,np.ones((5,5),np.uint8)); ref=cv2.inpaint(ref,bo*255,4,cv2.INPAINT_TELEA); lm=lm.copy()
        for a,b in((13,14),(82,87),(312,317),(81,178),(311,402),(80,88),(310,318),(191,95),(415,324)): v=(lm[a]+lm[b])/2; lm[a]=v; lm[b]=v
        yy=np.array([lm[i,:2] for i in(78,191,80,81,82,13,312,311,310,415,308)],np.int32); im=ref.copy(); cv2.polylines(im,[yy],False,(92,40,36),2,cv2.LINE_AA); ref=cv2.addWeighted(im,.7,ref,.3,0)
    ref=ref.astype(np.float32)/255; L=lin(ref).astype(np.float32); pm=((ref[...,0]>ref[...,2]+.05)&(ref[...,0]>.16)).astype(np.float32)*hull; PQ=np.zeros_like(hull); [cv2.circle(PQ,tuple(int(v) for v in lm[i,:2]),int(fac*.07),1,-1) for i in(50,280,205,425,9)]; med=np.median(L[(PQ>0)&(pm>0)],0); alvo=med*{'habo':1.12,'cau':1.0,'gus':.85,'caio':1.02 if NOVO_ else .80,'binha':1.0,'luis':1.34,'novo':1.12}[n]*(np.array([1.0,1.0,.80]) if n=='luis' else np.array([.95,1.02,1.03]) if n=='novo' else np.array([1.02,.97,.70]) if NOVO_ else 1); print(n,'pele',(srgb(alvo)*255).round())
    s=fac*.14; bl=np.stack([cv2.GaussianBlur(L[...,k]*pm,(0,0),s) for k in range(3)],-1)/np.maximum(cv2.GaussianBlur(pm,(0,0),s),.03)[...,None]; rat=np.clip(L/np.maximum(bl,.004),.01,2.4).astype(np.float32); rat*=(np.clip(bl/np.median(L[pm>0],0),.3,2.2)**.18).astype(np.float32); big=cv2.resize(rat,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); big=np.clip(big+.9*(big-cv2.GaussianBlur(big,(0,0),3.)),.01,2.4)
    pts=np.c_[K.C[:,0],K.C[:,2]]; _,i=np.unique(pts.round(2),axis=0,return_index=True); f=RBFInterpolator(pts[i],lm[i][:,:2],kernel='thin_plate_spline',smoothing=1.,degree=1); fr=cab&(ny>.05)&(Z>zol-10.5)&(Z<zol+7.5)&(np.abs(X)<9)
    if NOVO_:
        SU=[191,80,81,82,13,312,311,310,415]; IN=[95,88,178,87,14,317,402,318,324]; ig=lambda fora: [j for j in range(468) if j not in fora]
        def faz_f(fora): j=np.array(ig(fora)); pp=pts[j]; _,i_=np.unique(pp.round(2),axis=0,return_index=True); return RBFInterpolator(pp[i_],lm[j][i_][:,:2],kernel='thin_plate_spline',smoothing=.6,degree=1)
        fu,fl=faz_f(IN),faz_f(SU); ca=K.C[[78]+SU+[308]]; cb_=K.C[[78]+IN+[308]]; o_=np.argsort(ca[:,0]); sx_=ca[o_,0]; sz_=((ca[:,2]+cb_[:,2])/2)[o_]
        def f(q):
            q=np.asarray(q,float); s_=np.interp(q[:,0],sx_,sz_); den=(q[:,0]>sx_[0])&(q[:,0]<sx_[-1]); cima=q[:,1]>s_; a=q.copy(); b=q.copy(); a[den,1]=np.maximum(a[den,1],s_[den]+.12); b[den,1]=np.minimum(b[den,1],s_[den]-.27); return np.where(cima[:,None],fu(a),fl(b))
    def pg(sx):
        q=f(np.c_[sx*X[fr]+(0 if sx>0 else .1),Z[fr]]); mx=np.zeros((N,N),np.float32); my=mx.copy(); mx[fr]=q[:,0]*3+1; my[fr]=q[:,1]*3+1; return cv2.remap(big,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if n=='novo': # sombras do rosto: clareia e tira o tom esverdeado
        g_=big.mean(2,keepdims=True); big=g_*np.clip(big/np.maximum(g_,.01),.8,1.25); g_=big.mean(2,keepdims=True); big=(big*np.where(g_<1,np.maximum(g_,.05)**-.32,1)).astype(np.float32)
    # qual lado da foto aparece melhor
    yaw=(lm[1,0]-lm[234,0])/(lm[454,0]-lm[234,0]); 
    if abs(yaw-.5)<.08: D=pg(1)
    else: a,b=pg(1),pg(-1); wx=(sm(X,-3.4,-.6) if yaw<.5 else sm(-X,-3.4,-.6))[...,None]; D=a*wx+b*(1-wx)
    print('  virado',round(float(yaw),2)); DT=np.ones((N,N,3),np.float32); DT[fr]=D[fr]; lu=DT.mean(2,keepdims=True); esc=1-sm(lu,.34,.74); vz=cv2.GaussianBlur((esc[...,0]*fr).astype(np.float32),(0,0),4)[...,None]; DT=DT*(1-esc*.55*sm(vz,.16,.42)); DT=np.where((vz<.12)&(DT<.8),DT*.45+.8*.55,DT)
    perto=np.zeros((N,N),np.float32); perto[fr]=1-sm(cKDTree(K.C).query(np.c_[X[fr],Y[fr],Z[fr]])[0],1.0,2.0); cimaz={'habo':3.9,'cau':3.9,'gus':3.3,'caio':3.3,'binha':5.6,'luis':5.3,'novo':5.3}[n]; cimaz=3.2 if MAID else cimaz
    if NOVO_: g_=DT.mean(2,keepdims=True); e_=1-sm(g_,.38,.80); labio=(sm(-np.abs(X),-3.6,-3.0)*sm(-Z,-(zol-5.2),-(zol-5.8)))[...,None]; cor_l=sm(DT[...,:1]-DT[...,1:2],.02,.14)*labio; DT=DT*(1-cor_l*np.float32([.20,.40,.26])); DT=DT*(1-e_*(1-labio))+g_*np.float32([1.05,.97,.95])*e_*(1-labio)
    if NOVO_: DT=np.where(DT>1,1+(DT-1)*.75,DT); k_=np.maximum(sm(np.abs(X),3.6,5.6),0)[...,None]; DT=DT*(1-k_)+np.clip(DT,.84,1.08)*k_
    if n=='luis':                                    # barba e sobrancelha escuras de verdade; sombra da foto no resto da pele e clareada
        DT=np.nan_to_num(DT,nan=1.).clip(.01,2.4); g_=DT.mean(2,keepdims=True); sob=sm(Z,zol+.35,zol+.8)*sm(-Z,-(zol+2.7),-(zol+2.1)); hm=np.maximum(sob,sm(-(Z+.45*np.maximum(np.abs(X)-1.4,0)),-(zol-3.95),-(zol-4.3))*sm(Z,zol-9.6,zol-9.0)*sm(-np.abs(X),-4.6,-4.0)); hm=cv2.GaussianBlur(hm.astype(np.float32),(0,0),2)[...,None]; labio=(sm(-np.abs(X),-3.2,-2.7)*sm(-Z,-(zol-5.15),-(zol-5.45))*sm(Z,zol-6.75,zol-6.45))[...,None]; hm=hm*(1-labio)
        gb_=cv2.GaussianBlur(g_[...,0].astype(np.float32),(0,0),3.)[...,None]; g5_=cv2.GaussianBlur(g_[...,0].astype(np.float32),(0,0),5.)[...,None]; gh=np.minimum(g_,g5_*.92); so_=sm(Z,zol-2,zol-1)[...,None]; e_=(1-sm(gb_,.62,.95))*so_+(1-sm(g5_,.80,1.0))*(1-so_); gh=np.where(so_>.5,np.minimum(g_,gb_*1.10),np.minimum(gh,.50)); pelo=.85*gh**1.6*np.float32([1.08,.95,.90]); cl=np.where(g_<1,g_**.42,1+(g_-1)*.6)*np.clip(DT/g_,.90,1.10)
        DT=cl*(1-hm)+(DT*(1-e_)+pelo*e_)*hm; DT=np.where(DT>1,1+(DT-1)*.7,DT); k_=sm(np.abs(X),3.8,5.8)[...,None]; DT=DT*(1-k_)+np.clip(DT,.86,1.08)*k_
    w=perto*sm(ny,.12,.45)*sm(-Z,-(zol+cimaz),-(zol+cimaz-1.3))*sm(Z,zol-9.6,zol-8.4)*sm(-np.abs(X),*((-6.0,-4.6) if n=='gus' else (-7.0,-4.4) if n=='luis' else (-7.2,-5.6))); w=cv2.GaussianBlur((w*fr).astype(np.float32),(0,0),3)[...,None]
    tF=Tex(P+'C/Tough/Textures/T_Tough_Guy_Face_D'); tB=Tex(P+'C/Tough/Textures/Body/T_Counselor_Male_Tough_Body_D'); iF,iB=tF.img().astype(np.float32)/255,tB.img().astype(np.float32)/255; bB=lin(iB[...,:3]).astype(np.float32); bF=lin(iF[...,:3]).astype(np.float32)
    def tom(b,m): k=m.astype(np.float32); lo=np.stack([cv2.GaussianBlur(b[...,i]*k,(0,0),45) for i in range(3)],-1)/np.maximum(cv2.GaussianBlur(k,(0,0),45),.01)[...,None]; md=np.median(b[m],0); return np.clip(alvo*(b/np.maximum(lo,.004))**.85*(lo/md)**.30,0,1)
    lisa=alvo*(1+(ru(30,.045)+ru(5,.025)+ru(1.1,.045))[...,None]*np.array([.8,1,1.1])); col=lisa*(1-w)+np.clip(alvo*DT*1.02,0,1)*w
    # cabelo raspado/raiz e barba pintados
    ax=np.abs(X); ore=(np.abs(X)>7.0)&(Y>-4.2)&(Y<3)&(Z<zol+(1.2 if n in('novo','luis') or NOVO_ else 2.6))&(Z>zol-5.5); crn=ru(2.2)+.8*ru(1.2)+.5*ru(.7)
    if n in('binha','caio','novo','luis'):
        hl=zol+5.9-.012*X**2-.9*sm(ax,4.6,6.4); topo=np.where(Y>1.5,sm(Z,hl-.15,hl+.25),sm(Z,zol+1.2,zol+2.6)); lado=sm(-Y,-4.0,-3.5)*sm(Z,zol+.2,zol+1.6)*np.where(Y>1.5,1,1); nuca=sm(-Y,-.6,.6)*sm(Z,zol-6.6,zol-4.6); cb=np.maximum.reduce([topo,lado*.9,nuca]); deg=np.clip(.42+.58*sm(Z,zol+.5,zol+4.6),0,1); hc=np.array([24,19,17])/255.
        if n in('novo','luis'): deg=np.clip(.62+.38*sm(Z,zol-1.5,zol+2.4)+.22*sm(-Y,1.5,3.5),0,1)*1.0
    elif n in('cau','habo'): hl=zol+4.7-.055*np.maximum(ax-3.0,0)**2; cb=np.maximum.reduce([np.where(Y>1.5,sm(Z,hl-.3,hl+.5),sm(Z,zol+1.3,zol+2.2)),sm(-Y,1.8,2.8)*sm(Z,zol-5.8,zol-4.8)]); deg=1.; hc=np.array([20,16,14])/255.
    else: hl=zol+5.0-.03*X**2; cb=np.maximum.reduce([np.where(Y>2,sm(Z,hl-.2,hl+.8),sm(Z,zol+1.6,zol+2.6)),sm(-Y,1.8,2.8)*sm(Z,zol-6.2,zol-5.0)]); deg=1.; hc=np.array([44,29,23])/255.
    if n=='luis': nuca=sm(-Y,1.2,2.4)*sm(Z,zol-6.6,zol-4.6); cb=np.maximum.reduce([topo,lado*.9,nuca])
    if n in('novo','luis'): ore|=(ax>6.5)&(Y>-5.6)&(Y<4)&(Z<zol+.5)&(Z>zol-6.5)
    if NOVO_:                                        # cabelo escuro do lado e na nuca, como na foto
        lado=sm(-Y,-4.3,-3.7)*sm(Z,zol-1.9,zol-.9); nuca=sm(-Y,-1.2,.2)*sm(Z,zol-7.9,zol-5.6); cb=np.maximum.reduce([topo,lado,nuca]); deg=np.clip(.66+.40*sm(Z,zol-6.5,zol-2.5),0,1); hc=np.array([17,14,13])/255.
    if NOVO_: yy_,xx_=np.mgrid[0:N,0:N]; ore|=(xx_<.115*N)&(yy_>.29*N)&(yy_<.48*N)
    cb0=np.clip(cb,0,1)*cab*~ore
    cb=cv2.GaussianBlur((np.clip(cb,0,1)*cab*~ore).astype(np.float32),(0,0),3); cb=np.clip(cb/np.maximum(cv2.GaussianBlur(ok.astype(np.float32),(0,0),3),.3),0,1)*ok if n in('novo','luis') or NOVO_ else cb; dn=np.clip(cb*deg*1.3+crn*.14*(cb>.03)*(1-.6*cb),0,1)[...,None]*(cb>.02)[...,None]; col=col*(1-dn)+np.clip(lin(hc)*(1+.5*np.clip(crn,-1.4,2.2))[...,None],.0015,1)*dn
    if n in('cau','habo'):
        ids=[127,234,93,132,58,172,136,150,149,176,148,152,377,400,378,379,365,397,288,361,323,454,356]; J=K.C[ids]; W=np.concatenate([J[i]*(1-t)+J[i+1]*t for i in range(len(J)-1) for t in(0,.25,.5,.75)]).reshape(-1,3); dd=np.full((N,N),9.,np.float32); dd[cab]=cKDTree(W).query(np.c_[X[cab],Y[cab],Z[cab]])[0]; bb=sm(-dd,-2.0,-1.0)*~((ax<4.0)&(Z>zol-9.6)); bb=cv2.GaussianBlur((bb*cab).astype(np.float32),(0,0),4); bn=np.clip(bb*1.1+crn*.16*(bb>.05),0,.94)[...,None]*(bb>.02)[...,None]; col=col*(1-bn)+np.clip(lin(hc)*(1+.4*np.clip(crn,-1.4,2.2))[...,None],.0015,1)*bn; dn=np.maximum(dn,bn)
    dentes=np.zeros((N,N),bool); dentes[int(.66*N):]=1; dentes&=~(ok&((Z>156)|(Z<138))); mm=ok&~dentes; T=tom(bB,mm&~cab)
    if NOVO_:                                        # dentes mais claros
        for q_ in(bF,bB): v_=q_[dentes]; m_=v_.mean(1,keepdims=True); s_=(v_.max(1,keepdims=True)-v_.min(1,keepdims=True))/np.maximum(v_.max(1,keepdims=True),1e-3); k_=1-sm(s_,.30,.50); q_[dentes]=np.clip(v_*(1+k_*4.2)+k_*m_*np.float32([1.6,1.35,.95]),0,.95)
    def fim(b): r=np.where(cab[...,None]&~dentes[...,None],col,np.where((mm&~cab)[...,None],T,b)); return borra(np.clip(r,0,1)*255,ok|dentes)/255
    HB=None
    if n=='novo': from tronco import tronco; T,HB=tronco(H,B,alvo,T,rast,N)
    out=[]
    for b,o in((bF,iF),(bB,iB)): im=np.dstack([np.clip(srgb(fim(b)),0,1),o[...,3]]); out.append((im*255+.5).astype('u1'))
    nm=Tex(P+'C/Tough/Textures/T_Tough_Guy_Body_N').img()[...,:3].astype(np.float32)/127.5-1; li=cv2.GaussianBlur(nm,(0,0),14); nm=nm*(1-dn)+(li+normal(crn.astype(np.float32),.35)*np.float32([1,1,0]))*dn; nm=nm if HB is None else nm*np.float32([.8,.8,1])+HB*np.float32([1,1,0]); nm/=np.maximum(1e-3,np.linalg.norm(nm,axis=2,keepdims=True)); np.savez_compressed(P+f'am/pele_{'maid' if MAID else n}.npz',face=out[0],body=out[1],n=np.clip(nm*127.5+127.5,0,255).astype('u1')); Image.fromarray(out[0][...,:3]).save(f'/tmp/am_{n}_face.png'); Image.fromarray(out[1][...,:3]).save(f'/tmp/am_{n}_body.png'); Image.fromarray(np.clip(nm*127.5+127.5,0,255).astype('u1')).save(f'/tmp/am_{n}_N.png')
if __name__=='__main__':
    for n in(sys.argv[1:] or CFG): rosto(n)
