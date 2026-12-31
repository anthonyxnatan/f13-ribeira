from pose import *
from tex import Tex; from PIL import ImageFilter
R='/home/claude/roinha/mod/'
def tira(p,al,d,l,a,e,w,h):
    s=bpy.context.scene; s.render.film_transparent=True; s.render.image_settings.color_mode='RGBA'; foto(p,al,d,l,a,e,w=w*3,h=h*3,am=64,fundo=(.012,.014,.02)); return Image.open(p).convert('RGBA').resize((w,h),Image.LANCZOS)
def luzes():
    luz((170,-190,190),2.6e5,60,(1,.95,.88),(0,0,130)); luz((-190,60,190),7e5,60,(.75,.85,1),(0,0,130)); luz((150,190,200),4e5,60,(.8,.88,1),(0,0,130)); luz((0,-300,120),1.0e5,200,(.9,.93,1),(0,0,110))
cena(); luzes()
def grava(n,im,fundo=None):
    t=Tex('/home/claude/roinha/CT/'+n); assert t.fmt=='PF_B8G8R8A8'; k,o,z,w,h=t.m[0]; assert im.size==(w,h)
    if fundo: b=Image.new('RGBA',im.size,fundo); b.alpha_composite(im); im=b
    t.x[o:o+z]=np.asarray(im)[...,[2,1,0,3]].tobytes(); t.salva(R+n)
out=tira('/tmp/q1.png',(0,0,117),180,62,0,2,120,160)
for x in('Default','SwimWear'): grava('UI/Menu/Textures/CounselorClothing/Outfits/Img_Outfit_Nerd_'+x,out)
grava('UI/Unlocks/Characters/Img_CharUnlock_Counselors_Nerd',tira('/tmp/q2.png',(0,0,117),240,50,-24,2,840,656))
grava('UI/Lobby/Textures/Img_Lobby_PlayerModel_Nerd_01',tira('/tmp/q3.png',(0,0,149),95,95,-26,-6,58,58),(17,17,14,255))
cena(True); luzes(); grava('UI/Menu/Textures/CounselorClothing/Outfits/Img_Outfit_Nerd_Halloween',tira('/tmp/q4.png',(0,0,117),180,62,0,2,120,160)); tira('/tmp/q5.png',(0,0,84),330,60,-25,2,500,640); tira('/tmp/q6.png',(0,0,146),110,70,20,2,500,640)
print('retratos ok')
