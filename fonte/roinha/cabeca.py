import numpy as np
from skm import SKM
from scipy.spatial import cKDTree
from scipy.interpolate import RBFInterpolator
from PIL import Image
P='/home/claude/roinha/'
ref=np.load(P+'ref_lm.npy'); r34=np.load(P+'ref34.npy'); tl=np.load(P+'t_lm.npy')
E=32/800
T=np.c_[(tl[:,0]-400)*E, -tl[:,2]*E, 150-(tl[:,1]-400)*E]            # base, em cm: x lado, y frente, z cima
def v(p): return np.c_[p[:,0],-p[:,2],-p[:,1]]
OLHO_E=[33,133,159,145,160,144,158,153]; OLHO_D=[362,263,386,374,385,380,387,373]
RIG=[33,133,362,263,168,6,197,195,5,4,1,2,98,327,10,151,9,8,107,336,234,454,127,356,93,323,132,361]
esp=np.array([cKDTree(T).query([-(x-0.05)+0.05,y,z])[1] for x,y,z in T])     # indice do ponto espelhado
def alinha(p):
    A=v(p); a,b=A[RIG],T[RIG]; ca,cb=a.mean(0),b.mean(0); U,S,Vt=np.linalg.svd((a-ca).T@(b-cb)); D=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@D@Vt
    B=(A-ca)@R
    # escala e posicao travadas pelos olhos
    e=lambda q:(q[OLHO_E].mean(0),q[OLHO_D].mean(0)); (a1,a2),(b1,b2)=e(B),e(T); s=np.linalg.norm(b2-b1)/np.linalg.norm(a2-a1)
    return R,s,ca,(b1+b2)/2-(a1+a2)/2*s
def aplica(p,t): R,s,ca,tr=t; return (v(p)-ca)@R*s+tr
t1,t2=alinha(ref),alinha(r34); A1,A2=aplica(ref,t1),aplica(r34,t2)
A=.65*A1+.35*A2; m=A[esp].copy(); m[:,0]=.1-m[:,0]; A=.5*A+.5*m                    # simetriza
# fecha a boca
g=A[13,2]-A[14,2]; mz=(A[13,2]+A[14,2])/2
if __name__=='__main__': print('abertura',g.round(2),'escala',t1[1],t2[1])
baixo=np.clip((mz+.15-A[:,2])/.3,0,1)*np.clip(1-(np.abs(A[:,0])-3)/4,0,1); A[:,2]+=g*.85*baixo
D=A-T; D*=1.25; D[:,1]*=.7; 
for i in OLHO_E+OLHO_D+[246,161,163,7,154,155,173,157,398,384,381,382,249,390,388,466]: D[i]*=.25
D[:,2]=np.clip(D[:,2],-1.6,1.6); D[:,0]=np.clip(D[:,0],-1.2,1.2); D[:,1]=np.clip(D[:,1],-.8,.8)
B=SKM(P+'C/Tough/Meshes/Body/Tough_Body').lods[0]; pos=B['pos']; hd=pos[(pos[:,2]>134)&(np.abs(pos[:,0])<10)]
fr=hd[(hd[:,1]>0)]; kd=cKDTree(fr[:,[0,2]])
def sup(x,z):                                                     # ponto da superficie frontal em (x,z)
    d,i=kd.query([x,z],k=6); return np.array([x,np.sort(fr[i,1])[-3:].mean(),z])
C=np.array([sup(x,z) for x,_,z in T]); keep=np.ones(468,bool)
# contorno do cranio pela silhueta da foto de frente
im=np.asarray(Image.open('/mnt/user-data/uploads/66150d4e-image.png').convert('RGB')).astype(int)[0:549,391:753]
skin=((im[:,:,0]>im[:,:,2]+18)&(im.sum(2)>150)); R,s,ca,tr=t1
sx=[];
for y in range(15,150,3):
    xs=np.where(skin[y])[0]
    if len(xs)>20: sx.append((391+xs.min(),y)); sx.append((391+xs.max(),y))
sx=np.array(sx,float); zc=np.median(ref[[10,151,9],2]); S3=aplica(np.c_[sx,np.full(len(sx),zc)],t1)
topo=S3[:,2].max(); tt=pos[:,2].max()
if __name__=='__main__': 
    print('topo ref',topo,'base',tt); 
    for z in range(152,164,2):
        q=S3[np.abs(S3[:,2]-z)<.8]; w=hd[np.abs(hd[:,2]-z)<.8]
        if len(q) and len(w): print(z,'ref larg',(q[:,0].max()-q[:,0].min()).round(1),'base',(w[:,0].max()-w[:,0].min()).round(1))
ctrl=[C]; dd=[D]
def add(p,d): ctrl.append(np.atleast_2d(np.array(p,float))); dd.append(np.atleast_2d(np.array(d,float)))
EXTRA=[]   # (ponto, deslocamento) ajustes finos, preenchidos em ajuste.py
try: from ajuste import EXTRA
except ImportError: pass
for p,d in EXTRA: add(p,d)
base=pos[(pos[:,2]<139)&(pos[:,2]>130)&(np.abs(pos[:,0])<14)]; base=base[::12]; add(base,np.zeros_like(base))
cc,di=np.concatenate(ctrl),np.concatenate(dd); _,u=np.unique(cc.round(2),axis=0,return_index=True)
rbf=RBFInterpolator(cc[u],di[u],kernel='linear',smoothing=1.2,neighbors=80)
def campo(p):
    p=np.asarray(p,float); p0=p; w=np.clip((p[:,2]-137)/5,0,1)*np.clip((14-np.abs(p[:,0]))/3,0,1); w=w*w*(3-2*w); r=np.zeros_like(p); k=w>0; r[k]=rbf(p[k])*w[k,None]; h=np.clip((p[:,2]-153.5)/5,0,1); h=h*h*(3-2*h); c=np.array([.25,-.5,153.5]); r+=(p-c)*np.array([-.045,-.02,-.055])*h[:,None]; return r
if __name__=='__main__': print('desloc max',np.abs(D).max(0),'medio',np.abs(D).mean(0)); print({n:D[i].round(2).tolist() for n,i in dict(queixo=152,nariz=1,asaE=98,bocaE=61,labioS=0,labioI=17,mandE=172,mandD=397,maca=234,testa=10,sobr=105).items()})
