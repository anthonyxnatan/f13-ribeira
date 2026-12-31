import struct,os,numpy as np,texture2ddecoder as D,etcpak
from ua import A
from PIL import Image
class Tex:
    def __init__(s,p):
        a=s.a=A(p); s.p=p; e=a.exp[-1]; b=s.x=bytearray(a.x); s.ub=bytearray(open(p+'.ubulk','rb').read()) if os.path.exists(p+'.ubulk') else None
        s.start=len(a.h)+len(a.x)-4
        i=b.index(b'PF_',e['off']-a.hs); L=struct.unpack_from('<i',b,i-4)[0]; s.fmt=bytes(b[i:i+L-1]).decode(); s.w,s.h=struct.unpack_from('<2i',b,i-16)
        o=i+L; first,n=struct.unpack_from('<2i',b,o); o+=8; s.m=[]
        for _ in range(n):
            ck,fl,c,sz=struct.unpack_from('<iIii',b,o); off=struct.unpack_from('<q',b,o+16)[0]; o+=24
            if fl&0x40: s.m.append(('x',o,sz)); o+=sz
            else: s.m.append(('u',off+s.start,sz))
            w,h=struct.unpack_from('<2i',b,o); o+=8; s.m[-1]+=(w,h)
    def raw(s,k): t,o,z,w,h=s.m[k]; return bytes((s.x if t=='x' else s.ub)[o:o+z]),w,h
    def img(s,k=0):
        r,w,h=s.raw(k); f={'PF_DXT1':D.decode_bc1,'PF_DXT5':D.decode_bc3,'PF_BC5':D.decode_bc5,'PF_BC7':D.decode_bc7}[s.fmt]
        im=np.frombuffer(f(r,w,h),'u1').reshape(h,w,4)[:,:,[2,1,0,3]].copy()
        if s.fmt=='PF_BC5':
            n=im[:,:,:2]/127.5-1; im[:,:,2]=(np.sqrt(np.clip(1-(n**2).sum(2),0,1))*127.5+127.5); im[:,:,3]=255
        return im
    def put(s,im):
        """im RGBA uint8 no tamanho do mip 0; refaz todos os mips"""
        cur=Image.fromarray(im)
        for t,o,z,w,h in s.m:
            q=np.array(cur.resize((w,h),Image.LANCZOS if w<cur.width else Image.BICUBIC) if cur.size!=(w,h) else cur)
            W,H=max(4,(w+3)//4*4),max(4,(h+3)//4*4)
            if (W,H)!=(w,h): q=np.pad(q,((0,H-h),(0,W-w),(0,0)),'edge')
            if s.fmt=='PF_BC5':
                n=q[:,:,:3]/127.5-1; n/=np.maximum(1e-4,np.linalg.norm(n,axis=2,keepdims=True)); q=q.copy(); q[:,:,:3]=np.clip(n*127.5+127.5,0,255)
            by=q[:,:,[2,1,0,3]].tobytes()
            by=ENC[s.fmt](q,W,H); assert len(by)==z,(s.fmt,w,h,len(by),z)
            if t=='x': s.x[o:o+z]=by
            else: s.ub[o:o+z]=by
    def salva(s,p):
        os.makedirs(os.path.dirname(p),exist_ok=True)
        open(p+'.uasset','wb').write(s.a.h); open(p+'.uexp','wb').write(s.x)
        if s.ub is not None: open(p+'.ubulk','wb').write(s.ub)
def _e(f,ordem):
    return lambda q,w,h: f(np.ascontiguousarray(q[:,:,ordem]).tobytes(),w,h)
ENC={}
def calibra():
    # descobre a ordem de canais que cada codificador espera, testando ida e volta
    t=np.zeros((16,16,4),'u1'); t[:]=(200,90,30,255); 
    for fmt,f,d,ch in(('PF_DXT1',etcpak.compress_bc1,D.decode_bc1,3),('PF_DXT5',etcpak.compress_bc3,D.decode_bc3,4),('PF_BC5',etcpak.compress_bc5,D.decode_bc5,2)):
        for o in([0,1,2,3],[2,1,0,3]):
            r=np.frombuffer(d(_e(f,o)(t,16,16),16,16),'u1').reshape(16,16,4)[:,:,[2,1,0,3]]
            if np.abs(r[4,4,:ch].astype(int)-t[4,4,:ch]).max()<12: ENC[fmt]=_e(f,o); break
        else: raise Exception(fmt+str(r[4,4]))
calibra()
