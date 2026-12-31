# monta como a cutscene monta: corpo inteirico + rosto no osso da cabeca, com expressao
import sys; sys.path.insert(0,'/home/claude/roinha'); sys.path.insert(0,'/tmp/anl')
from posa import *; from cyc import *; import bpy; from ua import A
Q=dict(Prep='Caio Limpurb',Jock='Toni Troll',Nerd='Professor Roinha',Head='Son of Binha',Tough='GusGus',Shelly='Cau Whale'); CB='Characters/Counselors/'
def nomes_tx(D,v):
    c={'Jock':'Textures/T_Jock_Counselor_Clothes_','Nerd':'Textures/T_Nerd_Clothes_','Tough':'Textures/T_Tough_Guy_Clothes_','Prep':'Textures/T_Prep_Guy_Clothes_','Head':'Textures/T_Head_Counselor_Clothes_','Shelly':'Textures/Clothing_Default/T_Shelly_Counselor_Clothing_Default_'}[v]
    from importlib import import_module; sys.path.insert(0,'/home/claude/roinha/am'); q=import_module('cutscene').Q[v][1]
    f={'Jock':'Textures/T_Jock_Counselor_Face_D','Nerd':'Textures/T_Nerd_Face_D','Tough':'Textures/T_Tough_Guy_Face_D','Prep':'Textures/T_Prep_Guy_Face_D','Head':'Textures/T_Head_Counselor_Face_D','Shelly':'Textures/Body/T_Shelly_Counselor_Face_D'}[v]; return D+q,D+c,D+f
def png(p,s,al=False):
    im=Tex(p).img(); f=f'/tmp/cx_{s}.png'; Image.fromarray(im[...,:3]).save(f)
    if al: Image.fromarray(im[...,3]).convert('RGB').save(f[:-4]+'_a.png')
    return f
def morfos(p,W):
    a=A(p); d=np.zeros((SKM(p).lods[0]['nv'],3))
    for n,w in W.items():
        e=[e for e in a.exp if e['name']==n]
        if not e: continue
        b=bytes(a.x[e[0]['off']-a.hs+37:e[0]['off']-a.hs+e[0]['size']])
        for o in range(40):
            k=int.from_bytes(b[o:o+4],'little')
            if 0<k<=len(d) and o+4+28*k<=len(b):
                r=np.frombuffer(b,'u1',28*k,o+4).reshape(k,28); ix=r[:,24:].copy().view('<u4')[:,0]
                if ix.max()<len(d) and len(set(ix))==k: break
        d[ix]+=w*r[:,:12].copy().view('<f4')
    return d
def rend(v,anim_,saida,W={},angs=(0,),dist=350,z=88,velho=False,w=420,h=640):
    D=f'{MOD}{Q[v]}/Content/{CB}{v}/'; an=pose(anim_) if anim_ else None; b,c,f=nomes_tx(D,v); limpa()
    corpo=(UP if velho else MOD+Q[v]+'/Content/')+CB+f'{v}/Mesh/Skeletal/Counselor_Male_{v}' if v!='Shelly' else D+'Meshes/Body/Shelly_Body'
    out,G,nm=monta(corpo,None if v!='Shelly' else D+'Meshes/Clothing_Default/Shelly_Clothing_Default',D+f'Meshes/Body/{v}_Face',an)
    if W: m=out[-1][1]; m.lods[0]['pos']=m.lods[0]['pos']+morfos(D+f'Meshes/Body/{v}_Face',W); H=G[nm['head']]; out[-1]=('rosto',m,(np.c_[m.lods[0]['pos'],np.ones(m.lods[0]['nv'])]@H.T)[:,:3])
    pb=png((UP+CB+v+'/'+b[len(D):]) if velho else b,v+'b'+str(velho),True); pc=png(c+'D',v+'c'); pr=png(c+'RMA',v+'r'); pf=png(f,v+'f')
    for t,m,P in out:
        L=m.lods[0]
        for S in L['sec']:
            T=L['idx'][S['i0']:S['i0']+3*S['nt']].reshape(-1,3); mt=m.mats[S['mat']][0].lower(); ob=malha(t,P.astype('f4'),T,L['uv'][:,0])
            if any(x in mt for x in('shadow','lowerlid','gore','iris','lash')): bpy.data.objects.remove(ob); continue
            if t=='rosto': M=mat('f','/home/claude/roinha/dv/olho_D.png' if 'eye_' in mt else pf,rough=.5)
            elif 'body' in mt: M=mat('c',pb,None,rough=.5,alpha=pb[:-4]+'_a.png')
            else: M=mat('r',pc,None,pr)
            ob.data.materials.append(M)
    luz((-170,-300,250),1.7e6,120,(1,.95,.9),alvo=(0,0,110)); luz((280,-180,190),7e5,160,(.86,.92,1),alvo=(0,0,110)); luz((40,280,220),6e5,120,alvo=(0,0,110))
    if h==w: hd=G[nm['head']][:3,3]; alvo=(hd[0],hd[1],hd[2]+2)
    else: alvo=(0,0,z)
    for i,a in enumerate(angs): foto(f'{saida}_{i}.png',alvo,dist,60,a,1,w=w,h=h,am=10)
