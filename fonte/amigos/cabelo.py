# cabelo fosco e com sombra lisa: a luz do jogo fazia cada cacho brilhar prateado
import sys,os,glob; sys.path[:0]=['/home/claude/roinha','/home/claude/roinha/am']
import numpy as np
from skm import SKM; from tex import Tex; from posa import MOD
from pintar import UC
C_='Characters/Counselors/'
L_={'Cau Whale':['Shelly','Jock'],'GusGus':['Tough'],'Toni Troll':['Jock'],'Luis Labunda':['Stoner']}
if os.environ.get('SO'): L_={k:v for k,v in L_.items() if k==os.environ['SO']}
for n,vs in L_.items():
    for v in vs:
        for f in glob.glob(f'{MOD}{n}/Content/{C_}{v}/Meshes/Clothing_*/*.uexp'):
            if 'Arm_' in f or 'Leg_' in f: continue
            p=f[:-5]; m=SKM(p); L=m.lods[0]; u=L['uv'][:,0]%1; h=(u[:,0]>UC[0]-.002)&(u[:,0]<UC[2]+.002)&(u[:,1]>UC[1]-.002)&(u[:,1]<UC[3]+.002)&(L['pos'][:,2]>138)
            if not h.any(): print('sem cabelo',p); continue
            q=L['pos'][h]; c=np.array([0,(q[:,1].min()+q[:,1].max())/2,q[:,2].max()-13.]); r=q-c; r/=np.linalg.norm(r,axis=1,keepdims=True); k=L['tz'][h][:,:3].astype(float)/127.5-1; N=r*.85+k*.15; N/=np.linalg.norm(N,axis=1,keepdims=True)
            b=bytearray(open(f,'rb').read()); es,o,nv=L['vs'],L['voff'],L['nv']; R=np.frombuffer(bytes(b[o:o+es*nv]),'u1').reshape(nv,es).copy(); z=R[h]; z[:,4:7]=np.clip((N+1)*127.5+.5,0,255).astype('u1'); R[h]=z; b[o:o+es*nv]=R.tobytes(); open(f,'wb').write(b); SKM(p); print('ok',os.path.basename(p),h.sum())
        for f in glob.glob(f'{MOD}{n}/Content/{C_}{v}/Textures/**/*_RMA.uasset',recursive=True):
            if 'Body' in os.path.basename(f): continue
            p=f[:-7]; t=Tex(p); im=t.img().copy(); H,W=im.shape[:2]; s=(slice(int(UC[1]*H)-3,int(UC[3]*H)+3),slice(int(UC[0]*W)-3,int(UC[2]*W)+3)); print('  textura',os.path.basename(p),im[s][...,:3].reshape(-1,3).mean(0).round()); im[s]=(255,0,70,255); t.put(im); t.salva(p)
