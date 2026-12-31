# pinta os trajes: tecido + estampas do proprio jogo dele (Ribeira Madrugada)
from rosto import *; import trimesh; from roupas import FR,BK,MG,GO,PT,SX,ZT,ZB,LX,UB,UC
am_=lambda im,x,y,b=cv2.BORDER_CONSTANT:cv2.remap(im,(x*im.shape[1]-.5).astype(np.float32),(y*im.shape[0]-.5).astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=b)
def tinta(arq,box,a0,a1,elipse=None):               # recorta so a tinta da estampa
    im=np.asarray(Image.open(P+'am/'+arq).convert('RGB')).astype(np.float32); x0,y0,x1,y1=box; bg=cv2.GaussianBlur(cv2.medianBlur(im.astype(np.uint8),61),(0,0),12).astype(np.float32); c=im[y0:y1,x0:x1]; d=np.abs(c-bg[y0:y1,x0:x1]).sum(2); al=sm(d,a0,a1)
    if a0<0: al=np.ones_like(d)
    if elipse: yy,xx=np.mgrid[0:c.shape[0],0:c.shape[1]]; ex,ey,rx,ry=elipse; e=sm(-np.hypot((xx-ex)/rx,(yy-ey)/ry),-1.005,-.985); al=np.maximum(al*(yy<ey-ry*.98),e)
    k=3; return cv2.resize(np.dstack([c,al*255]),None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
def rgba(arq): return np.asarray(Image.open(P+'am/'+arq).convert('RGBA')).astype(np.float32)
SB=.79
EST=dict(luis1=dict(cor=(17,20,31)),luis0=dict(cor=(13,13,15),fr=[('luis_camisa.png',24.,0,123.8)]),
 cau0=dict(cor=(17,17,19),fr=[(('tex_camisa_681.png',(140,152,376,452),9,30),.122,0,128.)]),
 gus0=dict(cor=(10,58,150),fr=[(('tex_camisa_502.png',(150,192,360,300),16,48),.158,0,124.5)]),
 caio0=dict(cor=(236,104,14),fr=[('mat_CaioLimpurb_logo2.png',9.5,-9.0,125.5),('mat_CaioLimpurb_logo1.png',11.,9.0,126.5)],bk=[('mat_CaioLimpurb_logo3.png',24.,0,128.)]),
 caio1=dict(cor=(20,20,23),fr=[(('moeda_camisa_670.png',(128,126,384,332),999,1000,(127,103,124,97)),.128,0,127.5)],bk=[(('moeda_camisa_670.png',(640,100,896,326),90,200,(127,128,118,93)),.128,0,131.)]),
 cau1=dict(cor=(208,150,78)),
 novo0=dict(cor=(20,20,22)),
 novo1=dict(cor=(11,11,12),fr=[('toni_frente.png',17.,0,126.2)]),
 binha0=dict(cor=(94,176,42),fr=[(('tex_polo_490.png',(280,152,366,208),60,170),.150,8.2,125.)]),
 binha1=dict(cor=(214,212,204),fr=[(('conc_camisa_442.png',(126,226,386,384),40,130),.128,0,119.5)],bk=[(('conc_camisa_442.png',(640,104,894,444),40,130),.125,0,131.)]))
def cola(e):
    a,k,cx,zt=e
    if isinstance(a,str): im=rgba(a); w=k; h=k*im.shape[0]/im.shape[1] 
    else: im=tinta(*a); w=(a[1][2]-a[1][0])*SB*k; h=(a[1][3]-a[1][1])*k
    return im,w,h,cx,zt
ONCA=None
def onca(R,M,ok,X,Y,Z,nx,ny,nz_):                   # estampa de oncinha: rosetas espalhadas sobre a propria peca
    global ONCA
    if ONCA is None:
        rs=np.random.default_rng(4); T=trimesh.Trimesh(np.r_[R['camisa']['pos'],R['pt']['pos']],np.r_[R['camisa']['t'],R['pt']['t']+len(R['camisa']['pos'])],process=False); q,_=trimesh.sample.sample_surface(T,60000,seed=2); S_=[]; kd=None; q=q[rs.permutation(len(q))]; livre=np.ones(len(q),bool); K_=cKDTree(q)
        for i in range(len(q)):
            if livre[i]: S_.append(q[i]); livre[K_.query_ball_point(q[i],3.55)]=0
        S_=np.array(S_); ONCA=(cKDTree(S_),S_,rs.uniform(1.05,1.62,len(S_)),rs.uniform(0,6.28,(len(S_),3)),rs.uniform(.72,1.35,len(S_)))
    kd,S_,ra,ph,es=ONCA; pt=np.c_[X[ok],Y[ok],Z[ok]]; d,i=kd.query(pt,k=2); v=pt-S_[i[:,0]]; h=np.where(np.abs(ny[ok])>.6,v[:,0],np.where(np.abs(nx[ok])>.6,v[:,1],v[:,0]+v[:,1])); an=np.arctan2(v[:,2],h); j=i[:,0]; fx=.30*F_(X,ok); rr=np.linalg.norm(v*np.c_[es[j],es[j],1/es[j]],axis=1)/(ra[j]*(1+.13*np.sin(2*an+ph[j,0])+.10*np.sin(3*an+ph[j,1])))+fx*.35; gap=np.sin(an*2+ph[j,2])+.6*np.sin(an*3+ph[j,0]); anel_=sm(-np.abs(rr-1.)+.0,-.36,-.24)*sm(gap,-.95,-.55); miolo=sm(-rr,-.85,-.70); return anel_,miolo,d
def F_(X,ok): global _R2; return ONCAR[ok]
def gatuno(pg,X,Y,Z,F1,F2,T):                       # jaqueta azul e preta com ziper + sobretudo de la azul-escuro
    c=np.zeros((N,N,3),np.float32); hh=T*.35+F2*.3; r=np.zeros((N,N,3),np.float32); r[:]=(205,0,255); ax=np.abs(X); cs=121.5+.30*ax; az=Z>cs; c[:]=np.float32((17,19,27)); c[az]=(20,98,206); fx=np.abs(Z-cs+.9)<.42; c[fx]=(196,204,214); c*=(1+.05*F2+.05*F1+.05*T)[...,None]
    zi=ax<.62; c[zi]=(12,13,17); zd=ax<.24; c[zd]=(np.float32([168,170,174])*(.6+.4*(np.mod(Z,.62)<.38))[...,None])[zd]; r[zd]=(80,220,255); hh=hh+zd*2.+.8*np.sin(Z*.6+X*.4+F1)*sm(-Z,-112,-92)
    im=rgba('luis_camisa.png'); im=im[int(im.shape[0]*.52):]; w=4.6; al=w*im.shape[0]/im.shape[1]*1.0; u=(X-7.6)/(w*2)+.5; v=(118.-Z)/(al*2); o=am_(im,u,v); a=(o[...,3:]/255)*((pg==1)&(u>0)&(u<1)&(v>0)&(v<1))[...,None]*0; c=c*(1-a)+o[...,:3]*a
    ar=np.where(pg==3,ax,np.arctan2(X,np.abs(Y-.6)+1e-3)*17.); Yv=np.where(pg==3,Y,Z); mu=lambda q:cv2.remap(q.astype(np.float32),(np.mod(ar*15+900,N)).astype(np.float32),(np.mod(Yv*15+300,N)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); F1_,F2_,G_=F1,F2,ru(1.4); F1,F2,rl=mu(F1),mu(F2),mu(G_)
    co=pg>=2; la=np.float32([23,28,42])*(1+.10*F2+.08*F1+.10*T+.07*rl)[...,None]; c=np.where(co[...,None],la,c); hh=np.where(co,T*.30+rl*.12,hh); r[co]=(242,0,255); pu=(pg==3)&(ax>55.2)&(ax<55.6); c[pu]*=.5; b=co&(pg==2)&(np.abs(Z-25.6)<.2); c[b]*=.6
    return c,hh.astype(np.float32),r
def bermuda(M,ok,X,Y,Z,F1,F2,T,c,hh):              # bermuda de surf do Luis: degrade verde-agua, listras, arabescos e o nome na perna
    fre=M[...,4]>0; t=np.clip((92-Z)/51.,0,1); xs=np.float32([0,.07,.2,.36,.55,.74,1.]); cs=np.float32([[14,104,190],[12,112,130],[64,118,96],[96,100,70],[56,60,52],[16,84,78],[8,96,98]])
    c=np.stack([np.interp(t,xs,cs[:,i]) for i in range(3)],-1).astype(np.float32); sw_=np.abs(np.sin(np.hypot(np.mod(X+3*F1,6)-3,np.mod(Z+2*F2+(np.floor((X+3*F1)/6)%2)*3,6)-3)*3.1+np.arctan2(np.mod(Z+2*F2,6)-3,np.mod(X+3*F1,6)-3))); c*=(1-.20*sm(-sw_,-.42,-.18)*(.55+.45*np.clip(F2,-1,1)))[...,None]
    zl=Z+.45*np.sin(X*.16); li=[(76.6,75.5,(150,142,186)),(75.5,73.3,(226,150,52)),(73.3,72.2,(150,142,186)),(72.2,69.8,(226,120,104)),(69.8,68.8,(150,142,186)),(68.8,66.8,(150,104,104)),(66.8,65.8,(150,142,186))]
    for a,b,q in li: m=(zl<a)&(zl>=b); c[m]=np.float32(q)*(1+.10*F2[m]+.05*F1[m])[...,None]; e=(np.abs(zl-a)<.13)|(np.abs(zl-b)<.13); c[e]=np.float32((26,30,40))
    co=Z>88.2; c[co]=np.float32((16,96,176))*(1+.06*F2[co])[...,None]; l=np.abs(Z-88.2)<.12; c[l]*=.55; vz=fre&(np.abs(X-.7)<.10)&(Z>76)&(Z<88.2); c[vz]*=.5; c*=(1+.05*T+.05*F1)[...,None]
    b=np.abs(Z-42.6)<.12; c[b]*=.6
    for z in(90.6,89.2):
        m=fre&(np.hypot(X-.1,Z-z)<.42); c[m]=(150,152,156)
    for arq,cx,zt,w in(('luis_perna.png',LADO*11.6,75.6,4.0),('luis_formiga.png',LADO*11.6,49.6,4.4)):
        im=rgba(arq); al=w*im.shape[0]/im.shape[1]; u=(X-cx)/w+.5; v=(zt-Z)/al; o=am_(im,u,v); a=(o[...,3:]/255)*(fre&(u>0)&(u<1)&(v>0)&(v<1))[...,None]; c=c*(1-a)+o[...,:3]*a
    m=fre&(np.abs(X+LADO*19)<.42)&(Z<64.5)&(Z>53); c[m]=(214,214,214); m=fre&(np.abs(X+LADO*19)<.28)&(Z<64.5)&(Z>53); c[m]=(16,16,18)          # ziper do bolso
    return c,T*.4+F2*.3+1.2*np.sin(Z*.42+X*.5+F1*1.2)*sm(-Z,-74,-58),None
LADO=1
def pinta(k):
    R=pickle.load(open(P+f'am/tr_{k}.pkl','rb')); n=k[:-1]; E=EST[k]; d=np.zeros((N,N,3),np.float32); d[:]=30; h=np.zeros((N,N),np.float32); r=np.zeros((N,N,3),np.float32); r[:]=(215,0,255); ch=np.zeros((N,N),bool); F1,F2,T=fbm(),fbm(),trama(); cor=np.float32(E['cor']); S=R['camisa']
    M=rast(S['uv'][:,0],S['t'],np.c_[S['pos'],S['n']]); ok=~np.isnan(M[...,0]); M=np.nan_to_num(M); X,Y,Z=M[...,0],M[...,1],M[...,2]; ax=np.abs(X); cl=.35 if cor.mean()>60 else 1.; c=cor*(1+cl*(.055*F1+.04*F2)+.04*T)[...,None]; hh=T*.35+F2*.35+1.0*np.sin(Z*.55+X*.35+F1*1.2)*sm(-Z,-108,-84); pg=np.zeros((N,N),np.uint8); s_=lambda b:(slice(int(b[1]*N),int(b[3]*N)),slice(int(b[0]*N),int(b[2]*N))); pg[s_(FR)]=1; pg[s_(BK)]=2; pg[s_(MG)]=3
    if n=='caio' and k[-1]=='0':
        mg=sm(ax,17.6,17.8)*(Z>112); mg=np.where(pg==3,1,mg)[...,None]; c=c*(1-mg)+np.float32([12,48,150])*(1+.06*F1+.05*T)[...,None]*mg; rf=((ax>33.5)&(ax<38.5)&(pg==3)); c=np.where(rf[...,None],np.float32([196,198,196])*(1+.05*ru(1.5))[...,None],c); r[rf]=(110,40,255); hh=np.where((np.abs(ax-33.5)<.25)|(np.abs(ax-38.5)<.25),hh-2,hh); pu=(ax>57.6)&(pg==3); c=np.where(pu[...,None],c*.82,c)
    bar=np.abs(Z-(ZB+2.2 if n not in('cau',) else 79.8))<.12; c=np.where((bar&(pg<3))[...,None],c*.78,c); mz=np.abs(ax-{'cau':35.2,'gus':33.3,'caio':34.2,'binha':33.0,'luis':35.3,'novo':999}[n])<.13
    if not(n=='caio' and k[-1]=='0'): c=np.where((mz&(pg==3))[...,None],c*.78,c)
    if n=='binha':                                   # punho e carcela da polo
        if k[-1]=='0': c=np.where(((ax>32.2)&(pg==3))[...,None],c*.90,c)
        pl=(pg==1)&(np.abs(X)<1.45)&(Z>126.5); ln=(pg==1)&(((np.abs(np.abs(X)-1.45)<.10)&(Z>126.5))|((np.abs(Z-126.5)<.10)&(np.abs(X)<1.45))); c=np.where(ln[...,None],c*.72,c); hh=hh+pl*1.6
    for q,(pag,sx) in((E.get('fr',[]),(1,1)),(E.get('bk',[]),(2,-1))):
        for e in q:
            im,w,al,cx,zt=cola(e); u=(sx*X-cx)/w+.5; v=(zt-Z)/al; o=am_(im,u,v); a=(o[...,3:]/255*(pg==pag)[...,None]*((u>0)&(u<1)&(v>0)&(v<1))[...,None]); a=np.clip(a,0,1)*.97; c=c*(1-a)+np.clip(o[...,:3],0,255)*.96*a; m=a[...,0]>.5; r[m]=((95,150,255) if k=='caio1' else (170,0,255)); hh=hh*(1-.5*a[...,0])
            if k=='caio1': hh=hh+a[...,0]*cv2.GaussianBlur(o[...,:3].mean(2),(0,0),1.)*.10
    if k=='cau1':
        global ONCAR; ONCAR=ru(5.)*.55+ru(2.)*.45
        def veste(M,ok,X,Y,Z,nx,ny,nz_):
            c=np.float32([206,146,72])*(1+.05*F1+.05*F2+.06*T+.05*ru(1.2))[...,None]; cl=sm(ny*0-Z,-60,-20)*0; an,mi,_=onca(R,M,ok,X,Y,Z,nx,ny,nz_); C_=c[ok]; C_=C_*(1-mi[:,None])+np.float32([150,88,34])*mi[:,None]; C_=C_*(1-an[:,None])+np.float32([24,15,10])*an[:,None]; c[ok]=C_; return c
        c=veste(M,ok,X,Y,Z,M[...,3],M[...,4],M[...,5]); hh=ru(1.2,.8)+F2*.4+1.0*np.sin(Z*.5+X*.3+F1)*sm(-Z,-108,-84)
        zi=(pg==1)&(Y>0)&(np.abs(X)<.95)&(Z<139.5); c=np.where(zi[...,None],np.float32([18,16,15]),c); zd=(pg==1)&(Y>0)&(np.abs(X)<.26)&(Z<139); c=np.where(zd[...,None],np.float32([172,170,164])*(.62+.38*(np.mod(Z,.62)<.38))[...,None],c); hh=hh+zd*2.; r[zd]=(80,220,255); pu=(pg==3)&(ax>55.6); c=np.where(pu[...,None],np.float32([20,17,15]),c); hh=np.where(pu,np.sin(Y*7)*1.2,hh); r[(pg>0)&~zd]=(235,0,255)
    if k=='luis1': c,hh,rc=gatuno(pg,X,Y,Z,F1,F2,T); r[pg>0]=rc[pg>0]
    d[ok]=c[ok]; h[ok]=hh[ok]; ch|=ok
    # calca / bermuda
    V=R['pt']; M=rast(V['uv'][:,0],V['t'],np.c_[V['pos'],V['n'],V['orig']]); ok=~np.isnan(M[...,0]); M=np.nan_to_num(M); X,Y,Z,NX=M[...,0],M[...,1],M[...,2],M[...,3]; ax=np.abs(X); pc=np.float32({'cau0':(20,20,22),'gus0':(27,25,28),'caio0':(21,21,23),'caio1':(168,154,122),'binha0':(21,21,23),'binha1':(26,45,92),'novo0':(20,20,22),'novo1':(20,20,22),'cau1':(200,140,70),'luis0':(20,90,92),'luis1':(20,24,38)}[k]); c=pc*(1+.07*F2+.06*F1+.07*T)[...,None]; hh=T*.4+F2*.35; lat=(NX*np.sign(X)>.55)
    if k=='cau1':
        c=veste(M,ok,X,Y,Z,M[...,3],M[...,4],M[...,5]); hh=ru(1.2,.8)+F2*.4; fre=M[...,4]>.05; zi=ok&fre&(np.abs(X)<.95)&(Z>74); c=np.where(zi[...,None],np.float32([18,16,15]),c); zd=ok&fre&(np.abs(X)<.26)&(Z>74.6); c=np.where(zd[...,None],np.float32([172,170,164])*(.62+.38*(np.mod(Z,.62)<.38))[...,None],c); bn=Z<11.8; c=np.where(bn[...,None],np.float32([20,17,15]),c)
    if k=='luis0': c,hh,r_b=bermuda(M,ok,X,Y,Z,F1,F2,T,c,hh)
    if k=='luis1': co_=lat&(np.abs(Y+.4)<.16); c=np.where(co_[...,None],c*.6,c); hh=hh+.9*np.sin(Z*.7+X*.3+F1)*sm(-Z,-34,-14)
    if n=='gus': f=lat&(np.abs(Y+.6)<1.0); c=np.where(f[...,None],np.float32([196,194,192])*(1+.05*T)[...,None],c); b=lat&(np.abs(np.abs(Y+.6)-1.0)<.12); c=np.where(b[...,None],c*.6,c)
    if n=='novo':
        yc=Y+.6; f=lat&(np.abs(yc)<.62); c=np.where(f[...,None],np.float32([206,204,200])*(1+.05*T)[...,None],c); b=lat&(np.abs(np.abs(yc)-.62)<.10); c=np.where(b[...,None],c*.6,c); hh=hh+.9*np.sin(Z*.7+X*.3+F1)*sm(-Z,-30,-12)
    if k in('caio0','binha0'):
        for l in((np.abs(Z-42.4)<.16)&(np.abs(Y+.5)<6.1),(np.abs(Z-55.4)<.22)&(np.abs(Y+.5)<6.1),(np.abs(Z-59.2)<.16)&(np.abs(Y+.5)<6.1),(np.abs(np.abs(Y+.5)-6.1)<.16)&(Z>42)&(Z<59.3)): c=np.where((l&lat)[...,None],c*.45+3,c); hh=np.where(l&lat,hh-2.5,hh)
    if k in('cau0','caio1','binha1'): zb={'cau0':40,'caio1':44,'binha1':45}[k]; b=np.abs(Z-zb-2.2)<.12; c=np.where(b[...,None],c*.72,c)
    d[ok]=c[ok]; h[ok]=hh[ok]; r[ok]=(222,0,255) if n!='luis' else (165,0,255) if k=='luis0' else (225,0,255); ch|=ok; nn=normal(h,.05)
    if V['orig'].max()>0:
        sN=Tex('CT/Characters/Counselors/Shelly/Textures/Clothing_Default/T_Shelly_Counselor_Clothing_Default_N').img()[...,:3].astype(np.float32)/127.5-1; q=am_(sN,M[...,6],M[...,7]); nn[ok]=(q*np.float32([.8,.8,1])+nn*np.float32([1,1,0]))[ok]
    # tenis
    if R.get('pg'):
        o,on=[cv2.resize(np.asarray(Image.open(P+f'png/T_Tough_Guy_Clothes_{x}.png').convert('RGB')).astype(np.float32),(N,N),interpolation=cv2.INTER_AREA) for x in('D','N')]; on=on/127.5-1
        for (a_,b_,c_,e_),(x,y) in R['pg']:
            w,h_=int((min(c_,1)-a_)*N),int((min(e_,1)-b_)*N); sy,sx=int(b_*N),int(a_*N); dy,dx=int(y*N),int(x*N); g=o[sy:sy+h_,sx:sx+w].mean(2,keepdims=True)/255; d[dy:dy+h_,dx:dx+w]={'gus0':25+g*250,'caio0':8+g*26,'caio1':8+g*26,'binha0':40+g*245,'binha1':40+g*245,'novo0':10+g*40,'novo1':10+g*40,'luis1':12+g*34}[k]; nn[dy:dy+h_,dx:dx+w]=on[sy:sy+h_,sx:sx+w]; r[dy:dy+h_,dx:dx+w]=(150,0,250); ch[dy:dy+h_,dx:dx+w]=1
        V=R['te']; M=rast(V['uv'][:,0],V['t'],np.c_[V['pos'],V['orig'],V['n']]); ok=~np.isnan(M[...,0]); M=np.nan_to_num(M); X,Y,Z=M[...,0],M[...,1],M[...,2]; so=ok&(Z<1.7)
        if n in('caio','novo'): d[so]=np.float32([205,204,200])
        if n=='luis': d[so]=np.float32([30,30,33])
        if n=='gus': esc=ok&(((Z>1.9)&(Z<4.6)&(Y>5.5))|((Z>1.9)&(Z<6.2)&(Y<-4.5))|((np.abs(np.abs(X)-13)>99)))|(ok&(Z>10.2)); d[esc]=d[esc]*.42+np.float32([18,17,18]); d[so]=np.float32([214,212,206])
        if n=='binha': d[so]=np.float32([222,221,217])
    def sw(b,cor,rm=(200,0,255),e=6): q=(slice(int(b[1]*N)-e,int(b[3]*N)+e),slice(int(b[0]*N)-e,int(b[2]*N)+e)); d[q]=cor; r[q]=rm; nn[q]=(0,0,1); ch[q]=1; return q
    # gola, cabelo, bone, meias, chinelo e metais
    gc={'cau0':cor*.95,'gus0':cor*.93,'caio0':np.float32(E['cor']),'caio1':cor,'binha0':cor*.97,'binha1':np.float32([24,44,94]),'novo0':cor,'novo1':cor,'luis0':cor,'luis1':np.float32([18,92,196]),'cau1':np.float32([20,17,15])}[k]; q=sw(GO,gc,e=3); d[q]*=(1+.05*T[q]+.05*F2[q])[...,None]; nn[q]=normal(T*.4,.05)[q]
    hc={'cau':(19,16,14),'gus':(50,33,26),'novo':(20,16,14),'luis':(20,17,16)}.get(n)
    if hc: q=sw(UC,hc,(165,0,255)); xx=np.mgrid[0:N,0:N][1]; d[q]*=(1+.45*np.sin(xx[q]*1.1))[...,None]
    if n=='caio':
        bc=np.float32((10,50,168) if k[-1]=='0' else (22,22,25)); q=sw(UB,bc,(215,0,255)); d[q]*=(1+.05*T[q]+.05*F2[q])[...,None]; nn[q]=normal(T*.4,.05)[q]; u=(np.mgrid[0:N,0:N][1]/N-UB[0])/(UB[2]-UB[0]); v=(np.mgrid[0:N,0:N][0]/N-UB[1]); l=(np.abs(np.mod(u*6+.5,1)-.5)<.012)&(v>0)&(v<.16)&(u>0)&(u<1); d[l]*=.62; l2=(np.mod(v*N,9)<1.2)&(v>.172)&(v<.27)&(u>0)&(u<1); d[l2]*=.84
        # abertura de tras com a fivela, como na foto
        yy,xx=np.mgrid[0:N,0:N]; uu=np.mod((xx/N-UB[0])/(UB[2]-UB[0])+.5,1)-.5; vv=(yy/N-UB[1])/.16; dx=uu*(2*np.pi)*8.6; dz=(1-vv)*9.5; dentro=(xx/N>UB[0]-.002)&(xx/N<UB[2]+.002)&(vv>-.02)&(vv<1.04)
        ar=dentro&(np.hypot(dx/3.3,(dz-1.5)/2.9)<1)&(dz>1.5); bd=dentro&(np.abs(np.hypot(dx/3.3,(dz-1.5)/2.9)-1.09)<.07)&(dz>1.4); d[bd]=d[bd]*.72; d[ar]=np.float32((19,16,14))*(1+.5*np.sin(xx[ar]*.9+yy[ar]*.35))[...,None]; r[ar]=(250,0,90); st=dentro&(np.abs(dz-1.42)<.10)&(np.abs(dx)<3.6); d[st]=d[st]*.6; fv=dentro&(np.abs(dx-1.0)<.55)&(dz>.25)&(dz<1.35); d[fv]=(176,177,180); r[fv]=(80,255,255)
    if k=='luis1':                                   # la da boina em espinha de peixe
        q=sw(UB,(52,54,60),(235,0,255)); yy,xx=np.mgrid[0:N,0:N]; es=np.mod(yy+np.abs(np.mod(xx,14)-7)*1.6,5)<2.2; d[q]*=(1+.34*(es[q]-.45)+.05*T[q])[...,None]; u=(xx/N-UB[0])/(UB[2]-UB[0]); v=(yy/N-UB[1]); l=(np.abs(np.mod(u*8+.5,1)-.5)<.012)&(v>0)&(v<.16)&(u>0)&(u<1); d[l]*=.6; nn[q]=normal((es*1.2+T*.3).astype(np.float32),.05)[q]
    if k in('caio1','binha1'): q=sw(SX,(38,38,41) if n=='caio' else (226,224,219),(225,0,255)); d[q]*=(1+.10*np.sin(np.mgrid[0:N,0:N][1][q]*1.2))[...,None]
    if n=='cau': q=sw((.725,.30,.845,.39),(222,221,217),(120,0,255)); v=(np.mgrid[0:N,0:N][0]/N-.30)/.09; u=(np.mgrid[0:N,0:N][1]/N-.725)/.12; on_=np.abs(v-.5-.10*np.sin(u*26))<.055; d[on_&(u>.28)&(u<.72)]=22
    if k=='novo0': e_=(slice(int((FR[1])*N),int((FR[1]+.07)*N)),slice(int(FR[0]*N),int(FR[2]*N))); hh=np.sin(np.mgrid[0:N,0:N][1]*.42)*1.3+T*.3; nn[e_]=normal(hh.astype(np.float32),.12)[e_]; d[e_]*=(1+.22*np.sin(np.mgrid[0:N,0:N][1]*.42))[e_][...,None]
    sws=[((60,61,66) if n=='cau' else (13,13,14),(135,0,255) if n=='cau' else (85,0,255)),((190,190,194),(70,255,255)),((222,221,217) if n!='binha' or k[-1]=='1' else (120,196,70),(150,0,255)),((205,204,200),(205,0,255)),((34,36,40),(60,0,255)),((20,40,120) if n!='novo' else (206,204,200),(90,0,255) if n!='novo' else (210,0,255))]
    for i,(co,rm) in enumerate(sws): sw((.885+.03*i-.008 if 0 else .885+.03*i,.735,.885+.03*i,.735),co,rm,16)
    nn/=np.maximum(1e-3,np.linalg.norm(nn,axis=2,keepdims=True)); o=P+f'am/tex_{k}_'; Image.fromarray(np.clip(borra(d,ch)+.5,0,255).astype('u1')).save(o+'D.png'); Image.fromarray(np.clip(borra(nn*127.5+127.5,ch)+.5,0,255).astype('u1')).save(o+'N.png'); Image.fromarray(np.clip(r+.5,0,255).astype('u1')).save(o+'R.png')
    # mascara da pele visivel
    B=MT and SKM(P+'C/Tough/Meshes/Body/Tough_Body').lods[0]; C=R['C']; M=rast(B['uv'][:,0].astype(float)%1,B['idx'].reshape(-1,3),np.c_[B['pos'],R['hp']]); X,Y,Z,XX=[np.nan_to_num(M[...,i],nan=0) for i in(0,1,2,3)]; ax=np.abs(X); pe=R['pele']; dec={'cau':1.2,'gus':7.0,'caio':1.4,'binha':1.4,'luis':1.2,'novo':0}[n]; v=(Z>137.0)&(ax<13); v|=(np.hypot(X,Y+1.6)<9.6+dec*.3)&(Z>134.5-dec)&(Y<20)&(ax<12); v|=ax>pe['manga']; 
    if 'perna' in pe: v|=(Z<pe['perna'])&(Z>pe['pe'])&(ax<40)
    if n=='novo': v|=(Z>87.6) if k=='novo0' else ((Z>87.6)&((ax>9.)|(Z>125)))
    v&=~np.isnan(M[...,0]); mk=np.zeros((N,N),np.uint8); mk[v]=255; mk=cv2.dilate(mk,np.ones((5,5),np.uint8)); q_=mk[1230:1720,900:2048].copy() if 0 else None
    if n=='caio': tr_=(np.isin(np.zeros(1),[1]).any()) or (~np.isnan(M[...,0])&(Z>128)&(Z<143)&(ax<15)); m2=cv2.dilate(mk,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61))); mk=np.where(cv2.dilate(tr_.astype(np.uint8),np.ones((5,5),np.uint8))>0,m2,mk)
    Image.fromarray(np.dstack([mk]*3)).save(o+'M.png'); print(k,'ok')
if __name__=='__main__':
    for k in(sys.argv[1:] or EST): pinta(k)
