import sys; sys.path[:0]=['/home/claude/roinha/am','/home/claude/roinha']
from gb import *; from cyc import *; from lm import marcos
n='caio'; EX=P+f'am/extra_{n}.npz'
FT=SKM(P+'C/Tough/Meshes/Body/Tough_Face'); H=GT[51]
def partes_(K):
    L=FT.lods[0]; w=L['pos']@H[:3,:3].T+H[:3,3]; out=[]; AS=np.load(P+'am/assa_caio.npz')['d']@H[:3,:3].T if os.path.exists(P+'am/assa_caio.npz') else 0
    for s in L['sec']:
        m=FT.mats[s['mat']][0].lower(); t=L['idx'][s['i0']:s['i0']+3*s['nt']].reshape(-1,3)
        if any(k in m for k in('shadow','lowerlid','iris')): continue
        q=w if 'eye_' in m else w+K.campo(w)+AS; out.append(('olho' if 'eye_' in m else 'cilio' if 'hair' in m else 'face',q,t,L['uv'][:,0]))
    return out
def cena_(K,limpo=True):
    limpa(); T=f'/tmp/am_{n}_'
    M=dict(olho=mat('o',P+'dv/olho_D.png',rough=.2),face=mat('f',T+'face.png',rough=.55),corpo=mat('c',T+'body.png',rough=.55,alpha=P+f'am/tex_{n}0_M.png'),cilio=mat('l',None,cor=(.01,.008,.007)))
    for k,q,t,u in partes_(K):
        if k=='cilio': continue
        malha(k,q.astype('f4'),t,u).data.materials.append(M[k])
    luz((-120,-260,230),7e5,140,(1,.97,.93),alvo=(0,0,150)); luz((190,-190,190),4e5,160,(.95,.97,1),alvo=(0,0,150)); luz((0,-300,120),1.6e5,200,alvo=(0,0,150))
def olha(K,pre,angs=(0,30),w=640):
    cena_(K); r=[]
    for a in angs: foto(f'{pre}_{a}.png',(0,2,150.5),75,62,a,0,w=w,h=w,am=12); r.append(f'{pre}_{a}.png')
    return r
def mede(f):
    im=Image.open(f).convert('RGB'); w=im.size[0]; q,s=marcos(im,w/2,w/2,w*.75); return q,s
def junta_(K,a,b):
    A=.65*K.aplica(a,K.alinha(a))+.35*K.aplica(b,K.alinha(b)); m=A[K.esp].copy(); m[:,0]=.1-m[:,0]; return .5*A+.5*m
FA=None
def fatores(K):
    z=K.C[:,2]-K.C[K.OLHO_E+K.OLHO_D][:,2].mean(); f=np.ones((468,3)); alto=sm(z,-1.6,-.2); f*=(1-alto*.75)[:,None]; f[:,0]=np.maximum(f[:,0],1-alto*.5); 
    olho=K.OLHO_E+K.OLHO_D+[246,161,163,7,154,155,173,157,398,384,381,382,249,390,388,466,56,28,27,29,30,247,286,258,257,259,260,467,130,359,25,110,24,23,22,26,112,243,255,339,254,253,252,256,341,463]; f[olho]=[.25,.1,.12]
    f[[191,80,81,82,13,312,311,310,415,95,88,178,87,14,317,402,318,324]]=0; return f
def grava_assa(sE,sO,M_): np.savez(P+'am/assa_caio.npz',d=M_['E']*sE+M_['Happy']*.12+M_['EyesClosed']*sO,s=[sE,sO])
if __name__=='__main__':
    from morfo import morfos; M_=morfos(); nit=int(sys.argv[1]); BR=EX.replace('.npz','_bruto.npz'); K=cabeca(n); alvo=junta_(K,np.load(P+f'am/lm_{n}_a.npy'),np.load(P+f'am/lm_{n}_b.npy')); fa=fatores(K); c=K.C; b=K.B['pos']
    d=np.load(BR)['d'] if os.path.exists(BR) else np.zeros((468,3)); sE,sO=np.load(P+'am/assa_caio.npz')['s'] if os.path.exists(P+'am/assa_caio.npz') else (.32,.12); grava_assa(sE,sO,M_)
    ze=((b[:,2]<138.5)&(b[:,2]>130)&(np.abs(b[:,0])<14))|(b[:,2]>158.5)|((b[:,2]>140)&(b[:,1]<-2.5)); ba=b[ze][::12]; cc=np.concatenate([c,ba]); liv=(fa.sum(1)>0); idx=np.r_[np.where(liv)[0],np.arange(468,len(cc))]; _,u=np.unique(cc[idx].round(2),axis=0,return_index=True); u=idx[u]
    ab=lambda A:np.mean([A[13,2]-A[14,2],A[82,2]-A[87,2],A[312,2]-A[317,2]]); pal=lambda A:np.mean([A[159,2]-A[145,2],A[386,2]-A[374,2]])
    for it in range(nit):
        K=cabeca(n); f=olha(K,f'/tmp/cy{it}'); a,s1=mede(f[0]); bb,s2=mede(f[1]); at=junta_(K,a,bb); e=(alvo-at)
        print(it,'erro',np.abs(e[liv]).mean(0).round(3),'boca foto/boneco',ab(alvo).round(2),ab(at).round(2),'olho',pal(alvo).round(2),pal(at).round(2),'sE',round(float(sE),2),'sO',round(float(sO),2),{k:e[k].round(2).tolist() for k in(152,172,234,61,0,17,1)})
        d+=np.clip(e*fa*[.8,.5,.8],-.45,.45); d[:,0]=np.clip(d[:,0],-1.8,1.8); d[:,1]=np.clip(d[:,1],-1.0,1.0); d[:,2]=np.clip(d[:,2],-1.6,1.6); m=d[K.esp].copy(); m[:,0]*=-1; d=.5*d+.5*m
        sE=np.clip(sE+(ab(alvo)-ab(at))*.45,.1,.7); sO=np.clip(sO-(pal(alvo)-pal(at))*.35,0,.14); grava_assa(sE,sO,M_); dd=np.concatenate([d,np.zeros_like(ba)]); np.savez(EX,c=cc[u],d=dd[u],s=.6); np.savez(BR,d=d)
    K=cabeca(n); f=olha(K,'/tmp/cyF',(0,30,90))
