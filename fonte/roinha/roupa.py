import numpy as np,cv2,pickle
from PIL import Image
from scipy.spatial import cKDTree
from scipy.interpolate import griddata
from skm import SKM
from comp import ilhas
P='/home/claude/roinha/'
def q2m(q):
    x,y,z,w=q/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def globais(m):
    G=[]
    for (n,p),t in zip(m.bones,m.pose):
        M=np.eye(4); M[:3,:3]=q2m(t[:4].astype(float))*t[7:10]; M[:3,3]=t[4:7]; G.append(M if p<0 else G[p]@M)
    return np.array(G)
def d8(b): return b[:,:3].astype(float)/127.5-1
def nz(v): return v/np.maximum(1e-9,np.linalg.norm(v,axis=1,keepdims=True))
def normais(p,t):
    _,w=np.unique(p.round(3),axis=0,return_inverse=True); w=w.ravel(); f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); n=np.zeros((w.max()+1,3))
    for k in range(3): np.add.at(n,w[t[:,k]],f)
    return nz(n)[w]
def gira(v,n0,n1):                       # leva v de n0 para n1 (preserva o sombreado original)
    c=np.cross(n0,n1); d=(n0*n1).sum(1,keepdims=True); return nz(v+np.cross(c,v)+np.cross(c,np.cross(c,v))/(1+np.maximum(d,-.9)))
MT=SKM(P+'C/Tough/Meshes/Clothing_Default/Tough_Clothing_Default'); GT=globais(MT)
def peca(m,mat,filtro=None,rebind=True):
    L=m.lods[0]; t,c=ilhas(L,mat); 
    if filtro is not None: t=t[filtro(L,t,c)]
    u,i=np.unique(t,return_inverse=True); t=i.reshape(-1,3); W=L['bw'][u]/255.; gb=L['gb'][u]; V=dict(pos=L['pos'][u].astype(float),n=d8(L['tz'][u]),tn=d8(L['tx'][u]),sg=L['tz'][u][:,3].copy(),uv=L['uv'][u].copy(),gb=gb,bw=L['bw'][u].copy(),t=t)
    if rebind and m is not MT:
        T=GT@np.linalg.inv(globais(m)); S=(T[gb]*W[...,None,None]).sum(1); S/=np.maximum(W.sum(1),1e-6)[:,None,None]
        V['pos']=(S[:,:3,:3]@V['pos'][...,None])[...,0]+S[:,:3,3]; 
        for k in('n','tn'): V[k]=nz((S[:,:3,:3]@V[k][...,None])[...,0])
    return V
def corta(V,k):
    t=V['t'][k]; u,i=np.unique(t,return_inverse=True); return {**{a:b[u] for a,b in V.items() if a!='t'},'t':i.reshape(-1,3)}
def move(V,novo):
    a=normais(V['pos'],V['t']); b=normais(novo,V['t']); V['n']=gira(V['n'],a,b); V['tn']=gira(V['tn'],a,b); V['pos']=novo; return V
def alisa(V,m,it=60):
    _,w=np.unique(V['pos'].round(3),axis=0,return_inverse=True); w=w.ravel(); n=w.max()+1; P0=np.zeros((n,3)); P0[w]=V['pos']; mm=np.zeros(n); np.maximum.at(mm,w,m.astype(float)); t=w[V['t']]; e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; dg=np.bincount(e[:,0],minlength=n)[:,None]
    for _ in range(it):
        s=np.zeros((n,3)); np.add.at(s,e[:,0],P0[e[:,1]]); P0=np.where(mm[:,None]>0,.35*P0+.65*s/np.maximum(dg,1),P0)
    return move(V,P0[w])
