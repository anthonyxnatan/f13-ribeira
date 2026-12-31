# grava os quatro amigos nos arquivos do jogo
from gb import *; from grava import troca; from ua import A; from tex import Tex; from trajes import troca_nomes; import shutil,re,glob
from monta import secao; H51=GT[51]; Hr,Ht=H51[:3,:3],H51[:3,3]; TG=P+'C/Tough/'; S0=P+'am/mod/'
BT=P+'C/'; R1='Meshes/Body/'; NI='/Game/Characters/Counselors/Nerd/'
TXC=dict(Stoner='Textures/Clothing_Default/T_Counselor_Male_Stoner_Clothing_Default_01_',Jock='Textures/T_Jock_Counselor_Clothes_',Shelly='Textures/Clothing_Default/T_Shelly_Counselor_Clothing_Default_',Tough='Textures/T_Tough_Guy_Clothes_',Prep='Textures/T_Prep_Guy_Clothes_',Head='Textures/T_Head_Counselor_Clothes_')
TXB=dict(Stoner=('Textures/Body/T_Counselor_Male_Stoner_Face_D','Textures/Body/T_Counselor_Male_Stoner_Body_D','Textures/Body/T_Counselor_Male_Stoner_Body_N','Textures/Body/T_Counselor_Male_Stoner_Body_RSA'),Jock=('Textures/T_Jock_Counselor_Face_D','Textures/Body/T_Counselor_Male_Jock_Body_D','Textures/T_Jock_Counselor_Body_N','Textures/T_Jock_Counselor_Body_RMA'),Shelly=('Textures/Body/T_Shelly_Counselor_Face_D','Textures/Body/T_Shelly_Counselor_Body_D','Textures/Body/T_Shelly_Counselor_Body_N','Textures/Body/T_Shelly_Counselor_Body_RMA'),Tough=('Textures/T_Tough_Guy_Face_D','Textures/Body/T_Counselor_Male_Tough_Body_D','Textures/T_Tough_Guy_Body_N','Textures/T_Tough_Guy_Body_RMA'),Prep=('Textures/T_Prep_Guy_Face_D','Textures/Body/T_Counselor_Male_Prep_Body_D','Textures/T_Prep_Guy_Body_N','Textures/T_Prep_Guy_Body_RMA'),Head=('Textures/T_Head_Counselor_Face_D','Textures/Body/T_Counselor_Male_Head_Body_D','Textures/T_Head_Counselor_Body_N','Textures/T_Head_Counselor_Body_RMA'))
MAT=dict(Stoner=('Materials/Body/MI_Stoner_Guy_Face_Inst','Materials/Body/MI_Stoner_Guy_Body_Inst','Materials/Body/MI_Stoner_Guy_Eye_Inst'),Jock=('Materials/M_Jock_Face_Inst','Materials/M_Jock_Body_Inst','Materials/M_Jock_Eye_Inst'),Shelly=('Materials/Body/M_Shelly_Face_Inst','Materials/Body/MI_Shelly_Guy_Body_Inst','Materials/Body/M_Shelly_Eye_Inst'),Tough=('Materials/M_Tough_Guy_Face_Inst','Materials/M_Tough_Guy_Body_Inst','Materials/M_Tough_Guy_Eye_Inst'),Prep=('Materials/M_Prep_Face_Inst','Materials/M_Prep_Body_Inst','Materials/M_Prep_Eye_Inst'),Head=('Materials/M_Head_Face_Inst','Materials/M_Head_Body_Inst','Materials/M_Head_Eye_Inst'))
def renomeia(src,dst,pares):                         # copia um arquivo do jogo com outro nome/caminho
    f=lambda s:next((s.replace(a,b) for a,b in pares if s==a or s.startswith(a+'.')),s); return troca_nomes(src,dst,f)
