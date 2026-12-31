# escreve o Jason novo (vaga escondida JX): malha, texturas, materiais, ficha, retratos e a lista do menu
import sys,struct,hashlib,re,shutil; sys.path[:0]=['/home/claude/roinha/mc','/home/claude/roinha/am','/home/claude/f13-ribeira/fonte']
from grava_am import renomeia,troca,tangente,J_; from gb import *; from tex import Tex; from ua import A; from trajes import troca_nomes,cab; from nomes import h1,h2; from mod import tags,fstr
CT_=P+'CT/'; S=P+'mc/mod/'; K='Characters/Killers/Jason/'; O=P+'mc/'; shutil.rmtree(S,ignore_errors=True); pn=lambda p:p.split('/')[-1]
import types; from alinha import alinha; sys.modules.setdefault('dcab',types.ModuleType('dcab')); src=open(P+'dv/base.py').read().split("if __name__")[0].replace("import dcab as K",""); D={}; exec(src.replace("from roupa import *;","from roupa import *\n"),D); leva=D['leva']; print('escala',round(float(D['ESC']),3))
# ---- malha no molde do Jason X (mesmos 67 ossos)
G=pickle.load(open(O+'geo.pkl','rb')); L={k:J_(tangente(leva(dict(G[k])))) for k in('pele','olho','cima','baixo','tiara')}
m=SKM(CT_+K+'JX/Mesh/Skeletal/Jason_X'); print([x[0] for x in m.mats],np.abs(D['globais'](m)[:,:3,3]-D['GJ'][:,:3,3]).max().round(3)); jp=D['MJ'].pose
troca(m,[(0,L['pele']),(1,L['olho']),(2,L['cima']),(3,L['baixo'])],S+K+'JX/Mesh/Skeletal/Jason_X',jp); k=SKM(CT_+K+'JX/Mesh/Skeletal/JX_Mask'); troca(k,[(0,L['tiara'])],S+K+'JX/Mesh/Skeletal/JX_Mask',D['MJ'].pose if k.pose.shape==jp.shape else None)
for f in('Jason_X','JX_Mask'): r=SKM(S+K+'JX/Mesh/Skeletal/'+f); q=r.lods[0]; print(f,q['nv'],sum(s['nt'] for s in q['sec']),'z',q['pos'][:,2].min().round(1),q['pos'][:,2].max().round(1),'sobra',r.e['size']-(r.end-r.base))
# ---- texturas 2048 (moldes do Jason 7)
MO=dict(D='jason_body',N='jason_body_normal',R='jason_body_RMA')
for alvo,f in(('Head',('pele',dict(D='D',N='N',R='RMA'))),('Body',('cima',dict(D='D',N='NOR',R='RMA'))),('Pants',('baixo',dict(D='D',N='NOR',R='RMA'))),('Mask',('tiara',dict(D='D',N='NOR',R='RMA')))):
    for c,suf in f[1].items():
        a_=K+'J7/Textures/'+MO[c]; b=K+f'JX/Textures/JasonX_{alvo}_{suf}'; n=renomeia(CT_+a_,S+b,[('/Game/'+a_,'/Game/'+b),(pn(a_),pn(b))]); assert n==2,(b,n); shutil.copy(CT_+a_+'.ubulk',S+b+'.ubulk'); alinha(S+b); t=Tex(S+b); w,h=t.m[0][3:5]; im=np.asarray(Image.open(O+f[0]+'_'+c+'.png').convert('RGB').resize((w,h),Image.LANCZOS)); t.put(np.dstack([im,np.full((h,w),255,'u1')])); t.salva(S+b)
# ---- materiais: parametros do Jason 3 com as texturas novas
T3=K+'J3/Textures/Jason_V3_'; TX=K+'JX/Textures/JasonX_'; M3=K+'J3/Materials/NewMaterials/'; MX=K+'JX/Materials/'
def mt(de,para,troc):
    pr=[('/Game/'+M3+de,'/Game/'+MX+para),(de,para)]
    for a_,b in troc: pr+=[('/Game/'+T3+a_,'/Game/'+TX+b),('Jason_V3_'+a_,'JasonX_'+b)]
    n=renomeia(CT_+M3+de,S+MX+para,pr); print(para,n,[x for x in A(S+MX+para).names if 'J3' in x or 'V3' in x])
mt('SkinMaster_JasonV3_Inst','M_Jason_VX_Head2',[('Head_Diffuse','Head_D'),('Head_Normal','Head_N'),('Head_RMA','Head_RMA')]); mt('ClothMAster_JasonV3_Arms_Inst','M_Jason_VX_UpperBody2',[('Torso_Diffuse','Body_D'),('Torso_Normal','Body_NOR'),('Torso_RMA','Body_RMA')]); mt('ClothMAster_JasonV3_Inst','M_Jason_VX_lowerbody2',[('Pants_Diffuse','Pants_D'),('Pants_Normal','Pants_NOR'),('Pants_RMA','Pants_RMA')]); mt('MiscMaster_JasonV3_Inst','M_Jason_VX_Mask2',[('Mask_Diffuse','Mask_D'),('Mask_Normal','Mask_NOR'),('Mask_RMA','Mask_RMA')])
print('nomes J3 do BP',[n for n in A(CT_+K+'J3/Jason_BigNeck').names if 'J3' in n or 'BigNeck' in n]); print('beleza',[n for n in A(CT_+K+'J3/Jason_BigNeck_Beauty').names if 'J3' in n or 'BigNeck' in n]); print('sombra',[n for n in A(CT_+K+'J3/AfterImage_BigNeck').names if 'J3' in n or 'BigNeck' in n]); print('queda',[n for n in A(CT_+'Blueprints/Items/JasonMaskPickups/J3_MaskPickup').names if 'J3' in n]); print('prop',[n for n in A(CT_+K+'J3/Mesh/Static/J3_Mask_Prop').names if 'J3' in n or 'V3' in n])
