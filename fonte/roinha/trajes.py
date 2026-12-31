import struct,os,sys,numpy as np
from ua import A
from nomes import h1,h2
P='/home/claude/roinha/'; CT=P+'CT/'; M=P+'mod/'
def cab(h):
    """posicoes dos campos de offset no cabecalho (UE 4.18)"""
    o=0; g=lambda f='<i':struct.unpack_from(f,h,o)[0]; C={}
    def i(n=None):
        nonlocal o; v=struct.unpack_from('<i',h,o)[0]
        if n: C[n]=(o,v)
        o+=4; return v
    def fs():
        nonlocal o; n=i(); o+=n if n>=0 else -2*n
    i();i();i();i();i(); assert i()==0; i('total'); fs(); i(); C['nn']=(o,struct.unpack_from('<i',h,o)[0]); i(); i('nomes'); i(); i('gather'); i(); i('exp'); C['ne']=i; 
    i(); i('imp'); i('dep'); i(); i('soft'); i('search'); i('thumb'); o+=16
    for _ in range(i()): o+=8
    for _ in range(2): o+=10; fs()
    i(); assert i()==0; i(); assert i()==0; i('areg'); C['bulk']=(o,struct.unpack_from('<q',h,o)[0]); o+=8; i('world')
    for _ in range(i()): i()
    i(); i('pre'); assert o==C['nomes'][1],(o,C['nomes']); return C
def troca_nomes(src,dst,f):
    a=A(src); h=bytes(a.h); C=cab(h); ini=C['nomes'][1]; p=ini; t=b''; k=0
    for _ in range(C['nn'][1]):
        L=struct.unpack_from('<i',h,p)[0]; assert L>0; s=h[p+4:p+3+L].decode('latin1'); assert struct.unpack_from('<2H',h,p+4+L)==(h1(s),h2(s)); n=f(s); k+=n!=s; t+=struct.pack('<i',len(n)+1)+n.encode('latin1')+b'\0'+struct.pack('<2H',h1(n),h2(n)); p+=8+L
    d=len(t)-(p-ini); b=bytearray(h[:ini]+t+h[p:])
    for n,(o,v) in C.items() if 0 else [(n,x) for n,x in C.items() if n not in('ne','nn','nomes','bulk')]:
        if v>=p: struct.pack_into('<i',b,o,v+d)
        else: assert v<=0,(n,v,p)
    struct.pack_into('<q',b,C['bulk'][0],C['bulk'][1]+d)
    for e in a.exp: struct.pack_into('<q',b,e['entry']+d+36,e['off']+d)
    os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst+'.uasset','wb').write(b); open(dst+'.uexp','wb').write(a.x)
    r=A(dst); assert [e['size'] for e in r.exp]==[e['size'] for e in a.exp] and r.exp[0]['off']==len(b) and [(c,o) for c,o,_ in r.imp]==[(c,o) for c,o,_ in a.imp]; cab(bytes(b)); return k
if __name__=='__main__':
    N='Characters/Counselors/Nerd/Materials/'; n=0
    def mi(pasta,nome,peca):
        base='MI_Nerd_Default_%s_Var01'%peca; pt='/Game/'+N; f=lambda s:s.replace(pt+'Clothing_Default/'+base,pt+pasta+'/'+nome) if s.startswith(pt+'Clothing_Default/'+base) else (nome if s==base else s)
        k=troca_nomes(CT+N+'Clothing_Default/'+base,M+N+pasta+'/'+nome,f); assert k==2,(nome,k)
    L=[('Clothing_Default','MI_Nerd_Default_%s_%s'%(p,v),p) for p in('Shirt','Pants','Shoes') for v in('BackerVar01','BackerVar02','BackerVar03','BoxVar01')]
    L+=[('Clothing_SwimWear','MI_Nerd_Swimwear_%s_Var0%d'%(p,i),p) for p in('Shirt','Pants','Shoes') for i in(1,2,3)]
    for x in L: mi(*x)
    D='/Game/Characters/Counselors/Nerd/'; W=D+'Meshes/Clothing_Default/Nerd_Clothing_Default'; K=D+'Textures/Clothing_Default/T_Counselor_Male_Nerd_Body_Default_Mask'
    R={'Halloween':[(D+'Meshes/Clothing_Halloween/Nerd_Clothing_Halloween','')],'Swimwear':[(D+'Meshes/Clothing_SwimWear/Nerd_Clothing_SwimWear','')]}
    for t,(vis) in(('Swimwear','SwimWear'),):
        def f(s,v=vis):
            a='%sMeshes/Clothing_%s/'%(D,v)
            if s.startswith(a): return s.replace(a,D+'Meshes/Clothing_Default/').replace('Nerd_Clothing_'+v,'Nerd_Clothing_Default').replace('Dismemberment_HeartPunch','HeartPunch')
            if s.startswith(D+'Textures/Clothing_%s/T_Counselor_Male_Nerd_Body_%s_Mask'%(v,v)): return K+('.T_Counselor_Male_Nerd_Body_Default_Mask' if '.' in s else '')
            return s
        q='Blueprints/ClothingData/Nerd/%s/Nerd_%s_Outfit'%(t,t); k=troca_nomes(CT+q,M+q,f); print(t,k,[x.split('/')[-1] for x in A(M+q).names if 'Meshes' in x or 'Mask' in x])
    for q in('Top','Shoes'):                         # as 3 cores do traje do desenho sao iguais
        for i in(2,3):
            a='MI_Nerd_Halloween_%s_Var01'%q; b=a[:-1]+str(i); k=troca_nomes(CT+N+'Clothing_Halloween/'+a,M+N+'Clothing_Halloween/'+b,lambda s:s.replace(a,b) if s.endswith(a) else s); assert k==2,k
    print(len(L),'materiais')
