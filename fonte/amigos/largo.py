# Cau Whale: afasta os ombros (ossos e malha juntos) e estreita a lateral da barriga, para o braco nao entrar nela em nenhuma pose
import sys,os; sys.path.insert(0,'/home/claude/roinha')
import numpy as np
from skm import SKM
from posa import mundo
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def normais(P,T):
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); _,i=np.unique(P.round(3),axis=0,return_inverse=True); i=i.ravel(); n=np.zeros((i.max()+1,3))
    for k in range(3): np.add.at(n,i[T[:,k]],f)
    n=n[i]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def alarga(p,W,cap,mole,saida=None,cot=0.):
    m=SKM(p); L=m.lods[0]; G=mundo(m); nm={b:i for i,(b,_) in enumerate(m.bones)}; assert len(nm)==67
    de={'l':set(),'r':set()}
    for s in de:
        r=nm['upperarm_'+s]
        for i,(b,q) in enumerate(m.bones):
            k=i
            while k>=0 and k!=r: k=m.bones[k][1]
            if k==r: de[s].add(i)
    w=L['bw']/255.; w=w/w.sum(1,keepdims=True); P=L['pos'].astype(float); Q=P.copy(); pose=m.pose.copy()
    arm=np.zeros(len(P))
    for s in de:
        r=nm['upperarm_'+s]; sg=np.sign(G[r][0,3]); d=np.array([sg*W,0,0]); a=(np.isin(L['gb'],list(de[s]))*w).sum(1); arm+=a
        cl=((L['gb']==nm['clavicle_'+s])*w).sum(1); Q+=(a+cl*.45)[:,None]*d
        if cot:                                        # cotovelo para fora: braco de gordo, aberto pela barriga
            e_=nm['lowerarm_'+s]; A0,B0=G[r][:3,3],G[e_][:3,3]; u=B0-A0; ln=np.linalg.norm(u); u/=ln; o_=np.array([sg,0,0.]); o_-=u*(o_@u); o_/=np.linalg.norm(o_); fil=set()
            for i,(b_,q_) in enumerate(m.bones):
                k_=i
                while k_>=0 and k_!=e_: k_=m.bones[k_][1]
                if k_==e_: fil.add(i)
            wf=(np.isin(L['gb'],list(fil))*w).sum(1); wu=np.clip(a-wf,0,1); t_=np.clip((P-A0)@u/ln,0,1); Q+=(wf+wu*sm(t_,.05,1.05))[:,None]*o_*cot; pose[e_][4:7]=np.linalg.inv(G[r])[:3,:3]@(B0+o_*cot-A0)
        pa=m.bones[r][1]; pose[r][4:7]=np.linalg.inv(G[pa])[:3,:3]@(G[r][:3,3]+d-G[pa][:3,3])
    # lateral do tronco: teto suave de largura, so na altura em que o antebraco e a mao passam
    x=np.abs(Q[:,0]); z=Q[:,2]; c=cap; ex=np.clip(x-(c-mole),0,None); y=(c-mole)+mole*(1-np.exp(-ex/mole)); k=(1-np.clip(arm*1.6,0,1))*sm(z,60,74)*sm(-z,-128,-112); lado=np.where(x>c-mole,y,x); Q[:,0]=np.sign(Q[:,0])*(x*(1-k)+lado*k)
    # o que sai do lado vai para a frente: continua gordo
    dx=x-np.abs(Q[:,0]); 
    T=L['idx'].reshape(-1,3); n0=normais(P,T); n1=normais(Q,T); N=(L['tz'][:,:3].astype(float)/127.5-1); N2=N+(n1-n0); N2/=np.maximum(np.linalg.norm(N2,axis=1,keepdims=True),1e-9)
    b=bytearray(open(p+'.uexp','rb').read()); es,o,n=L['vs'],L['voff'],L['nv']; R=np.frombuffer(bytes(b[o:o+es*n]),'u1').reshape(n,es).copy()
    R[:,8:20]=Q.astype('<f4').view('u1').reshape(n,12); tz=L['tz'].copy(); tz[:,:3]=np.clip((N2+1)*127.5+.5,0,255).astype('u1'); R[:,4:8]=tz; b[o:o+es*n]=R.tobytes(); b[m.pose_off:m.pose_off+pose.size*4]=pose.astype('<f4').tobytes()
    s=saida or p; os.makedirs(os.path.dirname(s),exist_ok=True); open(s+'.uexp','wb').write(b); 
    if s!=p: open(s+'.uasset','wb').write(open(p+'.uasset','rb').read())
    SKM(s); return np.abs(P[arm<.1][:,0]).max(),dx.max()
