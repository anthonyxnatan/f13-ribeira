# mascara do corpo (a original de cada vaga cortava a pele) e poses masculinas
import sys,os; sys.path.insert(0,'/home/claude/roinha')
from posa import UP,MOD; from trajes import troca_nomes; from alinha import alinha; from tex import Tex; from ua import A
import numpy as np
P='/home/claude/roinha/'; CB='Characters/Counselors/'; pn=lambda p:p.split('/')[-1]
def ren(src,dst,pares):
    f=lambda s:next((s.replace(a,b) for a,b in pares if s==a or s.startswith(a+'.')),s); os.makedirs(os.path.dirname(dst),exist_ok=True); return troca_nomes(src,dst,f)
ADAM=Tex(UP+CB+'Tough/Textures/Body/T_Counselor_Male_Tough_Body_Mask').img()      # todos usam o corpo do Adam: so o pescoco aparece, a cabeca do corpo fica escondida sob o rosto
VG={'Head':'Son of Binha','Jock':'Toni Troll','Prep':'Caio Limpurb','Tough':'GusGus','Shelly':'Cau Whale','Stoner':'Luis Labunda'}
if os.environ.get('SO'): VG={k:v for k,v in VG.items() if v==os.environ['SO']}
for v,n in VG.items():
    m='Nerd/Textures/Clothing_Default/T_Counselor_Male_Nerd_Body_Default_Mask'; d=f"{v}/Textures/Body/T_Counselor_{'Female' if v=='Shelly' else 'Male'}_{v}_Body_Mask"; dst=f'{MOD}{n}/Content/{CB}{d}'
    k=ren(P+'C/'+m,dst,[('/Game/'+CB+m,'/Game/'+CB+d),(pn(m),pn(d))]); t=Tex(dst); w,h=t.m[0][3:5]; t.put(ADAM); t.salva(dst); r=Tex(dst); o=A(UP+CB+d); q=A(dst); assert abs(r.img()[...,:3].mean()-ADAM[...,:3].mean())<1 and q.exp[-1]['name']==o.exp[-1]['name'] and r.ub is None; print('mascara',v,k)
if os.environ.get('SO'): sys.exit()
CP=CB+'Base/Shared/Counselor_Poses/'
def pose(v,arq,de,para):
    dst=f'{MOD}{VG[v]}/Content/{CB}{v}/{arq}'; k=ren(UP+CB+f'{v}/{arq}',dst,[('/Game/'+CP+de,'/Game/'+CP+para),(pn(de),pn(para))]); assert k==2,k; a,o=A(dst),A(UP+CB+f'{v}/{arq}'); assert a.x==o.x and [i[2] for i in a.imp]!=[i[2] for i in o.imp]; print('pose',v,arq,'->',pn(para))
pose('Shelly','Shelly_BeautyPose','AM_Stoner_Beauty_Pose','AM_Nerd_Beauty_Pose'); pose('Shelly','Shelly_AnimBP','Custom_Idles/Shelly_Idle_Pose','Custom_Idles/Nerd_Idle_Pose')
pose('Head','Head_BeautyPose','AM_Head_Beauty_Pose','AM_Jock_Beauty_Pose'); pose('Prep','Prep_BeautyPose','AM_Prep_Beauty_Pose','AM_Tough_Beauty_Pose')

# a ficha do Shelly usa a miniatura sem nome (Img_Lobby_PlayerModel_01), entao a do Cau vai nela tambem
a,b='UI/Lobby/Textures/Img_Lobby_PlayerModel_Shelly_01','UI/Lobby/Textures/Img_Lobby_PlayerModel_01'; D=MOD+'Cau Whale/Content/'; k=ren(D+a,D+b,[('/Game/'+a,'/Game/'+b),(pn(a),pn(b))]); assert k==2 and Tex(D+a).x==Tex(D+b).x; print('miniatura do Cau',k)
