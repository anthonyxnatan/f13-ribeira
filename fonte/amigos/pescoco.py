# recolhe para dentro a barra do pescoco que faz parte da malha do rosto: ela gira com a cabeca e furava a gola
import sys,os,shutil; sys.path[:0]=['/home/claude/roinha','/home/claude/roinha/am']
from posa import *; from scipy.ndimage import gaussian_filter1d
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
MK=Tex(UP+'Characters/Counselors/Tough/Textures/Body/T_Counselor_Male_Tough_Body_Mask').img()[...,0]
Q_=[('Cau Whale','Shelly'),('GusGus','Tough'),('Caio Limpurb','Prep'),('Toni Troll','Jock'),('Son of Binha','Head'),('Professor Roinha','Nerd'),('Luis Labunda','Stoner')]
if os.environ.get('SO'): Q_=[q for q in Q_ if q[0]==os.environ['SO']]
def faz(n,v):
    D=f'{MOD}{n}/Content/Characters/Counselors/{v}/Meshes/Body/{v}_'; g=P_+n.replace(' ','_')+'_Face'
    if not os.path.exists(g+'.uexp') or n in sys.argv[1:]: [shutil.copy(D+'Face'+e,g+e) for e in('.uexp','.uasset')]
    B=SKM(D+'Body'); b=B.lods[0]; u=b['uv'][:,0]%1; vis=MK[(u[:,1]*2047).astype(int),(u[:,0]*2047).astype(int)]>128; p=b['pos']; H=mundo(B)[[i for i,(x,_) in enumerate(B.bones) if x=='head'][0]]; k=vis&(p[:,2]>134)&(np.abs(p[:,0])<13)
    m=SKM(g); f=m.lods[0]; q=f['pos']@H[:3,:3].T+H[:3,3]; c=np.array([.05,-1.6]); an=lambda r:np.degrees(np.arctan2(r[:,0]-c[0],r[:,1]-c[1])); A=np.arange(-180,180,5); T=[]
    for a in A: s=np.abs((an(p)-a+180)%360-180)<9; T.append(p[k&s][:,2].max() if (k&s).any() else np.nan)
    T=np.array(T); i=np.isnan(T); T[i]=np.interp(A[i],A[~i],T[~i]); T=gaussian_filter1d(T,1.2,mode='wrap')
    face=np.zeros(f['nv'],bool)
    for S in f['sec']:
        x=m.mats[S['mat']][0].lower()
        if not any(y in x for y in('eye','lash','hair')): face[S['v0']:S['v0']+S['nv']]=True
    zt=np.interp(an(q),np.r_[A,180],np.r_[T,T[0]]); rr=np.hypot(q[:,0]-c[0],q[:,1]-c[1]); fora=face&~((q[:,1]>3.2)&(q[:,2]>139.5))       # boca e dentes ficam
    fundo_=zt-q[:,2]; d=np.where(fora,1.2*sm(fundo_,1.3,3.0),0); d=np.minimum(d,rr*.3); w=q.copy(); w[:,2]=np.where(fora&(fundo_>2.4),zt-2.4-(fundo_-2.4)*.14,q[:,2]); from scipy.spatial import cKDTree
    bp=p[k]; br=np.hypot(bp[:,0]-c[0],bp[:,1]-c[1]); esc=lambda r,z:np.c_[np.cos(np.radians(an(r)))*6,np.sin(np.radians(an(r)))*6,z]; kd=cKDTree(esc(bp,bp[:,2])); lim=br[kd.query(esc(q,w[:,2]),k=6)[1]].min(1)-.02-.75*sm(fundo_,1.2,2.6); alvo=np.where(fora&(fundo_>1.2),np.minimum(rr-d,lim),rr-d); kk=np.clip(alvo,.5,None)/np.maximum(rr,.1); w[:,0]=c[0]+(q[:,0]-c[0])*kk; w[:,1]=c[1]+(q[:,1]-c[1])*kk; w=(w-H[:3,3])@H[:3,:3]
    x=bytearray(open(g+'.uexp','rb').read()); es,o,nv=f['vs'],f['voff'],f['nv']; R=np.frombuffer(bytes(x[o:o+es*nv]),'u1').reshape(nv,es).copy(); R[:,8:20]=w.astype('<f4').view('u1').reshape(nv,12); x[o:o+es*nv]=R.tobytes(); open(D+'Face.uexp','wb').write(x); SKM(D+'Face'); print(n,'recolhidos',int((d>.05).sum()),'de',nv)
P_='/tmp/face_orig/'; os.makedirs(P_,exist_ok=True)
for n,v in Q_: faz(n,v)
