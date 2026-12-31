import sys; sys.path[:0]=['/home/claude/roinha/mh','/home/claude/roinha/am']
from pintar import *
G=pickle.load(open(P+'mh/geo.pkl','rb')); F1,F2,T=fbm(),fbm(),trama(); yy,xx=np.mgrid[0:N,0:N].astype(np.float32)/N; O=P+'mh/'
def novo(c): d=np.zeros((N,N,3),np.float32); d[:]=c; r=np.zeros((N,N,3),np.float32); r[:]=(218,0,255); return d,np.zeros((N,N),np.float32),r
def salva(n,d,h,r,ch=None,nn=None):
    nn=normal(h,.06) if nn is None else nn; nn=nn/np.maximum(1e-3,np.linalg.norm(nn,axis=2,keepdims=True)); d=d if ch is None else borra(d,ch); nn=nn*127.5+127.5; nn=nn if ch is None else borra(nn,ch); [Image.fromarray(np.clip(i+.5,0,255).astype('u1')).save(O+n+'_'+k+'.png') for k,i in(('D',d),('N',nn),('R',r))]
def tri(X,Y,Z,NY,e,s):                               # ruido em cm no espaco do corpo, sem riscos nas costuras da textura
    g=ru(e,s) if s else ru(e); q=lambda a,b:cv2.remap(g,np.mod(a*22+700,N).astype(np.float32),np.mod(b*22+300,N).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP); w=np.clip(np.abs(NY)*2.2-.6,0,1); return q(X+(NY<0)*40,Z)*w+q(Y+20,Z)*(1-w)
def lama(q,base,k): return sm(q,base,base+k)
def cima():
    d,h,r=novo((206,198,186)); S=G['cima']; M=rast(S['uv'][:,0],S['t'],np.c_[S['pos'],S['n']]); ok=~np.isnan(M[...,0]); M=np.nan_to_num(M); X,Y,Z,NY=M[...,0],M[...,1],M[...,2],M[...,4]
    a=tri(X,Y,Z,NY,60.,0); b=tri(X,Y,Z,NY,18.,0); c_=tri(X,Y,Z,NY,5.,0); a,b,c_=[q/max(1e-3,q[ok].std()) for q in(a,b,c_)]
    c=np.float32((188,179,164))*(1+.030*a+.022*b+.03*T)[...,None]; can=np.sin((np.where(np.abs(NY)>.5,X,Y))*2*np.pi/.42); h=T*.3+can*.35+b*.25+1.3*np.sin(Z*.62+X*.16+a*.9)*sm(-Z,-112,-88)
    def suja(c,m,cor): m=np.clip(m,0,1)[...,None]; return c*(1-m)+np.float32(cor)*(1+.12*b)[...,None]*m
    c=suja(c,.75*sm(-Z+3.0*a+1.6*b,-97,-78),(134,108,78)); c=suja(c,.6*sm(a*.8+b*.6,.6,2.1),(142,118,88)); c=suja(c,.35*np.exp(-((np.abs(X)-17.5)/3.6)**2)*sm(Z,106,119)*(.8+.3*b),(160,136,84)); c=suja(c,.30*np.exp(-(X/5.)**2)*sm(Z,112,127)*(NY>0)*(.8+.3*b),(166,146,104))
    rs=np.random.default_rng(5)
    for x,z,R_,cor,f in[(-1.2,99.5,1.0,(150,92,42),.6),(8.4,96.,1.1,(148,88,40),.55),(6.8,97.8,.6,(156,98,48),.5),(-5.5,88.5,1.6,(118,84,52),.55),(1.5,86.4,2.3,(112,80,50),.55),(11.2,90.,1.2,(120,84,50),.5),(-10.5,93.,1.5,(122,90,58),.5),(4.4,110.,1.3,(134,98,60),.45),(-7.4,114.,.9,(130,92,54),.45),(-12.,103.,1.8,(128,102,72),.4)]:
        q=np.hypot(X-x,(Z-z)*.92)/R_+.30*b+.18*c_; an=np.exp(-((q-.85)/.22)**2)*.5+sm(-q,-1.,-.6)*.75; c=suja(c,an*f*(NY>0),cor)
    # sangue seco espirrado (nao na barriga toda, so respingos)
    for x,z,R_,e in[(-3.,118.,1.5,.35),(-.6,122.5,.8,.5),(5.6,115.4,1.0,.35),(-8.4,108.5,.8,.35),(9.6,105.,.7,.45),(2.2,105.5,.5,.6),(-6.3,122.8,.45,.7),(7.7,121.8,.35,.8),(-1.8,111.6,.4,.7)]:
        dz=Z-z; q=np.hypot(X-x,dz*np.where(dz<0,e,1.))+.28*b*R_+.12*c_; m=sm(-q,-R_-.12,-R_+.16)*(NY>0); c=suja(c,m*.93,(74,10,8)); r[...,0]-=60*m
    t=rs.uniform(size=(150,3)); 
    for u,v,w in t: x,z,R_=-11+22*u,101+24*v,.10+.16*w**3; m=sm(-np.hypot(X-x,Z-z),-R_-.05,-R_+.05)*(NY>.1); c=suja(c,m*.9,(80,12,9))
    f=sm(-Z+1.2*b+.8*c_,-83.4,-80.6); c=suja(c,f*.5,(98,78,56)); h=h+f*np.sin((X+Y)*9+a)*1.0
    gola=np.isin(np.arange(1),[1]).any(); d[ok]=c[ok]; q=(slice(int(GO[1]*N)-3,int(GO[3]*N)+3),slice(int(GO[0]*N)-3,int(GO[2]*N)+3)); d[q]=np.float32((214,205,190))*(1+.05*F1[q]+.05*T[q])[...,None]*(1-.12*sm(F2[q],.3,1.2))[...,None]; h[q]=T[q]*.4; ch=ok.copy(); ch[q]=1; salva('cima',d,h,r,ch)
