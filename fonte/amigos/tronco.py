# musculos do tronco e dos bracos: tira da foto (frente, costas) e assenta na pele do jogo
from gb import *; from scipy.interpolate import RBFInterpolator
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
gb_=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def tronco(H,B,alvo,T,rast,N):
    ref=np.asarray(Image.open(f"/mnt/user-data/uploads/{CFG['novo']['foto']}-image.png").convert('RGB')).astype(np.float32)/255; L=lin(ref).astype(np.float32); pm=((ref[...,0]>ref[...,2]+.07)&(ref[...,0]>.17)).astype(np.float32); pm=cv2.erode(pm,np.ones((3,3)))
    def prep(x0,y0,x1,y1,s):                        # relevo relativo de um recorte, sem a cor geral
        l=L[y0:y1,x0:x1]; m=pm[y0:y1,x0:x1]; med=np.median(l[m>0],0); b=gb_(l*m[...,None],s)/np.maximum(gb_(m,s),.03)[...,None]; r=np.clip(l/np.maximum(b,.004),.25,2.); r=r*(np.clip(b/med,.35,2.)**.45); r=np.where(m[...,None]>0,r,1); r=cv2.resize(r.astype(np.float32),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); return r,(x0,y0)
    M=rast(B['uv'][:,0].astype(float)%1,B['idx'].reshape(-1,3),np.c_[B['pos'],d8(B['tz'])]); ok=~np.isnan(M[...,0]); X,Y,Z,nx,ny,nz_=[np.nan_to_num(M[...,i]) for i in range(6)]; ax=np.abs(X)
    D=np.ones((N,N,3),np.float32); W=np.zeros((N,N),np.float32)
    def poe(r,o,q,m,w):
        nonlocal D,W
        a=np.zeros((N,N),np.float32); b=a.copy(); a[m]=(q[:,0]-o[0])*3+1; b[m]=(q[:,1]-o[1])*3+1; v=cv2.remap(r,a,b,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); w=np.where(m,w,0).astype(np.float32); D=np.where((w>0)[...,None],(D*W[...,None]+v*w[...,None])/np.maximum(W+w,1e-4)[...,None],D); W=np.maximum(W,w)
    # ---- frente
    c=lambda x,y:(20+x/2,190+y/2); E=[((0,133.6),c(478,150)),((0,117.2),c(475,378)),((0,98.9),c(478,647)),((0,89.),c(478,778)),((0,108.5),c(477,520))]
    for s in(1,-1):
        f=lambda x,z,px,py:E.append(((s*x,z),c(478+s*px,py)))
        f(10,119.7,159,382); f(7.6,115.6,133,421); f(14.3,103.5,204,572); f(14.6,92.5,203,722); f(16.2,121.6,258,322); f(15.5,133.6,247,125); f(6.5,137.5,100,60); f(7.,126.,110,250); f(7.,104.,100,560); f(15.2,113.,240,455); f(20.,127,320,250)
    P0=np.array([e[0] for e in E],float); P1=np.array([e[1] for e in E],float); F=RBFInterpolator(P0,P1,kernel='thin_plate_spline',smoothing=.2,degree=1)
    tor=ok&(ax<21)&(Z>86)&(Z<138); m=tor&(ny>.05); r,o=prep(60,190,452,590,26); w=sm(ny,.10,.5)*sm(-ax,-19.,-14.5)*sm(-Z,-135.5,-131.5); poe(r,o,F(np.c_[X[m],Z[m]]),m,w)
    # ---- costas (foto de tras: +x do corpo aparece do lado esquerdo)
    c=lambda x,y:(895+(x-940)/2,660+y/2); E=[((0,136.5),c(1280,330)),((0,120),c(1287,560)),((0,104),c(1283,740)),((0,92),c(1283,875))]
    for s in(1,-1):
        f=lambda x,z,px,py:E.append(((s*x,z),c(1283-s*px,py)))
        f(14.4,104,175,740); f(14.8,92.5,168,880); f(15.8,120,225,590); f(16.5,131.5,215,420); f(7,137.5,95,330); f(8,117,115,610); f(9,127,110,470)
    P0=np.array([e[0] for e in E],float); P1=np.array([e[1] for e in E],float); F=RBFInterpolator(P0,P1,kernel='thin_plate_spline',smoothing=.2,degree=1); m=tor&(ny<-.05); r,o=prep(905,770,1205,1098,24); w=sm(-ny,.10,.5)*sm(-ax,-19.,-14.5)*sm(-Z,-137,-132); poe(r,o,F(np.c_[X[m],Z[m]]),m,w)
    # ---- braco: posicao ao longo do osso x lado, a partir do braco esquerdo da foto (direita da imagem)
    s0,el=seg('upperarm_l'); _,ha=seg('lowerarm_l'); q=np.stack([ax,Y,Z],-1); r,o=prep(375,250,492,700,22)
    cen=np.array([[420,300],[432,390],[443,470],[450,560],[455,655]],float); hw=np.array([30,44,38,38,22.]); tt=np.array([0,.55,1,1.4,2.])
    for a,b,t0 in((s0,el,0),(el,ha,1)):
        e=b-a; t=((q-a)@e)/(e@e); n=np.cross(e,[0,1,0]); n=n/np.linalg.norm(n); n*=np.sign(n[0]) ; lt=((q-a)-t[...,None]*e)@n; m=ok&(ax>14)&(t>-.12 if t0==0 else t>0)&(t<=1)&(ny>-.1); 
        R_=np.interp(t+t0,[0,.5,1,1.3,2],[6.2,5.2,4.4,4.6,3.]); g=t0+t; px=np.interp(g,tt,cen[:,0])+np.clip(lt/R_,-1,1)*np.interp(g,tt,hw)*.86; py=np.interp(g,tt,cen[:,1]); w=sm(ny,.0,.45)*sm(ax,16.,20.5)*sm(-t-t0,-1.95,-1.7); poe(r,o,np.c_[px[m],py[m]],m,w)
    k0=ok.astype(np.float32); W=np.clip(gb_(W,3)/np.maximum(gb_(k0,3),.3),0,1); W[~ok]=0; lum=D.mean(2); D=gb_(D,3.5)*.55+D*.45; g_=D.mean(2,keepdims=True); D=g_*np.clip(D/np.maximum(g_,.01),.8,1.25)*np.where(g_<1,np.maximum(g_,.05)**-.12,1); T2=np.clip(alvo*D*1.02,0,1)
    k=ok.astype(np.float32); lo=np.stack([gb_(T[...,i]*k,2.) for i in range(3)],-1)/np.maximum(gb_(k,2.),.01)[...,None]; gr=np.clip(T/np.maximum(lo,.003),.85,1.15); T2=T2*gr
    T=np.clip(T,lo*.9,lo*1.1); lb=np.stack([gb_(lo[...,i]*k,25) for i in range(3)],-1)/np.maximum(gb_(k,25),.01)[...,None]; T=T*np.clip(lb/np.maximum(lo,.003),.8,1.35)
    out=T*(1-W[...,None])+T2*W[...,None]
    h=(gb_(np.log(np.clip(lum,.2,2.5)),5)*1.+gb_(np.log(np.clip(lum,.2,2.5)),2.2)*.10)*W; gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8; HB=np.dstack([np.clip(-gx*12,-.55,.55),np.clip(-gy*12,-.55,.55),np.zeros_like(h)]).astype(np.float32); HB*=gb_(cv2.erode(k,np.ones((25,25))),4)[...,None]; print('  tronco cobre',round(float((W>.5).sum()/ok.sum()),2)); return out.astype(np.float32),HB