def como(v): return S0+CFGV[v]+'/Characters/Counselors/'+v+'/'
CFGV={c['vaga']:c['nome'] for c in CFG.values()}
def novo_tx(molde,v,dest,im,geral=None):             # textura nova a partir de um molde do Nerd
    base=(geral or como(v))+dest; src=BT+'Nerd/'+molde; pn=lambda p:p.split('/')[-1]; pg='/Game/'+('Characters/Counselors/'+v+'/' if geral is None else '')+dest; k=renomeia(src,base,[(NI+molde,pg),(pn(molde),pn(dest))]); assert k==2,(dest,k)
    if os.path.exists(src+'.ubulk'): shutil.copy(src+'.ubulk',base+'.ubulk')
    t=Tex(base); w,h=t.m[0][3:5]; im=np.asarray(im); im=np.dstack([im,np.full(im.shape[:2],255,'u1')]) if im.shape[2]==3 else im
    if im.shape[:2]!=(h,w): im=np.asarray(Image.fromarray(im).resize((w,h),Image.LANCZOS))
    t.put(im); t.salva(base)
def mi(molde,v,dest,trocas,dono='Nerd'):
    pn=lambda p:p.split('/')[-1]; O='/Game/Characters/Counselors/'+dono+'/'; X='/Game/Characters/Counselors/'+v+'/'; pr=[(O+molde,X+dest),(pn(molde),pn(dest))]
    for a,b in trocas: pr+=[(O+a,X+b),(pn(a),pn(b))]
    renomeia(BT+dono+'/'+molde,como(v)+dest,pr)
KEY=[('lowerlid','lowerlid'),('shadow','shadow'),('iris','iris'),('eye_inst','eye_inst'),('lash','cilio'),('hair','cilio'),('gorecap','gore'),('body_inst','corpo'),('face_inst','face'),('refractive','iris')]
tipo=lambda n:next((b for a,b in KEY if a in n.lower()),'?')
def pele(n,mesh_o,mesh_d,face,morph=False):
    c=CFG[n]; v=c['vaga']; a,m=SKM(TG+mesh_o),SKM(BT+v+'/'+mesh_d)
    if [b for b,_ in a.bones]!=[b for b,_ in m.bones]:   # peca do Jock com menos ossos: parte da peca do Adam com os nomes trocados
        O,X='/Game/Characters/Counselors/Tough/',f'/Game/Characters/Counselors/{v}/'; pn=lambda p:p.split('/')[-1]; mb='Materials/M_Tough_Guy_Body_Inst'; tmp='/tmp/base_'+pn(mesh_d)
        print('  base do Adam em',pn(mesh_d),renomeia(TG+mesh_o,tmp,[(O+mesh_o,X+mesh_d),(pn(mesh_o),pn(mesh_d)),(O+mb,X+MAT[v][1]),(pn(mb),pn(MAT[v][1]))])); m=SKM(tmp)
    AS=np.load(P+'am/assa_caio.npz')['d'] if n=='caio' and mesh_o.endswith('Tough_Face') and not os.environ.get('MAID') and os.path.exists(P+'am/assa_caio.npz') else None
    L=a.lods[0]; al=[tipo(x[0]) for x in m.mats]; K=HH[n].K; g={}; gd=c['gordo']; ordem=[]; nb=[b for b,_ in a.bones]; assert nb==[b for b,_ in m.bones],mesh_d; mp=np.array([JA.get(b,0) for b in nb]) if not face else None
    for s_ in L['sec']:
        V=secao(L,s_); tp=tipo(a.mats[s_['mat']][0]); some=False
        if tp not in al:
            alt={'corpo':'face','face':'corpo'}.get(tp)
            if alt in al: tp=alt
            else: some=True; tp='lowerlid' if 'lowerlid' in al else al[0]
        k=al.index(tp); w=V['pos']@Hr.T+Ht if face else V['pos']
        if some: q=np.tile([[.05,-1.,150.]],(len(w),1))
        elif tipo(a.mats[s_['mat']][0]) in('eye_inst','iris'): q=w+0
        elif face and getattr(K,'musc',0):               # pescoco a mostra: rosto deforma com os mesmos pesos do corpo
            i_=cKDTree(K.B['pos']).query(w)[1]; q=forma(dict(pos=w,gb=K.B['gb'][i_],bw=K.B['bw'][i_]),gd,K); q=q-nz((q-[.05,-1.5,0])*[1,1,0])*(.30*sm(-w[:,2],-141.5,-137.5))[:,None]
        elif face: q=forma(dict(pos=w,gb=np.full((len(w),1),JA['head']),bw=np.ones((len(w),1))),gd,K)
        else: q=forma(dict(pos=w,gb=mp[V['gb']],bw=V['bw']),gd,K)
        if AS is not None and not some and tipo(a.mats[s_['mat']][0]) not in('eye_inst','iris'): q=q+AS[s_['v0']:s_['v0']+s_['nv']]@Hr.T
        if some: V['pos']=(q-Ht)@Hr if face else q
        elif not np.allclose(q,w): V=RP_move(V,(q-Ht)@Hr if face else q)
        g[k]=junta(g[k],V) if k in g else V; ordem.append(k)
    od=list(dict.fromkeys(ordem)); ex={}
    if morph:
        # indices das expressoes seguem a ordem dos vertices originais
        vd=np.concatenate([np.arange(s_['v0'],s_['v0']+s_['nv']) for k in od for s_,kk in zip(L['sec'],ordem) if kk==k]); inv=np.empty(L['nv'],int); inv[vd]=np.arange(L['nv']); igual=(inv==np.arange(L['nv'])).all(); eb={e['name']:e for e in a.a.exp if e['name']!=a.e['name']}; me=min(eb.values(),key=lambda e:e['size'])
        for e in m.a.exp:
            if e['name']==m.e['name']: continue
            o=eb.get({'Smile':'Happy','A':'AI'}.get(e['name'],e['name'])) or eb.get(e['name']) or eb.get(e['name']+'s') or eb.get(e['name'].rstrip('s')) or me; pre=bytes(m.a.x[e['off']-m.a.hs:e['off']-m.a.hs+37]); q=bytearray(a.a.x[o['off']-a.a.hs+37:o['off']-a.a.hs+o['size']]); ex[e['name']]=pre+(bytes(q) if igual else reindexa(q,inv,L['nv']))
        print('  expressoes',len(ex),'ordem igual',igual)
    pts=[(k,g[k]) for k in od]; troca(m,pts,como(v)+mesh_d,(SKM(BT+'Prep/'+R1+'Prep_Face').pose if v=='Stoner' else None) if face else a.pose,ex)            # rosto: fica com os ossos da vaga (cada uma tem a sua animacao)
    r=SKM(como(v)+mesh_d); assert r.e['size']-(r.end-r.base)==m.e['size']-(m.end-m.base)