def baixo():
    d,h,r=novo((40,74,128)); S=G['partes']['bermuda']; M=rast(S['uv'][:,0],S['t'],np.c_[S['pos'],S['n']]); ok=~np.isnan(M[...,0]); M=np.nan_to_num(M); X,Y,Z,NX,NY=M[...,0],M[...,1],M[...,2],M[...,3],M[...,4]
    a=tri(X,Y,Z,NY,60.,0); b=tri(X,Y,Z,NY,18.,0); c_=tri(X,Y,Z,NY,5.,0); a,b,c_=[q/max(1e-3,q[ok].std()) for q in(a,b,c_)]; c=np.float32((42,86,150))*(1+.05*a+.035*b+.05*T)[...,None]; h=T*.45+b*.3+1.4*np.sin(Z*.5+X*.35+a)*sm(-Z,-76,-62)
    def suja(c,m,cor): m=np.clip(m,0,1)[...,None]; return c*(1-m)+np.float32(cor)*(1+.12*b)[...,None]*m
    lat=(NX*np.sign(X)>.6)&(np.abs(Y+.5)<.14); c[lat]*=.6; vz=(NY>0)&(((np.abs(X-.8)<.10)&(Z>74))|((np.abs(Z-88.6)<.10))); c[vz]*=.62
    bo=(NY>0)&(np.abs((np.abs(X)-13.6)-(88.4-Z)*.28)<.14)&(Z<88.4)&(Z>76); c[bo]*=.55
    c=suja(c,.55*sm(-Z+2.6*a+1.4*b,-62,-46),(58,58,56)); c=suja(c,.45*sm(a*.8+b*.6,.9,2.2),(70,68,62)); c=suja(c,.5*sm(-np.hypot((X-7.5)*.6+(Z-61)*.5,(X-7.5)*.5-(Z-61)*.6)/.9+.2*b,-1.2,-.7)*(NY>0),(30,24,20))
    f=sm(-Z+1.1*b+.9*c_,-47.8,-44.4); c=suja(c,.42*f,(112,134,164)); h=h+f*np.sin((X+Y)*8+a)*1.
    for x,z,R_,e in[(-9.,72.,1.4,.35),(-6.6,66.,.7,.5),(12.5,70.,1.1,.4),(15.,64.,.6,.5),(-15.,60.,.9,.4),(4.6,78.,.6,.6)]:
        dz=Z-z; q=np.hypot(X-x,dz*np.where(dz<0,e,1.))+.28*b*R_+.12*c_; m=sm(-q,-R_-.12,-R_+.16)*(NY>0); c=suja(c,m*.88,(44,9,10)); r[...,0]-=60*m
    d[ok]=c[ok]; ch=ok.copy(); nn=normal(h,.06)
    for i,(co,rm) in enumerate([((44,36,30),(205,0,255)),((70,62,54),(200,0,255)),((38,31,26),(225,0,255)),((62,51,42),(205,0,255)),((46,38,31),(190,0,255))]):
        e=16; x,y=int((.885+.03*i)*N),int(.735*N); q=(slice(y-e,y+e),slice(x-e,x+e)); d[q]=co; r[q]=rm; nn[q]=(0,0,1); ch[q]=1
    salva('baixo',d,h,r,ch,nn)
def tiara():
    d,h,r=novo((46,49,57)); r[:]=(150,0,255); e=16
    for i,(co,rm) in enumerate([((46,49,57),(150,0,255)),((150,152,158),(80,220,255)),((214,212,206),(150,0,255)),((40,42,48),(140,0,255)),((34,36,40),(60,0,255))]): x,y=int((.885+.03*i)*N),int(.735*N); q=(slice(y-e,y+e),slice(x-e,x+e)); d[q]=co; r[q]=rm
    salva('tiara',d,h,r)
def pele():
    z=np.load(P+'am/pele_habo.npz'); d=z['body'][...,:3].astype(np.float32); n=z['n'].astype(np.float32); r=cv2.resize(Tex(P+'C/Tough/Textures/T_Tough_Guy_Body_RMA').img()[...,:3].astype(np.float32),(N,N)); r[...,0]=np.maximum(r[...,0],125); r[...,1]=0
    e=np.asarray(Image.open(P+'dv/olho_D.png').convert('RGB').resize((int(.12*N),)*2,Image.LANCZOS)).astype(np.float32); y,x=int(.872*N),int(.872*N); q=(slice(y-6,y+len(e)+6),slice(x-6,x+len(e)+6)); d[q]=cv2.copyMakeBorder(e,6,6,6,6,cv2.BORDER_REPLICATE); n[q]=(127.5,127.5,255); r[q]=(35,0,255)
    q=(slice(int(.90*N),int(.96*N)),slice(int(.795*N),int(.855*N))); d[q]=np.float32([21,17,15])*(1+.45*np.sin(xx[q]*N*1.1))[...,None]; n[q]=(127.5,127.5,255); r[q]=(185,0,255); [Image.fromarray(np.clip(i+.5,0,255).astype('u1')).save(O+'pele_'+k+'.png') for k,i in(('D',d),('N',n),('R',r))]
if __name__=='__main__': [globals()[k]() for k in(sys.argv[1:] or('cima','baixo','tiara','pele'))]; print('pintado')
