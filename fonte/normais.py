# Vertices sem normal (pontos pretos na luz) e pecas de tamanho zero: confere e, com --conserta, arruma no proprio arquivo
import sys,os,glob,struct
aqui=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,aqui)
import numpy as np
from ua import A
from skm import SKM
def trata(p,conserta):
    a=A(p)
    if not any(a.ob(e['cls'])=='SkeletalMesh' for e in a.exp): return 0
    m=SKM(p); b=bytearray(a.x); n=0
    for L in m.lods:
        P=L['pos']; z=L['tz'][:,:3].astype(float)-127.5; ruim=np.where(np.abs(z).sum(1)<6)[0]; junto=np.ptp(P,axis=0).max()<1e-4
        if not len(ruim) and not junto: continue
        n+=len(ruim)+int(junto)
        if not conserta: continue
        un=P[:3].astype('<f4').tobytes(); nv=L['nv']; ach=None                                    # acha o buffer: tangente 4, normal 4, posicao 12, uv
        for s in(24,28,32,36):
            i=-1
            while ach is None:
                i=b.find(P[0].astype('<f4').tobytes(),i+1)
                if i<0: break
                o=i-8
                if o+s*nv<=len(b) and (np.frombuffer(bytes(b[o:o+s*nv]),'u1').reshape(nv,s)[:,8:20].copy().view('<f4')==P.astype('<f4')).all(): ach=(o,s)
        assert ach,p; o,s=ach; V=np.frombuffer(bytes(b[o:o+s*nv]),'u1').reshape(nv,s).copy()
        if junto: d=np.array([[0,0,0],[.01,0,0],[0,.01,.01]],'<f4'); Q=(P+d[np.arange(nv)%3]).astype('<f4'); V[:,8:20]=np.ascontiguousarray(Q).view('u1').reshape(nv,12)
        if len(ruim):
            t=L['idx'].reshape(-1,3); f=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]); bom=np.setdiff1d(np.arange(nv),ruim); zz=z/np.maximum(1e-6,np.linalg.norm(z,axis=1,keepdims=True)); sg=np.sign((f*zz[t].sum(1)).sum()); N=np.zeros_like(P,float)
            for k in range(3): np.add.at(N,t[:,k],f*sg)
            for v in ruim:
                w=N[v]; l=np.linalg.norm(w)
                if l<1e-9: k=bom[np.argsort(((P[bom]-P[v])**2).sum(1))[:3]]; w=zz[k].sum(0); l=np.linalg.norm(w)
                w=w/l if l>1e-9 else np.array([0,0,1.]); x=np.cross([0,0,1.] if abs(w[2])<.9 else [1.,0,0],w); x/=np.linalg.norm(x); V[v,4:7]=np.clip(np.round(w*127.5+127.5),0,255); V[v,:3]=np.clip(np.round(x*127.5+127.5),0,255); V[v,7]=V[v,7] if V[v,7] in(0,255) else 255
        b[o:o+s*nv]=V.tobytes()
    if n and conserta:
        if any(np.ptp(L['pos'],axis=0).max()<1e-4 for L in m.lods): c=struct.unpack_from('<3f',b,m.bounds_off); struct.pack_into('<7f',b,m.bounds_off,*c,.01,.01,.01,.02)
        open(p+'.uexp','wb').write(b); r=trata(p,False); assert r==0,(p,r)
    return n
if __name__=='__main__':
    q=n=0
    for f in sorted(glob.glob(sys.argv[1]+'/**/*.uasset',recursive=True)):
        p=f[:-7]
        if p.endswith(('_Counselor','BeautyPose')) or '/Blueprints/' in p or os.path.basename(p) in('Jason_Uber','Jason_Habo','Jason_HaboB','Jason_MaidB') or '/UI/' in p or '/Maps/' in p or '/Textures/' in p or '/Materials/' in p: continue
        k=trata(p,'--conserta' in sys.argv); n+=1; q+=k
        if k: print(p.split('/mods/')[-1],k,'consertado' if '--conserta' in sys.argv else 'RUIM')
    print('normais: arquivos',n,'pontos ruins',q); sys.exit(q>0 and '--conserta' not in sys.argv)
