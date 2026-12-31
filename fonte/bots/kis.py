# leitor do bytecode de blueprint (UE 4.18): devolve texto e confere tamanho em memoria
import struct,sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))); from ua import A
class K:
    def __init__(s,a,q,o): s.a=a; s.q=q; s.o=o; s.m=0; s.saltos=[]; s.marc={}
    def b(s): v=s.q[s.o]; s.o+=1; s.m+=1; return v
    def f(s,t,n): v=struct.unpack_from('<'+t,s.q,s.o)[0]; s.o+=n; s.m+=n; return v
    def u(s): return s.f('I',4)
    def i(s): return s.f('i',4)
    def p(s): v=struct.unpack_from('<i',s.q,s.o)[0]; s.o+=4; s.m+=8; return s.nome(v)
    def nome(s,v):
        if v==0: return 'null'
        if v>0: return s.a.exp[v-1]['name']
        c,out,n=s.a.imp[-v-1]
        return (s.a.imp[-out-1][2].split('/')[-1]+'.' if out<0 and not c in('Class','Package') else '')+n
    def n(s): k,n=struct.unpack_from('<2i',s.q,s.o); s.o+=8; s.m+=12; return s.a.names[k]+(f'_{n-1}' if n else '')
    def st(s): e=s.q.index(b'\0',s.o); v=s.q[s.o:e].decode('latin1'); s.m+=e+1-s.o; s.o=e+1; return v
    def ate(s,fim):
        r=[]
        while True:
            c=s.q[s.o]
            x=s.e()
            if c==fim: return r
            r.append(x)
    def pula(s): v=s.u(); s.saltos.append(v); return f'@{v}'
    def e(s):
        s.marc[s.m]=s.o; c=s.b()
        if c in(0,1,2,0x48): return ('' if c!=0x48 else 'out ')+s.p()
        if c==0x04: return 'return '+s.e()
        if c==0x06: return 'jump '+s.pula()
        if c==0x07: j=s.pula(); return f'ifnot {s.e()} jump {j}'
        if c==0x09: l=s.f('H',2); d=s.b(); return f'assert {s.e()}'
        if c==0x0b: return 'nop'
        if c==0x0f: s.p(); x=s.e(); return f'{x} = {s.e()}'
        if c in(0x12,0x1a): x=s.e(); sk=s.u(); s.p(); m=s.m; y=s.e(); assert s.m-m==sk,('ctx',s.m-m,sk); return f'{x}::{y}'
        if c==0x11: r=s.p(); return f'bitfield {r}'
        if c in(0x14,0x5f,0x60,0x43,0x44): x=s.e(); return f'{x} := {s.e()}'
        if c in(0x19,): x=s.e(); sk=s.u(); s.p(); m=s.m; y=s.e(); assert s.m-m==sk,('ctx',s.m-m,sk); return f'{x}.{y}'
        if c==0x16: return ')'
        if c==0x17: return 'self'
        if c==0x18: j=s.u(); return f'skip{j} {s.e()}'
        if c==0x1b: f=s.n(); return f'{f}({", ".join(s.ate(0x16))})'
        if c in(0x1c,0x68): f=s.p(); return f'{f}({", ".join(s.ate(0x16))})'
        if c==0x45: f=s.n(); return f'local {f}({", ".join(s.ate(0x16))})'
        if c==0x46: f=s.p(); return f'local {f}({", ".join(s.ate(0x16))})'
        if c==0x1d: return str(s.i())
        if c==0x1e: return repr(round(s.f('f',4),4))
        if c==0x1f: return repr(s.st())
        if c==0x20: return 'obj:'+s.p()
        if c==0x21: return "'"+s.n()+"'"
        if c in(0x22,0x23): return str(tuple(round(s.f('f',4),3) for _ in range(3)))
        if c in(0x24,0x2c): return f'b{s.b()}'
        if c==0x25: return '0'
        if c==0x26: return '1'
        if c==0x27: return 'True'
        if c==0x28: return 'False'
        if c==0x29:
            t=s.b()
            if t==0: return 'text""'
            if t==1: a,b,d=s.e(),s.e(),s.e(); return f'text({a})'
            if t in(2,3): return f'text({s.e()})'
            if t==4: s.p(); a,b=s.e(),s.e(); return f'text({a}.{b})'
        if c==0x2a: return 'None'
        if c==0x2b: return 'T'+str(tuple(round(s.f('f',4),3) for _ in range(10)))
        if c==0x2d: return 'nullif'
        if c==0x2e: t=s.p(); return f'cast<{t}>({s.e()})'
        if c==0x2f: t=s.p(); n=s.i(); return f'{t}{{{", ".join(s.ate(0x30))}}}'
        if c==0x30: return '}'
        if c==0x31: x=s.e(); return f'{x} = [{", ".join(s.ate(0x32))}]'
        if c==0x32: return ']'
        if c==0x34:
            e=s.o
            while s.q[e:e+2]!=b'\0\0': e+=2
            v=s.q[s.o:e].decode('utf-16le'); s.m+=e+2-s.o; s.o=e+2; return 'u'+repr(v)
        if c==0x36: return f'I64 {s.f("q",8)}'
        if c==0x38: t=s.b(); return f'conv{t}({s.e()})'
        if c in(0x39,0x3a): x=s.e(); s.o+=2; s.m+=2; return f'setset {x}'
        if c==0x42: p=s.p(); return f'{s.e()}.{p}'
        if c==0x4b: return 'delegate '+s.n()
        if c==0x4c: return 'push '+s.pula()
        if c==0x4d: return 'pop'
        if c==0x4e: return f'goto {s.e()}'
        if c==0x4f: return f'popifnot {s.e()}'
        if c in(0x50,0x5a,0x5e): return {0x50:'break',0x5a:'wiretrace',0x5e:'tp'}[c]
        if c==0x51: return f'iface({s.e()})'
        if c in(0x52,0x54,0x55): t=s.p(); return f'icast<{t}>({s.e()})'
        if c==0x53: return 'END'
        if c==0x5b: return f'skipoff @{s.pula()}'
        if c==0x5c: x=s.e(); return f'{x} += {s.e()}'
        if c==0x5d: return f'clear {s.e()}'
        if c==0x61: f=s.n(); x=s.e(); return f'bind {f} {x} {s.e()}'
        if c==0x62: x=s.e(); return f'{x} -= {s.e()}'
        if c==0x63: f=s.p(); x=s.e(); return f'broadcast {x}({", ".join(s.ate(0x16))})'
        if c==0x64: return 'persist '+s.p()
        if c==0x65: p=s.p(); t=s.p(); n=s.i(); return '['+', '.join(s.ate(0x66))+']'
        if c==0x66: return ']'
        if c==0x67: return f'soft({s.e()})'
        if c==0x69:
            n=s.f('H',2); f=s.u(); r=[s.e()]
            for _ in range(n): k=s.e(); x=s.u(); r.append(f'{k}->{s.e()}'); assert s.m==x,('sw',s.m,x)
            r.append('else '+s.e()); assert s.m==f; return f'switch({"; ".join(r)})'
        if c==0x6a: return 'instr '+str(s.b())
        if c==0x6b: x=s.e(); return f'{x}[{s.e()}]'
        raise Exception(f'op {c:x} em {s.o}')
