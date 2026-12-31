import sys; sys.path[:0]=['/home/claude/roinha/am','/home/claude/roinha']
import numpy as np,struct
from skm import SKM
F_=SKM('/home/claude/roinha/C/Tough/Meshes/Body/Tough_Face'); NV=F_.lods[0]['nv']
def morfos():
    a=F_.a; R={}; u=lambda b,o:struct.unpack_from('<i',b,o)[0]
    for e in a.exp:
        if a.ob(e['cls'])!='MorphTarget': continue
        q=a.x[e['off']-a.hs+37:e['off']-a.hs+e['size']]
        for o in range(40):
            n=u(q,o)
            if 0<n<=NV and o+4+28*n<=len(q):
                v=np.frombuffer(q,'u1',28*n,o+4).reshape(n,28); ix=v[:,24:28].copy().view('<u4').ravel()
                if ix.max()<NV and len(set(ix))==n: break
        else: continue
        D=np.zeros((NV,3)); D[ix]=v[:,:12].copy().view('<f4').reshape(n,3); R[e['name']]=D
    return R
