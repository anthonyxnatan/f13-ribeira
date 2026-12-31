from grava_am import *; from cyc import *
def txp(v,n): im=Tex(como(v)+n).img(); f=f'/tmp/tx/{v}_'+n.split('/')[-1]+'.png'; Image.fromarray(im[...,:3]).save(f); return f
def cena_(k): cena('Shelly',veste=('Jock','Clothing_SwimWear','Textures/Clothing_SwimWear/T_Counselor_Male_Jock_Clothing_SwimWear_','Textures/Clothing_SwimWear/T_Counselor_Male_Jock_Body_SwimWear_Mask'))
def cena(v,hw=False,veste=None):
    limpa(); os.makedirs('/tmp/tx',exist_ok=True); S=como(v); fD,bD,bN,bR=TXB[v]; pasta='Clothing_Halloween' if hw else 'Clothing_Default'; tb=f'Textures/Clothing_Halloween/T_Counselor_Male_{v}_Clothing_Halloween_' if hw else TXC[v]; mk=f'Textures/{pasta}/T_Counselor_Male_{v}_{"Clothing_" if hw and v=="Jock" else ""}Body_{"Halloween" if hw else "Default"}_Mask'
    vr=v; Sr=S
    if veste: vr,pasta,tb,mk=veste; Sr=como(vr)
    r=mat('r',txp(vr,tb+'D'),txp(vr,tb+'N'),txp(vr,tb+'RMA')); f=mat('f',txp(v,fD),txp(v,bN),rough=.5); b=mat('b',txp(v,bD),txp(v,bN),rough=.5,alpha=txp(vr,mk)); ey=mat('e',P+'dv/olho_D.png',rough=.1)
    C=SKM(Sr+f'Meshes/{pasta}/{vr}_{pasta}'); G_=globais(C); nm=[n for n,_ in C.bones]; par=[p for _,p in C.bones]; Q={i:np.eye(4) for i in range(len(nm))}
    def rot(ax,g): a=math.radians(g); u=np.array(ax,float); k=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+math.sin(a)*k+(1-math.cos(a))*k@k
    def gi(o,R):
        i=nm.index(o); M=np.eye(4); c=(Q[i]@G_[i])[:3,3]; M[:3,:3]=R; M[:3,3]=c-R@c; fil={i}
        for k in range(i+1,len(nm)):
            if par[k] in fil: fil.add(k)
        for k in fil: Q[k]=M@Q[k]
    for l in 'lr': sx=np.sign(G_[nm.index('hand_'+l)][0,3]); gi('upperarm_'+l,rot([0,1,0],sx*(32 if v=='Shelly' else 38))); gi('lowerarm_'+l,rot([1,0,0],14))
    QQ=np.array([Q[i] for i in range(len(nm))])
    def sk(L): W=L['bw']/255.; Tm=(QQ[L['gb']]*W[...,None,None]).sum(1); L['pos']=((Tm[:,:3,:3]@L['pos'][...,None])[...,0]+Tm[:,:3,3]).astype('f4'); return L
    poe('roupa',sk(C.lods[0]),None,{i:r for i in range(len(C.mats))}); B=SKM(S+f'Meshes/Body/{v}_Body'); z0=B.lods[0]['pos'][:,2].copy(); L=sk(B.lods[0]); q=L['idx'].reshape(-1,3); o=malha('corpo',L['pos'],q[z0[q].mean(1)<(143 if v=='Jock' else 139)],L['uv'][:,0]); o.data.materials.append(b)
    F=SKM(S+f'Meshes/Body/{v}_Face'); L=F.lods[0]; L['pos']=(L['pos']@Hr.T+Ht).astype('f4'); mm={}
    for i,x in enumerate(F.mats):
        if tipo(x[0])=='face': mm[i]=f
        if tipo(x[0])=='eye_inst': mm[i]=ey
    mm={i:x for i,x in mm.items() if any(s['mat']==i for s in L['sec'])}; poe('rosto',L,None,mm)
