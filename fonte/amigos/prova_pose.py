import sys; sys.path.insert(0,'/home/claude/roinha')
from posa import *; from cyc import *; import bpy
Q=dict(novo=('Toni Troll','Jock'),binha=('Son of Binha','Head'),cau=('Cau Whale','Shelly'),caio=('Caio Limpurb','Prep'),gus=('GusGus','Tough'),roinha=('Professor Roinha','Nerd'))
def tx(p,s):
    if not os.path.exists(s): Image.fromarray(Tex(p).img()[...,:3]).resize((1024,1024)).save(s)
    return s
def rend(k,traje,anim_,saida,angs=(0,),dist=350,z=88):
    n,v=Q[k]; D=f'{MOD}{n}/Content/Characters/Counselors/{v}/'; onde=glob.glob(f'{D}Meshes/Clothing_{traje}/*_{traje}.uasset')
    if k=='cau' and traje=='SwimWear': onde=glob.glob(MOD+'Cau Whale/Content/Characters/Counselors/Jock/Meshes/Clothing_SwimWear/Jock_Clothing_SwimWear.uasset')
    an=pose(anim_) if anim_ else None; out,G,nm=monta(D+f'Meshes/Body/{v}_Body',onde[0][:-7],D+f'Meshes/Body/{v}_Face',an); limpa()
    kk=k+('0' if traje=='Default' else '1'); o=f'/home/claude/roinha/am/tex_{kk}_'
    for t,m,P in out:
        L=m.lods[0]
        for S in L['sec']:
            T=L['idx'][S['i0']:S['i0']+3*S['nt']].reshape(-1,3); mt=m.mats[S['mat']][0].lower(); ob=malha(t,P.astype('f4'),T,L['uv'][:,0])
            if any(x in mt for x in('shadow','lowerlid','gore')): bpy.data.objects.remove(ob); continue
            if t=='roupa': M=mat('r',o+'D.png',None,o+'R.png')
            elif t=='corpo': M=mat('c',f'/tmp/am_{k}_body.png',None,rough=.5,alpha=(f'/tmp/cm_{kk}.png' if os.environ.get('CM') else o+'M.png'))
            else: M=mat('f','/home/claude/roinha/dv/olho_D.png' if 'eye_' in mt else f'/tmp/am_{k}_face.png',rough=.5)
            ob.data.materials.append(M)
    luz((-170,-300,250),1.7e6,120,(1,.95,.9),alvo=(0,0,110)); luz((280,-180,190),7e5,160,(.86,.92,1),alvo=(0,0,110)); luz((40,280,220),6e5,120,alvo=(0,0,110))
    for i,a in enumerate(angs): foto(f'{saida}_{i}.png',(0,0,z),dist,60,a,1,w=420,h=640,am=10)
FACE=1
if __name__=='__main__':
    for s in sys.argv[1:]:
        k,t,a=s.split(':')[:3]; rend(k,t,a,f'/tmp/P_{k}_{t}_{a}',tuple(int(x) for x in s.split(':')[3].split(',')) if s.count(':')>2 else (0,))
