# bonecos inteiricos usados na cutscene de entrada (Counselor_Male_X) = corpo + roupa padrao do amigo; expressoes sem par no molde
import sys,os,glob,struct; sys.path.insert(0,'/home/claude/roinha')
import numpy as np
from posa import UP,MOD; from skm import SKM; from tex import Tex; from ua import A; from grava import troca,exporta; from monta import secao; from PIL import Image
CB='Characters/Counselors/'; ADAM=Tex(UP+CB+'Tough/Textures/Body/T_Counselor_Male_Tough_Body_Mask').img()[...,0]
Q=dict(Prep=('Caio Limpurb','Textures/T_Prep_Guy_Body_D'),Jock=('Toni Troll','Textures/T_Jock_Counselor_Body_D'),Nerd=('Professor Roinha','Textures/T_Nerd_Body_D'),Head=('Son of Binha','Textures/T_Head_Counselor_Body_D'),Tough=('GusGus','Textures/T_Tough_Guy_Body_D'),Shelly=('Cau Whale','Textures/Clothing_Default/T_Counselor_Male_Shelly_Body_Default_Merged_D'))
PELE=dict(Shelly='Textures/Body/T_Shelly_Counselor_Body_D')
def mascara(D,v):
    m=Tex(D+f'Textures/Clothing_Default/T_Counselor_Male_{v}_Body_Default_Mask').img()[...,0]; r=lambda x:np.asarray(Image.fromarray(x).resize((2048,2048),Image.BILINEAR)); return np.minimum(r(m),r(ADAM))
def textura(v):
    n,tx=Q[v]; D=f'{MOD}{n}/Content/{CB}{v}/'; pl=Tex(D+PELE.get(v,f'Textures/Body/T_Counselor_Male_{v}_Body_D')).img()[...,:3]; M=mascara(D,v)
    t=Tex(UP+CB+v+'/'+tx) if v!='Nerd' else Tex(D+tx); w,h=t.m[0][3:5]; assert t.fmt=='PF_DXT5'
    im=np.dstack([np.asarray(Image.fromarray(pl).resize((w,h),Image.LANCZOS)),np.asarray(Image.fromarray(M).resize((w,h)))]); t.put(im); t.salva(D+tx); r=Tex(D+tx).img(); print('textura',v,(w,h),'erro cor',np.abs(r[...,:3].astype(int)-im[...,:3]).mean().round(1),'alfa',r[...,3].mean().round(1),im[...,3].mean().round(1)); return M
def boneco(v,M):
    n,_=Q[v]; D=f'{MOD}{n}/Content/{CB}{v}/'; b=SKM(D+f'Meshes/Body/{v}_Body'); c=SKM(D+f'Meshes/Clothing_Default/{v}_Clothing_Default'); p=f'Mesh/Skeletal/Counselor_Male_{v}'; o=SKM(UP+CB+v+'/'+p)
    nb=[x for x,_ in o.bones]; assert nb==[x for x,_ in b.bones]==[x for x,_ in c.bones] and np.allclose(b.pose,c.pose,atol=1e-3)
    L=b.lods[0]; pts=[]; assert len(L['sec'])==1 and 'Body_Masked' in o.mats[0][0]; V=secao(L,L['sec'][0]); uv=V['uv'][:,0]; T=V['t']; am=lambda u:M[np.clip((u[:,1]%1*2048).astype(int),0,2047),np.clip((u[:,0]%1*2048).astype(int),0,2047)]
    bar=[(1,0,0),(0,1,0),(0,0,1),(.33,.33,.34),(.5,.5,0),(0,.5,.5),(.5,0,.5)]; vis=np.max([am(sum(k*uv[T[:,j]] for j,k in enumerate(q))) for q in bar],0)>40      # tira so o que esta todo escondido; a borda fica com a transparencia
    T=T[vis]; u,i=np.unique(T,return_inverse=True); V={k:(x[u] if k!='t' else i.reshape(-1,3)) for k,x in V.items()}; pts.append((0,V)); R=c.lods[0]
    for s in R['sec']: k=1+min(s['mat'],len(o.mats)-2); assert 'Clothes' in o.mats[k][0]; pts.append((k,secao(R,s)))
    ks=[k for k,_ in pts]; assert len(set(ks))==len(ks),ks; troca(o,pts,D+p,b.pose); r=SKM(D+p); assert r.e['size']-(r.end-r.base)==o.e['size']-(o.end-o.base) and np.allclose(r.pose,b.pose); print('boneco',v,n,'corpo',len(T),'de',len(vis),'total',r.lods[0]['nv'],[(r.mats[s['mat']][0],s['nt']) for s in r.lods[0]['sec']])
