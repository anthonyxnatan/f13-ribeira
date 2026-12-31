from gb import *; from cyc import *
def cena(k):
    limpa(); R=pickle.load(open(P+f'am/tr_{k}.pkl','rb')); m=lambda n,c:mat(n,None,cor=c,rough=.8); C=R['C']; pe=R['pele']; pm=C['pos'][C['t']].mean(1); kk=(np.abs(pm[:,0])>pe['manga'])|(pm[:,2]>137)|((pm[:,2]<pe.get('perna',0))&(pm[:,2]>pe.get('pe',99))); malha('c',C['pos'],C['t'][kk],C['uv'][:,0]).data.materials.append(m('c',(.4,.22,.13)))
    for i,(V,c) in enumerate([(R['camisa'],(.1,.2,.5)),(R['pt'],(.03,.03,.035))]+([(R['te'],(.5,.5,.5))] if 'te' in R else [])+[(a,[(.1,.2,.5),(.02,.015,.012),(.2,.2,.2),(.6,.6,.6)][min(j,3)]) for j,a in enumerate(R['ac'])]): malha(str(i),V['pos'],V['t'],V['uv'][:,0]).data.materials.append(m(str(i),c))
if __name__=='__main__':
    for k in sys.argv[1:]:
        cena(k); estudio(110); foto(f'/tmp/w_{k}_0.png',(0,0,84),365,60,0,1,w=560,h=760,am=10); foto(f'/tmp/w_{k}_1.png',(0,0,146),130,70,-30,3,w=560,h=760,am=10)
