# le animacoes do jogo (AnimSequence 4.18, chaves sem compressao) e o esqueleto
import sys,struct,glob,io,contextlib; sys.path.insert(0,'/home/claude/roinha')
import numpy as np
from ua import A
UP=glob.glob('/mnt/user-data/uploads/**/SummerCamp/Content',recursive=True)[0]+'/'
def _fim(a,e):
    a.b=a.x; a.o=e['off']-a.hs
    with contextlib.redirect_stdout(io.StringIO()): a.props()
    return a.o
def esqueleto(p=UP+'Characters/Counselors/Base/Male/Mesh/Skeletal/Counselor_Male_Base_Skeleton'):
    a=A(p); e=[e for e in a.exp if a.ob(e['cls'])=='Skeleton'][0]; o=_fim(a,e); a.o=o+0
    for k in range(0,40):
        n=struct.unpack_from('<i',a.x,o+k)[0]
        if 40<n<200:
            a.o=o+k+4
            try: B=[(a.nm(),a.i()) for _ in range(n)]
            except Exception: continue
            if B[0][1]==-1 and all(-1<q<i for i,(b,q) in enumerate(B) if i): break
    m=a.i(); assert m==n; P=np.frombuffer(a.x,'<f4',m*10,a.o).reshape(m,10)
    # modo de translacao
    from mod import tags; d=[d for n,ix,t,so,sz,d in tags(a,e) if n=='BoneTree'][0]; nomes=[a.names[i] for i in range(len(a.names))]; k=d+4+49; modo=[]
    seg=b''; ia,isk=[a.names.index(q) if q in a.names else -9 for q in('EBoneTranslationRetargetingMode::Animation','EBoneTranslationRetargetingMode::Skeleton')]
    for i in range(n): modo.append(struct.unpack_from('<i',a.x,d+4+49+49*i+33)[0] if d+4+49+49*i+37<=len(a.x) else 0)
    return B,P,[{ia:'A',isk:'S'}.get(m,m) for m in modo]
def anim(p,B,f=0):
    a=A(p); e=[e for e in a.exp if a.ob(e['cls'])=='AnimSequence'][0]; s=io.StringIO(); a.b=a.x; a.o=e['off']-a.hs
    from mod import tags
    for n,ix,t,so,sz,d in tags(a,e):
        if n=='TrackToSkeletonMapTable': a_=d,sz
        if n=='NumFrames': nf=struct.unpack_from('<i',a.x,d)[0]
    o=_fim(a,e); x=a.x
    # tabela: cada item tem um int BoneTreeIndex
    d,sz=a_; cnt=struct.unpack_from('<i',x,d)[0]; a.b=x; nome=[]
    k=d+4; a.o=k; a.nm(); a.nm(); a.i(); a.i(); a.nm(); a.o+=17
    for _ in range(cnt):
        a.nm(); a.nm(); a.i(); a.i(); g=a.by(); nome.append(B[a.i()][0]); assert a.nm()=='None'
    q=o+26; fmt=x[q:q+4]; q+=4; n=struct.unpack_from('<i',x,q)[0]; T=np.frombuffer(x,'<i4',n,q+4).reshape(-1,4); q+=4+4*n; ns=struct.unpack_from('<i',x,q)[0]; q+=8+4*ns; nm=struct.unpack_from('<i',x,q)[0]; nome=[B[i][0] for i in np.frombuffer(x,'<i4',nm,q+4)]; q+=4+4*nm
    a.b=x; a.o=q
    with contextlib.redirect_stdout(io.StringIO()): a.props()
    q=a.o+4; nb=struct.unpack_from('<i',x,q)[0]; q+=4; assert T[-1][2]+12*T[-1][3]<=nb<=len(x)-q,(nb,T[-1],len(x)-q)
    assert len(T)==len(nome)
    R={}
    for b,(to,tn,ro,rn) in zip(nome,T):
        t=np.frombuffer(x,'<f4',3,q+to+(12*min(f,tn-1) if tn>1 else 0)); 
        if rn==1 or fmt[2]==1: r=np.frombuffer(x,'<f4',3,q+ro+12*min(f,rn-1)); r=np.r_[r,np.sqrt(max(0,1-(r*r).sum()))]
        else: raise Exception(('rot',fmt))
        R[b]=(r,t)
    return R,fmt.hex(),nf
if __name__=='__main__':
    B,P,md=esqueleto(); print(len(B),[(b[0],m) for b,m in zip(B,md)])
    ref=dict(zip([b for b,_ in B],P)); K=('pelvis','clavicle_l','upperarm_l','lowerarm_l','hand_l','calf_l','neck_01','spine_01'); print('esq',{b:ref[b][4:7].round(2).tolist() for b in K})
    for f in sorted(glob.glob(UP+'Characters/Counselors/Base/Shared/Counselor_Poses/**/*.uasset',recursive=True)):
        R,fm,nf=anim(f[:-7],B); print(f.split('/')[-1][:-7],fm,nf,len(R),{b:R[b][1].round(2).tolist() for b in K})
    from skm import SKM
    for v in('Tough','Jock','Shelly','Head','Nerd','Prep'):
        m=SKM(f'/home/claude/roinha/C/{v}/Meshes/Clothing_Default/{v}_Clothing_Default'); d=dict(zip([b for b,_ in m.bones],m.pose[:,4:7])); print(v,{b:d[b].round(2).tolist() for b in K})
