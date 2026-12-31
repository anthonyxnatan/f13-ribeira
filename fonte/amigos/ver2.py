from gb import *; from cyc import *
def cena(k,posed=False):
    limpa(); n=k[:-1]; R=pickle.load(open(P+f'am/tr_{k}.pkl','rb')); o=P+f'am/tex_{k}_'; M=mat('r',o+'D.png',o+'N.png',o+'R.png'); C=R['C']; malha('c',C['pos'],C['t'],C['uv'][:,0]).data.materials.append(mat('c',f'/tmp/am_{n}_body.png',f'/tmp/am_{n}_N.png',rough=.5,alpha=o+'M.png'))
    for i,V in enumerate([R['camisa'],R['pt']]+([R['te']] if 'te' in R else [])+R['ac']): malha(str(i),V['pos'],V['t'],V['uv'][:,0]).data.materials.append(M)
    F=SKM(P+'C/Tough/Meshes/Body/Tough_Face'); L=F.lods[0]; H=GT[51]; s=[s for s in L['sec'] if s['mat']==5][0]; p=(L['pos']@H[:3,:3].T+H[:3,3]); t=L['idx'][s['i0']:s['i0']+3*s['nt']].reshape(-1,3); malha('ey',p.astype('f4'),t,L['uv'][:,0]).data.materials.append(mat('ey',P+'dv/olho_D.png',rough=.15))
if __name__=='__main__':
    for k in sys.argv[1:]:
        cena(k); luz((-170,-300,250),1.7e6,120,(1,.95,.9),alvo=(0,0,110)); luz((280,-180,190),7e5,160,(.86,.92,1),alvo=(0,0,110)); luz((40,280,220),6e5,120,alvo=(0,0,110)); foto(f'/tmp/w_{k}_0.png',(0,0,84),350,60,0,1,w=560,h=760,am=14); foto(f'/tmp/w_{k}_1.png',(0,0,150),105,70,0,1,w=560,h=760,am=16); foto(f'/tmp/w_{k}_2.png',(0,0,150),105,70,-32,2,w=560,h=760,am=16)
        if k[:3]=='cau':
            foto('/tmp/w_'+k+'_5.png',(0,0,95),300,60,-90,1,w=560,h=760,am=14)
        if k[:4]=='novo':
            foto('/tmp/w_'+k+'_3.png',(0,0,118),190,60,0,1,w=760,h=760,am=16); luz((0,400,240),1.5e6,160,alvo=(0,0,110)); foto('/tmp/w_'+k+'_4.png',(0,0,118),190,60,180,1,w=760,h=760,am=16)
