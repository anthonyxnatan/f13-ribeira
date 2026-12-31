import numpy as np
from skm import SKM
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def ilhas(L,mat):
    S=[s for s in L['sec'] if s['mat']==mat][0]; t=L['idx'][S['i0']:S['i0']+3*S['nt']].reshape(-1,3)
    _,w=np.unique(L['pos'].round(3),axis=0,return_inverse=True); w=w.ravel(); a=w[t]; n=w.max()+1
    e=np.r_[a[:,[0,1]],a[:,[1,2]]]; _,c=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),False); return t,c[a[:,0]]
if __name__=='__main__':
    for p,m in(('Tough/Meshes/Clothing_Default/Tough_Clothing_Default',0),('Head/Meshes/Clothing_Default/Head_Clothing_Default',0),('Prep/Meshes/Clothing_Default/Prep_Clothing_Default',1),('Prep/Meshes/Clothing_Default/Prep_Clothing_Default',2)):
        L=SKM('C/'+p).lods[0]; t,c=ilhas(L,m); print('==',p.split('/')[-1],m)
        for k in np.unique(c):
            q=np.unique(t[c==k]); P=L['pos'][q]; U=L['uv'][q,0]; 
            if (c==k).sum()>30: print(k,'tri',(c==k).sum(),'min',P.min(0).round(1),'max',P.max(0).round(1),'uv',U.min(0).round(2),U.max(0).round(2))
