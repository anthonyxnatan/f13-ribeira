# menu: 11o item na lista de Jasons + pose de vitrine do Habo Man (comparacao nova no codigo da funcao GetBeautyPoseClass)
import sys,struct,io,contextlib,os; sys.path[:0]=['/home/claude/roinha','/home/claude/f13-ribeira/fonte']
from ua import A; from mod import tags; from trajes import cab; from nomes import h1,h2
P='/home/claude/roinha/'; K='Characters/Killers/Jason/'; W0=P+'mh/w0/Jason_Select_Widget'; W='/home/claude/f13-ribeira/mods/Maid Caio/Content/UI/Menu/Character/Killer/Jason_Select_Widget'
s=open(P+'mc/grava2.py').read(); exec(s[s.index("def cresce("):s.index("p=S+K+'JX/Jason_Uber'")]); exec(s[s.index("def mais_nome("):s.index("W='UI/Menu")])
def lista(p):
    a=A(p); a.b=a.x; de=next(e for e in a.exp if e['name'].startswith('Default__')); q=next(q for q in tags(a,de) if q[0]=='JasonClassList'); n,_,t,so,sz,d=q; a.o=d; c=a.i(); a.nm();a.nm();a.o+=0; so2=a.o; s2=a.i(); a.i(); a.nm(); a.o+=17; i0=a.o; L=[]
    for k in range(c):
        o=a.o; bf=io.StringIO()
        with contextlib.redirect_stdout(bf): a.props()
        z=bytes.fromhex(bf.getvalue().split('sz=12 ')[1].split('\n')[0]); L.append((o,a.o,a.names[struct.unpack_from('<i',z)[0]]))
    assert a.o==d+sz; return a,so,sz,d,so2,s2,L
