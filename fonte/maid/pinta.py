import sys; sys.path[:0]=['/home/claude/roinha/mc','/home/claude/roinha/am']
from pintar import *; import geo_const as gc; from geo_const import *
G=pickle.load(open(P+'mc/geo.pkl','rb')); F1,F2,T=fbm(),fbm(),trama(); yy,xx=np.mgrid[0:N,0:N].astype(np.float32)/N; BR=np.float32([226,225,221]); PT_=np.float32([15,15,17]); O=P+'mc/'
s_=lambda b,e=0:(slice(max(0,int(b[1]*N)-e),min(N,int(b[3]*N)+e)),slice(max(0,int(b[0]*N)-e),min(N,int(b[2]*N)+e)))
def novo(): d=np.zeros((N,N,3),np.float32); d[:]=PT_; h=np.zeros((N,N),np.float32); r=np.zeros((N,N,3),np.float32); r[:]=(205,0,255); return d,h,r
def uv_(b): return (xx-b[0])/(b[2]-b[0]),(yy-b[1])/(b[3]-b[1])
branco=lambda k=1.:BR*k*(1+.030*F1+.025*F2+.035*T)[...,None]; preto=lambda k=1.:PT_*k*(1+.10*F1+.08*F2+.12*T)[...,None]
rs=np.random.default_rng(13)
def sangue(X,Z,ok,pts):                              # respingos e manchas em cm
    a=np.zeros((N,N),np.float32); q=.55*F2+.35*ru(3.)
    for x,z,r,esc in pts:
        dx,dz=X-x,Z-z; d=np.hypot(dx,dz*np.where(dz<0,esc,1.)); a=np.maximum(a,sm(-(d-r-q*r*.55),-.18,.18))
    return np.clip(a*ok*(.95+.06*F1),0,.985)
def mancha(d,r,a): d=d*(1-a[...,None])+np.float32([58,3,3])*(1+.18*F2)[...,None]*a[...,None]; r[...,0]=r[...,0]*(1-a*.45); return d,r
def cima():
    d,h,r=novo(); d=preto(); S=G['partes']['corpete']; M=rast(S['uv'][:,0],S['t'],np.c_[S['pos'],S['n']]); ok=~np.isnan(M[...,0]); M=np.nan_to_num(M); X,Y,Z=M[...,0],M[...,1],M[...,2]; ax=np.abs(X); fr=(yy<.67)&(xx<.42); h=T*.4+F2*.3
    # alca branca do avental com dois frisos pretos
    c_=np.interp(Z,[98,106,118,130,141],[5.2,5.8,7.6,9.2,9.6]); ld=np.interp(Z,[98,141],[1.75,1.7]); u=(ax-c_)/ld; al=ok&(np.abs(u)<1); d[al]=branco()[al]; f=al&((np.abs(np.abs(u)-.62)<.10)); d[f]=PT_; h=np.where(al,h+2.5,h)
    pr=ok&fr&~al&(ax<6.5); h=np.where(pr,h+.9*np.sin(X*3.1)*sm(-Z,-130,-120),h)
    for b,k in((BAB,1.),(COS,1.),(LAB,1.),(PUN,1.)): q=s_(b,6); d[q]=branco(k)[q]
    u,v=uv_(BAB); m=(u>-.02)&(u<1.02)&(v>-.03)&(v<1.03); d[m]=(d*(1-.16*(1-np.clip(v,0,1))**2-.05*(np.sin(u*150)>.6))[...,None])[m]; l=m&(np.abs(v-.93)<.02); d[l]*=.86
    u,v=uv_(COS); m=(u>=0)&(u<=1)&(v>=0)&(v<=1); a=(u-.5)*2*np.pi; xc=a*13.5; zc=(1-v)*9.6; bd=m&((np.abs(v-.10)<.018)|(np.abs(v-.92)<.018)); d[bd]=PT_
    for z0 in(2.6,5.0,7.4):                          # cadarco preto em X
        for s in(1,-1): l=m&(np.abs((zc-z0)-s*xc*.55)<.24)&(np.abs(xc)<2.1); d[l]=PT_; h[l]+=2
        for s in(1,-1): l=m&(np.hypot(xc-s*2.2,zc-z0-1.1)<.34); d[l]=(70,70,74)
    h=np.where(m,h+1.1*np.exp(-((np.abs(np.mod(xc+2.4,4.8)-2.4))/.12)**2),h)
    u,v=uv_(LAB); m=(u>-.03)&(u<1.03)&(v>-.03)&(v<1.03); d[m]=(d*(1-.10*np.abs(np.sin(v*20))[...,None]))[m]
    a=sangue(X,Z,(ok&fr).astype(np.float32),[(5.6,113,1.0,.35),(6.9,119.5,.55,.5),(-6.6,121,.7,.4),(-6.2,108,.4,.6),(2.,124,.8,.4),(8.6,127,.5,.5)]); d,r=mancha(d,r,a)
    for b in(LAP,FIT): q=s_(b,6); d[q]=preto(1.1)[q]; r[q]=(120,0,255)
    salva('cima',d,h,r)
