import struct,zlib
T=[]
for i in range(256):
    c=i<<24
    for _ in range(8): c=((c<<1)^0x04C11DB7 if c&0x80000000 else c<<1)&0xffffffff
    T.append(c)
def h1(s):
    h=0
    for ch in s.upper(): h=((h>>8)&0xffffff)^T[(h^ord(ch))&255]
    return h&0xffff
def h2(s): return zlib.crc32(b''.join(struct.pack('<I',ord(c)) for c in s))&0xffff
def renomeia(h,de,para):
    """troca 'de' por 'para' (mesmo tamanho) na tabela de nomes, refazendo os hashes"""
    assert len(de)==len(para); from ua import A
    b=bytearray(h); o=struct.unpack_from('<i',b,0) and 193; k=0
    n=struct.unpack_from('<i',b,41)[0]
    while True:
        L=struct.unpack_from('<i',b,o)[0]
        if not 0<L<300 or b[o+3+L]!=0: break
        s=bytes(b[o+4:o+3+L]).decode('latin1'); assert struct.unpack_from('<2H',b,o+4+L)==(h1(s),h2(s)),s
        if de in s: s=s.replace(de,para); b[o+4:o+3+L]=s.encode('latin1'); struct.pack_into('<2H',b,o+4+L,h1(s),h2(s)); k+=1
        o+=8+L
        if o>=lim(h): break
    return bytes(b),k
def lim(h):
    from ua import A
    return LIM
if __name__=='__main__':
    import nomes as M,os
    from ua import A
    P='/home/claude/roinha/'; B='Characters/Counselors/Nerd/Materials/Clothing_Default/'
    for pc in('Shirt','Pants','Shoes'):
        p=P+'C/Nerd/Materials/Clothing_Default/MI_Nerd_Default_%s_Var01'%pc; a=A(p); M.LIM=a.io
        for v in range(2,13):
            h,k=M.renomeia(a.h,'Default_%s_Var01'%pc,'Default_%s_Var%02d'%(pc,v)); assert k==2,k; d=P+'mod/'+B; os.makedirs(d,exist_ok=True); q=d+'MI_Nerd_Default_%s_Var%02d'%(pc,v); open(q+'.uasset','wb').write(h); open(q+'.uexp','wb').write(a.x); r=A(q); assert r.exp[0]['name'].endswith('Var%02d'%v)
    print('variantes ok')
