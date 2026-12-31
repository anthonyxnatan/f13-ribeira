import sys; sys.path[:0]=['/home/claude/roinha/dv','/home/claude/roinha']; import os; os.chdir('/home/claude/roinha')
from roupa import *; import dcab as K
J3=P+'CT/Characters/Killers/Jason/J3/'; MJ=SKM(J3+'Mesh/Skeletal/Jason_BigNeck'); GJ=globais(MJ); ESC=GJ[51][2,3]/GT[51][2,3]
def tj(Gs):
    G=Gs.copy(); G[:,:3,3]*=ESC; return GJ@np.linalg.inv(G)
def leva(V,Gs=None):                       # do esqueleto dos monitores para o do Jason (mais alto)
    T=tj(GT if Gs is None else Gs); W=V['bw']/255.; S=(T[V['gb']]*W[...,None,None]).sum(1); S/=np.maximum(W.sum(1),1e-6)[:,None,None]; V=dict(V); V['pos']=(S[:,:3,:3]@(V['pos']*ESC)[...,None])[...,0]+S[:,:3,3]
    for k in('n','tn'): V[k]=nz((S[:,:3,:3]@V[k][...,None])[...,0])
    return V
def pega(p,mat,filtro=None): return peca(SKM(P+'C/'+p),mat,filtro)
if __name__=='__main__':
    from cyc import *
    print('escala',ESC,'cabeca',GJ[51][:3,3]); limpa(); B=MT and SKM(P+'C/Tough/Meshes/Body/Tough_Body'); 
    b=peca(B,0,lambda L,t,c:np.ones(len(t),bool)); q=b['pos']; b['pos']=q+K.campo(q); b=leva(b)
    c=lambda n,x,**k:mat(n,None,cor=x,**k); PC=[(b,(.35,.18,.1)),(leva(pega('Shelly/Meshes/Clothing_Default/Shelly_Clothing_Default',1,lambda L,t,c:np.isin(c,[0,3547]))),(.5,.3,.05)),(leva(pega('Shelly/Meshes/Clothing_Default/Shelly_Clothing_Default',0)),(.06,.035,.02)),(leva(pega('Head/Meshes/Clothing_Default/Head_Clothing_Default',2)),(.02,.018,.015))]
    for i,(V,x) in enumerate(PC): malha(str(i),V['pos'],V['t'],V['uv'][:,0]).data.materials.append(c(str(i),x)); print(i,V['pos'].min(0).round(1),V['pos'].max(0).round(1))
    L=MJ.lods[0]; o=L['pos'].copy(); o[:,0]+=150; malha('j',o,L['idx'].reshape(-1,3)).data.materials.append(c('j',(.3,.3,.3)))
    M=SKM(J3+'Mesh/Skeletal/J3_Mask').lods[0]; o=M['pos'].copy(); print('mascara',o.min(0),o.max(0)); o[:,0]+=150; malha('m',o,M['idx'].reshape(-1,3)).data.materials.append(c('m',(.8,.7,.6)))
    luz((-150,-320,260),1.6e6,200,alvo=(60,0,110)); luz((320,-200,180),7e5,200,alvo=(60,0,110)); foto('/tmp/d0.png',(75,0,102),560,50,0,2,w=1100,h=760,am=16)
    # rosto de frente e 3/4
    foto('/tmp/d1.png',(0,0,GJ[51][2,3]+8),130,75,0,0,w=500,h=600,am=16); foto('/tmp/d2.png',(0,0,GJ[51][2,3]+8),130,75,-28,4,w=500,h=600,am=16)