def reindexa(q,inv,nv):
    """MorphTarget (UE 4.18): por LOD, numero de vertices + [posicao 12, tangente 12, indice u32]"""
    for o in range(0,40):
        n=struct_u(q,o)
        if 0<n<=nv and o+4+28*n<=len(q):
            ix=[struct_u(q,o+4+28*j+24) for j in range(n)]
            if max(ix)<nv and len(set(ix))==n: break
    else: raise Exception('morph')
    rec=[(int(inv[ix[j]]),bytes(q[o+4+28*j:o+28+28*j])) for j in range(n)]; rec.sort(); b=b''.join(r+i.to_bytes(4,'little') for i,r in rec); q[o+4:o+4+28*n]=b; return bytes(q)
struct_u=lambda b,o:int.from_bytes(b[o:o+4],'little')
from roupa import move as RP_move
def partes(R): return R['camisa'],R['pt'],R.get('te'),R['ac']
def remapa(V,nb):
    mp=np.zeros(67,int)
    for i,(b,q) in enumerate(MT.bones):
        k=i
        while MT.bones[k][0] not in nb and k>0: k=MT.bones[k][1]
        mp[i]=nb.index(MT.bones[k][0]) if MT.bones[k][0] in nb else 0
    V=dict(V); V['gb']=np.where(V['bw']>0,mp[V['gb']],0).astype('u1'); return V
