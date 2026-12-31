# grava a skin no traje "Halloween"
from sk2 import *; from grava import troca; import shutil
R=pickle.load(open(P+'out/skin2.pkl','rb')); L=[{k:v for k,v in V.items() if k!='orig'} for V in R[:8]]; A_,B_,G,PT,T,CB,RA,BG=L
D='Characters/Counselors/Nerd/'; O=P+'CT/'+D; S=P+'mod/'+D; H='Meshes/Clothing_Halloween/Nerd_Clothing_Halloween'
def grava(n,partes): m=SKM(O+n); troca(m,partes,S+n,MT.pose if len(m.pose)==len(MT.pose) else None); r=SKM(S+n); print(n,[x[0] for x in r.mats],r.lods[0]['nv'],sum(s['nt'] for s in r.lods[0]['sec']),'sobra',r.e['size']-(r.end-r.base))
grava(H,[(0,junta(A_,B_,G)),(1,junta(PT,T,CB,RA,BG))])
def furo(V): p=V['pos'][V['t']].mean(1); return corta(V,~((np.hypot(p[:,0],p[:,2]-121)<6.8)))
grava(H+'_Dismemberment_HeartPunch',[(0,junta(furo(A_),furo(B_),furo(G))),(1,junta(PT,T,CB,RA,BG))])
m=SKM(O+H+'_Dismemberment_Leg_L'); nb=[b for b,_ in m.bones]; print(nb); L0=SKM(P+'C/Tough/Meshes/Clothing_Default/Tough_Clothing_Default_Dismemberment_Leg_L').lods[0]['pos']; print('perna ref',L0.min(0),L0.max(0))
def perna(V):
    p=V['pos'][V['t']].mean(1); V=corta(V,(p[:,2]<46)&(p[:,0]>0)); mp=np.zeros(67,int)
    for i,(b,q) in enumerate(MT.bones):
        k=i
        while MT.bones[k][0] not in nb and k>0: k=MT.bones[k][1]
        mp[i]=nb.index(MT.bones[k][0]) if MT.bones[k][0] in nb else 0
    V['gb']=np.where(V['bw']>0,mp[V['gb']],0).astype('u1'); return V
print(m.mats); grava(H+'_Dismemberment_Leg_L',[(0,perna(PT)),(1,perna(T))] if len(m.mats)>1 else [(0,junta(perna(PT),perna(T)))])
def tx(n,im):
    t=Tex(O+'Textures/Clothing_Halloween/'+n); im=np.asarray(Image.open(P+'out/'+im+'.png').convert('RGBA').resize((t.m[0][3],t.m[0][4]),Image.LANCZOS)); t.put(im); t.salva(S+'Textures/Clothing_Halloween/'+n)
X='T_Counselor_Male_Nerd_Clothing_Halloween_'
for n in('D','N'): tx(X+n,'skin2_'+n)
from trajes import troca_nomes; from ua import A
a='/Game/'+D+'Textures/T_Nerd_Clothes_RMA'; b='/Game/'+D+'Textures/Clothing_Halloween/'+X+'RMA'; src=O+'Textures/T_Nerd_Clothes_RMA'; dst=S+'Textures/Clothing_Halloween/'+X+'RMA'
k=troca_nomes(src,dst,lambda s:b if s==a else X+'RMA' if s=='T_Nerd_Clothes_RMA' else s); print('rma',k); shutil.copy(src+'.ubulk',dst+'.ubulk'); t=Tex(dst); im=np.asarray(Image.open(P+'out/skin2_RMA.png').convert('RGBA')); print(t.fmt,t.m[0]); t.put(np.asarray(Image.fromarray(im).resize((t.m[0][3],)*2,Image.LANCZOS))); t.salva(dst)
tx('T_Counselor_Male_Nerd_Body_Halloween_Mask','skin2_mask'); print('ok')