n1='/Game/'+K+'JH/Jason_Habo.Jason_Habo_C'; n2='/Game/'+K+'JH/Jason_HaboB.Jason_HaboB_C'
ix=mais_nome(W0,W,n1); a,so,sz,d,so2,s2,L=lista(W); assert len(L)==10; o0,o1,nm=L[-1]; it=bytearray(a.x[o0:o1]); print(nm); v=a.names.index(nm); k=[j for j in range(len(it)-8) if struct.unpack_from('<2i',it,j)==(v,0)]; assert len(k)==1; struct.pack_into('<i',it,k[0],ix); el=len(it)
cresce(W,[(so,so+4,struct.pack('<i',sz+el)),(d,d+4,struct.pack('<i',11)),(so2,so2+4,struct.pack('<i',s2+el)),(d+sz,d+sz,bytes(it))])
# ---- roupa escolhida de cada killer: a lista vinha com 7 lugares para 9 killers (aviso no registro do jogo); agora um por killer
a=A(W); de=next(e for e in a.exp if e['name'].startswith('Default__')); n,_,t,so,sz,d=next(q for q in list(tags(a,de)) if q[0]=='CurrentSkinIndices'); assert struct.unpack_from('<i',a.x,d)[0]==7 and sz==32
cresce(W,[(so,so+4,struct.pack('<i',48)),(d,d+4,struct.pack('<i',11)),(d+sz,d+sz,bytes(16))]); a=A(W); de=next(e for e in a.exp if e['name'].startswith('Default__')); q=next(q for q in list(tags(a,de)) if q[0]=='CurrentSkinIndices'); assert q[4]==48 and a.x[q[5]:q[5]+48]==struct.pack('<12i',11,*[0]*11)
# ---- codigo
a=A(W); e=next(e for e in a.exp if e['name']=='GetBeautyPoseClass'); b=a.x; b0=e['off']-a.hs; q=bytes(b[b0:b0+e['size']]); mem,disk=struct.unpack_from('<2i',q,212); ini=220; assert ini+disk<=len(q)
r=q.index(bytes.fromhex('0f8e040000488e040000690200')); assert q.count(bytes.fromhex('0f8e04000048'))==1; fim=ini+disk; assert q[fim-7:fim]==bytes.fromhex('04488e04000053'),q[fim-8:fim].hex(); nsw=q[r:fim].count(bytes.fromhex('690200')); base=struct.unpack_from('<I',q,r+13)[0]-(18+21*nsw+9+23*nsw); assert base+18+21*nsw+9+23*nsw+11==mem
S1=lambda t:b'\x67\x1f'+t.encode()+b'\0'; inn=2+len(n1)+1+1+8+1+8+1; ctx=b'\x19\x20'+bytes.fromhex('cafeffff')+struct.pack('<I',inn)+bytes.fromhex('c7000000')+b'\x1c'+bytes.fromhex('37ffffff')+b'\x48'+bytes.fromhex('bd000000')+S1(n1)+b'\x16'; assert bytes.fromhex('1920cafeffff1c000000c70000001c37ffffff48bd000000')in q
let=b'\x0f'+bytes.fromhex('82040000')+b'\0'+bytes.fromhex('82040000')+S1(n2); assert q.count(b'\x0f'+bytes.fromhex('820400000082040000671f'))==1
M=1+4+(1+1+8+4+8+inn)+(1+8+1+8+len(S1(n2))); ins=b'\x07'+struct.pack('<I',base+M)+ctx+let; ret=bytearray(q[r:fim])
o=10; k=0                                            # desloca os saltos do retorno
for _ in range(nsw): assert ret[o]==0x69; struct.pack_into('<I',ret,o+3,struct.unpack_from('<I',ret,o+3)[0]+M); assert ret[o+7]==0 and ret[o+12]==0x28; struct.pack_into('<I',ret,o+13,struct.unpack_from('<I',ret,o+13)[0]+M); o+=17
assert ret[o]==0; o+=5
for _ in range(nsw): assert ret[o]==0x27; struct.pack_into('<I',ret,o+1,struct.unpack_from('<I',ret,o+1)[0]+M); assert ret[o+5]==0 and ret[o+10]==0; o+=15
assert o==len(ret)-7
cresce(W,[(b0+212,b0+220,struct.pack('<2i',mem+M,disk+len(ins))),(b0+r,b0+fim,ins+bytes(ret))])
# ---- confere lendo o codigo do comeco ao fim (tamanho em memoria e saltos)
a=A(W); e=next(e for e in a.exp if e['name']=='GetBeautyPoseClass'); q=bytes(a.x[e['off']-a.hs:][:e['size']]); mem,disk=struct.unpack_from('<2i',q,212); pos=[220,0]; marc={}; alvo=[]
def u32(): v=struct.unpack_from('<I',q,pos[0])[0]; pos[0]+=4; pos[1]+=4; return v
def ptr(): v=struct.unpack_from('<i',q,pos[0])[0]; pos[0]+=4; pos[1]+=8; return v
def ex():
    marc[pos[1]]=pos[0]; c=q[pos[0]]; pos[0]+=1; pos[1]+=1
    if c in(0,1,0x48,0x20): ptr()
    elif c==0x67: return ex()
    elif c==0x1f: k=q.index(b'\0',pos[0])+1-pos[0]; pos[0]+=k; pos[1]+=k
    elif c==0x0f: ptr(); ex(); ex()
    elif c==0x14: ex(); ex()
    elif c==0x19: ex(); s=u32(); ptr(); m=pos[1]; ex(); assert pos[1]-m==s,(pos[1]-m,s)
    elif c==0x1c:
        ptr()
        while ex()!=0x16: pass
    elif c in(0x16,0x27,0x28,0x53): pass
    elif c==0x07: alvo.append(u32()); ex()
    elif c==0x04: ex()
    elif c==0x69:
        n=struct.unpack_from('<H',q,pos[0])[0]; pos[0]+=2; pos[1]+=2; f=u32(); ex()
        for _ in range(n): ex(); x=u32(); ex(); assert pos[1]==x,(pos[1],x)
        ex(); assert pos[1]==f,(pos[1],f)
    else: raise Exception(hex(c))
    return c
tops=[]
while pos[0]<220+disk: tops.append(pos[1]); ex()
assert pos==[220+disk,mem]; assert all(t in tops for t in alvo),(alvo,tops[-6:]); print('codigo ok: comandos',len(tops),'salto para',alvo,'ultimos',tops[-5:],'resto',q[220+disk:].hex())
for x in lista(W)[-1]: print('  ',x[2].split('/')[-1])
