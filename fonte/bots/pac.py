# leitura crua do pacote cozido (4.18): resumo, nomes, imports, exports, dependencias
import struct,sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
from ua import A
class P(A):
    def __init__(s,p):
        super().__init__(p); h=s.h; s.b=h; s.o=s.after-0
        s.o=0; s.i(); s.i(); s.i(); s.ue4=s.i(); s.i(); n=s.i(); s.cv=[]; s.o+=20*n; s.hs_at=s.o; s.i(); s.fs(); s.u(); s.i(); no=s.i()
        s.sum=dict(no=no); 
        for k in('gtc','gto','ec','eo','ic','io','do','sprc','spro','sso','tho'): s.sum[k]=s.i()
        s.guid=h[s.o:s.o+16]; s.o+=16; g=s.i(); s.gens=[(s.i(),s.i()) for _ in range(g)]
        s.engv=(s.o,); s.o+=0
        a=s.o; 
        def ev(): v=h[s.o:s.o+10]; s.o+=10; return v,s.fs()
        s.ev=[ev(),ev()]; s.cflags=s.u(); n=s.i(); assert n==0; s.psrc=s.u(); n=s.i(); s.addpk=[s.fs() for _ in range(n)]
        s.pos=s.o; s.aro=s.i(); s.bulk=s.q(); s.wto=s.i(); n=s.i(); s.chunk=[s.i() for _ in range(n)]; s.pdc=s.i(); s.pdo=s.i(); s.fim=s.o
        s.exps=[]
        for k in range(s.sum['ec']):
            s.o=s.sum['eo']+104*k; r=struct.unpack_from('<4i2iI2q3i16sI2i5i',h,s.o); s.exps.append(r)
        s.pd=[struct.unpack_from('<i',h,s.pdo+4*i)[0] for i in range(s.pdc)]
if __name__=='__main__':
    p=P(sys.argv[1]); print('resumo',p.sum,'guid',p.guid.hex(),p.gens,p.ev,hex(p.cflags),hex(p.psrc),p.addpk,'ar',p.aro,p.bulk,p.wto,p.chunk,p.pdc,p.pdo,'fimres',p.fim,'hs',p.hs,'len',len(p.h))
    print('dep bytes',p.h[p.sum['do']:p.sum['do']+60].hex())
    for z in('spro','sso','tho'): print(z,p.sum[z],p.sum['sprc'])
    for i,r in enumerate(p.exps[:int(sys.argv[2]) if len(sys.argv)>2 else 999]):
        cl,su,te,ou,n,nn,fl,sz,off,fe,nfc,nfs,g,pf,nae,isa,fed,a,b,c,d=r
        print(i+1,p.names[n],'cls',p.ob(cl),'sup',p.ob(su),'tpl',p.ob(te),'out',p.ob(ou),hex(fl),sz,off,(fe,nfc,nfs),g.hex()[:4],hex(pf),nae,isa,'dep',[[p.ob(x) for x in p.pd[s:s+q]] for s,q in zip((fed,fed+a,fed+a+b,fed+a+b+c),(a,b,c,d))] if fed>=0 else fed)