def monta():
    uvc=lambda L,t:L['uv'][t,0].mean(1)
    def fj(L,t,c):
        u=uvc(L,t); tira=((u[:,0]>.70)&(u[:,0]<.875)&(u[:,1]>.19)&(u[:,1]<.325)); return (c==0)
    J=peca(MT,0,fj); TE=peca(MT,0,lambda L,t,c:c!=0)
    uu=J['uv'][:,0]; R0=lambda a,b,c,d:(uu[:,0]>a)&(uu[:,0]<b)&(uu[:,1]>c)&(uu[:,1]<d); J=alisa(J,(R0(.560,.612,.13,.325)|R0(.11,.155,.245,.345)|R0(.49,.53,.245,.345)|R0(.068,.138,.155,.245)|R0(.05,.105,.27,.33)|R0(.08,.15,.42,.505)|R0(.57,.65,.65,.745)),60); J=alisa(J,R0(.70,.875,.19,.325),14)
    H=SKM(P+'C/Head/Meshes/Clothing_Default/Head_Clothing_Default'); PR=SKM(P+'C/Prep/Meshes/Clothing_Default/Prep_Clothing_Default')
    C=peca(H,0,lambda L,t,c:~((uvc(L,t)[:,0]<.18)&(uvc(L,t)[:,1]>.475)&(uvc(L,t)[:,1]<.60)))
    # camisa: assenta sobre o peito magro e entra na calca
    p=C['pos'].copy(); tp=TE['pos'][TE['pos'][:,1]>0]; kd=cKDTree(tp[:,[0,2]]); d,i=kd.query(p[:,[0,2]],k=8); w=1/(d+.25)**2; ty=(tp[i,1]*w).sum(1)/w.sum(1)
    b=np.clip((139.5-p[:,2])/4,0,1); b=b*b*(3-2*b); fr=p[:,1]>1
    kk=cKDTree(p[fr][:,[0,2]]); yy=p[fr][:,1]; base=np.array([np.median(yy[i])  for i in kk.query_ball_point(p[:,[0,2]],1.3)] if fr.any() else 0); rel=np.clip(p[:,1]-base,-.18,.4)
    p[:,1]=np.where(fr,p[:,1]*(1-b)+(ty+.42+rel)*b,p[:,1])
    # nunca passa a frente do paleto onde ele cobre
    jf=J['pos'][(J['pos'][:,1]>4)&(np.abs(J['pos'][:,0])<16)]; kj=cKDTree(jf[:,[0,2]])
    for k,i in enumerate(kj.query_ball_point(p[:,[0,2]],1.5)):
        if i and fr[k] and p[k,2]<137.5: p[k,1]=min(p[k,1],jf[i,1].min()-.30)
    # gola: por dentro da gola do paleto e por fora do pescoco
    ax=np.array([.25,-1.2]); pol=lambda q:(np.arctan2(q[:,1]-ax[1],q[:,0]-ax[0]),np.hypot(q[:,0]-ax[0],q[:,1]-ax[1]))
    import cabeca as KB; nk=KB.pos[(KB.pos[:,2]>131)&(KB.pos[:,2]<148)&(np.abs(KB.pos[:,0])<11)]; jc=J['pos'][(J['pos'][:,2]>132)&(np.abs(J['pos'][:,0])<13)]; an,rn=pol(nk); aj,rj=pol(jc); ap,rp=pol(p)
    for k in np.where(p[:,2]>133)[0]:
        g=lambda A,Z,R,dz,da:R[(np.abs(Z-p[k,2])<dz)&(np.abs(np.angle(np.exp(1j*(A-ap[k]))))<da)]
        frente=(ap[k]>.75)&(ap[k]<2.4); r=rp[k]; rel=0
        if not frente:
            w=g(aj,jc[:,2],rj,1.1,.22)
            if len(w): r=min(r,np.percentile(w,8)-(.30 if p[k,1]>0 else .75))
        w=g(an,nk[:,2],rn,.9,.18)
        if len(w): r=max(r,np.percentile(w,70)+(.18 if p[k,1]>0 else .06))
        p[k,:2]=ax+(p[k,:2]-ax)*r/max(rp[k],.01)
    C=move(C,p); q=p[C['t']].mean(1); lim=np.where(q[:,2]<128,8.2,9.4)
    C=corta(C,(q[:,2]>95.8)&np.where(q[:,2]<136.5,(np.abs(q[:,0])<lim)&(q[:,1]>1),(np.abs(q[:,0])<11)&((q[:,2]>138.5)|(q[:,1]>1))))
    K=peca(PR,1); S=peca(PR,2)
    # barra da calca: desce ate o sapato
    p=K['pos'].copy(); z=p[:,2]; k=np.clip((26-z)/16,0,1); 
    for sg in(1,-1):                                          # tira o dobrado da barra
        m=(p[:,0]*sg>0)&(z<19); a0=(p[:,0]*sg>0)&(z>14.6)&(z<17.5); c0=p[a0][:,:2].mean(0); v=p[:,:2]-c0; an=np.arctan2(v[:,1],v[:,0]); r=np.hypot(*v.T); o=np.argsort(an[a0]); aa=an[a0][o]; rr=r[a0][o]; ref=np.array([np.percentile(rr[np.abs(np.angle(np.exp(1j*(aa-x))))<.35],55) if (np.abs(np.angle(np.exp(1j*(aa-x))))<.35).any() else 9 for x in an[m]])*.985
        f=np.minimum(1,(ref)/np.maximum(r[m],.01)); p[np.where(m)[0],:2]=c0+v[m]*f[:,None]
    p[:,2]-=3.2*k*k*(3-2*k); K=move(K,p)
    return J,C,K,S,TE
