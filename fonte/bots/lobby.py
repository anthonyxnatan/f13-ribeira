# lobby: host sozinho na partida privada consegue iniciar (os bots completam)
from mon import *; from mod import tags; from gm import C,E_,S_,I_
SEG=10; NF='RibeiraComecar'
def lobby(dst):
    arq=C+'UI/Lobby/LobbyWidget'; k=Pac(arq=arq); a=k.p; q=Asm(k); B='BndEvt__ReadyButton_K2Node_ComponentBoundEvent_82_OnButtonClickedEvent__DelegateSignature'
    ix={e['name']:i+1 for i,e in enumerate(a.exp)}; CLS=ix['LobbyWidget_C']; T0_=struct.pack('<2i',k.n('None'),0); fim=[lambda p:(b'\x04\x0b',2),lambda p:(b'\x53',1)]
    est=lambda p,c,f,*x:q.ctx(q.obj(k.cdo(p,c)),q.cha(k.fn(p,c,f),*x)); mt=lambda f,*x:q.mat(k.fn(E_,'KismetMathLibrary',f),*x); on=lambda f:est(I_,'ILLGameOnlineBlueprintLibrary',f,q.self_())
    modo=lambda:est(E_,'GameplayStatics','GetGameMode',q.self_()); vale=lambda x:est(E_,'KismetSystemLibrary','IsValid',x)
    pc=lambda:q.cha(k.fn('/Script/UMG','UserWidget','GetOwningPlayer')); pps=k.pr(E_,'Controller','ObjectProperty','PlayerState'); prt=k.pr(S_,'SCPlayerState_Lobby','BoolProperty','bIsReady'); PSL=k.cl(S_,'SCPlayerState_Lobby')
    pronto=lambda:q.ctx(q.cast(PSL,q.ctx(pc(),q.mem(pps),pps)),q.mem(prt),prt)
    # so o dono da sala tem o modo de jogo; privada ou LAN; ninguem alem dele; e ele esta "pronto"
    regra=lambda:[q.se_nao(vale(modo()),'fim'),q.se_nao(mt('BooleanOR',on('IsCurrentGameSessionPrivate'),on('IsCurrentGameSessionLAN')),'fim'),
        q.se_nao(mt('EqualEqual_IntInt',q.ctx(modo(),q.cha(k.fn(E_,'GameModeBase','GetNumPlayers'))),q.int(1)),'fim'),q.se_nao(pronto(),'fim')]
    def func(antes,cod):
        d,m=q.monta(([lambda p,x=antes:x] if antes else [])+cod+['fim']+fim); return d,m,[r for r in k.cadeia(q.refs) if r<0]
    rel=lambda f,*x:est(E_,'KismetSystemLibrary',f,q.self_(),q.str(NF),*x)
    aviso=q.cha(k.fn(I_,'ILLUserWidget','EmitButtonTip'),q.txt(f'Só você na sala: a partida começa com bots em {SEG} segundos. Clique de novo para cancelar.'))
    clique=[rel('K2_ClearTimer')]+regra()+[rel('K2_SetTimer',q.flo(float(SEG)),q.t(False)),aviso]
    for n,cod in((B,clique),('OnReadyPressed',clique),('EmitReadyUnreadyTip',regra()+[aviso])):
        e=k.ex[ix[n]-1]; b=e['dados']; mem,disk=struct.unpack_from('<2i',b,20-4+0) if 0 else (None,None)
        o=20; assert struct.unpack_from('<i',b,16)[0]==0; mem,disk=struct.unpack_from('<2i',b,o-0-0); assert (mem,disk)==(22,18),(n,mem,disk)
        s=b[28:28+18]; assert s[0]==0x1b and s[-3:]==b'\x04\x0b\x53',s.hex(); d,m,refs=func((s[:15],19),cod); assert refs
        e['dados']=b[:20]+struct.pack('<2i',m,len(d))+d+b[46:]; e['dep'][1]=e['dep'][1]+[r for r in refs if r not in e['dep'][1]]
    # funcao nova chamada pelo relogio: confere tudo de novo e usa o caminho normal do jogo (contagem encerrada)
    LOC=k.cl(I_,'ILLPlayerController_Lobby')
    def virt(f,*x):
        def g(p):
            d,m=q.seq(p+4,0x1b,struct.pack('<2i',k.n(f),0),*x,fim=b'\x16'); return d,m+4        # nome: 8 bytes no arquivo, 12 na memoria
        return g
    d,m,refs=func(None,regra()+[q.ctx(q.cast(LOC,pc()),virt('ServerStartTravelCountdown',q.int(-1)))]); refs=refs if LOC in refs else refs+[LOC]
    k.ex.append(dict(r=[k.cl(COR,'Function'),0,k.im(COR,'Function',k.pk(COR),'Default__Function'),CLS,k.n(NF),0,1,0,0,0,0,0,bytes(16),0,0,0],dep=[[],refs,[],[CLS]],dados=T0_+i4(0)+i4(0)+i4(0)+struct.pack('<2i',m,len(d))+d+struct.pack('<I2i',0x0C000000,0,0))); NOVO=len(k.ex)
    # registra na classe
    e=k.ex[CLS-1]; b=e['dados']; ce=a.exp[CLS-1]; list(tags(a,ce)); o=a.o-(ce['off']-a.hs); assert struct.unpack_from('<i',b,o)[0]==0; o+=8
    n=struct.unpack_from('<i',b,o)[0]; f=o+4+4*n; assert struct.unpack_from('<2i',b,f)==(0,0); nf=struct.unpack_from('<i',b,f+8)[0]; g=f+12; fm=[struct.unpack_from('<3i',b,g+12*i) for i in range(nf)]; assert all(z==0 and a.names[x]==a.exp[y-1]['name'] for x,z,y in fm[:9]),fm[:3]
    e['dados']=b[:o]+i4(n+1)+i4(NOVO)+b[o+4:f+8]+i4(nf+1)+struct.pack('<3i',k.n(NF),0,NOVO)+b[g:]; e['dep'][1]=e['dep'][1]+[NOVO]; k.grava(dst); print('lobby: funcoes',nf,'->',nf+1,'filhos',n)
if __name__=='__main__': lobby('/home/claude/bots/sai/Content/UI/Lobby/LobbyWidget')
