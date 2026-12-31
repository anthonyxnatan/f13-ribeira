import struct,os,pickle,shutil,numpy as np,cv2
from PIL import Image
from grava import *; from tex import Tex; import cabeca as K; import roupa as RP; from roupa import normais,gira,nz,d8
P='/home/claude/roinha/'; N=P+'C/Nerd/'; T=P+'C/Tough/'; S=P+'mod/Characters/Counselors/Nerd/'
H=RP.globais(K.SKM(T+'Meshes/Body/Tough_Body'))[51]; Hr,Ht=H[:3,:3],H[:3,3]
def secao(L,S_):
    q=slice(S_['v0'],S_['v0']+S_['nv']); return dict(pos=L['pos'][q].astype(float),n=d8(L['tz'][q]),tn=d8(L['tx'][q]),sg=L['tz'][q][:,3].copy(),uv=L['uv'][q].copy(),gb=L['gb'][q],bw=L['bw'][q].copy(),t=L['idx'][S_['i0']:S_['i0']+3*S_['nt']].reshape(-1,3)-S_['v0'])
def cola(a,b): return RP.junta(a,b)
def nomeN(n):                                      # material do Adam -> equivalente no Nerd
    return n.replace('Tough_Guy','Nerd').replace('Tough','Nerd')
def porta(orig,dest,modo,morphs=False):
    a,m=SKM(T+orig),SKM(N+dest); L=a.lods[0]; al=[x[0].lower() for x in m.mats]; g={}
    for s_ in L['sec']:
        V=secao(L,s_); n=nomeN(a.mats[s_['mat']][0]).lower()
        if n not in al: print('   sem material',n,'->',al[0]); n=al[0]
        if modo in('corpo','rosto'):
            w=V['pos']@Hr.T+Ht if modo=='rosto' else V['pos']; w2=w+K.campo(w)
            if not (s_['mat'] and 'eye_inst' in n or 'iris' in n): V=RP.move(V,(w2-Ht)@Hr if modo=='rosto' else w2)
        if modo=='roupa': RP.atlas(V,'J')
        k=al.index(n); g[k]=cola(g[k],V) if k in g else V
        if morphs and k in g: assert True
    ordem=[]; 
    for s_ in L['sec']:
        k=al.index(nomeN(a.mats[s_['mat']][0]).lower()) if nomeN(a.mats[s_['mat']][0]).lower() in al else 0
        if k not in ordem: ordem.append(k)
    ex={}
    if morphs:                                     # expressoes: indices seguem a ordem dos vertices do Adam
        v=np.concatenate([g[k]['pos'] for k in ordem]); assert len(v)==L['nv'] and np.abs((v@Hr.T+Ht)-(L['pos']@Hr.T+Ht)).max()<3
        eb={e['name']:e for e in a.a.exp}
        for e in m.a.exp:
            if e['name']==m.e['name']: continue
            o=eb.get(e['name']) or eb[e['name']+'s']; ex[e['name']]=bytes(m.a.x[e['off']-m.a.hs:e['off']-m.a.hs+37])+bytes(a.a.x[o['off']-a.a.hs+37:o['off']-a.a.hs+o['size']])
    assert [b for b,_ in a.bones]==[b for b,_ in m.bones]
    troca(m,[(k,g[k]) for k in ordem],S+dest,a.pose,ex); r=SKM(S+dest); print('ok',dest,r.lods[0]['nv'],r.e['size']-(r.end-r.base))