Q={'J':(0,0),'C':(0,.5),'K':(.5,0),'S':(.5,0)}
def atlas(V,k): V['uv']=V['uv'].copy(); V['uv'][:,0]=(V['uv'][:,0]%1.0000001)*.5+np.array(Q[k]); return V
def junta(*Vs):
    o={}; n=0; T=[]
    for V in Vs: T.append(V['t']+n); n+=len(V['pos'])
    nc=max(V['bw'].shape[1] for V in Vs); Vs=[{**V,**{k:np.pad(V[k],((0,0),(0,nc-V[k].shape[1]))) for k in('gb','bw')}} for V in Vs]
    for k in('pos','n','tn','sg','uv','gb','bw'): o[k]=np.concatenate([V[k] for V in Vs])
    o['t']=np.concatenate(T); return o
def pinta():
    A=lambda n:np.asarray(Image.open(P+'png/'+n+'.png').convert('RGB')).astype(np.float32)
    r=lambda im,n:cv2.resize(im,(n,n),interpolation=cv2.INTER_AREA if im.shape[0]>n else cv2.INTER_CUBIC)
    ref=np.asarray(Image.open('/mnt/user-data/uploads/66150d4e-image.png').convert('RGB')).astype(float); cam=np.concatenate([ref[200:400,185:228].reshape(-1,3),ref[430:545,500:680].reshape(-1,3),ref[930:1085,540:660].reshape(-1,3)]).reshape(-1,3); cam=cam[(cam[:,0]>cam[:,1]*2)&(cam[:,2]>cam[:,1]*1.6)]; print([np.percentile(cam,k,axis=0).round() for k in(50,72,85)]); mag=np.percentile(cam,85,axis=0)*.98; 
    pal=ref[330:420,95:150].reshape(-1,3); print('magenta da foto',mag.round(),'paleto',np.median(pal,0)); preto=np.array([15.,14.,15.])
    rng=np.random.default_rng(3); tr=cv2.GaussianBlur(rng.standard_normal((2048,2048)).astype(np.float32),(0,0),.8); tr/=tr.std()
    def var(im,s,f,lo,hi): g=im.mean(2)+1; return np.clip((g/cv2.GaussianBlur(g,(0,0),s))**f,lo,hi)[...,None]
    # paleto: tecido preto liso
    D,Nn,R=A('T_Tough_Guy_Clothes_D'),A('T_Tough_Guy_Clothes_N'),r(A('T_Tough_Guy_Clothes_RMA'),2048)
    met=(R[...,1]>70)|((D.max(2)-D.min(2))>34)|(D.mean(2)>105); 
    for a_,b_,c_,d_ in((.56,.612,.13,.325),(.05,.105,.27,.33),(.70,.875,.19,.325),(.08,.15,.42,.505),(.57,.65,.65,.745)): met[int(c_*2048):int(d_*2048),int(a_*2048):int(b_*2048)]=1
    met=cv2.dilate(met.astype(np.uint8),np.ones((23,23)))>0
    n=Nn/127.5-1; sua=cv2.GaussianBlur(np.where(met[...,None],np.float32([0,0,1]),n).astype(np.float32),(0,0),4.5); fino=np.dstack([tr*.035,np.roll(tr,900,0)*.035,np.zeros_like(tr)])
    sua=sua*np.float32([1.1,1.1,1])+fino; sua/=np.linalg.norm(sua,axis=2,keepdims=True); jN=sua*127.5+127.5
    ao=cv2.GaussianBlur(R[...,2],(0,0),3); jD=np.clip(preto*(1+tr[...,None]*.05),0,255); jR=np.dstack([np.full_like(ao,228),np.zeros_like(ao),np.where(met,np.maximum(ao,225),ao)])
    # camisa magenta
    D,Nn,R=A('T_Head_Counselor_Clothes_D'),A('T_Head_Counselor_Clothes_N'),r(A('T_Head_Counselor_Clothes_RMA'),2048)
    cD=np.clip(mag*var(D,60,.55,.72,1.18),0,255); cN=(Nn/127.5-1)*np.float32([.8,.8,1]); cN/=np.maximum(1e-3,np.linalg.norm(cN,axis=2,keepdims=True)); cN=cN*127.5+127.5; cR=np.dstack([np.full((2048,2048),170.),np.zeros((2048,2048)),R[...,2]])
    # calca, cinto e sapato
    D,Nn,R=A('T_Prep_Guy_Clothes_D'),A('T_Prep_Guy_Clothes_N'),r(A('T_Prep_Guy_Clothes_RMA'),2048)
    kD=np.clip(preto*var(D,40,.5,.8,1.2)*(1+tr[...,None]*.05),0,255); kR=np.dstack([np.full((2048,2048),228.),np.zeros((2048,2048)),R[...,2]]); yy,xx=np.mgrid[0:2048,0:2048]/2048.
    n=Nn/127.5-1; n2=cv2.GaussianBlur(n.astype(np.float32),(0,0),3); 
    n2[int(.94*n2.shape[0]):,:int(.62*n2.shape[1])]=(0,0,1)
    cinto=(yy<.115)&(yy>.02)&(xx>.40)&(xx<.96); marrom=cinto&(D.mean(2)<95); metal=cinto&(R[...,1]>60); print('px metal no cinto',metal.sum())
    kD[marrom]=(14,13,13); kR[marrom]=(150,0,220); bk=cinto&(xx>.676)&(xx<.724)&(yy>.055)&(yy<.105)&(D.mean(2)>105); bk=metal|bk; bk=cv2.morphologyEx(bk.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5)))>0
    kD[bk]=(196,197,200); kR[bk]=(75,255,235)
    sola=((xx<.075)&(yy>.18)&(yy<.34))|((xx>.88)&(yy>.27)&(yy<.43)); shoe=((xx>.055)&(xx<.19)&(yy>.08)&(yy<.2))|((xx>.52)&(xx<.655)&(yy>.09)&(yy<.21))|((xx>.875)&(yy>.55)&(yy<.82))|((xx>.605)&(xx<.725)&(yy>.735)&(xx<.725))
    kD[shoe]=(np.float32([12,11,11])*var(D,30,.35,.8,1.25))[shoe]; kR[shoe]=np.dstack([np.full((2048,2048),132.),np.zeros((2048,2048)),R[...,2]])[shoe]; kD[sola]=(14,13,13)
    kN=np.where((cinto|shoe|sola)[...,None],n,cv2.resize(n2,(n.shape[1],n.shape[0]))) if n.shape[0]==2048 else None
    if kN is None:
        g=cv2.resize((cinto|shoe|sola).astype(np.uint8),(n.shape[1],n.shape[0]))>0; kN=np.where(g[...,None],n,n2)
    kN=kN/np.maximum(1e-3,np.linalg.norm(kN,axis=2,keepdims=True))*127.5+127.5
    def quad(a,b,c,t,cor): o=np.empty((t,t,3),np.float32); o[:]=cor; h=t//2; o[:h,:h]=r(a.astype(np.float32),h); o[:h,h:]=r(b.astype(np.float32),h); o[h:,:h]=r(c.astype(np.float32),h); return o
    oD=quad(jD,kD,cD,2048,(8,8,9)); oN=quad(jN,kN,cN,4096,(127.5,127.5,255)); oR=quad(jR,kR,cR,2048,(105,0,255))
    for o,nn in((oD,'roupa_D'),(oN,'roupa_N'),(oR,'roupa_RMA')): Image.fromarray(np.clip(o+.5,0,255).astype('u1')).save(P+'out/'+nn+'.png')
if __name__=='__main__':
    pinta(); J,C,K,S,TE=monta(); [atlas(a,b) for a,b in((J,'J'),(C,'C'),(K,'K'),(S,'S'))]; pickle.dump([junta(J,C),K,S],open(P+'out/roupa.pkl','wb')); print([len(x['pos']) for x in(J,C,K,S)])
