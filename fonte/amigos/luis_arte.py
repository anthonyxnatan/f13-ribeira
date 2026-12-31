# estampas do Luis Labunda: letreiro SIWHEI desenhado aqui e a formiga com o cubo de acucar
from PIL import Image,ImageDraw,ImageFont,ImageFilter; import subprocess,numpy as np
P='/home/claude/roinha/am/'; F=subprocess.run(['fc-match','-f','%{file}','Archivo Black'],capture_output=True,text=True).stdout
def formiga(w,cor,cubo,borda):
    S=4; im=Image.new('RGBA',(w*S,int(w*.62)*S),(0,0,0,0)); d=ImageDraw.Draw(im); k=w*S/100; e=lambda x,y,a,b,c:d.ellipse(((x-a)*k,(y-b)*k,(x+a)*k,(y+b)*k),fill=c); l=lambda pts,c,g:d.line([(x*k,y*k) for x,y in pts],fill=c,width=int(g*k),joint='curve')
    for a,b,c_ in((36,28,46),(46,48,58),(56,66,72)): l([(a+6,38),(b,46),(b-4,57)],cor,2.6)
    e(26,37,17,11,cor); e(50,37,10,7.5,cor); e(68,35,10.5,9.5,cor); l([(73,28),(80,18),(88,17)],cor,2.2); l([(68,27),(72,15),(80,10)],cor,2.2); e(71,33,2.1,2.1,borda)
    q=[(34,8),(50,3),(62,9),(46,15)]; b_=[(34,8),(46,15),(46,30),(34,22)]; c2=[(46,15),(62,9),(62,24),(46,30)]
    for p,t in((q,1.),(b_,.86),(c2,.72)): d.polygon([(x*k,y*k) for x,y in p],fill=tuple(int(v*t) for v in cubo)+(255,)); l(p+[p[0]],borda,1.0)
    return im.resize((w,int(w*.62)),Image.LANCZOS)
def letras(t,h,fill,b1=None,g1=0,b2=None,g2=0,esp=0,incl=0,esc=1.):
    S=3; f=ImageFont.truetype(F,h*S); xs=[f.getlength(c)+esp*S for c in t]; W=int(sum(xs)+(g1+g2+h)*2*S); H=int(h*1.5*S); im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for g,c in((g2,b2),(g1,b1),(0,fill)):
        if c is None: continue
        x=(g1+g2+h*.4)*S
        for ch,w in zip(t,xs): d.text((x,h*.1*S),ch,font=f,fill=c,stroke_width=int(g*S),stroke_fill=c); x+=w
    if incl: im=im.transform((W+int(H*incl),H),Image.AFFINE,(1,incl,-H*incl,0,1,0),Image.BICUBIC)
    im=im.crop(im.getbbox()); return im.resize((int(im.width/S*esc),im.height//S),Image.LANCZOS)
c=letras('SIWHEI',150,(198,198,206,255),incl=.22,esp=4,esc=1.12); a=formiga(300,(198,198,206,255),(236,236,240),(16,16,18,255)); im=Image.new('RGBA',(c.width,c.height+a.height+26),(0,0,0,0)); im.paste(c,(0,0),c); im.paste(a,((c.width-a.width)//2,c.height+26),a); im.save(P+'luis_camisa.png')
p=letras('SIWHEI',150,(250,246,248,255),(214,72,104,255),7,(18,16,24,255),13,esp=14,esc=1.2).rotate(90,expand=True); p.save(P+'luis_perna.png'); a=formiga(400,(18,18,20,255),(250,250,250),(240,240,240,255)); b=Image.new('RGBA',(460,330),(0,0,0,0)); d=ImageDraw.Draw(b); d.rounded_rectangle((4,4,455,325),70,fill=(244,244,240,255),outline=(18,18,22,255),width=10); b.paste(a,(30,36),a); b.save(P+'luis_formiga.png'); print(im.size,p.size,b.size)
