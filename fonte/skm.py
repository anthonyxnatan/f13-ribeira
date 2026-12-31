import struct,sys,numpy as np
from ua import A
class SKM:
    def __init__(s,p,name=None,v=False):
        a=s.a=A(p); s.path=p
        e=s.e=[e for e in a.exp if a.ob(e['cls'])=='SkeletalMesh'][0]; s.base=e['off']-a.hs
        a.b=a.x; a.o=s.base
        while True:
            n=a.nm()
            if n=='None': break
            t=a.nm(); sz=a.i(); a.i()
            if t=='StructProperty': a.nm(); a.o+=16
            elif t=='BoolProperty': a.by()
            elif t in('ByteProperty','EnumProperty','ArrayProperty','SetProperty'): a.nm()
            elif t=='MapProperty': a.nm();a.nm()
            if a.by(): a.o+=16
            a.o+=sz
        assert a.i()==0; a.o+=2; s.bounds_off=a.o; a.o+=28
        s.mats=[]
        for _ in range(a.i()):
            m=a.ob(a.i()); sl=a.nm(); a.o+=24; s.mats.append((m,sl))
        s.bones=[(a.nm(),a.i()) for _ in range(a.i())]
        n=a.i(); s.pose=np.frombuffer(a.b,'<f4',n*10,a.o).reshape(n,10).copy(); s.pose_off=a.o; a.o+=n*40
        n=a.i(); a.o+=12*n
        s.cooked=1; s.lods=[]
        if v: print('lods at',a.o,'cooked',s.cooked)
        s.lods_off=a.o
        for l in range(a.i()): s.lods.append(s.lod(a,v))
        s.end=a.o
    def bulk(s,a):
        es=a.i(); n=a.i(); o=a.o; a.o+=es*n; return es,n,o
    def lod(s,a,v):
        L={}; g,c=a.by(),a.by(); L['sec']=[]
        for _ in range(a.i()):
            a.o+=2; S={}
            S['mat']=struct.unpack_from('<H',a.b,a.o)[0]; a.o+=2
            S['i0']=a.u(); S['nt']=a.u(); S['rt']=a.i(); a.o+=8; S['shadow']=a.i(); S['v0']=a.u()
            n=a.i(); S['bm']=list(struct.unpack_from(f'<{n}H',a.b,a.o)); a.o+=2*n
            S['nv']=a.i(); S['mi']=a.i()
            n=a.i(); 
            if n: S['cloth']=n; a.o+=64*n
            n=a.i(); a.o+=12*n; n=a.i(); a.o+=12*n
            a.o+=2; a.o+=20
            if v: print({k:(x if k!='bm' else len(x)) for k,x in S.items()},a.o)
            assert 0<S['nv']<99999 and S['mi']<=8,S
            L['sec'].append(S)
        L['isz']=a.by(); es,n,o=s.bulk(a); assert es==L['isz'],(es,L['isz'],a.o); L['idx_off']=o; L['idx']=np.frombuffer(a.b,'<u2' if es==2 else '<u4',n,o).astype(int)
        n=a.i(); L['act']=struct.unpack_from(f'<{n}H',a.b,a.o); a.o+=2*n
        L['size']=a.u(); L['nv']=a.u()
        n=a.i(); L['req']=struct.unpack_from(f'<{n}H',a.b,a.o); a.o+=2*n
        n=a.i(); a.o+=4*n; L['mimp']=n; a.i()
        L['nuv']=a.u()
        if v: print('nv',L['nv'],'nuv',L['nuv'],'at',a.o)
        a.o+=2; nu=a.u(); full=a.i(); 
        L['full']=full; a.o+=24
        es,n,o=s.bulk(a)
        if v: print('vbuf',es,n,o,'nu',nu,'full',full)
        L['vs']=es; L['voff']=o; assert n==L['nv']
        raw=np.frombuffer(a.b,'u1',es*n,o).reshape(n,es)
        L['tx']=raw[:,:4].copy(); L['tz']=raw[:,4:8].copy(); L['pos']=raw[:,8:20].copy().view('<f4').reshape(n,3)
        L['uv']=raw[:,20:20+(8 if full else 4)*nu].copy().view('<f4' if full else '<f2').reshape(n,nu,2).astype('f4')
        a.o+=2; ex=a.i(); a.i(); es,n,o=s.bulk(a)
        if v: print('weights',es,n,ex)
        assert n==L['nv']; k=es//2; r=np.frombuffer(a.b,'u1',es*n,o).reshape(n,es); L['bi']=r[:,:k].copy(); L['bw']=r[:,k:].copy(); L['woff']=o
        # indices globais de osso
        gb=np.zeros_like(L['bi'],int)
        for S in L['sec']:
            q=slice(S['v0'],S['v0']+S['nv']); bm=np.array(S['bm']); gb[q]=bm[np.minimum(L['bi'][q],len(bm)-1)]
        L['gb']=gb
        s.tail=a.o
        # cores (se houver) e adjacencia: achadas pelo formato
        vc=s.vcol if hasattr(s,'vcol') else None
        o0=a.o
        for tryc in (False,True):
            a.o=o0
            try:
                if tryc:
                    a.o+=2; st=a.i(); nn=a.i(); 
                    if nn: es,n,o=s.bulk(a); assert es==4 and n==L['nv']; L['col']=np.frombuffer(a.b,'u1',4*n,o).reshape(n,4); L['coff']=o
                    
                dz=a.by(); es,n,o=s.bulk(a); assert dz in(2,4) and es==dz and n%12==0; L['adj']=n; break
            except (AssertionError,struct.error): continue
        else: raise Exception('adj %d'%o0)
        if any('cloth' in S for S in L['sec']):
            a.o+=2; es,n,o=s.bulk(a); 
            m=a.i(); a.o+=8*m
        if v: print('fim lod',a.o)
        return L
def tz(t): return (t[:,:3].astype('f4')/127.5-1)
if __name__=='__main__':
    for p in sys.argv[1:]:
        try:
            m=SKM(p); print(p.split('/')[-1],[x[0] for x in m.mats],'ossos',len(m.bones)); 
            for i,L in enumerate(m.lods): print('  LOD',i,'v',L['nv'],'t',len(L['idx'])//3,'uv',L['nuv'],[(S['mat'],S['nt']) for S in L['sec']],'z',L['pos'][:,2].min().round(1),L['pos'][:,2].max().round(1), 'cloth' if any('cloth' in S for S in L['sec']) else '')
            print('  sobra',m.e['size']-(m.end-m.base))
        except Exception as x:
            import traceback; print(p,'ERRO',repr(x)); 
