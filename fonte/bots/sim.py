# executa o bytecode do modo num mundo de mentira, para conferir a logica
import random,struct
from kis import *
class O(dict):
    __getattr__=dict.get
    def __hash__(s): return id(s)
class Sim:
    def __init__(s,a,nome,mundo): s.a=a; s.e,s.o,k,_,s.q=acha(a,nome); s.w=mundo; s.mem,s.disk=struct.unpack_from('<2i',s.q,s.o); s.mapa=k.marc; s.L={}
    def roda(s,**arg):
        s.L=dict(arg); s.p=s.o+8; s.obj=s.w.self; s.n=0
        while True:
            s.n+=1; assert s.n<200000,'laco infinito'
            c=s.q[s.p]
            if c==4: return
            if c==6: s.p=s.mapa[s.u(s.p+1)]; continue
            if c==7:
                j=s.u(s.p+1); s.p+=5; v=s.ev()
                if not v: s.p=s.mapa[j]
                continue
            s.ev()
    def u(s,p): return struct.unpack_from('<I',s.q,p)[0]
    def ptr(s): v=struct.unpack_from('<i',s.q,s.p)[0]; s.p+=4; return s.nome(v)
    def nome(s,v): return s.a.ob(v) if v else None
    def pula(s): k=K(s.a,s.q,s.p); k.m=0; k.saltos=[]; k.e(); s.p=k.o
    def lv(s):    # destino
        c=s.q[s.p]; s.p+=1
        if c==0: n=s.ptr(); return lambda v:s.L.__setitem__(n,v)
        if c==1: n=s.ptr(); o=s.obj; return lambda v:o.__setitem__(n,v)
        if c==0x19: o=s.ev(); s.p+=8; v=s.obj; s.obj=o; r=s.lv(); s.obj=v; return r
        raise Exception(hex(c))
    def args(s):
        r=[]
        while s.q[s.p]!=0x16:
            if s.q[s.p]==0: n=struct.unpack_from('<i',s.q,s.p+1)[0]; r.append(('ref',s.nome(n),s.ev()))
            else: r.append(('val',None,s.ev()))
        s.p+=1; return r
    def ev(s):
        c=s.q[s.p]; s.p+=1
        if c==0: n=s.ptr(); return s.L.get(n,[] if n=='todos' else 0 if len(n)==1 else None)
        if c==1: n=s.ptr(); assert s.obj is not None,('membro de None',n); return s.obj.get(n)
        if c==0x0f: s.p+=4; d=s.lv(); d(s.ev()); return
        if c in(0x5f,0x14): d=s.lv(); d(s.ev()); return
        if c==0x17: return s.w.self
        if c==0x19: o=s.ev(); s.p+=8; v=s.obj; s.obj=o; assert o is not None; r=s.ev(); s.obj=v; return r
        if c in(0x1c,0x68):
            f=s.ptr(); o=s.obj; s.obj=s.w.self; a=s.args(); s.obj=o; return s.w.chama(s,o,f,a)
        if c==0x1d: v=struct.unpack_from('<i',s.q,s.p)[0]; s.p+=4; return v
        if c==0x1f: e=s.q.index(b'\0',s.p); v=s.q[s.p:e].decode(); s.p=e+1; return v
        if c==0x20: return s.ptr()
        if c==0x21: k=struct.unpack_from('<i',s.q,s.p)[0]; s.p+=8; return s.a.names[k]
        if c==0x24: s.p+=1; return s.q[s.p-1]
        if c in(0x27,0x28): return c==0x27
        if c==0x2a: return None
        if c==0x2b: s.p+=40; return 'T'
        if c==0x2e: t=s.ptr(); o=s.ev(); return o if o is not None and t in o.cls else None
        if c==0x67: return s.ev()
        if c==0x69:
            n=struct.unpack_from('<H',s.q,s.p)[0]; s.p+=6; i=s.ev(); r=None; ok=False
            for _ in range(n):
                k=s.ev(); s.p+=4
                if not ok and k==i: r=s.ev(); ok=True
                else: s.pula()
            if ok: s.pula()
            else: r=s.ev()
            return r
        raise Exception(hex(c))
