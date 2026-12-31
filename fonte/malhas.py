# Confere (ou conserta com --conserta) as malhas: a marca bHasVertexColors tem que bater com as cores gravadas, senao o jogo cai
import sys,os,glob,struct
aqui=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,aqui)
from ua import A
from mod import tags
from skm import SKM
def confere(p,conserta=False):
    a=A(p); r=[]
    for e in a.exp:
        if a.ob(e['cls'])!='SkeletalMesh': continue
        pos=[d-2 for n,ix,t,so,sz,d in tags(a,e) if n=='bHasVertexColors']
        marca=bool(pos and a.x[pos[0]]); s=SKM(p); cor=[('col' in l) for l in s.lods]
        ok=all(c==marca for c in cor); fim=e['off']-a.hs+e['size']
        cauda=a.x[s.end:fim]; assert cauda[:4]==b'\0\0\0\0' and len(cauda)==4,(p,'cauda',cauda[:16].hex())
        if not ok and conserta and marca and not any(cor):
            x=bytearray(a.x); assert x[pos[0]]==1; x[pos[0]]=0; open(p+'.uexp','wb').write(x); return confere(p)+['consertada']
        r.append((marca,cor[:3],'ok' if ok else 'QUEBRADA'))
    return r
if __name__=='__main__':
    n=q=0
    for f in sorted(glob.glob(sys.argv[1]+'/**/*.uasset',recursive=True)):
        p=f[:-7]
        if p.endswith(('_Counselor','_BeautyPose')) or '/Blueprints/' in p or 'Jason_Uber' in p: continue     # fichas so apontam para as malhas
        if not any(A(p).ob(e['cls'])=='SkeletalMesh' for e in A(p).exp): continue
        r=confere(p,'--conserta' in sys.argv); n+=1
        ruim=any(isinstance(x,tuple) and x[2]!='ok' for x in r); q+=ruim
        if ruim or 'consertada' in r: print(p.split('/mods/')[-1],r)
    print('malhas',n,'quebradas',q); sys.exit(q>0)