if __name__=='__main__':
    B='Meshes/Body/'; R='Meshes/Clothing_Default/'
    m=SKM(N+R+'Nerd_Clothing_Default'); rp=pickle.load(open(P+'out/roupa.pkl','rb')); troca(m,list(enumerate(rp)),S+R+'Nerd_Clothing_Default',RP.MT.pose); r=SKM(S+R+'Nerd_Clothing_Default'); print('roupa',r.lods[0]['nv'],[x[0] for x in r.mats])
    porta(B+'Tough_Body',B+'Nerd_Body','corpo'); porta(B+'Tough_Face',B+'Nerd_Face','rosto',True); porta(B+'Tough_Body_HeartPunch',B+'Nerd_Body_HeartPunch','corpo'); porta(B+'Tough_Jawrip',B+'Nerd_Jawrip','rosto')
    for x in('Arm_L','Arm_R','Leg_L'): porta(B+'Tough_Body_Dismemberment_'+x,B+'Nerd_Body_Dismemberment_'+x,'corpo'); porta(R+'Tough_Clothing_Default_Dismemberment_'+x,R+'Nerd_Clothing_Default_Dismemberment_'+x,'roupa')
    porta(R+'Tough_Clothing_Default_HeartPunch',R+'Nerd_Clothing_Default_HeartPunch','roupa')
    # careca: some com a malha do cabelo (um triangulo invisivel dentro da cabeca)
    m=SKM(N+B+'Nerd_Hair'); L=m.lods[0]; V=secao(L,L['sec'][0]); i=slice(0,3); V={k:(v[i] if k!='t' else np.array([[0,1,2]])) for k,v in V.items()}; V['pos']=np.array([[1.,0,0],[1,.01,0],[1,0,.01]])
    troca(m,[(0,V)],S+B+'Nerd_Hair'); r=SKM(S+B+'Nerd_Hair'); print('cabelo',r.lods[0]['nv'],r.lods[0]['nuv'])
    # oculos
    F=RP.MT.lods[0]; tt=F['idx'].reshape(-1,3); fn=np.cross(F['pos'][tt[:,1]]-F['pos'][tt[:,0]],F['pos'][tt[:,2]]-F['pos'][tt[:,0]]); sinal=np.sign(np.median(np.sign((fn*d8(F['tz'][tt[:,0]])).sum(1)))); print('sentido',sinal)
    A_,M_,LE=pickle.load(open(P+'out/oculos_full.pkl','rb'))
    def fora(V):                                   # normais para fora e triangulos no sentido do jogo
        p,t=V['pos'],V['t'].copy(); n=np.zeros_like(p); f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]); 
        for k in range(3): np.add.at(n,t[:,k],f)
        return nz(n)
    def oc(nome):
        a=A(N+'Mesh/Static/'+nome); b=bytearray(a.x); o=next(o for o in range(len(b)-16) if struct.unpack_from('<2i',b,o)==(12,struct.unpack_from('<i',b,o+12)[0]) and struct.unpack_from('<i',b,o+8)[0]==12 and 0<struct.unpack_from('<i',b,o+4)[0]<60000)
        nv=struct.unpack_from('<i',b,o+4)[0]; po=o+16; q=po+12*nv; nt,vs=struct.unpack_from('<2i',b,q+2); vo=q+30; ix=vo+vs*nv+22; ni=struct.unpack_from('<i',b,ix-4)[0]//2
        s0=np.frombuffer(b,'<i4',5,o-44+0) if 0 else None
        se=[struct.unpack_from('<5i',b,k) for k in range(o-60,o-16) if struct.unpack_from('<5i',b,k)[:3]==(0,0,2808)] ; assert se,'secao'; mx=se[0][4]
        pos=np.zeros((nv,3)); nn=np.tile([0,1.,0],(nv,1)); uv=np.zeros((nv,2)); I=np.zeros(ni,int)
        def poe(Vs,v0,i0,imax):
            v,k=v0,i0
            for V in Vs:
                p=V['pos']; t=V['t'].copy(); 
                n=fora(V); ctr=None
                pos[v:v+len(p)]=(p-Ht)@Hr; nn[v:v+len(p)]=(n*V.get('s',1))@Hr; uv[v:v+len(p)]=V['uv']; I[k:k+3*len(t)]=(t+v).ravel(); v+=len(p); k+=3*len(t)
            assert k<=imax; I[k:imax]=v0; pos[v:(mx+1 if v0==0 else nv)]=pos[v0]
        poe([A_,M_],0,0,8424); poe([LE],mx+1,8424,ni)
        b[po:q]=pos.astype('<f4').tobytes(); tn=nz(np.cross(nn,[0,0,1.])+1e-6); vb=np.frombuffer(b,'u1',vs*nv,vo).reshape(nv,vs).copy(); vb[:,:4]=np.c_[q8(tn)]; vb[:,4:8]=q8(nn,np.full(nv,255,'u1')); u2=np.ascontiguousarray(uv.astype('<f2')).view('u1').reshape(nv,4)
        for c in range(nt): vb[:,8+4*c:12+4*c]=u2
        b[vo:vo+vs*nv]=vb.tobytes(); b[ix:ix+2*ni]=I.astype('<u2').tobytes(); d=S+'Mesh/Static/'+nome; os.makedirs(os.path.dirname(d),exist_ok=True); open(d+'.uasset','wb').write(a.h); open(d+'.uexp','wb').write(b); print('oculos',nome,nv,ni,pos.min(0).round(2),pos.max(0).round(2))
    # orientacao: cada tubo tem de apontar para fora
    for V in(A_,M_):
        p,t=V['pos'],V['t']; f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
        from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        e=np.r_[t[:,[0,1]],t[:,[1,2]]]; _,c=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(p),)*2),False); s=np.ones(len(p))
        for k in np.unique(c):
            m_=c[t[:,0]]==k; vol=(p[t[m_,0]]*f[m_]).sum()    # volume com sinal: >0 aponta para fora
            if vol*sinal<0 and m_.sum()>6: t[m_]=t[m_][:,::-1]
            s[c==k]=sinal
        V['s']=s[:,None]
    LE['s']=sinal; 
    for n in('nerdGlasses','nerdBrokenGlasses'): oc(n)
    # texturas
    def tx(nome,im):
        t=Tex(N+'Textures/'+nome); im=np.asarray(im); w=t.m[0][3]; 
        if im.shape[2]==3: im=np.dstack([im,np.full(im.shape[:2],255,'u1')])
        if im.shape[0]!=w: im=np.asarray(Image.fromarray(im).resize((w,w),Image.LANCZOS))
        t.put(im); t.salva(S+'Textures/'+nome); print('tex',nome,w)
    op=lambda n:np.asarray(Image.open(P+'out/'+n+'.png').convert('RGB'))
    tx('T_Nerd_Clothes_D',op('roupa_D')); tx('T_Nerd_Clothes_N',op('roupa_N')); tx('T_Nerd_Clothes_RMA',op('roupa_RMA')); tx('T_Nerd_Face_D',np.load(P+'out/face.npy')); tx('Body/T_Counselor_Male_Nerd_Body_D',np.load(P+'out/body.npy')); tx('T_Nerd_Body_D',np.load(P+'out/body.npy')); tx('T_Nerd_Body_N',op('body_N')); tx('T_Nerd_Body_RMA',Tex(T+'Textures/T_Tough_Guy_Body_RMA').img()); tx('T_Nerd_Eye_D',op('olho')); tx('Body/T_Counselor_Male_Nerd_Body_Mask',Tex(T+'Textures/Body/T_Counselor_Male_Tough_Body_Mask').img())
    mk=Tex(T+'Textures/Clothing_Default/T_Counselor_Male_Tough_Body_Default_Mask').img().astype(float); from pele import rast; L=K.B; M=rast(L['uv'][:,0].astype(float)%1,L['idx'].reshape(-1,3),L['pos'].astype(float),2048); X,Y,Z=[np.nan_to_num(M[...,i],nan=-99) for i in range(3)]
    v=(Y>0)&(Z>122)&(Z<139)&(np.abs(X)<np.clip((Z-124)*.42,0,5.4)); a=cv2.dilate(v.astype('u1'),np.ones((13,13)))*255.; mk[...,:3]=np.maximum(mk[...,:3],a[...,None]); tx('Clothing_Default/T_Counselor_Male_Nerd_Body_Default_Mask',mk.astype('u1'))

    import subprocess,sys; subprocess.check_call([sys.executable,P+'nomes.py']); subprocess.check_call([sys.executable,P+'trajes.py'])
