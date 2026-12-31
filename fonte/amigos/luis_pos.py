# acertos da vaga do Mitch: esconde os oculos soltos, usa os cilios do Adam e da uma imagem propria de desbloqueio
import sys,os,struct,glob; sys.path.insert(0,'/home/claude/roinha')
import numpy as np
from ua import A; from trajes import troca_nomes,cab; from posa import MOD
O='/home/claude/roinha/C/Stoner/'; D=MOD+'Luis Labunda/Content/'; S=D+'Characters/Counselors/Stoner/'
def oculos(nome):
    p=O+'Meshes/Static/'+nome; x=bytearray(open(p+'.uexp','rb').read()); k=0; o=0
    while o<len(x)-16:                               # buffer de posicoes do StaticMesh: stride 12, n, 12, n, dados
        a,n,b,m=struct.unpack_from('<4i',x,o)
        if a==12 and b==12 and n==m and 100<n<99999 and o+16+12*n<=len(x):
            v=np.frombuffer(bytes(x[o+16:o+16+12*n]),'<f4').reshape(n,3); assert np.isfinite(v).all() and np.abs(v).max()<500; x[o+16:o+16+12*n]=np.tile(v.mean(0).astype('<f4'),(n,1)).tobytes(); k+=1; o+=16+12*n
        else: o+=1
    assert k>=1,nome; q=S+'Meshes/Static/'+nome; os.makedirs(os.path.dirname(q),exist_ok=True); open(q+'.uexp','wb').write(x); open(q+'.uasset','wb').write(open(p+'.uasset','rb').read()); print('oculos escondidos',nome,k)
def cilios(src,dst,de,velho):
    T='/Game/Characters/Counselors/Tough/Materials/M_Tough_Guy_Hair_Inst'; f=lambda s:{velho:T,de:T.split('/')[-1]}.get(s,s); k=troca_nomes(src,dst,f); a=A(dst); b=bytearray(a.h); ic=a.names.index('MaterialInstanceConstant'); n=0
    io=a.io
    for i,(c,o,nm) in enumerate(a.imp):
        if nm=='M_Tough_Guy_Hair_Inst':
            e=io+28*i; assert struct.unpack_from('<i',b,e+8)[0]==a.names.index(c); struct.pack_into('<ii',b,e+8,ic,0); n+=1
    open(dst+'.uasset','wb').write(b); r=A(dst); print('cilios',dst.split('/')[-1],k,n,[(c,m) for c,_,m in r.imp if 'Hair' in m]); assert n>=1
if __name__=='__main__':
    oculos('Stoner_Glasses'); oculos('Stoner_Glasses_Broken'); B='/Game/Characters/MasterMaterials/HairMaster_Beard_04_m'
    cilios(S+'Meshes/Body/Stoner_Face',S+'Meshes/Body/Stoner_Face','HairMaster_Beard_04_m',B); cilios(S+'Meshes/Body/Stoner_Jawrip',S+'Meshes/Body/Stoner_Jawrip','MI_Stoner_Guy_Hair_Inst','/Game/Characters/Counselors/Stoner/Materials/Body/MI_Stoner_Guy_Hair_Inst'); cilios(O+'Stoner_BeautyPose',S+'Stoner_BeautyPose','HairMaster_Beard_04_m',B)
    u='UI/Unlocks/Characters/Img_CharUnlock_Counselors_'; f=lambda s:s.replace('Counselors_Stoner','Counselors_Luis'); assert troca_nomes(D+u+'Stoner',D+u+'Luis',f)==2; [os.remove(D+u+'Stoner'+e) for e in('.uasset','.uexp')]
