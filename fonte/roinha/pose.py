# render final lendo os arquivos JA no formato do jogo, com os bracos abaixados pelos ossos (prova dos pesos)
from cyc import *
import struct,cabeca as K; from skm import SKM; from tex import Tex; from ua import A; from PIL import Image; import roupa as RP, os
S='/home/claude/roinha/mod/Characters/Counselors/Nerd/'; os.makedirs('/tmp/tx',exist_ok=True)
def t(n): im=Tex(S+'Textures/'+n).img(); p='/tmp/tx/'+n.split('/')[-1]+'.png'; Image.fromarray(im[...,:3]).save(p); return p
def cena(hw=False):
    limpa(); r=mat('r',t('T_Nerd_Clothes_D'),t('T_Nerd_Clothes_N'),t('T_Nerd_Clothes_RMA')); f=mat('f',t('T_Nerd_Face_D'),t('T_Nerd_Body_N'),rough=.5); b=mat('b',t('Body/T_Counselor_Male_Nerd_Body_D'),t('T_Nerd_Body_N'),rough=.5,alpha=t('Clothing_Halloween/T_Counselor_Male_Nerd_Body_Halloween_Mask' if hw else 'Clothing_Default/T_Counselor_Male_Nerd_Body_Default_Mask')); ey=mat('e',t('T_Nerd_Eye_D'),rough=.1)
    rh=mat('rh',*[t('Clothing_Halloween/T_Counselor_Male_Nerd_Clothing_Halloween_'+x) for x in('D','N','RMA')]) if hw else r; C=SKM(S+('Meshes/Clothing_Halloween/Nerd_Clothing_Halloween' if hw else 'Meshes/Clothing_Default/Nerd_Clothing_Default')); G=RP.globais(C); nm=[n for n,_ in C.bones]; par=[p for _,p in C.bones]
    def rot(ax,g): 
        a=math.radians(g); u=np.array(ax,float); k=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+math.sin(a)*k+(1-math.cos(a))*k@k
    Q={i:np.eye(4) for i in range(len(nm))}
    def gira(o,R):
        i=nm.index(o); M=np.eye(4); c=(Q[i]@G[i])[:3,3]; M[:3,:3]=R; M[:3,3]=c-R@c
        fil={i}; 
        for k in range(i+1,len(nm)):
            if par[k] in fil: fil.add(k)
        for k in fil: Q[k]=M@Q[k]
    for l,s in(('l',1),('r',-1)):
        sx=np.sign(G[nm.index('hand_'+l)][0,3]); gira('upperarm_'+l,rot([0,1,0],sx*42)); gira('lowerarm_'+l,rot([1,0,0],14))
    QQ=np.array([Q[i] for i in range(len(nm))])
    def sk(L): W=L['bw']/255.; Tm=(QQ[L['gb']]*W[...,None,None]).sum(1); L['pos']=((Tm[:,:3,:3]@L['pos'][...,None])[...,0]+Tm[:,:3,3]).astype('f4'); return L
    poe('roupa',sk(C.lods[0]),None,{0:rh,1:rh,2:rh}); B=SKM(S+'Meshes/Body/Nerd_Body'); L=sk(B.lods[0]); q=B.lods[0]['idx'].reshape(-1,3); L['sec']=[{**L['sec'][0]}]; 
    ti=q[L['pos'][q][:,:,2].mean(1)<(141 if hw else 136)]; o=malha('corpo',L['pos'],ti,L['uv'][:,0]); o.data.materials.append(b)
    H=G[51]; F=SKM(S+'Meshes/Body/Nerd_Face'); L=F.lods[0]; L['pos']=(L['pos']@H[:3,:3].T+H[:3,3]).astype('f4'); poe('rosto',L,None,{0:f,4:ey})
    a=A(S+'Mesh/Static/nerdGlasses'); x=a.x; o=1355; n=struct.unpack_from('<i',x,o+4)[0]; p=np.frombuffer(x,'<f4',3*n,o+16).reshape(-1,3); k=o+16+12*n; vs=struct.unpack_from('<i',x,k+6)[0]; ix=k+30+vs*n+22; I=np.frombuffer(x,'<u2',8424,ix).reshape(-1,3).astype(int); uv=np.frombuffer(x,'u1',vs*n,k+30).reshape(n,vs)[:,8:12].copy().view('<f2').astype('f4'); I=I[(I[:,0]!=I[:,1])]
    g=malha('oc',(p@H[:3,:3].T+H[:3,3]).astype('f4'),I,uv); g.data.materials.append(r)
if __name__=='__main__':
    cena(); estudio(110); luz((0,-320,120),4e5,220)
    for i,(al,d,l,a,e,w) in enumerate([((0,0,82),345,60,0,1,560),((0,0,150),95,70,0,1,760),((0,0,148),100,70,-38,2,760),((0,0,82),345,60,180,1,560)]): foto(f'/tmp/e{i}.png',al,d,l,a,e,w=w,h=900,am=56)
