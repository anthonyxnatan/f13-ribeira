import sys,struct,hashlib,shutil; sys.path[:0]=['/home/claude/roinha/mc','/home/claude/roinha/am','/home/claude/f13-ribeira/fonte']
exec(open('/home/claude/roinha/mc/grava.py').read().split("# ---- malha no molde")[0].replace("shutil.rmtree(S,ignore_errors=True)","0")); from grava import q8
import grava_am,trajes,inspect
_s=inspect.getsource(trajes.troca_nomes).replace("[(c,o) for c,o,_ in r.imp]==[(c,o) for c,o,_ in a.imp]","[o for c,o,_ in r.imp]==[o for c,o,_ in a.imp]"); exec(_s,trajes.__dict__); grava_am.troca_nomes=trajes.troca_nomes   # aqui a propria classe muda de nome
G=pickle.load(open(O+'geo.pkl','rb')); GK='/Game/'+K; CUI='UI/Unlocks/Characters/Img_CharUnlock_Jasons_'; LUI='UI/Lobby/Textures/Img_Lobby_PlayerModel_'; MP='Blueprints/Items/JasonMaskPickups/'
def cls(a,b): return [(a+'_C',b+'_C'),('Default__'+a+'_C','Default__'+b+'_C')]
def copia(a,b,pares,quer=None): n=renomeia(CT_+a,S+b,pares); r=A(S+b); print(pn(b),n,'sobrou J3:',[x for x in r.names if ('J3' in x or 'BigNeck' in x)]); return r
malhaP=[(GK+'J3/Mesh/Skeletal/Jason_BigNeck',GK+'JX/Mesh/Skeletal/Jason_X'),('Jason_BigNeck','Jason_X')]
fic=[(GK+'J3/Jason_BigNeck',GK+'JX/Jason_Uber')]+cls('Jason_BigNeck','Jason_Uber')
som=[(GK+'J3/AfterImage_BigNeck',GK+'JX/AfterImage_Uber')]+cls('AfterImage_BigNeck','AfterImage_Uber')
que=[('/Game/'+MP+'J3_MaskPickup','/Game/'+MP+'JX_MaskPickup')]+cls('J3_MaskPickup','JX_MaskPickup')
BEL='Jason_MaidB'; bel=[(GK+'J3/Jason_BigNeck_Beauty',GK+'JX/'+BEL)]+cls('Jason_BigNeck_Beauty',BEL)
copia(K+'J3/AfterImage_BigNeck',K+'JX/AfterImage_Uber',som+malhaP); copia(MP+'J3_MaskPickup',MP+'JX_MaskPickup',que+[(GK+'J3/Mesh/Static/J3_Mask_Prop',GK+'JX/Mesh/Static/JX_Mask_Prop'),('J3_Mask_Prop','JX_Mask_Prop')]); copia(K+'J3/Jason_BigNeck_Beauty',K+'JX/'+BEL,bel+fic)
copia(K+'J3/Jason_BigNeck',K+'JX/Jason_Uber',fic+som+que+malhaP+[(GK+'J3/Mesh/Skeletal/J3_Mask',GK+'JX/Mesh/Skeletal/JX_Mask'),('J3_Mask','JX_Mask'),('/Game/'+LUI+'J3_01','/Game/'+LUI+'JX_01'),('Img_Lobby_PlayerModel_J3_01','Img_Lobby_PlayerModel_JX_01'),('/Game/'+CUI+'J3.Img_CharUnlock_Jasons_J3','/Game/'+CUI+'JX.Img_CharUnlock_Jasons_JX'),('/Game/'+CUI+'J3','/Game/'+CUI+'JX')])
r=A(S+K+'JX/Jason_Uber'); s='/Game/'+CUI+'JX.'; ruim=[x for x in r.names if x.startswith(s)]; print(ruim)
# ---- nome no menu e no jogo
def cresce(p,edits):                                 # edits: (inicio,fim,bytes) na .uexp, todos dentro de um unico export
    a=A(p); h=bytearray(a.h); x=bytearray(a.x); d=0; e=next(e for e in a.exp if e['off']-a.hs<=edits[0][0]<e['off']-a.hs+e['size'])
    for i,f,b in sorted(edits,reverse=True): assert e['off']-a.hs<=i<=f<=e['off']-a.hs+e['size']; x[i:f]=b; d+=len(b)-(f-i)
    tot=len(a.h)+len(a.x); c=[o for o in range(a.after,a.after+200) if struct.unpack_from('<q',h,o)[0]==tot-4]; assert len(c)==1; struct.pack_into('<q',h,c[0],tot-4+d); struct.pack_into('<q',h,e['entry']+28,e['size']+d)
    for q in a.exp:
        if q['off']>e['off']: struct.pack_into('<q',h,q['entry']+36,q['off']+d)
    open(p+'.uasset','wb').write(h); open(p+'.uexp','wb').write(x); b=A(p)
    for q,w in zip(a.exp,b.exp): assert q['name']==e['name'] or a.x[q['off']-a.hs:][:q['size']]==b.x[w['off']-b.hs:][:w['size']]
    return d