def expressoes(v):
    """Concept e uma forma so do original: zerada. A = mesma boca de AI"""
    p=f'{MOD}{Q[v][0]}/Content/{CB}{v}/Meshes/Body/{v}_Face'; a=A(p); E={e['name']:e for e in a.exp}; por={}; dd=lambda e:bytes(a.x[e['off']-a.hs:e['off']-a.hs+e['size']])
    if 'Concept' in E:
        q=bytearray(dd(E['Concept'])); n=(len(q)-55)//28; assert len(q)==55+28*n and q[43:47]==b'\1\0\0\0'       # 43: LODs, 47: quantos vertices, 28 bytes cada, 4 finais
        q[47:51]=n.to_bytes(4,'little')
        for j in range(n): q[51+28*j:51+28*j+24]=bytes(24)
        por['Concept']=bytes(q)
    if 'A' in E and 'AI' not in E:
        t=A(f'{MOD}GusGus/Content/{CB}Tough/Meshes/Body/Tough_Face'); e=[e for e in t.exp if e['name']=='AI'][0]; por['A']=dd(E['A'])[:37]+bytes(t.x[e['off']-t.hs+37:e['off']-t.hs+e['size']])
    if por: exporta(a,por,p); r=A(p); print('expressoes',v,{e['name']:e['size'] for e in r.exp if e['name'] in por})
def olhos_caio():
    """some com o risco escuro sob os olhos (a foto tem o olho apertado pelo sorriso) e tira o cinza dos dentes de baixo"""
    import cv2; f=np.load('/home/claude/roinha/am/pele_caio.npz')['face'][...,:3].copy(); assert f.shape[0]==2048
    lum=f.mean(2); Y,X=np.mgrid[:2048,:2048]; base=cv2.GaussianBlur(cv2.medianBlur(f,41).astype('f4'),(0,0),6).mean(2)
    m=np.zeros((2048,2048),bool)
    for x0,x1,y0,y1 in((446,508,300,321),(594,650,302,321)): m|=(X>=x0)&(X<=x1)&(Y>=y0)&(Y<=y1)
    k=cv2.dilate((m&(lum<base*.93)).astype('u1'),np.ones((5,5),'u1')); g=cv2.inpaint(f,k,7,cv2.INPAINT_TELEA); a=cv2.GaussianBlur(k.astype('f4'),(0,0),1.5)[...,None]; f=(g*a+f*(1-a)).astype('u1') if 1 else g
    d=(X>1480)&(X<1820)&(Y>1690)&(Y<1775)&(lum>62)&(np.ptp(f.astype(int),2)<40); f=np.where(d[...,None],np.clip(f*np.array([1.38,1.33,1.2]),0,225),f).astype('u1')
    q=MOD+'Caio Limpurb/Content/'+CB+'Prep/Textures/T_Prep_Guy_Face_D'; t=Tex(q); o=t.img(); o[...,:3]=f; t.put(o); t.salva(q); print('olhos do Caio',int(k.sum()),'dentes',int(d.sum()))
if __name__=='__main__':
    olhos_caio()
    for v in Q:
        M=textura(v)
        if v!='Shelly': boneco(v,M)
        expressoes(v)