def tira(p,al,d,l,a,e,w,h,k=3): s=bpy.context.scene; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; foto(p,al,d,l,a,e,w=w*k,h=h*k,am=40,fundo=(.012,.014,.02)); return Image.open(p).convert('RGBA').resize((w,h),Image.LANCZOS)
def ui(v,molde,dest,im,fundo=None):
    src=P+'CT/'+molde; base=S0+CFGV[v]+'/'+dest; pn=lambda p:p.split('/')[-1]; k=renomeia(src,base,[('/Game/'+molde,'/Game/'+dest),(pn(molde),pn(dest))]); assert k==2,(dest,k); t=Tex(base); k,o,z,w,h=t.m[0]; assert t.fmt=='PF_B8G8R8A8' and im.size==(w,h)
    if fundo: b=Image.new('RGBA',im.size,fundo); b.alpha_composite(im); im=b
    t.x[o:o+z]=np.asarray(im)[...,[2,1,0,3]].tobytes(); t.salva(base)
def luzes(): luz((170,-190,190),3.0e5,60,(1,.95,.88),(0,0,130)); luz((-190,60,190),6e5,60,(.75,.85,1),(0,0,130)); luz((150,190,200),4e5,60,(.8,.88,1),(0,0,130)); luz((-60,-300,140),1.7e5,200,(.95,.95,1),(0,0,110))
if __name__=='__main__':
    U='UI/Menu/Textures/CounselorClothing/Outfits/Img_Outfit_'
    for n in(sys.argv[1:] or CFG):
        v=CFG[n]['vaga']; HH[n]=None; cena(v); luzes(); a=tira(f'/tmp/a_{n}0.png',(0,0,117),188,62,0,2,120,160)
        for x in('Default','Halloween','SwimWear','Slumber') if v!='Jock' else('Default','Halloween','Slumber'): ui(v,U+'Nerd_Default',U+v+'_'+x,a)
        ui(v,'UI/Unlocks/Characters/Img_CharUnlock_Counselors_Nerd','UI/Unlocks/Characters/Img_CharUnlock_Counselors_'+v,tira(f'/tmp/b_{n}0.png',(0,0,117),240,50,-24,2,840,656,2)); ui(v,'UI/Lobby/Textures/Img_Lobby_PlayerModel_Nerd_01','UI/Lobby/Textures/Img_Lobby_PlayerModel_'+v+'_01',tira(f'/tmp/c_{n}0.png',(0,0,150),100,95,-26,-6,58,58,4),(17,17,14,255)); tira(f'/tmp/d_{n}0.png',(0,0,84),340,60,-18,2,460,640,2); tira(f'/tmp/e_{n}0.png',(0,0,149),108,70,-14,1,460,520,2)
        if n!='cau' and os.path.exists(P+f'am/tr_{n}1.pkl'): cena(v,True); luzes(); ui(v,U+'Nerd_Default',U+v+'_Halloween',tira(f'/tmp/a_{n}1.png',(0,0,117),188,62,0,2,120,160)); tira(f'/tmp/d_{n}1.png',(0,0,84),340,60,-18,2,460,640,2); tira(f'/tmp/f_{n}1.png',(0,0,84),340,60,196,2,460,640,2)
        if n=='cau':                                     # icone e previas do macacao
            CFGV['Jock']='Cau Whale'; cena_('cau1'); luzes(); ui('Jock',U+'Nerd_Default',U+'Jock_SwimWear',tira('/tmp/a_cau1.png',(0,0,117),188,62,0,2,120,160)); tira('/tmp/d_cau1.png',(0,0,84),340,60,-18,2,460,640,2); tira('/tmp/f_cau1.png',(0,0,84),340,60,196,2,460,640,2); CFGV['Jock']='Toni Troll'
        print(n,'retratos ok')