p=S+K+'JX/Jason_Uber'; a=A(p); e=next(e for e in a.exp if e['name']=='Default__Jason_Uber_C'); ed=[]
for n,ix,t,so,sz,d in tags(a,e):
    if t!='TextProperty': continue
    q=bytes(a.x[d:d+sz]); ns=9; k=int.from_bytes(q[ns:ns+4],'little') if q[5:9]==b'\0\0\0\0' else None
    if k is None: ns=10; k=int.from_bytes(q[10:14],'little')
    v=q[ns+4+k+4:].rstrip(b'\0').decode(); w={'Part':'Maid','3':'Caio'}[v]; nv=q[:ns]+fstr(hashlib.md5((n+w).encode()).hexdigest().upper())+fstr(w); ed+=[(d,d+sz,nv),(so,so+4,len(nv).to_bytes(4,'little'))]; print(n,v,'->',w)
cresce(p,ed)
# ---- lista do menu: nome novo na tabela + item 10 da JasonClassList + pose de vitrine
def mais_nome(src,dst,novo):
    a=A(src); h=bytes(a.h); C=cab(h); assert novo not in a.names; ini=C['nomes'][1]; q=ini
    for _ in range(C['nn'][1]): L=struct.unpack_from('<i',h,q)[0]; q+=8+(L if L>0 else -2*L)
    t=struct.pack('<i',len(novo)+1)+novo.encode('latin1')+b'\0'+struct.pack('<2H',h1(novo),h2(novo)); d=len(t); b=bytearray(h[:q]+t+h[q:])
    for n,(o,v) in [(n,x) for n,x in C.items() if n not in('ne','nn','nomes','bulk')]:
        if v>=q: struct.pack_into('<i',b,o,v+d)
        else: assert v<=0,(n,v,q)
    o,v=C['nn']; struct.pack_into('<i',b,o,v+1); g=bytes(b[:ini]); par=struct.pack('<2i',len(a.exp),v); j=[i for i in range(len(g)-8) if g[i:i+8]==par]; print('geracoes',len(j)); [struct.pack_into('<i',b,i+4,v+1) for i in j]
    struct.pack_into('<q',b,C['bulk'][0],C['bulk'][1]+d)
    for e in a.exp: struct.pack_into('<q',b,e['entry']+d+36,e['off']+d)
    os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst+'.uasset','wb').write(b); open(dst+'.uexp','wb').write(a.x); r=A(dst); assert r.names==a.names+[novo] and r.imp==a.imp and r.exp[0]['off']==len(b); cab(bytes(b)); return len(a.names)
