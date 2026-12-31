import sys; sys.path.insert(0,'/home/claude/roinha')
import numpy as np
from skm import SKM
C='/home/claude/roinha/C/'
def R(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def glob(s):
    G=[]
    for i,(b,p) in enumerate(s.bones):
        M=np.eye(4); M[:3,:3]=R(s.pose[i][:4]); M[:3,3]=s.pose[i][4:7]; G.append(M if p<0 else G[p]@M)
    return np.array(G)
def distorce(orig,novo_pose_sk,mesh):
    """anima com a pose de descanso ORIGINAL da vaga uma malha gravada com outra pose: quanto cada vertice anda"""
    A=glob(orig); B=glob(novo_pose_sk); T=A@np.linalg.inv(B); L=mesh.lods[0]; P=np.c_[L['pos'],np.ones(L['nv'])]; w=L['bw']/255.; q=np.einsum('vk,vkij,vj->vi',w,T[L['gb']],P)[:,:3]; return np.linalg.norm(q-L['pos'],axis=1)
if __name__=='__main__':
    M='/home/claude/f13-ribeira/mods/'
    for n,v in [('Cau Whale','Shelly'),('Professor Roinha','Nerd'),('GusGus','Tough'),('Caio Limpurb','Prep'),('Son of Binha','Head'),('Toni Troll','Jock')]:
        import glob as g,os
        for f in sorted(g.glob(f'{M}{n}/Content/Characters/Counselors/{v}/Meshes/**/*.uasset',recursive=True)):
            p=f[:-7]; o=C+p.split('/Counselors/')[1]
            if not os.path.exists(o+'.uexp'): print('   sem original',o); continue
            m,s=SKM(p),SKM(o)
            if [b for b,_ in m.bones]!=[b for b,_ in s.bones]: print('  ossos diferentes',os.path.basename(p),len(m.bones),len(s.bones)); continue
            d=distorce(s,m,m); print(n,os.path.basename(p),'media %.2f max %.2f cm'%(d.mean(),d.max()))
    T,S=SKM(C+'Tough/Meshes/Body/Tough_Face'),SKM(C+'Shelly/Meshes/Body/Shelly_Face')
    a,b=glob(T),glob(S)
    for i in range(len(T.bones)): print(T.bones[i],a[i][:3,3].round(1),b[i][:3,3].round(1),end=' | ')
