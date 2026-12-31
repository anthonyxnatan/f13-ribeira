import sk2; from sk2 import *
from scipy.ndimage import distance_transform_edt
A_,B_,G,PT,T,CB,RP_,BG,PG=pickle.load(open(P+'out/skin2.pkl','rb')); N=2048
verde=np.float32([2,104,30]); d=np.zeros((N,N,3),np.float32); d[:]=verde; nn=np.zeros((N,N,3),np.float32); nn[...,2]=1; r=np.zeros((N,N,3),np.float32); r[:]=(215,0,255)
S='CT/Characters/Counselors/Shelly/Textures/Clothing_Default/T_Shelly_Counselor_Clothing_Default_'; sN=Tex(S+'N').img()[...,:3].astype(np.float32)/127.5-1; sR=Tex(S+'RMA').img()[...,:3].astype(np.float32); f=lambda im,x,y:cv2.remap(im,(x*im.shape[1]-.5).astype(np.float32),(y*im.shape[0]-.5).astype(np.float32),cv2.INTER_LINEAR)
cheio=np.zeros((N,N),bool)
def mapa(V,o): return rast(V['uv'][:,0].astype(float),V['t'],np.c_[o,V['pos']].astype(float),N)
for V,k in((B_,.8),(PT,.8),(A_,.7)):
    M=mapa(V,V['orig']); ok=~np.isnan(M[...,0]); q=f(sN,M[...,0],M[...,1])*np.float32([k,k,1]); 
    if V is A_: X=M[...,2]; Z=M[...,4]; w=np.clip((np.abs(X)-1.6)/1.2,0,1)[...,None]; q=q*w+np.float32([0,0,1])*(1-w); frente=(ok,X,Z)
    nn[ok]=q[ok]; a=f(sR,M[...,0],M[...,1])[...,2]; r[...,2][ok]=np.clip(a[ok]*1.0,120,255); cheio|=ok
    if V is A_: r[...,2][ok]=np.where(np.abs(X[ok])<2.6,240,r[...,2][ok])
# estampa: recortada do proprio desenho
im=np.asarray(Image.open('/mnt/user-data/uploads/678e2d4e-image.png').convert('RGB')).astype(np.float32); x0,x1,y0,y1=226,618,464,800; e=im[y0:y1,x0:x1]; esc=2.4; e=cv2.resize(cv2.bilateralFilter(e,7,40,3),None,fx=esc,fy=esc,interpolation=cv2.INTER_CUBIC); fv=np.median(im[820:1000,250:600].reshape(-1,3),0); print('verde do desenho',fv)
bd=np.zeros(e.shape[:2],bool); h=lambda v,a:int((v-a)*esc); bd[h(532,y0):h(796,y0),h(230,x0):h(613,x0)]=1; tx=(e.sum(2)<130)&(np.arange(e.shape[0])[:,None]<h(531,y0)); tx=cv2.GaussianBlur(tx.astype(np.float32),(0,0),1.5); al=np.maximum(np.where(tx>.1,np.clip(tx*1.6,0,1),0),bd).astype(np.float32); al[bd]=1
larg=25.5; esc_cm=larg/(x1-x0); topo=118.3; ok,X,Z=frente; U=(X+larg/2)/larg; Vv=(topo-Z)/(esc_cm*(y1-y0)); c=f(e,np.nan_to_num(U,nan=-9),np.nan_to_num(Vv,nan=-9)); a=f(al,np.nan_to_num(U,nan=-9),np.nan_to_num(Vv,nan=-9)); a=np.where(ok&(U>.004)&(U<.996)&(Vv>.004)&(Vv<.996),a,0)[...,None]; d=d*(1-a)+np.clip(c,0,235)*.93*a; r[...,0]=r[...,0]*(1-a[...,0])+165*a[...,0]
# tenis: usa os detalhes do tenis original e pinta de preto com tres listras brancas
o=cv2.resize(np.asarray(Image.open(P+'png/T_Tough_Guy_Clothes_D.png').convert('RGB')).astype(np.float32),(N,N),interpolation=cv2.INTER_AREA); on=cv2.resize(np.asarray(Image.open(P+'png/T_Tough_Guy_Clothes_N.png').convert('RGB')).astype(np.float32),(N,N),interpolation=cv2.INTER_AREA)/127.5-1
for (a_,b_,c_,e_),(x,y) in PG:
    w,h_=int((min(c_,1)-a_)*N),int((min(e_,1)-b_)*N); sy,sx=int(b_*N),int(a_*N); dy,dx=int(y*N),int(x*N); w=min(w,N-dx); h_=min(h_,N-dy); g=o[sy:sy+h_,sx:sx+w].mean(2,keepdims=True); d[dy:dy+h_,dx:dx+w]=np.clip(6+g*.10,0,60); nn[dy:dy+h_,dx:dx+w]=on[sy:sy+h_,sx:sx+w]; r[dy:dy+h_,dx:dx+w]=(140,0,245)
