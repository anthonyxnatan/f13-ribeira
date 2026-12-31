# Killer novo (Habo Man) na lista de cutscenes de cada mapa (entrada e fim). Sem isso a partida nunca comeca.
# Nao distribui o mapa: gera um .remendo pequeno, que o Setup aplica no mapa original do proprio jogo
import sys,struct,os,hashlib,re; sys.path[:0]=['/home/claude/roinha','/home/claude/f13-ribeira/fonte']
import numpy as np; from ua import A; from mod import tags; from trajes import cab; from nomes import h1,h2
MAPAS=("HigginsHaven/HigginsHaven","CrystalLake/CrystalLake","CrystalLake_Small/CrystalLake_Small","HigginsHaven_small/HigginsHaven_small","JarvisHouse_Small/JarvisHouse_Small","Packanack/Packanack","Packanack_Small/Packanack_sm","Pinehurst/F13_Pinehurst_Level")
NOVO='/Game/Characters/Killers/Jason/JH/Jason_Habo.Jason_Habo_C'; IGUAL='/Game/Characters/Killers/Jason/JX/Jason_Uber.Jason_Uber_C'
class Mapa(A):
    def __init__(s,h,x):
        import builtins; o=builtins.open; import io; builtins.open=lambda f,*a,**k: io.BytesIO(h if f.endswith('.uasset') else x)
        try: A.__init__(s,'m')
        finally: builtins.open=o
