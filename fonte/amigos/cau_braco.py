import sys; sys.path[:0]=['/tmp/anl','/home/claude/roinha/am']
from braco import *; from largo import alarga; import shutil
D0=MOD+'Cau Whale/Content/Characters/Counselors/'; S='/tmp/cau_orig/'
if not os.path.exists(S): shutil.copytree(D0,S)
for f in ['Shelly/Meshes/Body/Shelly_Body','Shelly/Meshes/Body/Shelly_Body_HeartPunch','Shelly/Meshes/Clothing_Default/Shelly_Clothing_Default','Shelly/Meshes/Clothing_Default/Shelly_Clothing_Default_HeartPunch','Jock/Meshes/Clothing_SwimWear/Jock_Clothing_SwimWear','Jock/Meshes/Clothing_SwimWear/Jock_Clothing_SwimWear_HeartPunch']:
    if os.path.exists(S+f+'.uexp'): print(f,alarga(S+f,4.,25.,5.,D0+f,8.))
    else: print('sem',f)