def corpo(a,nome):
    e=next(e for e in a.exp if e['name']==nome); a.b=a.x; a.o=e['off']-a.hs; a.nm(); a.i(); # None + bSerializeGuid
    sup,filhos,n=0,0,0
    return e,bytes(a.x[e['off']-a.hs:][:e['size']])
ERR=[]
def acha(a,nome):
    e,q=corpo(a,nome)
    # UStruct: props(None) [8] guid[4] super[4] children[4] mem[4] disk[4]
    for o in range(8,min(len(q)-8,6000)):
        mem,disk=struct.unpack_from('<2i',q,o)
        if 0<disk<=len(q)-o-8 and disk<=mem<disk*3 and q[o+8+disk-1]==0x53:
            try:
                k=K(a,q[:o+8+disk],o+8); L=[]
                while k.o<o+8+disk: m=k.m; L.append((m,k.e()))
                if k.m==mem: return e,o,k,L,q
            except Exception as x: ERR.append((o,repr(x),k.o))
    return e,None,None,None,q
if __name__=='__main__':
    a=A(sys.argv[1])
    for e in a.exp:
        if a.ob(e['cls'])=='Function' and (len(sys.argv)<3 or any(z.lower() in e['name'].lower() for z in sys.argv[2:])):
            r=acha(a,e['name']); print('\n##',e['name'],'cabeca',r[1],r[4][:r[1] or 60].hex() if 0 else '')
            for m,t in r[3] or [(0,'?? '+str(e['size']))]: print(f'{m}: {t}')