class Mundo:
    def __init__(s,humanos,op='?game=hunt?listen?bIsPrivateMatch',priv=False):
        s.log=[]; s.self=O(cls=('RibeiraBots_C',),OptionsString=op,CounselorBehaviorTree='BT',GameState=O(cls=(),PlayerArray=[])); s.priv=priv; s.h=len(humanos); s.at=[]
        for x in humanos: s.self.GameState.PlayerArray.append(O(cls=('SCPlayerState','PlayerState'),PickedCounselorClass=x,humano=True))
    def chama(s,m,o,f,a):
        v=[x[2] for x in a]
        if f=='EqualEqual_NameName' or f=='EqualEqual_SoftClassReference': return v[0]==v[1]
        if f=='BooleanOR': return bool(v[0] or v[1])
        if f=='HasOption': return ('?'+v[1]) in v[0]
        if f=='IsCurrentGameSessionPrivate': return s.priv
        if f=='IsCurrentGameSessionLAN': return False
        if f=='Subtract_IntInt': return v[0]-v[1]
        if f=='Add_IntInt': return v[0]+v[1]
        if f=='Percent_IntInt': return v[0]%v[1]
        if f=='Less_IntInt': return v[0]<v[1]
        if f=='Not_PreBool': return not v[0]
        if f=='GetNumPlayers': return s.h
        if f=='RandomInteger': return random.randrange(v[0])
        if f=='IsValid': return v[0] is not None
        if f=='BeginDeferredActorSpawnFromClass': assert v[1]=='SCCounselorAIController' and v[3]==1; return O(cls=('SCCounselorAIController','Actor'))
        if f=='FinishSpawningActor':
            ps=O(cls=('SCPlayerState','PlayerState'),PickedCounselorClass=None); v[0]['PlayerState']=ps; s.self.GameState.PlayerArray.append(ps); s.at.append(v[0]); return v[0]
        if f=='Array_Length': return len(v[0])
        if f=='Array_Get': m.L[a[2][1]]=v[0][v[1]]; return
        if f=='ChangeName': v[0]['PlayerState']['nome']=v[1]; return
        if f=='HasFullyTraveled': assert o.bHasAckedPlayerState and o.nome; o['viajou']=True; return
        if f=='GetAllActorsOfClass': m.L[a[2][1]]=list(s.at); return
        if f=='K2_GetPawn': return o.get('corpo')
        if f=='RestartPlayer': assert v[0].corpo is None; v[0]['corpo']=O(cls=()); return
        if f=='RunBehaviorTree': assert v[0]=='BT' and o.corpo; o['bt']=1; return
        raise Exception(f)
if __name__=='__main__':
    a=A('/home/claude/bots/sai/Content/Blueprints/Ribeira/RibeiraBots'); cam=lambda v:f'/Game/Characters/Counselors/{v}/{v}_Counselor.{v}_Counselor_C'
    for hum in([None],[cam('Prep')],[cam('Nerd'),cam('Jock'),None],[cam(x) for x in('Nerd','Shelly','Tough','Prep','Head','Stoner','Jock')],[None]*8,[cam('Jock')]*4):
        for rep in range(200):
            w=Mundo(hum); s=Sim(a,'K2_OnSetMatchState',w)
            for st in('WaitingToStart','WaitingPreMatch','PreMatchIntro','InProgress','WaitingPostMatch'): s.roda(NewState=st)
            b=[x for x in w.self.GameState.PlayerArray if not x.humano]; assert len(b)==8-len(hum),len(b); c=[x.PickedCounselorClass for x in b]; assert None not in c and len(set(c))==len(c) and not set(c)&set(hum); assert all(x.viajou for x in b) and all(x.bt for x in w.at)
        print(len(hum),'pessoa(s):',[x.nome for x in b])
    w=Mundo([None],'?game=hunt'); s=Sim(a,'K2_OnSetMatchState',w); s.roda(NewState='WaitingPreMatch'); s.roda(NewState='InProgress'); print('publica: bots',len(w.at))
