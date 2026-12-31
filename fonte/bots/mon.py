# monta/edita pacotes cozidos 4.18 e escreve bytecode de blueprint
import struct,sys,os; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
from pac import P; from nomes import h1,h2
COR='/Script/CoreUObject'
class Pac:
    def __init__(s,arq=None,base=None):
        p=P(arq or base); s.p=p; h=p.h; s.velho=bool(arq); s.nome=[]; s.ih={}; s.imp=[]; s.ex=[]; s.novo_x=None
        if arq:
            o=p.sum['no']
            for n in p.names:
                p.b=h; p.o=o; t=p.fs(); s.nome.append((t,h[p.o:p.o+4],h[o:p.o])); o=p.o+4
            for k in range(p.sum['ic']): s.imp.append(list(struct.unpack_from('<7i',h,p.sum['io']+28*k)))
            for k,r in enumerate(p.exps):
                a=r[16]; q=[list(p.pd[a+sum(r[17:17+j]):a+sum(r[17:18+j])]) if a>=0 else [] for j in range(4)]
                s.ex.append(dict(r=list(r[:16]),sem=a<0,dep=q,dados=p.x[r[8]-p.hs:][:r[7]]))
        s.nx={t:i for i,(t,_,_) in enumerate(s.nome)}
    def n(s,t):
        if t not in s.nx:
            b=t.encode('latin1')+b'\0'; s.nx[t]=len(s.nome); s.nome.append((t,struct.pack('<2H',h1(t),h2(t)),struct.pack('<i',len(b))+b))
        return s.nx[t]
    def im(s,cp,cls,fora,nome):
        k=[s.n(cp),0,s.n(cls),0,fora,s.n(nome),0]
        for i,x in enumerate(s.imp):
            if x==k: return -i-1
        s.imp.append(k); return -len(s.imp)
    def pk(s,p): return s.im(COR,'Package',0,p)
    def cl(s,p,c): return s.im(COR,'Class',s.pk(p),c)
    def cdo(s,p,c): return s.im(p,c,s.pk(p),'Default__'+c)
    def fn(s,p,c,f): return s.im(COR,'Function',s.cl(p,c),f)
    def pr(s,p,c,t,f): return s.im(COR,t,s.cl(p,c),f)
    def cadeia(s,L):    # referencias + donos (menos pacotes)
        o=[]
        def poe(i):
            if i>=0: 
                if i and i not in o: o.append(i)
                return
            c=s.nome[s.imp[-i-1][2]][0]
            if c=='Package': return
            if i not in o: o.append(i)
            poe(s.imp[-i-1][4]) if s.imp[-i-1][4] else None
        for i in L: poe(i)
        return o
    def grava(s,dst):
        p=s.p; h=p.h; no=p.sum['no']; assert no==193
        N=b''.join(b+c for _,c,b in s.nome); I=b''.join(struct.pack('<7i',*x) for x in s.imp); io=no+len(N); eo=io+len(I); do=eo+104*len(s.ex); aro=do+4*len(s.ex); pdo=aro+4
        D=[]; E=[]; pos=0
        for e in s.ex:
            a=len(D) if not e.get('sem') else -1; q=e['dep']
            for L in q: D+=L
            E.append((a,[len(L) for L in q]))
        hs=pdo+4*len(D); X=b''; ent=b''
        for e,(a,q) in zip(s.ex,E):
            r=list(e['r']); r[7]=len(e['dados']); r[8]=hs+len(X); X+=e['dados']; ent+=struct.pack('<4i2iI2q3i16sI2i5i',*r,a,*q)
        # resumo: igual ao do pacote de origem, com contagens e enderecos novos
        b=bytearray(h[:no]); struct.pack_into('<i',b,p.hs_at,hs); o=p.hs_at+4; n=struct.unpack_from('<i',b,o)[0]; o+=4+n
        if not s.velho: struct.pack_into('<I',b,o,0x80000000)
        o+=4; struct.pack_into('<2i',b,o,len(s.nome),no); o+=8; assert struct.unpack_from('<2i',h,o)==(0,0); o+=8
        struct.pack_into('<5i',b,o,len(s.ex),eo,len(s.imp),io,do); o+=20; assert struct.unpack_from('<4i',h,o)==(0,0,0,0); o+=16
        if not s.velho: b[o:o+16]=__import__('hashlib').md5(N).digest()
        o+=16; assert struct.unpack_from('<i',h,o)[0]==1; struct.pack_into('<2i',b,o+4,len(s.ex),len(s.nome)); assert p.pos<no
        struct.pack_into('<iq',b,p.pos,aro,hs+len(X)); assert struct.unpack_from('<2i',h,p.pos+12)==(0,0); struct.pack_into('<2i',b,p.pos+20,len(D),pdo); assert p.pos+28==no,(p.pos,no)
        H=bytes(b)+N+I+ent+bytes(4*len(s.ex))+bytes(4)+struct.pack(f'<{len(D)}i',*D); assert len(H)==hs
        os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst+'.uasset','wb').write(H); open(dst+'.uexp','wb').write(X+h[:4])
