# monta o boneco com os arquivos do mod na pose real do jogo
import sys; sys.path.insert(0,'/home/claude/roinha'); sys.path.insert(0,'/tmp/anl')
import numpy as np,glob,os
from anim import *; from skm import SKM; from tex import Tex; from PIL import Image
MOD='/home/claude/f13-ribeira/mods/'; BS,PS,MD=esqueleto()
def R3(q): x,y,z,w=q/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def M4(q,t): M=np.eye(4); M[:3,:3]=R3(q); M[:3,3]=t; return M
def mundo(m,an=None):
    md=dict(zip([b for b,_ in BS],MD)); G=[]
    for i,(b,p) in enumerate(m.bones):
        q,t=m.pose[i][:4],m.pose[i][4:7]
        if an and b in an: q=an[b][0]; t=an[b][1] if md.get(b)=='A' else t
        L=M4(q,t); G.append(L if p<0 else G[p]@L)
    return np.array(G)
def pose(nome):
    p=glob.glob(UP+f'Characters/Counselors/Base/**/{nome}.uasset',recursive=True)[0][:-7]; return anim(p,BS)[0]
def pele_(m,T):
    L=m.lods[0]; P=np.c_[L['pos'],np.ones(L['nv'])]; w=L['bw']/255.; w=w/w.sum(1,keepdims=True); return np.einsum('vk,vkij,vj->vi',w,T[L['gb']],P)[:,:3]
def monta(corpo,roupa,rosto,an):
    b=SKM(corpo); G0=mundo(b); G=mundo(b,an); nm={n:i for i,(n,_) in enumerate(b.bones)}
    # endireita: pose de vitrine vem deitada (raiz girada)
    S=G[nm['head']][:3,3]-G[nm['pelvis']][:3,3]
    if abs(S[2])<30: X=np.eye(4); X[:3,:3]=np.array([[1,0,0],[0,0,-1],[0,1,0]]); G=np.array([X@g for g in G])
    out=[('corpo',b,pele_(b,G@np.linalg.inv(G0)))]
    if roupa:
        r=SKM(roupa); R0=np.linalg.inv(mundo(r)); T=np.array([G[nm[n]] if n in nm else np.eye(4) for n,_ in r.bones])@R0; out.append(('roupa',r,pele_(r,T)))
    f=SKM(rosto); H=G[nm['head']]; out.append(('rosto',f,(np.c_[f.lods[0]['pos'],np.ones(f.lods[0]['nv'])]@H.T)[:,:3])); return out,G,nm