def soltos(x,hs):                                    # dados embutidos que guardam o proprio endereco absoluto
    R=set()
    for sh in range(4):
        u=np.frombuffer(x[sh:sh+(len(x)-sh)//4*4],'<u4').astype(np.int64); L=u[3:-1]; hi=u[4:]; pos=np.arange(len(L))*4+sh+20+hs
        for k in np.where((L==pos)&(hi==0)&(u[1:-3]>0)&(u[2:-2]>0)&(u[:-4]&0x40>0))[0]: R.add(int(k)*4+sh+12)
    return sorted(R)
def lista(a,qual):
    ws=[e for e in a.exp if a.ob(e['cls'])=='SCWorldSettings']; assert len(ws)==1; e=ws[0]; t=[q for q in list(tags(a,e)) if q[0]==qual][0]; n,_,_,so,sz,d=t; a.b=a.x; a.o=d; k=a.i(); a.nm();a.nm(); so2=a.o; s2=a.i(); a.i(); assert a.nm()=='LevelSequenceVideo'; a.o+=17; assert a.o==d+53 and (d+sz-a.o)==74*k and s2==74*k; L=[]
    for i in range(k): b=a.x[a.o:a.o+74]; a.o+=74; L.append((a.names[struct.unpack_from('<i',b,25)[0]],a.ob(struct.unpack_from('<i',b,62)[0]),b))
    return e,so,sz,d,k,so2,L
def edita(h,x):
    a=Mapa(h,x); assert NOVO not in a.names; C=cab(h); nn=C['nn'][1]; q=C['nomes'][1]
    for _ in range(nn): L=struct.unpack_from('<i',h,q)[0]; q+=8+(L if L>0 else -2*L)
    t=struct.pack('<i',len(NOVO)+1)+NOVO.encode()+b'\0'+struct.pack('<2H',h1(NOVO),h2(NOVO)); dh=len(t); H=bytearray(h)
    ins=[]; X=bytearray(x); e=None                   # (posicao, bytes) a inserir na .uexp
    for w in('IntroSequences','OutroSequences'):
        e,so,sz,d,k,so2,L=lista(a,w); it=[z for z in L if z[0]==IGUAL]; assert len(it)==1 and k==10; b=bytearray(it[0][2]); struct.pack_into('<i',b,25,nn); ins.append((d+sz,bytes(b))); struct.pack_into('<i',X,so,sz+74); struct.pack_into('<i',X,d,k+1); struct.pack_into('<i',X,so2,74*(k+1))
    ins.sort(); dx=148; pos=e['off']-a.hs; assert all(pos<p<pos+e['size'] for p,_ in ins)
    for o in soltos(x,a.hs): struct.pack_into('<q',X,o,struct.unpack_from('<q',X,o)[0]+dh+sum(len(b) for p,b in ins if p<=o))
    # cabecalho
    for n in C:
        if n in('ne','nn','nomes','bulk'): continue
        o,v=C[n]
        if v>=q: struct.pack_into('<i',H,o,v+dh)
        else: assert v<=0,(n,v,q)
    struct.pack_into('<i',H,C['nn'][0],nn+1); par=struct.pack('<2i',len(a.exp),nn); g=bytes(H[:C['nomes'][1]]); j=[i for i in range(len(g)-8) if g[i:i+8]==par]; assert len(j)<=1; [struct.pack_into('<i',H,i+4,nn+1) for i in j]
    struct.pack_into('<q',H,C['bulk'][0],C['bulk'][1]+dh+dx)
    for f in a.exp: struct.pack_into('<q',H,f['entry']+36,f['off']+dh+(dx if f['off']>e['off'] else 0))
    struct.pack_into('<q',H,e['entry']+28,e['size']+dx)
    return [(q,t)],bytes(H),ins,bytes(X)
def junta(b,ins):
    r=b''; p=0
    for o,t in ins: r+=b[p:o]+t; p=o
    return r+b[p:]
def remendo(orig,mudado,ins,novo):                   # trocas no lugar + insercoes -> lista de operacoes sobre o original
    a=np.frombuffer(orig,'u1'); b=np.frombuffer(mudado,'u1'); d=np.where(a!=b)[0]; ops=[]
    if len(d): c=np.split(d,np.where(np.diff(d)>8)[0]+1); ops=[(int(g[0]),int(g[-1]-g[0]+1),mudado[g[0]:g[-1]+1]) for g in c]
    for o,t in ins:
        for z in ops: assert not z[0]<o<z[0]+z[1]
        ops.append((o,0,t))
    ops.sort(key=lambda z:(z[0],z[1])); r=b'RMD1'+hashlib.sha256(orig).digest()+hashlib.sha256(novo).digest()+struct.pack('<qi',len(orig),len(ops)); p=0; s=[]
    for o,n,t in ops: r+=struct.pack('<qii',o,n,len(t))+t; s.append(orig[p:o]); s.append(t); p=o+n
    s.append(orig[p:]); assert b''.join(s)==novo; return r
if __name__=='__main__':
    M=sys.argv[1]; D=sys.argv[2]
    for p in MAPAS:
        h,x=[open(M+'/'+p+s,'rb').read() for s in('.umap','.uexp')]; ih,H,ix,X=edita(h,x); nh,nx=junta(H,ih),junta(X,ix); os.makedirs(os.path.dirname(D+'/'+p),exist_ok=True); tam=0
        for s,o,mu,i,n in(('.umap',h,H,ih,nh),('.uexp',x,X,ix,nx)): r=remendo(o,mu,i,n); tam+=len(r); open(D+'/'+p+s+'.remendo','wb').write(r)
        # confere lendo o mapa novo do zero
        a,b=Mapa(h,x),Mapa(nh,nx); cab(nh); assert b.names==a.names+[NOVO] and b.imp==a.imp and b.hs==len(nh) and len(a.exp)==len(b.exp); s=soltos(x,a.hs); s2=soltos(nx,b.hs); assert len(s)==len(s2),(len(s),len(s2)); dif=0
        for u,v in zip(a.exp,b.exp):
            assert (u['name'],u['cls'])==(v['name'],v['cls']); c,d=bytearray(a.x[u['off']-a.hs:][:u['size']]),bytearray(b.x[v['off']-b.hs:][:v['size']])
            if a.ob(u['cls'])=='SCWorldSettings': assert v['size']==u['size']+148; continue
            for o in s:
                k=o-(u['off']-a.hs)
                if 0<=k<u['size']: c[k:k+8]=bytes(8)
            for o in s2:
                k=o-(v['off']-b.hs)
                if 0<=k<v['size']: d[k:k+8]=bytes(8)
            assert c==d,u['name']
        o=sorted(b.exp,key=lambda e:e['off']); assert o[0]['off']==b.hs and all(u['off']+u['size']==v['off'] for u,v in zip(o,o[1:])) and o[-1]['off']+o[-1]['size']==len(nh)+len(nx)-4==cab(nh)['bulk'][1]; assert nx[-4:]==bytes.fromhex('c1832a9e')
        ws=[e for e in b.exp if b.ob(e['cls'])=='SCWorldSettings'][0]; T=list(tags(b,ws)); assert [t[0] for t in T]==[t[0] for t in tags(a,[e for e in a.exp if a.ob(e['cls'])=='SCWorldSettings'][0])]
        for w in('IntroSequences','OutroSequences'): L=lista(b,w)[-1]; print(p.split('/')[1],w,len(L),L[-1][:2],L[-1][1]==[z for z in L if z[0]==IGUAL][0][1])
        print('   remendo',tam,'bytes; enderecos',len(s))