# reaplica o que o retangulo dos tenis possa ter coberto (calca/frente nao se cruzam com eles)
M=mapa(T,T['orig']); ok=~np.isnan(M[...,0]); X,Y,Z=M[...,2],M[...,3],M[...,4]; pe=np.where(X>0,1,-1)
for lado in(1,-1):
    w=ok&(pe==lado); q=T['pos'][(T['pos'][:,0]*lado>0)&(T['pos'][:,2]<4)]; c0=q[:,:2].mean(0); u,s_,vt=np.linalg.svd(q[:,:2]-c0,full_matrices=False); ax=vt[0]*np.sign(vt[0][1]); pr=np.array([ax[1],-ax[0]]); L_=(X-c0[0])*ax[0]+(Y-c0[1])*ax[1]; D_=np.abs((X-c0[0])*pr[0]+(Y-c0[1])*pr[1]); 
    for z0,l0,l1 in((8.1,-9.5,3.0),(6.3,-7.5,4.0),(4.5,-9.8,5.2)):
        zc=z0-.10*(L_-0)*.6; st=w&(np.abs(Z-zc)<.48)&(L_>l0)&(L_<l1)&(D_>1.9); d[st]=(225,225,222)
UVc=sk2.UV; bx=lambda b:(slice(int(b[1]*N)-4,int(b[3]*N)+6),slice(int(b[0]*N)-4,int(b[2]*N)+6))
d[bx((.84,.90,.90,.985))]=(140,66,20); d[bx((.92,.90,.995,.99))]=(13,10,9); r[bx((.92,.90,.995,.99))]=(150,0,255); r[bx((.84,.90,.90,.985))]=(200,0,255); nn[bx((.84,.90,.995,.99))]=(0,0,1)
yy,xx=np.mgrid[0:N,0:N]; s_=bx((.92,.90,.995,.99)); d[s_]*=(1+.5*np.sin(xx[s_]*1.1))[...,None]          # fios do cabelo
tr=rng.standard_normal((N,N)).astype(np.float32); tr=cv2.GaussianBlur(tr,(0,0),.7); d*=1+tr[...,None]*.06
nn/=np.maximum(1e-3,np.linalg.norm(nn,axis=2,keepdims=True)); sv=lambda a,n:Image.fromarray(np.clip(a+.5,0,255).astype('u1')).save(P+'out/skin2_%s.png'%n); sv(d,'D'); sv(nn*127.5+127.5,'N'); sv(r,'RMA')
# pele visivel: mascara do terno + decote em V
mk=Tex(P+'mod/Characters/Counselors/Nerd/Textures/Clothing_Default/T_Counselor_Male_Nerd_Body_Default_Mask').img()[...,:3]; L=K.B; M=rast(L['uv'][:,0].astype(float)%1,L['idx'].reshape(-1,3),L['pos'].astype(float),2048); X,Y,Z=[np.nan_to_num(M[...,i],nan=-99) for i in range(3)]
v=((Y>0)&(Z>117.2)&(np.abs(X)<np.clip((Z-116.8)*.72,0,10.6)))|((Z>134.5)&(np.hypot(X,Y+1)<10.6)); mk=np.maximum(mk,(cv2.dilate(v.astype('u1'),np.ones((5,5)))*255)[...,None]); Image.fromarray(mk).save(P+'out/skin2_mask.png')
