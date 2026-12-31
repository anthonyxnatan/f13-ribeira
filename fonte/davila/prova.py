from base import *; from cyc import *
def cena():
    limpa(); G=pickle.load(open(P+'dv/geo.pkl','rb')); c=dict(corpo=(.30,.15,.08),colete=(.5,.32,.06),camisa=(.05,.14,.10),gola=(.05,.14,.10),calca=(.045,.022,.014),bota=(.02,.013,.01),saia=(.5,.32,.06),faixa=(.10,.055,.11),cinto=(.008,.008,.008),ferro=(.5,.33,.12),panos=(.10,.055,.11),canos=(.03,.02,.015),olhos=(.7,.7,.7),chapeu=(.035,.02,.013))
    for k,x in c.items(): V=G[k]; malha(k,V['pos'],V['t'],V['uv'][:,0]).data.materials.append(mat(k,None,cor=x,rough=.8))
if __name__=='__main__':
    cena(); luz((-150,-320,260),1.6e6,200,alvo=(0,0,110)); luz((320,-200,180),7e5,200,alvo=(0,0,110)); luz((0,300,200),6e5,200,alvo=(0,0,110))
    for i,(al,d,l,a,e) in enumerate([((0,0,107),540,60,0,2),((0,0,140),230,60,-25,4),((0,0,102),500,60,180,2),((0,0,190),190,60,-20,-4),((0,0,190),190,60,180,12),((0,0,190),190,60,90,2)]): foto(f'/tmp/p{i}.png',al,d,l,a,e,w=640,h=820,am=14)
