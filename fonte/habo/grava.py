# Habo Man: Jason 100% novo na pasta JH. Os arquivos do Maid Caio (feitos do Jason 3) servem de molde; tudo com nome proprio
import sys,struct,hashlib,re,shutil,glob,types; sys.path[:0]=['/home/claude/roinha/mh','/home/claude/roinha/am','/home/claude/f13-ribeira/fonte']
from grava_am import troca,tangente,J_; from gb import *; from tex import Tex; from ua import A; from trajes import cab; from nomes import h1,h2; from mod import tags,fstr; from alinha import alinha
from importlib.machinery import SourceFileLoader as SL; q8=SL("gv",P+"grava.py").load_module().q8
MC='/home/claude/f13-ribeira/mods/Maid Caio/Content/'; S=P+'mh/mod/'; O=P+'mh/'; K='Characters/Killers/Jason/'
def novo(s): return s.replace('Jason/JX/','Jason/JH/').replace('JX_','JH_').replace('Jasons_JX','Jasons_JH').replace('_JX_','_JH_').replace('Jason_Uber','Jason_Habo').replace('AfterImage_Uber','AfterImage_Habo').replace('Jason_MaidB','Jason_HaboB').replace('Jason_X','Jason_H').replace('JasonX_','JasonH_').replace('Jason_VX_','Jason_VH_')
def ren(src,dst):                                    # troca nomes de mesmo tamanho na tabela, refazendo os hashes
    a=A(src); b=bytearray(a.h); o,v=cab(bytes(b))['nomes']; q=v; k=0
    for _ in range(cab(bytes(b))['nn'][1]):
        L=struct.unpack_from('<i',b,q)[0]; assert L>0; s=bytes(b[q+4:q+3+L]).decode('latin1'); n=novo(s); assert len(n)==len(s); 
        if n!=s: b[q+4:q+3+L]=n.encode('latin1'); struct.pack_into('<2H',b,q+4+L,h1(n),h2(n)); k+=1
        q+=8+L
    os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst+'.uasset','wb').write(b); shutil.copy(src+'.uexp',dst+'.uexp')
    if os.path.exists(src+'.ubulk'): shutil.copy(src+'.ubulk',dst+'.ubulk')
    r=A(dst); assert not [x for x in r.names if 'JX' in x or 'Uber' in x or 'Maid' in x],[x for x in r.names if 'JX' in x or 'Uber' in x or 'Maid' in x]; return k
shutil.rmtree(S,ignore_errors=True)
for f in glob.glob(MC+'**/*.uasset',recursive=True):
    r=f[len(MC):-7]
    if 'Select_Widget' in r: continue
    print(novo(r),ren(MC+r,S+novo(r)))
sys.modules.setdefault('dcab',types.ModuleType('dcab')); src=open(P+'dv/base.py').read().split("if __name__")[0].replace("import dcab as K",""); D={}; exec(src.replace("from roupa import *;","from roupa import *\n"),D); leva=D['leva']; print('escala',round(float(D['ESC']),3))
G=pickle.load(open(O+'geo.pkl','rb')); L={k:J_(tangente(leva(dict(G[k])))) for k in('pele','olho','cima','baixo','tiara')}; KS=K+'JH/Mesh/Skeletal/'
m=SKM(S+KS+'Jason_H'); jp=D['MJ'].pose; print([x[0] for x in m.mats],np.abs(D['globais'](m)[:,:3,3]-D['GJ'][:,:3,3]).max().round(3))
troca(m,[(0,L['pele']),(1,L['olho']),(2,L['cima']),(3,L['baixo'])],S+KS+'Jason_H',jp); k=SKM(S+KS+'JH_Mask'); troca(k,[(0,L['tiara'])],S+KS+'JH_Mask',jp if k.pose.shape==jp.shape else None)
for f in('Jason_H','JH_Mask'): r=SKM(S+KS+f); q=r.lods[0]; print(f,q['nv'],sum(s['nt'] for s in q['sec']),'z',q['pos'][:,2].min().round(1),q['pos'][:,2].max().round(1),'sobra',r.e['size']-(r.end-r.base))
for alvo,(f,c3) in dict(Head=('pele',('D','N','RMA')),Body=('cima',('D','NOR','RMA')),Pants=('baixo',('D','NOR','RMA')),Mask=('tiara',('D','NOR','RMA'))).items():
    for c,suf in zip('DNR',c3): b=S+K+f'JH/Textures/JasonH_{alvo}_{suf}'; t=Tex(b); w,h=t.m[0][3:5]; im=np.asarray(Image.open(O+f+'_'+c+'.png').convert('RGB').resize((w,h),Image.LANCZOS)); t.put(np.dstack([im,np.full((h,w),255,'u1')])); t.salva(b)
# ---- nome
s=open(P+'mc/grava2.py').read(); a_=s.index("def cresce("); b_=s.index("p=S+K+'JX/Jason_Uber'"); exec(s[a_:b_])
p=S+K+'JH/Jason_Habo'; a=A(p); e=next(e for e in a.exp if e['name']=='Default__Jason_Habo_C'); ed=[]
for n,ix,t,so,sz,d in tags(a,e):
    if t!='TextProperty': continue
    q=bytes(a.x[d:d+sz]); ns=9; k=int.from_bytes(q[ns:ns+4],'little') if q[5:9]==b'\0\0\0\0' else None
    if k is None: ns=10; k=int.from_bytes(q[10:14],'little')
    v=q[ns+4+k+4:].rstrip(b'\0').decode(); w={'Maid':'Habo','Caio':'Man'}[v]; nv=q[:ns]+fstr(hashlib.md5((n+w).encode()).hexdigest().upper())+fstr(w); ed+=[(d,d+sz,nv),(so,so+4,len(nv).to_bytes(4,'little'))]; print(n,v,'->',w)
cresce(p,ed)
# ---- oculos no chao
s=open(P+'mc/grava2.py').read(); s=s[s.index("def prop():"):]; s=s[:s.index("\nprop()")]; s=s.replace("n1=K+'JX/Mesh/Static/JX_Mask_Prop'; copia(n0,n1,","n1=K+'JH/Mesh/Static/JH_Mask_Prop'; (lambda *z:0)(n0,n1,"); exec(s); prop(); print('gravado')