def baixo():
    d,h,r=novo(); d=preto(); h=T*.4+F2*.4; L=G['baixo']; M=rast(L['uv'][:,0],L['t'],L['pos']); ok=~np.isnan(M[...,0]); M=np.nan_to_num(M); X,Y,Z=M[...,0],M[...,1],M[...,2]
    u,v=uv_(SAI); m=(u>=0)&(u<=1)&(v>=0)&(v<=1); d[m]=(d*(1+.35*np.sin(u*2*np.pi*13)*v)[...,None])[m]; h=np.where(m,h+1.4*np.sin(u*2*np.pi*39+F1)*(.3+.7*v),h); l=m&(np.abs(v-.965)<.006); d[l]=(34,34,37)
    q=s_(AVE,5); d[q]=branco()[q]; u,v=uv_(AVE); m=(u>=-.01)&(u<=1.01)&(v>=-.01)&(v<=1.01); bx=np.minimum(np.minimum(u,1-u)*46+np.where(v<.28,99*0,0),(1-v)*36)
    for z0,e in((3.0,.42),(4.4,.42)): l=m&(np.abs(bx-z0)<e/2)&(v>.26); d[l]=PT_
    h=np.where(m,h+1.2*np.sin(u*2*np.pi*7+F1*.7)*(1-.6*v),h); d[m]=(d*(1-.05*np.sin(u*2*np.pi*7)*(1-v))[...,None])[m]
    q=s_(BAV,4); d[q]=branco()[q]; u,v=uv_(BAV); m=(u>-.01)&(u<1.01)&(v>-.04)&(v<1.04); d[m]=(d*(1-.17*(1-np.clip(v,0,1))**2)[...,None])[m]; l=m&(np.abs(v-.92)<.03); d[l]*=.88
    u,v=uv_(MEI); m=(u>=-.01)&(u<=1.01)&(v>=-.01)&(v<=1.01); z=100-v*98; w=m&(z<63); d[w]=(branco(.97)*(1+.035*np.sin(xx*N*1.2))[...,None])[w]; re=m&(np.abs(z-61.5)<2.2); h=np.where(re,h+np.sin(z*5)*1.5,h); l=m&(np.abs(z-59)<.28); d[l]=PT_
    # sapato preto brilhante
    o,on=[cv2.resize(np.asarray(Image.open(P+f'png/T_Tough_Guy_Clothes_{x}.png').convert('RGB')).astype(np.float32),(N,N),interpolation=cv2.INTER_AREA) for x in('D','N')]; nn=normal(h,.06); on=on/127.5-1
    for (a_,b_,c_,e_),(x,y) in G['PG']:
        w,h_=int((min(c_,1)-a_)*N),int((min(e_,1)-b_)*N); sy,sx=int(b_*N),int(a_*N); dy,dx=int(y*N),int(x*N); q=(slice(dy,dy+h_),slice(dx,dx+w)); g=o[sy:sy+h_,sx:sx+w].mean(2,keepdims=True)/255; d[q]=7+g*20; nn[q]=on[sy:sy+h_,sx:sx+w]; r[q]=(95,0,255)
    a=sangue(X,Z,((xx<.425)&(yy>.435)&(yy<.865)).astype(np.float32),[(7,84,2.0,.30),(3.4,88,.7,.5),(-4,73,1.3,.35),(-9,80,.6,.6),(11,70,.9,.4),(0,66,.6,.6),(-12.5,66,1.0,.4),(9.5,91,.45,.6)]); a=np.maximum(a,sangue(X,Z,((xx<.425)&(yy>.868)).astype(np.float32),[(17,30,.9,.35),(-15.5,22,.7,.4),(14,38,.5,.6)])); d,r=mancha(d,r,a); salva('baixo',d,h,r,nn)
def tiara():
    d,h,r=novo(); d=preto(1.1); r[:]=(150,0,255); m=yy<.59; d[m]=branco()[m]; h=T*.4; w=(yy>.15)&(yy<.55); v=(yy-.15)/.40; d[w]=(d*(1-.17*(1-v)**2)[...,None])[w]; l=(np.abs(yy-.52)<.006); d[l]*=.86; r[m]=(215,0,255); salva('tiara',d,h,r)
def pele():
    z=np.load(P+'am/pele_maid.npz'); d=z['body'][...,:3].astype(np.float32); n=z['n'].astype(np.float32); r=Tex(P+'C/Tough/Textures/T_Tough_Guy_Body_RMA').img()[...,:3].astype(np.float32); r=cv2.resize(r,(N,N)); r[...,0]=np.maximum(r[...,0],120); r[...,1]=0
    e=np.asarray(Image.open(P+'dv/olho_D.png').convert('RGB').resize((int(.12*N),)*2,Image.LANCZOS)).astype(np.float32); y,x=int(.02*N),int(.862*N); q=(slice(y-6,y+len(e)+6),slice(x-6,x+len(e)+6)); d[q]=cv2.copyMakeBorder(e,6,6,6,6,cv2.BORDER_REPLICATE); n[q]=(127.5,127.5,255); r[q]=(35,0,255)
    q=s_((.865,.155,.925,.215)); d[q]=np.float32([22,17,15])*(1+.45*np.sin(xx[q]*N*1.1))[...,None]; n[q]=(127.5,127.5,255); r[q]=(170,0,255); [Image.fromarray(np.clip(i+.5,0,255).astype('u1')).save(O+'pele_'+k+'.png') for k,i in(('D',d),('N',n),('R',r))]
def salva(n,d,h,r,nn=None):
    nn=normal(h,.06) if nn is None else nn; nn=nn/np.maximum(1e-3,np.linalg.norm(nn,axis=2,keepdims=True)); [Image.fromarray(np.clip(i+.5,0,255).astype('u1')).save(O+n+'_'+k+'.png') for k,i in(('D',d),('N',nn*127.5+127.5),('R',r))]
if __name__=='__main__': cima(); baixo(); tiara(); pele(); print('pintado')
