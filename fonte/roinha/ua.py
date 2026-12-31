import struct,sys
class A:
    def __init__(s,p):
        s.h=open(p+'.uasset','rb').read(); s.x=open(p+'.uexp','rb').read(); s.o=0; s.b=s.h
        s.i();lv=s.i();s.i();s.ue4=s.i();s.i()
        n=s.i(); s.o+=20*n
        s.hs=s.i(); s.folder=s.fs(); s.flags=s.u(); nc=s.i();no=s.i(); 
        s.meta=(lv,s.ue4,s.hs,s.folder,hex(s.flags),nc,no); s.after=s.o
        s.gc=s.i();s.go=s.i(); s.ec=s.i();s.eo=s.i();s.ic=s.i();s.io=s.i()
        s.o=no; s.names=[]
        for _ in range(nc): s.names.append(s.fs()); s.o+=4
        s.o=s.io; s.imp=[]
        for _ in range(s.ic):
            a=s.nm();c=s.nm();out=s.i();n=s.nm(); s.imp.append((c,out,n))
        s.o=s.eo; s.exp=[]
        st=(s.eo,)
        for _ in range(s.ec):
            p0=s.o; cl=s.i();su=s.i();te=s.i();ou=s.i();n=s.nm();fl=s.u();sz=s.q();off=s.q(); s.o=p0+104
            s.exp.append(dict(cls=cl,name=n,size=sz,off=off,entry=p0))
    def i(s): v=struct.unpack_from('<i',s.b,s.o)[0]; s.o+=4; return v
    def u(s): v=struct.unpack_from('<I',s.b,s.o)[0]; s.o+=4; return v
    def q(s): v=struct.unpack_from('<q',s.b,s.o)[0]; s.o+=8; return v
    def f(s): v=struct.unpack_from('<f',s.b,s.o)[0]; s.o+=4; return v
    def by(s): v=s.b[s.o]; s.o+=1; return v
    def fs(s):
        n=s.i()
        if n==0: return ''
        if n<0: r=s.b[s.o:s.o-2*n-2].decode('utf-16le'); s.o+=-2*n
        else: r=s.b[s.o:s.o+n-1].decode('latin1'); s.o+=n
        return r
    def nm(s):
        k=s.i();n=s.i(); return s.names[k]+(f'_{n-1}' if n else '')
    def ob(s,k): return 'None' if k==0 else (s.imp[-k-1][2] if k<0 else s.exp[k-1]['name'])
    def props(s,ind=0,end=None):
        while True:
            at=s.o; n=s.nm()
            if n=='None': return
            t=s.nm(); sz=s.i(); ix=s.i(); ex=''
            if t=='StructProperty': ex=s.nm(); s.o+=16
            elif t=='BoolProperty': ex=s.by()
            elif t in('ByteProperty','EnumProperty','ArrayProperty','SetProperty'): ex=s.nm()
            elif t=='MapProperty': ex=(s.nm(),s.nm())
            if s.by(): s.o+=16
            d=s.o; v=''
            if t=='FloatProperty': v=s.f()
            elif t=='IntProperty': v=s.i()
            elif t=='ObjectProperty': v=s.ob(s.i())
            elif t=='NameProperty': v=s.nm()
            elif t=='TextProperty': v=s.b[d:d+sz]
            elif t in('ByteProperty','EnumProperty') and sz==8: v=s.nm()
            elif sz<40: v=s.b[d:d+sz].hex()
            print('  '*ind+f'@{d} {n}[{ix}] {t} {ex} sz={sz} {v}')
            if t=='StructProperty' and ex not in('Vector','Rotator','LinearColor','Guid','Color','Vector2D','Quat','Box','SoftObjectPath'):
                try: s.props(ind+1)
                except Exception as e: print('  '*ind+' ?',e)
            s.o=d+sz
if __name__=='__main__':
    a=A(sys.argv[1]); print(a.meta,len(a.h),len(a.x))
    for e in a.exp:
        print('\n##',e['name'],a.ob(e['cls']),e['size'],e['off'])
        if e['name'].startswith('Default__') or len(sys.argv)>2:
            a.b=a.x;a.o=e['off']-a.hs
            try:a.props()
            except Exception as x: print('ERR',x)