# ---------------- expressoes: funcao(posicao)->(bytes,tamanho em memoria)
u4=lambda v:struct.pack('<I',v); i4=lambda v:struct.pack('<i',v)
class Asm:
    def __init__(s,pac): s.k=pac; s.refs=[]; s.lab={}
    def ptr(s,i): s.refs.append(i) if i else None; return i4(i)
    def seq(s,pos,op,*xs,fim=b''):
        d=bytes([op]); m=1
        for x in xs:
            if isinstance(x,int): b,t=s.ptr(x),8
            elif isinstance(x,bytes): b,t=x,len(x)
            else: b,t=x(pos+m)
            d+=b; m+=t
        return d+fim,m+len(fim)
    def var(s,i,op=0): return lambda p:s.seq(p,op,i)          # 0 local, 1 membro
    def mem(s,i): return s.var(i,1)
    def self_(s): return lambda p:(b'\x17',1)
    def obj(s,i): return lambda p:s.seq(p,0x20,i)
    def none(s): return lambda p:(b'\x2a',1)
    def t(s,v): return lambda p:(b'\x27' if v else b'\x28',1)
    def int(s,v): return lambda p:(b'\x1d'+i4(v),5)
    def flo(s,v): return lambda p:(b'\x1e'+struct.pack('<f',v),5)
    def byt(s,v): return lambda p:(b'\x24'+bytes([v]),2)
    def str(s,v): return lambda p:(b'\x1f'+v.encode('ascii')+b'\0',2+len(v))
    def uni(s,v): return lambda p:(b'\x34'+v.encode('utf-16le')+b'\0\0',3+2*len(v))
    def txt(s,v): return lambda p:s.seq(p,0x29,b'\x02',s.uni(v))
    def nam(s,v): return lambda p:(b'\x21'+struct.pack('<2i',s.k.n(v),0),13)
    def soft(s,v): return lambda p:s.seq(p,0x67,s.str(v))
    def trf(s): return lambda p:(b'\x2b'+struct.pack('<10f',0,0,0,1,0,0,0,1,1,1),41)
    def cha(s,f,*a,op=0x1c): return lambda p:s.seq(p,op,f,*a,fim=b'\x16')
    def mat(s,f,*a): return s.cha(f,*a,op=0x68)
    def ctx(s,o,x,prop=0):
        def g(p):
            a,m=o(p+1); b,n=x(p+1+m+12); return b'\x19'+a+u4(n)+s.ptr(prop)+b,1+m+12+n
        return g
    def cast(s,c,x): return lambda p:s.seq(p,0x2e,c,x)
    def let(s,prop,v,x): return lambda p:s.seq(p,0x0f,prop,v,x)
    def leto(s,v,x): return lambda p:s.seq(p,0x5f,v,x)
    def letb(s,v,x): return lambda p:s.seq(p,0x14,v,x)
    def alvo(s,l): return lambda p:(u4(s.lab.get(l,0)),4)
    def jmp(s,l): return lambda p:s.seq(p,0x06,s.alvo(l))
    def se_nao(s,x,l): return lambda p:s.seq(p,0x07,s.alvo(l),x)
    def sw(s,i,casos,resto):
        def g(p):
            d=b'\x69'+struct.pack('<H',len(casos)); q=p+7; a,m=i(q); q+=m; r=b''
            for v,x in casos:
                c,m=v(q); q+=m; b,n=x(q+4); q+=4+n; r+=c+u4(q)+b
            b,n=resto(q); q+=n; return d+u4(q)+a+r+b,q-p
        return g
    def monta(s,L):
        for _ in range(2):
            s.refs=[]; p=0; d=b''
            for x in L:
                if isinstance(x,str): s.lab[x]=p; continue
                b,m=x(p); d+=b; p+=m
        s.refs=list(dict.fromkeys(s.refs)); return d,p
