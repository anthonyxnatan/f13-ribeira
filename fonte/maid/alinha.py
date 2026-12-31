# deixa o endereco dos dados grandes (.ubulk) igual ao formato original do jogo depois de renomear uma textura
import struct,glob,sys,os
from tex import Tex
def alinha(p):
    t=Tex(p); 
    if t.ub is None: return 0
    b=t.x; e=t.a.exp[-1]; i=b.index(b'PF_',e['off']-t.a.hs); L=struct.unpack_from('<i',b,i-4)[0]; o=i+L; n=struct.unpack_from('<i',b,o+4)[0]; o+=8; pos=[]
    for _ in range(n):
        fl,c,sz=struct.unpack_from('<Iii',b,o+4); q=o+16; o+=24
        if fl&0x40: o+=sz
        else: pos.append(q)
        o+=8
    mn=min(m[1] for m in t.m if m[0]=='u'); tot=max(m[1]+m[2] for m in t.m if m[0]=='u')-mn
    if mn==0 and tot==len(t.ub): return 0
    for q in pos: struct.pack_into('<q',b,q,struct.unpack_from('<q',b,q)[0]-mn)
    ub=bytes(t.ub) if len(t.ub)==tot else bytes(t.ub[mn:mn+tot]); assert len(ub)==tot; open(p+'.uexp','wb').write(b); open(p+'.ubulk','wb').write(ub); r=Tex(p); assert min(m[1] for m in r.m if m[0]=='u')==0 and [m[2:] for m in r.m]==[m[2:] for m in t.m]; return mn
if __name__=='__main__':
    n=0
    for f in glob.glob(sys.argv[1]+'/**/*.ubulk',recursive=True):
        import numpy as np; p=f[:-6]; a=Tex(p).img(); k=alinha(p); n+=k!=0; assert (Tex(p).img()==a).all()
    print('alinhadas',n)
