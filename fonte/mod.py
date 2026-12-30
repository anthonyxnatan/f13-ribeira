# Altera nome, apelido e atributos na ficha (Blueprint) de um sobrevivente
import struct,sys,os,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ua import A
def fstr(t):
    try: b=t.encode('ascii')+b'\0'; return struct.pack('<i',len(b))+b
    except UnicodeEncodeError: b=(t+'\0').encode('utf-16le'); return struct.pack('<i',-len(b)//2)+b
def tags(a,e):
    a.b=a.x; a.o=e['off']-a.hs
    while True:
        n=a.nm()
        if n=='None': return
        t=a.nm(); so=a.o; sz=a.i(); ix=a.i()
        if t=='StructProperty': a.nm(); a.o+=16
        elif t=='BoolProperty': a.by()
        elif t in('ByteProperty','EnumProperty','ArrayProperty','SetProperty'): a.nm()
        elif t=='MapProperty': a.nm();a.nm()
        if a.by(): a.o+=16
        yield n,ix,t,so,sz,a.o; a.o+=0; a.o=a.o+sz
def patch(src,dst,name,trope,stats,unlock):
    a=A(src); h=bytearray(a.h); x=bytearray(a.x)
    e=next(e for e in a.exp if e['name'].startswith('Default__') and e['name'].endswith('_Counselor_C'))
    ts=list(tags(a,e)); delta=0
    for n,ix,t,so,sz,d in reversed(ts):
        if n=='Stats': x[d]=stats[ix]
        elif n=='UnlockLevel': struct.pack_into('<i',x,d,unlock)
        elif n in('CharacterName','CharacterTropeName'):
            v=name if n=='CharacterName' else trope
            assert x[d+4]==0 and t=='TextProperty'
            ns=fstr('') if x[d+5:d+9]==b'\0\0\0\0' else None; 
            key=hashlib.md5((n+v).encode()).hexdigest().upper()      # chave nova: nao puxa a traducao antiga
            new=bytes(x[d:d+5])+bytes(x[d+5:d+10] if x[d+5:d+9]==b'\1\0\0\0' else x[d+5:d+9])+fstr(key)+fstr(v)
            x[d:d+sz]=new; struct.pack_into('<i',x,so,len(new)); delta+=len(new)-sz
    assert sorted(ix for n,ix,*_ in ts if n=='Stats')==list(range(7))
    tot=len(a.h)+len(a.x)
    cand=[o for o in range(a.after,a.after+200) if struct.unpack_from('<q',h,o)[0]==tot-4]
    assert len(cand)==1,cand
    struct.pack_into('<q',h,cand[0],tot-4+delta)
    struct.pack_into('<q',h,e['entry']+28,e['size']+delta)
    for q in a.exp:
        if q['off']>e['off']: struct.pack_into('<q',h,q['entry']+36,q['off']+delta)
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    open(dst+'.uasset','wb').write(h); open(dst+'.uexp','wb').write(x)
    b=A(dst); assert len(a.exp)==len(b.exp)
    for p,q in zip(a.exp,b.exp):
        A1=a.x[p['off']-a.hs:][:p['size']]; B1=b.x[q['off']-b.hs:][:q['size']]
        assert p is e or A1==B1 or p['name']==e['name'],p['name']
    assert b.exp[-1]['off']+b.exp[-1]['size']==len(b.h)+len(b.x)-4
    print('ok delta',delta)