def roupa(n,R,pasta,pre):
    v=CFG[n]['vaga']; D=BT+v+'/Meshes/'+pasta+'/'; S=como(v)+'Meshes/'+pasta+'/'; tz=lambda V:J_(tangente(dict(V))); cam=tz(R['camisa']); pt=tz(R['pt']); te=[tz(R['te'])] if 'te' in R else []; ac=[tz(a) for a in R['ac']]; gola=ac[0]; resto=ac[1:]
    def poe(nome,A_,B_,C_):                          # camisa / calca / calcado+acessorios
        if not os.path.exists(D+nome+'.uasset'): print('  (sem',nome,')'); return
        m=SKM(D+nome); nm=[x[0].lower() for x in m.mats]; f=lambda *ks:next((i for i,x in enumerate(nm) if any(k in x for k in ks)),0); g={}
        for V,k in((A_,f('shirt','top')),(B_,f('pants','shorts','bottom')),(C_,f('shoes','boots','pants'))):
            V=[x for x in V if x is not None and len(x['t'])]
            if V: V=junta(*V); g[k]=junta(g[k],V) if k in g else V
        if not g: print('  vazio',nome); V=corta(cam,slice(0,1)); V['pos']=V['pos']*0+V['pos'].mean(0); g[0]=V
        nb=[b for b,_ in m.bones]; full=len(nb)==67; 
        if nb!=[b for b,_ in MT.bones]: g={k:remapa(V,nb) for k,V in g.items()}
        ref=None
        if full: ref=MT.pose
        else:
            for q in('Arm_L','Arm_R','Leg_L'):
                if q in nome: T_=SKM(TG+'Meshes/Clothing_Default/Tough_Clothing_Default_Dismemberment_'+q); ref=T_.pose if [b for b,_ in T_.bones]==nb else None
        troca(m,sorted(g.items()),S+nome,ref); r=SKM(S+nome); print('  ',nome,r.lods[0]['nv'],sum(s['nt'] for s in r.lods[0]['sec']))
    furo=lambda V:corta(V,~(np.hypot(V['pos'][V['t']].mean(1)[:,0],V['pos'][V['t']].mean(1)[:,2]-121)<6.8)); ladoL=np.sign(seg('lowerarm_l')[1][0])
    def bra(V,s): p=V['pos'][V['t']].mean(1); return corta(V,(p[:,0]*s>21)&(p[:,2]>94))
    def per(V): p=V['pos'][V['t']].mean(1); return corta(V,(p[:,2]<46.5)&(p[:,0]>0))
    poe(pre,[cam,gola],[pt],te+resto)
    for h in('_HeartPunch','_Dismemberment_HeartPunch'):
        if os.path.exists(D+pre+h+'.uasset'): poe(pre+h,[furo(cam),gola],[pt],te+resto)
    poe(pre+'_Dismemberment_Arm_L',[bra(cam,ladoL)],[],[]); poe(pre+'_Dismemberment_Arm_R',[bra(cam,-ladoL)],[],[]); poe(pre+'_Dismemberment_Leg_L',[],[per(pt)],[per(x) for x in te+([resto[-1]] if n=='cau' or len(resto)>3 else [])])
def some_cabelo(v,nome):
    m=SKM(BT+v+'/'+R1+nome); L=m.lods[0]; V=secao(L,L['sec'][0]); i=slice(0,3); V={k:(x[i] if k!='t' else np.array([[0,1,2]])) for k,x in V.items()}; b=V['gb'][0,0]; V['gb']=np.zeros_like(V['gb'])+b; V['bw']=np.zeros_like(V['bw']); V['bw'][:,0]=255; V['pos']=V['pos'].mean(0)*0+np.array([[1.,0,0],[1,.01,0],[1,0,.01]]) if len(m.bones)>10 else np.array([[1.,0,0],[1,.01,0],[1,0,.01]]); troca(m,[(0,V)],como(v)+R1+nome); SKM(como(v)+R1+nome)
skin_cau=lambda:os.path.exists(P+'am/tr_cau1.pkl')
def onca_cau():                                      # a Shelly so tem 1 traje: o de praia do Jock passa a ser do Cau (macacao de oncinha)
    v='Jock'; antes=CFGV[v]; CFGV[v]='Cau Whale'; vc=CFG['cau']['vaga']
    try:
        hb='Textures/Clothing_SwimWear/T_Counselor_Male_Jock_Clothing_SwimWear_'; o=P+'am/tex_cau1_'; im=lambda x:np.asarray(Image.open(o+x+'.png').convert('RGB')); novo_tx('Textures/T_Nerd_Clothes_D',v,hb+'D',im('D')); novo_tx('Textures/T_Nerd_Body_N',v,hb+'N',im('N')); novo_tx('Textures/T_Nerd_Clothes_RMA',v,hb+'RMA',im('R')); novo_tx('Textures/Clothing_Default/T_Counselor_Male_Nerd_Body_Default_Mask',v,'Textures/Clothing_SwimWear/T_Counselor_Male_Jock_Body_SwimWear_Mask',im('M'))
        for q in('Shirt','Shorts'):
            for i in(1,2,3): mi('Materials/Clothing_Default/MI_Nerd_Default_Shirt_Var01',v,f'Materials/Clothing_SwimWear/MI_Jock_Swimwear_{q}_Var0{i}',[('Textures/T_Nerd_Clothes_'+x,hb+x) for x in('D','N','RMA')])
        CFG['cau']['vaga']=v; roupa('cau',pickle.load(open(P+'am/tr_cau1.pkl','rb')),'Clothing_SwimWear','Jock_Clothing_SwimWear')
        J='/Game/Characters/Counselors/Jock/Jock_Counselor'; H_='/Game/Characters/Counselors/Shelly/Shelly_Counselor'; bp='Blueprints/ClothingData/Jock/Swimwear/Jock_Swimwear_Outfit'; print('  traje de oncinha',renomeia(P+'CT/'+bp,S0+'Cau Whale/'+bp,[(J+'.Jock_Counselor_C',H_+'.Shelly_Counselor_C'),(J,H_)]),[x for x in A(S0+'Cau Whale/'+bp).names if '_Counselor' in x])
    finally: CFGV[v]=antes; CFG['cau']['vaga']=vc