W='UI/Menu/Character/Killer/Jason_Select_Widget'; ix=mais_nome(CT_+W,S+W,GK+'JX/Jason_Uber.Jason_Uber_C'); a=A(S+W); a.b=a.x; de=next(e for e in a.exp if e['name'].startswith('Default__')); ts={q[0]:q for q in tags(a,de)}; n,_,t,so,sz,d=ts['JasonClassList']; x=a.x; assert struct.unpack_from('<i',x,d)[0]==9
a.o=d+4; a.nm(); a.nm(); so2=a.o; s2=a.i(); a.i(); a.nm(); a.o+=17; i0=a.o; assert (d+sz-i0)%9==0; el=(d+sz-i0)//9; it=bytearray(x[i0+5*el:i0+6*el]); k=[j for j in range(len(it)-8) if 0<=struct.unpack_from('<2i',it,j)[0]<len(a.names) and a.names[struct.unpack_from('<2i',it,j)[0]].endswith('Jason_Zombie_C') and struct.unpack_from('<2i',it,j)[1]==0]; assert len(k)==1,k; struct.pack_into('<i',it,k[0],ix)
cresce(S+W,[(so,so+4,struct.pack('<i',sz+el)),(d,d+4,struct.pack('<i',10)),(so2,so2+4,struct.pack('<i',s2+el)),(d+sz,d+sz,bytes(it))])
v=(GK+'Base/Jason_Base.Jason_Base_C').encode(); w=(GK+'JX/%s.%s_C'%(BEL,BEL)).encode(); print(len(v),len(w)); assert len(v)==len(w); a=A(S+W); f=next(e for e in a.exp if e['name']=='GetBeautyPoseClass'); q=bytearray(a.x); i=q.find(v,f['off']-a.hs); assert 0<i<f['off']-a.hs+f['size']; print('antes do texto',bytes(q[i-12:i]).hex(),'depois',bytes(q[i+len(v):i+len(v)+30]).hex()); q[i:i+len(v)]=w; open(S+W+'.uexp','wb').write(q)
a=A(S+W); a.b=a.x; a.o=next(e for e in a.exp if e['name'].startswith('Default__'))['off']-a.hs
import io,contextlib; bf=io.StringIO()
with contextlib.redirect_stdout(bf): a.props()
print(bf.getvalue()[:700]); print(len(bf.getvalue().split('\n')),'propriedades lidas ate o fim'); a.o=ts['JasonClassList'][5]; n=a.i(); a.nm();a.nm();a.i();a.i();a.nm();a.o+=17
a.b=a.x
for k in range(n):
    bf=io.StringIO()
    with contextlib.redirect_stdout(bf): a.props()
    z=bytes.fromhex(bf.getvalue().split('sz=12 ')[1].split('\n')[0]); print('   ',k+1,a.names[struct.unpack_from('<i',z)[0]].split('.')[-1])
assert a.o==ts['JasonClassList'][5]+sz+el
print('itens',n)
j=[a.names[struct.unpack_from('<i',a.x,m+25-0)[0]] for m in range(0)]
# ---- tiara no chao
def prop():
    V=J_(tangente(leva(dict(G['tiara'])))); n0=K+'J3/Mesh/Static/J3_Mask_Prop'; n1=K+'JX/Mesh/Static/JX_Mask_Prop'; copia(n0,n1,[('/Game/'+n0,'/Game/'+n1),('J3_Mask_Prop','JX_Mask_Prop'),('/Game/'+K+'J3/Materials/NewMaterials/MiscMaster_JasonV3_Inst','/Game/'+K+'JX/Materials/M_Jason_VX_Mask2'),('MiscMaster_JasonV3_Inst','M_Jason_VX_Mask2')]); a=A(S+n1); b=bytearray(a.x); po,nv=150356+16,3523; q=po+12*nv; vs=16; vo=q+30; ix=vo+vs*nv+22; ni=struct.unpack_from('<i',b,ix-4)[0]//2
    p=V['pos'].copy(); p-=np.array([0,p[:,1].mean(),p[:,2].min()+.3]); n=len(p); t=V['t']; pos=np.tile(p[:1],(nv,1)); pos[:n]=p; nn=np.tile([0,0,1.],(nv,1)); nn[:n]=V['n']; tn=np.tile([1.,0,0],(nv,1)); tn[:n]=V['tn']; sg=np.full(nv,255,'u1'); sg[:n]=V['sg']; uv=np.zeros((nv,2)); uv[:n]=V['uv'][:,0]; I=np.zeros(ni,int); assert 3*len(t)<=4994*3 and n<=nv,(n,len(t)); I[:3*len(t)]=t.ravel()
    vb=np.frombuffer(bytes(b[vo:vo+vs*nv]),'u1').reshape(nv,vs).copy(); vb[:,:4]=q8(tn); vb[:,4:8]=q8(nn,sg); u=np.ascontiguousarray(uv.astype('<f2')).view('u1').reshape(nv,4); vb[:,8:12]=u; vb[:,12:16]=u; b[po:q]=pos.astype('<f4').tobytes(); b[vo:vo+vs*nv]=vb.tobytes(); b[ix:ix+2*ni]=I.astype('<u2').tobytes(); open(S+n1+'.uexp','wb').write(b)
prop()
