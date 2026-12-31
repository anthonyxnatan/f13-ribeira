from base import *; from cyc import *; import sys
D=P+'dv/'
def cena():
    limpa(); sl,ch=pickle.load(open(D+'pronto.pkl','rb'))
    for i,(V,n) in enumerate(zip(sl,('pele','torso','pernas','olho'))):
        malha(n,V['pos'],V['t'],V['uv'][:,0]).data.materials.append(mat(n,D+n+'_D.png',D+n+'_N.png',D+n+'_R.png') if n!='olho' else mat(n,D+'olho_D.png',rough=.15))
    malha('ch',ch['pos'],ch['t'],ch['uv'][:,0]).data.materials.append(mat('ch',D+'chapeu_D.png',D+'chapeu_N.png',D+'chapeu_R.png'))
def luzes(): luz((-170,-330,270),2.4e6,120,(1,.95,.88),alvo=(0,0,120)); luz((300,-190,200),1.0e6,160,(.85,.92,1),alvo=(0,0,120)); luz((60,300,240),9e5,120,alvo=(0,0,120))
if __name__=='__main__':
    cena(); luzes()
    for i,(al,d,l,a,e) in enumerate([((0,0,107),540,60,0,2),((0,0,186),115,60,0,0),((0,0,186),125,75,20,-3),((0,0,140),230,60,-20,4),((0,0,107),540,60,180,2)]): foto(f'/tmp/v{i}.png',al,d,l,a,e,w=640,h=820,am=24)