def faz(n):
    c=CFG[n]; v=c['vaga']; print('==',c['nome'],v); z=np.load(P+f'am/pele_{n}.npz'); fD,bD,bN,bR=TXB[v]
    novo_tx('Textures/T_Nerd_Face_D',v,fD,z['face']); novo_tx('Textures/Body/T_Counselor_Male_Nerd_Body_D',v,bD,z['body']); novo_tx('Textures/T_Nerd_Body_N',v,bN,z['n']); novo_tx('Textures/T_Nerd_Clothes_RMA',v,bR,Tex(TG+'Textures/T_Tough_Guy_Body_RMA').img())
    mf,mb,me=MAT[v]; mi('Materials/M_Nerd_Face_Inst',v,mf,[('Textures/T_Nerd_Body_N',bN),('Textures/T_Nerd_Body_RMA',bR),('Textures/T_Nerd_Face_D',fD)]); mi('Materials/M_Nerd_Body_Inst',v,mb,[('Textures/T_Nerd_Body_N',bN),('Textures/T_Nerd_Body_RMA',bR),('Textures/Body/T_Counselor_Male_Nerd_Body_D',bD)])
    # olhos castanhos: textura unica na pasta do Tough, usada pelos quatro
    if v=='Tough': t=Tex(TG+'Textures/T_Tough_Guy_Eye_D'); w,h=t.m[0][3:5]; t.put(np.asarray(Image.open(P+'dv/olho_D.png').convert('RGBA').resize((w,h),Image.LANCZOS))); t.salva(como(v)+'Textures/T_Tough_Guy_Eye_D')
    else: X='/Game/Characters/Counselors/'+v+'/'+me; renomeia(TG+'Materials/M_Tough_Guy_Eye_Inst',como(v)+me,[('/Game/Characters/Counselors/Tough/Materials/M_Tough_Guy_Eye_Inst',X),('M_Tough_Guy_Eye_Inst',X.split('/')[-1])])
    pele(n,R1+'Tough_Body',R1+v+'_Body',0); pele(n,R1+'Tough_Face',R1+v+'_Face',1,True); pele(n,R1+'Tough_Body_HeartPunch',R1+v+'_Body_HeartPunch',0); pele(n,R1+'Tough_Jawrip',R1+v+'_Jawrip',1)
    for x in('Arm_L','Arm_R','Leg_L'): pele(n,R1+'Tough_Body_Dismemberment_'+x,R1+v+'_Body_Dismemberment_'+x,0)
    some_cabelo(v,{'Stoner':'Stoner_Hair','Shelly':'Shelly_Hair_SM','Tough':'Tough_Hair','Jock':'Jock_Hair','Prep':'Prep_Hair','Head':'Head_Hair_SM'}[v])
    def tecido(k,base,mk):
        o=P+f'am/tex_{k}_'; im=lambda x:np.asarray(Image.open(o+x+'.png').convert('RGB')); novo_tx('Textures/T_Nerd_Clothes_D',v,base+'D',im('D')); novo_tx('Textures/T_Nerd_Body_N',v,base+'N',im('N')); novo_tx('Textures/T_Nerd_Clothes_RMA',v,base+'RMA',im('R')); novo_tx('Textures/Clothing_Default/T_Counselor_Male_Nerd_Body_Default_Mask',v,mk,im('M'))
    M0='Materials/Clothing_Default/MI_Nerd_Default_Shirt_Var01'; tr=lambda b:[('Textures/T_Nerd_Clothes_'+x,b+x) for x in('D','N','RMA')]
    tecido(n+'0',TXC[v],f'Textures/Clothing_Default/T_Counselor_Male_{v}_Body_Default_Mask'); vs=['Var%02d'%i for i in range(1,(7 if v in('Shelly','Stoner') else 13))]+([] if v in('Shelly','Stoner') else ['BackerVar01','BackerVar02','BackerVar03','BoxVar01'])
    for q in('Shirt','Pants','Shoes'):
        for i in vs: mi(M0,v,f'Materials/Clothing_Default/MI_{v}_Default_{q}_{i}',tr(TXC[v]))
    R=pickle.load(open(P+f'am/tr_{n}0.pkl','rb')); roupa(n,R,'Clothing_Default',v+'_Clothing_Default')
    if v=='Head': mi(M0,v,'Materials/Clothing_Default/MI_Head_Default_Jewlery',tr(TXC[v]))
    skin=os.path.exists(P+f'am/tr_{n}1.pkl') and n!='cau'; hal={'Jock':('Top','Shoes'),'Prep':('Pants','Shirt'),'Head':('Shirt','Shorts','Boots'),'Tough':('Top','Bottom','Boots'),'Shelly':(),'Stoner':('Shirt',)}[v]; swi={'Jock':[],'Prep':[('Clothing_SwimWear','Suit')],'Head':[('Clothing_SwimWear','Suit')],'Tough':[('Clothing_SwimWear','Shirt'),('Clothing_SwimWear','Shorts')],'Shelly':[],'Stoner':[]}[v]; hb=f'Textures/Clothing_Halloween/T_Counselor_Male_{v}_Clothing_Halloween_'
    if skin: tecido(n+'1',hb,f'Textures/Clothing_Halloween/T_Counselor_Male_{v}_'+('Clothing_' if v=='Jock' else '')+'Body_Halloween_Mask'); roupa(n,pickle.load(open(P+f'am/tr_{n}1.pkl','rb')),'Clothing_Halloween',v+'_Clothing_Halloween')
    for q in hal:
        for i in(1,2,3): mi(M0,v,f'Materials/Clothing_Halloween/MI_{v}_Halloween_{q}_Var0{i}',tr(hb if skin else TXC[v]))
    for pa,q in swi:
        for i in(1,2,3): mi(M0,v,f'Materials/{pa}/MI_{v}_Swimwear_{q}_Var0{i}',tr(TXC[v]))
    if n=='cau' and skin_cau(): onca_cau()
    # trajes sem skin propria usam a roupa padrao
    for t,vis in(('Halloween','Halloween'),('Swimwear','SwimWear')):
        bp=f'Blueprints/ClothingData/{v}/{t}/{v}_{t}_Outfit'
        if (t=='Halloween' and skin) or (v=='Jock' and t=='Swimwear') or not os.path.exists(P+'CT/'+bp+'.uasset'): continue
        G='/Game/Characters/Counselors/'+v+'/'
        def f(s):
            a=G+f'Meshes/Clothing_{vis}/'
            if s.startswith(a): return s.replace(a,G+'Meshes/Clothing_Default/').replace(f'{v}_Clothing_{vis}',f'{v}_Clothing_Default').replace('Dismemberment_HeartPunch','HeartPunch')
            m=re.match(re.escape(G)+r'Textures/Clothing_[Ss]?[A-Za-z]+/T_Counselor_Male_'+v+'_(?:Clothing_)?Body_'+vis+r'_Mask(\..*)?$',s)
            if m: k=f'T_Counselor_Male_{v}_Body_Default_Mask'; return G+'Textures/Clothing_Default/'+k+('.'+k if m.group(1) else '')
            return s
        k=troca_nomes(P+'CT/'+bp,S0+c['nome']+'/'+bp,f); print('  traje',t,k)
HH={}
if __name__=='__main__':
    for n in(sys.argv[1:] or CFG): HH[n]=Cabeca(n); faz(n)
