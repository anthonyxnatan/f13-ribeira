import sys; sys.path[:0]=['/home/claude/roinha/mc','/home/claude/roinha/am']
from gb import *; from cyc import *
G=pickle.load(open(P+'mc/geo.pkl','rb')); limpa(); O=P+'mc/'
mm={k:mat(k,O+k+'_D.png',O+k+'_N.png',O+k+'_R.png') for k in('pele','cima','baixo','tiara')}; mm['olho']=mm['pele']
for k in('pele','olho','cima','baixo','tiara'): malha(k,G[k]['pos'],G[k]['t'],G[k]['uv'][:,0]).data.materials.append(mm[k])
luz((-170,-300,250),1.7e6,120,(1,.95,.9),alvo=(0,0,110)); luz((280,-180,190),7e5,160,(.86,.92,1),alvo=(0,0,110)); luz((40,280,220),9e5,120,alvo=(0,0,110)); luz((0,-300,20),2e5,200,alvo=(0,0,60))
for i,(al,d,l,a,w,h) in enumerate([((0,0,84),350,60,0,620,800),((0,0,84),350,60,180,620,800),((0,0,126),190,65,-25,620,800),((0,0,150),105,70,0,620,800)]): foto(f'/tmp/m{i}.png',al,d,l,a,2,w=w,h=h,am=14)
