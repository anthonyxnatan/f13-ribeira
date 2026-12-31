# chapeu no chao (quando cai) + retratos do menu
from base import *; from cyc import *; from ua import A; from tex import Tex; import struct
from grava import q8
S=P+'dv/mod/'; D=P+'dv/'
def prop():
    V=pickle.load(open(D+'geo.pkl','rb'))['prop']; n0='Characters/Killers/Jason/J3/Mesh/Static/J3_Mask_Prop'; a=A(P+'CT/'+n0); b=bytearray(a.x); po,nv=150356+16,3523; q=po+12*nv; vs=16; vo=q+30; ix=vo+vs*nv+22; ni=struct.unpack_from('<i',b,ix-4)[0]//2; I0=np.frombuffer(b,'<u2',ni,ix); print('indices',ni,I0.max(),4994*3)
    p=V['pos'].copy(); p-=np.array([0,0,p[:,2].min()+.3]); p[:,2]-=0; n=len(p); t=V['t']; pos=np.tile(p[:1],(nv,1)); pos[:n]=p; nn=np.tile([0,0,1.],(nv,1)); nn[:n]=V['n']; tn=np.tile([1.,0,0],(nv,1)); tn[:n]=V['tn']; sg=np.full(nv,255,'u1'); sg[:n]=V['sg']; uv=np.zeros((nv,2)); uv[:n]=V['uv'][:,0]; I=np.zeros(ni,int); k=4994*3; assert 3*len(t)<=k and n<=nv; I[:3*len(t)]=t.ravel()
    old=np.frombuffer(bytes(b[vo:vo+vs*nv]),'u1').reshape(nv,vs); print('uv antiga',old[:,8:16].copy().view('<f2').reshape(nv,4)[:3])
    vb=old.copy(); vb[:,:4]=q8(tn); vb[:,4:8]=q8(nn,sg); u=np.ascontiguousarray(uv.astype('<f2')).view('u1').reshape(nv,4); vb[:,8:12]=u; vb[:,12:16]=u; b[po:q]=pos.astype('<f4').tobytes(); b[vo:vo+vs*nv]=vb.tobytes(); b[ix:ix+2*ni]=I.astype('<u2').tobytes(); d=S+n0; os.makedirs(os.path.dirname(d),exist_ok=True); open(d+'.uasset','wb').write(a.h); open(d+'.uexp','wb').write(b)
def cena():
    limpa(); T_='Characters/Killers/Jason/J3/Textures/Jason_V3_'; os.makedirs('/tmp/tx',exist_ok=True)
    def t(n): im=Tex(S+T_+n).img(); f='/tmp/tx/dv_'+n+'.png'; Image.fromarray(im[...,:3]).save(f); return f
    mm=[mat(a,t(a+'_Diffuse'),t(a+'_Normal'),t(a+'_RMA')) for a in('Head','Torso','Pants','Mask')]; ey=mat('ey',t('Eyes_Diffuse'),rough=.15)
    B=SKM(S+'Characters/Killers/Jason/J3/Mesh/Skeletal/Jason_BigNeck'); H=SKM(S+'Characters/Killers/Jason/J3/Mesh/Skeletal/J3_Mask'); G_=globais(B); nm=[n for n,_ in B.bones]; par=[p for _,p in B.bones]; Q={i:np.eye(4) for i in range(len(nm))}
    def rot(ax,g): a=math.radians(g); u=np.array(ax,float); k=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+math.sin(a)*k+(1-math.cos(a))*k@k
    def gira_(o,R):
        i=nm.index(o); M=np.eye(4); c=(Q[i]@G_[i])[:3,3]; M[:3,:3]=R; M[:3,3]=c-R@c; f={i}
        for k in range(i+1,len(nm)):
            if par[k] in f: f.add(k)
        for k in f: Q[k]=M@Q[k]
    for l in('l','r'): sx=np.sign(G_[nm.index('hand_'+l)][0,3]); gira_('upperarm_'+l,rot([0,1,0],sx*36)); gira_('lowerarm_'+l,rot([1,0,0],20))
    QQ=np.array([Q[i] for i in range(len(nm))])
    for M_,mt,nome in((B,{0:mm[0],1:mm[1],2:mm[2],3:ey},'c'),(H,{0:mm[3]},'h')):
        L=M_.lods[0]; W=L['bw']/255.; Tm=(QQ[L['gb']]*W[...,None,None]).sum(1); L['pos']=((Tm[:,:3,:3]@L['pos'][...,None])[...,0]+Tm[:,:3,3]).astype('f4'); poe(nome,L,None,mt)
def tira(p,al,d,l,a,e,w,h,k=2): s=bpy.context.scene; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; foto(p,al,d,l,a,e,w=w*k,h=h*k,am=48,fundo=(.012,.014,.02)); return Image.open(p).convert('RGBA').resize((w,h),Image.LANCZOS)
def grava(n,im,fundo=None):
    t=Tex(P+'CT/'+n); k,o,z,w,h=t.m[0]
    if fundo: b=Image.new('RGBA',im.size,fundo); b.alpha_composite(im); im=b
    t.x[o:o+z]=np.asarray(im)[...,[2,1,0,3]].tobytes(); t.salva(S+n)
prop(); cena(); luz((-190,-260,240),1.5e6,70,(1,.93,.84),(0,0,150)); luz((230,60,230),1.3e6,70,(.75,.85,1),(0,0,150)); luz((-200,150,230),6e5,70,(.8,.88,1),(0,0,150)); luz((0,-380,140),2.5e5,220,(.9,.93,1),(0,0,130))
grava('UI/Unlocks/Characters/Img_CharUnlock_Jasons_J3',tira('/tmp/k1.png',(0,0,152),310,62,18,-3,840,656)); grava('UI/Lobby/Textures/Img_Lobby_PlayerModel_J3_01',tira('/tmp/k2.png',(0,0,187),120,95,18,-3,58,58,4),(17,17,14,255))
tira('/tmp/k3.png',(0,0,106),470,60,-14,1,520,720); tira('/tmp/k4.png',(0,0,190),125,70,16,-3,520,720); tira('/tmp/k5.png',(0,0,106),470,60,190,3,520,720); print('extra ok')
