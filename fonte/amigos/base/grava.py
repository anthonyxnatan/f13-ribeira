import struct,numpy as np,os
from skm import SKM
from ua import A
def q8(v,w=None):
    b=np.clip(np.round((v+1)*127.5),0,255).astype('u1'); return np.c_[b,np.full(len(v),0,'u1') if w is None else w]
def lod_bytes(partes,tp,pais,uvs=2):
    """partes=[(slot,V)]: um trecho por material. V: pos,n,tn,sg,uv(n,2,2),gb,bw,t"""
    nc=max(V['bw'].shape[1] for _,V in partes); pad=lambda x:np.pad(x,((0,0),(0,nc-x.shape[1])))
    partes=[(k,{**V,'bw':pad(V['bw']),'gb':pad(V['gb'])}) for k,V in partes]
    o=bytearray(b'\1\0'); o+=struct.pack('<i',len(partes)); v0=i0=0; idx=[]; vb=[]; wb=[]; usados=set()
    for slot,V in partes:
        W=V['bw'].astype(int); gb=V['gb']; u=np.unique(gb[W>0]); usados|=set(u.tolist()); mp=np.zeros(256,int); mp[u]=np.arange(len(u)); loc=np.where(W>0,mp[gb],0).astype('u1'); nv=len(V['pos']); nt=len(V['t']); mi=int((W>0).sum(1).max())
        assert (W.sum(1)==255).all() and len(u)<=75,(np.unique(W.sum(1)),len(u))
        o+=b'\1\0'+struct.pack('<HIIi',slot,i0,nt,0)+bytes.fromhex('00ffffcd00000000')+struct.pack('<iI',1,v0)+struct.pack('<i',len(u))+u.astype('<u2').tobytes()+struct.pack('<ii',nv,mi)+struct.pack('<iii',0,0,0)+struct.pack('<h',-1)+bytes(16)+struct.pack('<i',-1)
        idx.append(V['t']+v0); v0+=nv; i0+=3*nt
        uv=V['uv']; uv=uv if uv.shape[1]==uvs else np.repeat(uv[:,:1],uvs,1)
        vb.append(np.c_[q8(V['tn']),q8(V['n'],V['sg']),np.ascontiguousarray(V['pos'].astype('<f4')).view('u1').reshape(nv,12),np.ascontiguousarray(uv.astype('<f2')).view('u1').reshape(nv,4*uvs)]); wb.append(np.c_[loc,V['bw'].astype('u1')])
    I=np.concatenate(idx).ravel(); assert v0<65536; vb=np.concatenate(vb); wb=np.concatenate(wb)
    bulk=lambda es,n,b: struct.pack('<ii',es,n)+b
    o+=b'\2'+bulk(2,len(I),I.astype('<u2').tobytes())
    act=set()
    for b in usados:
        while b>=0 and b not in act: act.add(b); b=pais[b]
    act=sorted(act); o+=struct.pack('<i',len(act))+np.array(act,'<u2').tobytes(); o+=struct.pack('<II',0,v0)
    req=list(range(len(pais))); o+=struct.pack('<i',len(req))+np.array(req,'<u2').tobytes(); o+=struct.pack('<i',v0)+np.arange(v0,dtype='<i4').tobytes()+struct.pack('<i',v0-1)+struct.pack('<I',uvs)
    o+=tp['vhead']+bulk(vb.shape[1],v0,vb.tobytes()); o+=b'\1\0'+struct.pack('<ii',int(nc>4),v0)+bulk(2*nc,v0,wb.tobytes())
    T=I.reshape(-1,3); a,b,c=T.T; adj=np.stack([a,b,c,a,b,b,c,c,a,a,b,c],1).ravel(); o+=b'\2'+bulk(2,len(adj),adj.astype('<u2').tobytes()); return bytes(o)
def modelo(m):
    """localiza os pedacos do arquivo do jogo que sao reaproveitados"""
    L=m.lods[0]; b=m.a.x; vo=L['voff']-8; return dict(vhead=b[vo-34:vo])
def troca(m,partes,destino,pose=None,extra=None):
    """regrava o SkeletalMesh dentro do arquivo m (mesmos nomes, materiais e ossos); extra={export: bytes}"""
    a=m.a; b=bytes(a.x); tp=modelo(m); nu=struct.unpack_from('<I',tp['vhead'],2)[0]
    pre=bytearray(b[m.base:m.lods_off+4]); 
    P=np.concatenate([V['pos'] for _,V in partes]); 
    if pose is not None: assert pose.shape==m.pose.shape; k=m.pose_off-m.base; pre[k:k+pose.size*4]=pose.astype('<f4').tobytes()
    mn,mx=P.min(0),P.max(0); c=(mn+mx)/2; e=(mx-mn)/2; k=m.bounds_off-m.base; pre[k:k+28]=struct.pack('<7f',*c,*e,np.linalg.norm(P-c,axis=1).max())
    from mod import tags; cor=[d-2 for n,ix,t,so,sz,d in tags(a,m.e) if n=='bHasVertexColors']      # nao gravo cores por vertice: a marca tem que ser 0, senao o jogo cai
    if cor: pre[cor[0]-m.base]=0
    novo=bytes(pre)+lod_bytes(partes,tp,[p for _,p in m.bones],nu)+b[m.end:m.base+m.e['size']]
    por={m.e['name']:novo}; por.update(extra or {}); exporta(a,por,destino)
def exporta(a,por,destino):
    h=bytearray(a.h); x=bytearray(); off=len(a.h); fim=max(e['off']+e['size'] for e in a.exp)-a.hs
    for e in sorted(a.exp,key=lambda e:e['off']):
        d=por.get(e['name'],bytes(a.x[e['off']-a.hs:e['off']-a.hs+e['size']])); struct.pack_into('<q',h,e['entry']+28,len(d)); struct.pack_into('<q',h,e['entry']+36,off+len(x)); x+=d
    x+=a.x[fim:]; tot=len(a.h)+len(a.x); cand=[o for o in range(a.after,a.after+200) if struct.unpack_from('<q',h,o)[0]==tot-4]; assert len(cand)==1; struct.pack_into('<q',h,cand[0],len(h)+len(x)-4)
    os.makedirs(os.path.dirname(destino),exist_ok=True); open(destino+'.uasset','wb').write(h); open(destino+'.uexp','wb').write(x)
