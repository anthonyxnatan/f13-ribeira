# RibeiraBots: modo online do jogo + bots sobreviventes completando a partida privada
from mon import *
C="/mnt/user-data/uploads/Friday the 13th The Game/Friday the 13th The Game/SummerCamp/Content/"
E_='/Script/Engine'; S_='/Script/SummerCamp'; I_='/Script/ILLGameFramework'; A_='/Script/AIModule'
GENTE=[('Nerd','Professor Roinha'),('Shelly','Cau Whale'),('Tough','GusGus'),('Prep','Caio Limpurb'),('Head','Son of Binha'),('Stoner','Luis Labunda'),('Jock','Toni Troll'),
       ('Athlete','Vanessa'),('Bookworm','Deborah'),('Flirt','Tiffany'),('Hero','Jenny'),('Rocker','A.J.'),('Biker','Fox'),('Catty','Victoria')]
AM=7
def modo(dst):
    k=Pac(base=C+'Blueprints/MapRegistry/ModeDef_Hunt'); q=Asm(k); CAM='/Game/Blueprints/Ribeira/RibeiraBots'
    k.n(CAM); NONE=k.n('None'); T0_=struct.pack('<2i',NONE,0)
    pai=k.cl(S_,'SCGameMode_Hunt'); cpai=k.cdo(S_,'SCGameMode_Hunt'); FN='K2_OnSetMatchState'
    fpai=k.fn(E_,'GameMode',FN); cbg=k.cl(E_,'BlueprintGeneratedClass'); dbg=k.cdo(E_,'BlueprintGeneratedClass')
    # ordem dos exports: 1 classe, 2 CDO, 3 funcao, 4.. parametro e locais
    CLS,CDO,FUN=1,2,3; V={}; ex=[None]*3
    cls_=k.cl(COR,'Class')
    def prop(nome,tipo,extra=(),flags=0,fora=FUN,dep=()):
        d=T0_+i4(0)+i4(1)+struct.pack('<Q',flags)+T0_+b''.join(i4(x) for x in extra)+(b'\x01\x01' if tipo=='BoolProperty' else b'')
        ex.append(dict(r=[k.cl(COR,tipo),0,k.im(COR,tipo,k.pk(COR),'Default__'+tipo),fora,k.n(nome),0,1,0,0,0,0,0,bytes(16),0,0,0],dep=[[],list(dep),[],[fora]],dados=d)); return len(ex)
    AIC=k.cl(A_,'AIController') if False else k.cl('/Script/AIModule','AIController'); SAI=k.cl(S_,'SCCounselorAIController'); SPS=k.cl(S_,'SCPlayerState'); PS=k.cl(E_,'PlayerState'); ACT=k.cl(E_,'Actor'); SCC=k.cl(S_,'SCCounselorCharacter'); CTR=k.cl(E_,'Controller')
    P1=prop('NewState','NameProperty',flags=0x94)
    for n in('n','i','k','t','j','x'): V[n]=prop(n,'IntProperty')
    V['bot']=prop('bot','ObjectProperty',(SAI,),dep=(SAI,)); V['ps']=prop('ps','ObjectProperty',(SPS,),dep=(SPS,)); V['item']=prop('item','ObjectProperty',(PS,),dep=(PS,)); V['outro']=prop('outro','ObjectProperty',(SPS,),dep=(SPS,)); V['ator']=prop('ator','ObjectProperty',(ACT,),dep=(ACT,))
    V['classe']=prop('classe','SoftClassProperty',(cls_,SCC),dep=(SCC,))
    arr=len(ex)+1; V['todos']=prop('todos','ArrayProperty',(arr+1,)); ini=prop('todos','ObjectProperty',(ACT,),fora=arr,dep=(ACT,)); assert ini==arr+1; ex[arr-1]['dep'][0]=[ini]
    L=lambda n:q.var(V[n]); mt=lambda f,*a:q.mat(k.fn(E_,'KismetMathLibrary',f),*a)
    est=lambda p,c,f,*a:q.ctx(q.obj(k.cdo(p,c)),q.cha(k.fn(p,c,f),*a))
    vale=lambda x:est(E_,'KismetSystemLibrary','IsValid',x)
    pi=lambda n,x:q.let(V[n],L(n),x)
    mb=lambda p,c,t,f:k.pr(p,c,t,f)
    lista=lambda:q.ctx(q.mem(mb(E_,'GameModeBase','ObjectProperty','GameState')),q.mem(mb(E_,'GameStateBase','ArrayProperty','PlayerArray')),mb(E_,'GameStateBase','ArrayProperty','PlayerArray'))
    tam=lambda a:est(E_,'KismetArrayLibrary','Array_Length',a); pega=lambda a,i,o:est(E_,'KismetArrayLibrary','Array_Get',a,i,o)
    opc=lambda s:est(E_,'GameplayStatics','HasOption',q.mem(mb(E_,'GameModeBase','StrProperty','OptionsString')),q.str(s))
    on=lambda f:est(I_,'ILLGameOnlineBlueprintLibrary',f,q.self_()); ou=lambda a,b:mt('BooleanOR',a,b)
    pcl=mb(S_,'SCPlayerState','SoftClassProperty','PickedCounselorClass'); ack=mb(I_,'ILLPlayerState','BoolProperty','bHasAckedPlayerState')
    cam=lambda v:f'/Game/Characters/Counselors/{v}/{v}_Counselor.{v}_Counselor_C'
    dc=lambda f,*a:q.cha(k.fn(E_,'GameplayStatics',f),*a)
    cod=[
     q.se_nao(mt('EqualEqual_NameName',L2(q,P1),q.nam('WaitingPreMatch')),'inicio'),
     # so em partida privada ou LAN
     q.se_nao(ou(ou(opc('bIsPrivateMatch'),opc('bIsLanMatch')),ou(on('IsCurrentGameSessionPrivate'),on('IsCurrentGameSessionLAN'))),'fim'),
     pi('n',mt('Subtract_IntInt',q.int(8),q.cha(k.fn(E_,'GameModeBase','GetNumPlayers')))),
     pi('k',mt('RandomInteger',q.int(AM))), pi('i',q.int(0)),
     'cria', q.se_nao(mt('Less_IntInt',L('i'),L('n')),'fim'), pi('i',mt('Add_IntInt',L('i'),q.int(1))),
     q.leto(L('ator'),est(E_,'GameplayStatics','BeginDeferredActorSpawnFromClass',q.self_(),q.obj(SAI),q.trf(),q.byt(1),q.none())),
     q.se_nao(vale(L('ator')),'fim'),
     q.leto(L('ator'),est(E_,'GameplayStatics','FinishSpawningActor',L('ator'),q.trf())),
     q.leto(L('bot'),q.cast(SAI,L('ator'))), q.se_nao(vale(L('bot')),'cria'),
     q.leto(L('ps'),q.cast(SPS,q.ctx(L('bot'),q.mem(mb(E_,'Controller','ObjectProperty','PlayerState')),mb(E_,'Controller','ObjectProperty','PlayerState')))), q.se_nao(vale(L('ps')),'cria'),
     # personagem que ninguem escolheu ainda: primeiro os sete amigos, depois as personagens do jogo
     pi('t',q.int(0)),
     'tenta', q.se_nao(mt('Less_IntInt',L('t'),q.int(len(GENTE))),'cria'),
     q.se_nao(mt('Less_IntInt',L('t'),q.int(AM)),'original'),
     pi('k',mt('Percent_IntInt',mt('Add_IntInt',L('k'),q.int(1)),q.int(AM))), pi('x',L('k')), q.jmp('escolhe'),
     'original', pi('x',L('t')),
     'escolhe', pi('t',mt('Add_IntInt',L('t'),q.int(1))),
     pi('classe',q.sw(L('x'),[(q.int(i),q.soft(cam(v))) for i,(v,_) in enumerate(GENTE)],q.soft(cam('Nerd')))),
     pi('j',q.int(0)),
     'olha', q.se_nao(mt('Less_IntInt',L('j'),tam(lista())),'usa'),
     pega(lista(),L('j'),L('item')), pi('j',mt('Add_IntInt',L('j'),q.int(1))),
     q.leto(L('outro'),q.cast(SPS,L('item'))), q.se_nao(vale(L('outro')),'olha'),
     q.se_nao(est(E_,'KismetSystemLibrary','EqualEqual_SoftClassReference',q.ctx(L('outro'),q.mem(pcl),pcl),L('classe')),'olha'),
     q.jmp('tenta'),
     'usa', q.let(pcl,q.ctx(L('ps'),q.mem(pcl),pcl),L('classe')),
     q.cha(k.fn(E_,'GameModeBase','ChangeName'),L('bot'),q.sw(L('x'),[(q.int(i),q.str(n+' (bot)')) for i,(_,n) in enumerate(GENTE)],q.str('Bot')),q.t(False)),
     q.letb(q.ctx(L('ps'),q.mem(ack),ack),q.t(True)),
     q.ctx(L('ps'),q.cha(k.fn(I_,'ILLPlayerState','HasFullyTraveled'),q.t(True))),
     q.jmp('cria'),
     # comecou: cada bot ganha corpo e cerebro
     'inicio', q.se_nao(mt('EqualEqual_NameName',L2(q,P1),q.nam('InProgress')),'fim'),
     est(E_,'GameplayStatics','GetAllActorsOfClass',q.self_(),q.obj(SAI),L('todos')), pi('j',q.int(0)),
     'nasce', q.se_nao(mt('Less_IntInt',L('j'),tam(L('todos'))),'fim'),
     pega(L('todos'),L('j'),L('ator')), pi('j',mt('Add_IntInt',L('j'),q.int(1))),
     q.leto(L('bot'),q.cast(SAI,L('ator'))), q.se_nao(vale(L('bot')),'nasce'),
     q.se_nao(mt('Not_PreBool',vale(q.ctx(L('bot'),q.cha(k.fn(E_,'Controller','K2_GetPawn'))))),'nasce'),
     q.cha(k.fn(E_,'GameModeBase','RestartPlayer'),L('bot')),
     q.se_nao(vale(q.ctx(L('bot'),q.cha(k.fn(E_,'Controller','K2_GetPawn')))),'nasce'),
     q.ctx(L('bot'),q.cha(k.fn(A_,'AIController','RunBehaviorTree'),q.mem(mb(S_,'SCGameMode','ObjectProperty','CounselorBehaviorTree')))),
     q.jmp('nasce'),
     'fim', lambda p:(b'\x04\x0b',2), lambda p:(b'\x53',1)]
    d,m=q.monta(cod); filhos=list(range(4,arr+1))
    fd=T0_+i4(0)+i4(fpai)+i4(len(filhos))+b''.join(map(i4,filhos))+struct.pack('<2i',m,len(d))+d+struct.pack('<I2i',0x08080800,0,0)
    refs=[r for r in k.cadeia(q.refs) if not(3<=r)]; refs=[r for r in refs if r!=fpai]
    dono=k.cl(E_,'GameMode'); refs=refs if dono in refs else refs+[dono]
    ex[FUN-1]=dict(r=[k.cl(COR,'Function'),fpai,k.im(COR,'Function',k.pk(COR),'Default__Function'),CLS,k.n(FN),0,1,0,0,0,0,0,bytes(16),0,0,0],dep=[[fpai]+filhos,refs,[],[CLS,fpai]],dados=fd)
    nc='RibeiraBots_C'
    cd=T0_+i4(0)+i4(pai)+i4(1)+i4(FUN)+struct.pack('<2i',0,0)+i4(1)+struct.pack('<3i',k.n(FN),0,FUN)+struct.pack('<I',0x0084021C)+i4(k.cl(COR,'Object'))+struct.pack('<2i',k.n('Game'),0)+i4(0)+i4(0)+i4(0)+T0_+i4(1)+i4(CDO)
    ex[CLS-1]=dict(r=[cbg,pai,dbg,0,k.n(nc),0,9,0,0,0,0,0,bytes(16),0,0,0],dep=[[pai,cpai],[FUN],[cbg,dbg],[pai]],dados=cd)
    ex[CDO-1]=dict(r=[CLS,0,cpai,0,k.n('Default__'+nc),0,0x31,0,0,0,0,0,bytes(16),0,0,0],dep=[[],[],[CLS,cpai],[]],dados=struct.pack('<2i',k.n('MinimumPlayerCount'),0)+struct.pack('<2i',k.n('IntProperty'),0)+struct.pack('<2iBi',4,0,0,1)+T0_)
    # componente raiz vazio, como em todo blueprint de ator do jogo
    SCS,NO,RAIZ=[len(ex)+i for i in(1,2,3)]; SC=k.cl(E_,'SceneComponent'); tag=lambda n,t,v,meio=b'':struct.pack('<4i',k.n(n),0,k.n(t),0)+struct.pack('<2i',len(v),0)+meio+b'\0'+v; ob=lambda i:i4(i)
    def sub(cl,nome,num,fora,fl,dep,d): ex.append(dict(r=[k.cl(E_,cl),0,k.cdo(E_,cl),fora,k.n(nome),num,fl,0,0,0,0,0,bytes(16),0,0,0],dep=dep,dados=d))
    sub('SimpleConstructionScript','SimpleConstructionScript',1,CLS,8,[[],[NO],[k.cl(E_,'SimpleConstructionScript'),k.cdo(E_,'SimpleConstructionScript')],[CLS]],tag('DefaultSceneRootNode','ObjectProperty',ob(NO))+T0_+i4(0))
    sub('SCS_Node','SCS_Node',1,SCS,8,[[],[RAIZ,SC],[k.cl(E_,'SCS_Node'),k.cdo(E_,'SCS_Node')],[SCS]],tag('ComponentClass','ObjectProperty',ob(SC))+tag('ComponentTemplate','ObjectProperty',ob(RAIZ))+tag('VariableGuid','StructProperty',bytes.fromhex('5269626569726131332d426f74735f31'),struct.pack('<2i',k.n('Guid'),0)+bytes(16))+tag('InternalVariableName','NameProperty',struct.pack('<2i',k.n('DefaultSceneRoot'),0))+T0_+i4(0))
    sub('SceneComponent','DefaultSceneRoot_GEN_VARIABLE',0,CLS,0x29,[[CLS],[],[SC,k.cdo(E_,'SceneComponent')],[CLS]],T0_+i4(0))
    ex[CLS-1]['dados']=tag('SimpleConstructionScript','ObjectProperty',ob(SCS))+ex[CLS-1]['dados']; ex[CLS-1]['dep'][1]=[SCS,FUN]
    k.ex=ex; k.grava(dst); print('modo',len(ex),'exports',len(k.imp),'imports',len(k.nome),'nomes; codigo',m,len(d)); return m
L2=lambda q,i:q.var(i)
if __name__=='__main__': modo('/home/claude/bots/sai/Content/Blueprints/Ribeira/RibeiraBots')
