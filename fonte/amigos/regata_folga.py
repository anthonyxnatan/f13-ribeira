import sys,os; sys.path[:0]=['/home/claude/roinha','/home/claude/roinha/am']
import numpy as np
from scipy.spatial import cKDTree
from skm import SKM; from posa import MOD
D=MOD+'Toni Troll/Content/Characters/Counselors/Jock/Meshes/'; b=SKM(D+'Body/Jock_Body').lods[0]; T=cKDTree(b['pos']); nb=b['tz'][:,:3]/127.5-1
for f in('Jock_Clothing_Halloween','Jock_Clothing_Halloween_Dismemberment_HeartPunch'):
    p=D+'Clothing_Halloween/'+f; m=SKM(p); L=m.lods[0]; P=L['pos'].astype(float); s=(P[:,2]>88)&(P[:,2]<138); d,i=T.query(P[s]); n=nb[i]; h=((P[s]-b['pos'][i])*n).sum(1); add=np.clip(.75-h,0,1.)*(d<2.5); Q=P.copy(); Q[s]+=n*add[:,None]
    B=bytearray(open(p+'.uexp','rb').read()); es,o,nv=L['vs'],L['voff'],L['nv']; R=np.frombuffer(bytes(B[o:o+es*nv]),'u1').reshape(nv,es).copy(); R[:,8:20]=Q.astype('<f4').view('u1').reshape(nv,12); B[o:o+es*nv]=R.tobytes(); open(p+'.uexp','wb').write(B); SKM(p); print(f,(add>0).sum(),add.max().round(2))
