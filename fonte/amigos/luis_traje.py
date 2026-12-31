# segundo traje do Luis: ocupa o lugar do traje de praia do GusGus (que so repetia a roupa padrao dele)
import sys,os,struct,glob,shutil; sys.path.insert(0,'/home/claude/roinha')
from ua import A; from trajes import troca_nomes; from mod import tags,fstr; import hashlib
P='/home/claude/roinha/'; G='/Game/Characters/Counselors/'; pn=lambda p:p.split('/')[-1]
def ren(src,dst,pares):
    f=lambda s:next((s.replace(a,b) for a,b in pares if s==a or s.startswith(a+'.')),s); os.makedirs(os.path.dirname(dst),exist_ok=True); return troca_nomes(src,dst,f)
def moldes():                                        # pecas do traje novo = arquivos do traje padrao com outro nome
    C=P+'C/Stoner/Meshes/'; a_=G+'Stoner/Meshes/Clothing_Default/'; b_=G+'Stoner/Meshes/Clothing_Halloween/'; m=G+'Stoner/Materials/'
    for s in('','_HeartPunch','_Dismemberment_Arm_L','_Dismemberment_Arm_R','_Dismemberment_Leg_L'):
        x,y='Stoner_Clothing_Default'+s,'Stoner_Clothing_Halloween'+s; pr=[(a_+x,b_+y),(x,y)]
        for i,q in enumerate(('Shirt','Pants','Shoes')): u,w=f'MI_Stoner_Default_{q}_Var01',f'MI_Stoner_Halloween_Shirt_Var0{i+1}'; pr+=[(m+'Clothing_Default/'+u,m+'Clothing_Halloween/'+w),(u,w)]
        ren(C+'Clothing_Default/'+x,C+'Clothing_Halloween/'+y,pr)
def texto(p,campo,novo):
    a=A(p); h=bytearray(a.h); x=bytearray(a.x); e=next(e for e in a.exp if e['name'].startswith('Default__')); 
    for n,ix,t,so,sz,d in list(tags(a,e)):
        if n!=campo: continue
        v=bytes(x[d:d+9])+fstr(hashlib.md5((campo+novo).encode()).hexdigest().upper()); assert x[d+5:d+9]==b'\0\0\0\0'; v=bytes(x[d:d+9])+v[9:]+fstr(novo); dl=len(v)-sz; x[d:d+sz]=v; struct.pack_into('<i',x,so,len(v)); tot=len(a.h)+len(a.x); c=[o for o in range(a.after,a.after+200) if struct.unpack_from('<q',h,o)[0]==tot-4]; assert len(c)==1; struct.pack_into('<q',h,c[0],tot-4+dl); struct.pack_into('<q',h,e['entry']+28,e['size']+dl)
        for q in a.exp:
            if q['off']>e['off']: struct.pack_into('<q',h,q['entry']+36,q['off']+dl)
        open(p+'.uasset','wb').write(h); open(p+'.uexp','wb').write(x); return
    raise Exception(campo)
def liga(D,GUS):
    bp='Blueprints/ClothingData/Tough/Swimwear/Tough_Swimwear_Outfit'; T,S=G+'Tough/',G+'Stoner/'; o,n=T+'Meshes/Clothing_SwimWear/Tough_Clothing_SwimWear',S+'Meshes/Clothing_Halloween/Stoner_Clothing_Halloween'; U='/Game/UI/Menu/Textures/CounselorClothing/Outfits/Img_Outfit_'
    pr=[(o+s,n+s) for s in('_Dismemberment_Arm_L','_Dismemberment_Arm_R','_HeartPunch','')]
    k1,k2=T+'Textures/Clothing_SwimWear/T_Counselor_Male_Tough_Body_SwimWear_Mask',S+'Textures/Clothing_Halloween/T_Counselor_Male_Stoner_Body_Halloween_Mask'; q1,q2='/Game/Characters/Counselors/Base/Shared/Counselor_Poses/AM_Tough_Beauty_Pose','/Game/Characters/Counselors/Base/Shared/Counselor_Poses/AM_Stoner_Beauty_Pose'
    ex={T+'Tough_Counselor':S+'Stoner_Counselor',T+'Tough_Counselor.Tough_Counselor_C':S+'Stoner_Counselor.Stoner_Counselor_C',U+'Tough_SwimWear':U+'Stoner_Halloween',U+'Tough_SwimWear.Img_Outfit_Tough_SwimWear':U+'Stoner_Halloween.Img_Outfit_Stoner_Halloween',k1:k2,k1+'.'+pn(k1):k2+'.'+pn(k2),q1:q2,pn(q1):pn(q2)}
    for a,b in pr: ex[a]=b; ex[a+'.'+pn(a)]=b+'.'+pn(b)
    k=troca_nomes(P+'CT/'+bp,D+bp,lambda s:ex.get(s,s)); texto(D+bp,'OutfitName','O Gatuno'); texto(D+bp,'OutfitDescription','Ladrão de Casaca'); r=A(D+bp); print('traje',k,[x for x in r.names if 'Tough' in x and x.startswith('/Game') and 'Swimwear_S' not in x])
    b='Materials/Clothing_Halloween/MI_Stoner_Halloween_Shirt_Var01'
    for q in('Shirt','Shorts'):
        for i in(1,2,3): c=f'Materials/Clothing_SwimWear/MI_Tough_Swimwear_{q}_Var0{i}'; assert ren(D+'Characters/Counselors/Stoner/'+b,D+'Characters/Counselors/Tough/'+c,[(S+b,T+c),(pn(b),pn(c))])==2
    for f in glob.glob(GUS+bp+'.*')+glob.glob(GUS+'Characters/Counselors/Tough/Materials/Clothing_SwimWear/*')+glob.glob(GUS+'UI/Menu/Textures/CounselorClothing/Outfits/Img_Outfit_Tough_SwimWear.*'): os.remove(f)
if __name__=='__main__':
    if sys.argv[1]=='moldes': moldes()
    else: M='/home/claude/f13-ribeira/mods/'; liga(M+'Luis Labunda/Content/',M+'GusGus/Content/')
