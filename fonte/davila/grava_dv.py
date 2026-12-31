from base import *; from grava import troca; import shutil
sys.path.insert(0,'/home/claude/f13-ribeira/fonte'); from mod import tags,fstr; from ua import A; import hashlib
D=P+'dv/'; O=P+'CT/'; S=D+'mod/'; J='Characters/Killers/Jason/J3/'; sl,ch=pickle.load(open(D+'pronto.pkl','rb'))
def g(n,pt): m=SKM(O+J+'Mesh/Skeletal/'+n); troca(m,pt,S+J+'Mesh/Skeletal/'+n); r=SKM(S+J+'Mesh/Skeletal/'+n); L=r.lods[0]; print(n,[x[0] for x in r.mats],L['nv'],sum(s['nt'] for s in L['sec']),'z',L['pos'][:,2].min().round(1),L['pos'][:,2].max().round(1),'sobra',r.e['size']-(r.end-r.base))
g('Jason_BigNeck',list(enumerate(sl))); g('J3_Mask',[(0,ch)])
def tx(n,f,a=255):
    t=Tex(O+J+'Textures/Jason_V3_'+n); w,h=t.m[0][3:5]; im=np.asarray(Image.open(D+f+'.png').convert('RGB').resize((w,h),Image.LANCZOS)); t.put(np.dstack([im,np.full((h,w),a,'u1')])); t.salva(S+J+'Textures/Jason_V3_'+n)
from tex import Tex
for a,b in(('Head','pele'),('Torso','torso'),('Pants','pernas'),('Mask','chapeu')): tx(a+'_Diffuse',b+'_D'); tx(a+'_Normal',b+'_N'); tx(a+'_RMA',b+'_R',{'Head':47,'Torso':12}.get(a,255))
tx('Eyes_Diffuse','olho_D')
# nome: "Part" + "3" -> "Senhor" + "Davila"
a=A(O+J+'Jason_BigNeck'); h=bytearray(a.h); x=bytearray(a.x); e=next(e for e in a.exp if e['name'].startswith('Default__Jason_BigNeck')); ts=[q for q in tags(a,e) if q[2]=='TextProperty']; print(ts); novo={'Part':'Senhor','3':'Davila'}; delta=0
for n,ix,t,so,sz,d in reversed(ts):
    q=bytes(x[d:d+sz]); assert q[4]==0; ns=9; k=struct_l=int.from_bytes(q[ns:ns+4],'little') if q[5:9]==b'\0\0\0\0' else None
    if k is None: ns=10; k=int.from_bytes(q[10:14],'little')
    o=ns+4+k; v=q[o+4:].rstrip(b'\0').decode(); w=novo[v]; nv=q[:ns]+fstr(hashlib.md5((n+w).encode()).hexdigest().upper())+fstr(w); x[d:d+sz]=nv; x[so:so+4]=len(nv).to_bytes(4,'little'); delta+=len(nv)-sz; print(n,v,'->',w)
import struct
tot=len(a.h)+len(a.x); c=[o for o in range(a.after,a.after+200) if struct.unpack_from('<q',h,o)[0]==tot-4]; assert len(c)==1; struct.pack_into('<q',h,c[0],tot-4+delta); struct.pack_into('<q',h,e['entry']+28,e['size']+delta)
for q in a.exp:
    if q['off']>e['off']: struct.pack_into('<q',h,q['entry']+36,q['off']+delta)
open(S+J+'Jason_BigNeck.uasset','wb').write(h); open(S+J+'Jason_BigNeck.uexp','wb').write(x); b=A(S+J+'Jason_BigNeck'); f=[q for q in b.exp if q['name']==e['name']][0]; print([ (q[0],bytes(b.x[q[5]:q[5]+q[4]])[-8:]) for q in tags(b,f) if q[2]=='TextProperty'])
