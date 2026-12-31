# Confere cada expressao (MorphTarget): tamanho declarado = tamanho que o jogo le, e indices dentro da malha. Erro aqui fecha o jogo ("Serial size mismatch")
import sys,os,glob,struct
aqui=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,aqui)
from ua import A
from mod import tags
from skm import SKM
def confere(p):
    a=A(p); M=[e for e in a.exp if a.ob(e['cls'])=='MorphTarget']; r=[]
    if not M: return 0,r
    nv=SKM(p).lods[0]['nv']
    for e in M:
        b=a.x[e['off']-a.hs:][:e['size']]; T=list(tags(a,e)); i=43; nl,n=struct.unpack_from('<2i',b,i)      # UE 4.18: 1 LOD, n vertices de 28 bytes e o total da malha
        if nl!=1: r.append((e['name'],'lods',nl)); continue
        if 55+28*n!=e['size']: r.append((e['name'],'le',55+28*n,'declarado',e['size'])); continue
        tot,=struct.unpack_from('<i',b,51+28*n); ix=[struct.unpack_from('<I',b,51+28*k+24)[0] for k in range(n)]
        if tot!=nv or (ix and max(ix)>=nv): r.append((e['name'],'total',tot,'malha',nv,'maior indice',max(ix or [0])))
    return len(M),r
if __name__=='__main__':
    n=q=0
    for f in sorted(glob.glob(sys.argv[1]+'/**/*.uasset',recursive=True)):
        p=f[:-7]
        if not os.path.exists(p+'.uexp') or not any(A(p).ob(e['cls'])=='MorphTarget' for e in A(p).exp): continue
        k,r=confere(p); n+=k; q+=len(r)
        if r: print(p.split('/mods/')[-1],r[:6],len(r))
    print('expressoes',n,'quebradas',q); sys.exit(q>0)
