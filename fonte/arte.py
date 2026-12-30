# Desenha capa.jpg (Ribeira a noite) e icon.ico. Uso: python arte.py fonte.ttf pasta_saida
# Fonte do titulo: Rubik Dirt (SIL Open Font License)
import sys, random, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont
F, O = sys.argv[1], sys.argv[2]
S = 4; W, H = 820, 230; HZ = 150          # escala interna, tamanho e linha do mar
R = random.Random(13)

def mix(a, b, t): return tuple(int(x + (y - x) * t) for x, y in zip(a, b))
def P(*v): return [x * S for x in v]
def grad(w, h, stops):
    im = Image.new('RGB', (1, h))
    for y in range(h):
        t = y / (h - 1)
        for (p, a), (q, b) in zip(stops, stops[1:]):
            if p <= t <= q: im.putpixel((0, y), mix(a, b, (t - p) / (q - p))); break
    return im.resize((w, h))

im = grad(W*S, H*S, [(0, (7,14,24)), (.38, (17,40,54)), (HZ/H, (74,84,78)), (HZ/H+.001, (20,44,54)), (1, (6,13,20))])
def luz(cx, cy, r, c, a):
    g = Image.new('L', im.size, 0); ImageDraw.Draw(g).ellipse(P(cx-r, cy-r, cx+r, cy+r), fill=a)
    im.paste(Image.new('RGB', im.size, c), (0, 0), g.filter(ImageFilter.GaussianBlur(r*S*.45)))

# lua e estrelas
MX, MY = 622, 62
luz(MX, MY, 150, (226,150,70), 70); luz(MX, MY, 74, (240,186,104), 120)
d = ImageDraw.Draw(im)
for _ in range(70):
    x, y = R.uniform(0, W), R.uniform(0, 84)
    if math.hypot(x-MX, y-MY) > 80: d.ellipse(P(x, y, x+R.uniform(.5,1.2), y+R.uniform(.5,1.2)), fill=mix((40,64,76), (190,200,190), R.random()))
d.ellipse(P(MX-36, MY-36, MX+36, MY+36), fill=(244,208,140))
for x, y, r in ((-12,-8,9), (10,4,6), (-4,14,5), (15,-15,4)): d.ellipse(P(MX+x-r, MY+y-r, MX+x+r, MY+y+r), fill=(231,190,120))
cl = Image.new('L', im.size, 0); c = ImageDraw.Draw(cl)
for x, y, w, h, a in ((560,72,170,7,150), (610,83,120,5,120), (120,40,220,6,60), (330,60,160,5,50)): c.ellipse(P(x, y, x+w, y+h), fill=a)
im.paste(Image.new('RGB', im.size, (22,42,54)), (0, 0), cl.filter(ImageFilter.GaussianBlur(3*S))); d = ImageDraw.Draw(im)

# colina ao fundo, com igreja
hill = (20,38,46)
d.polygon(P(330,HZ, 390,128, 450,116, 500,112, 560,120, 660,134, 820,128, 820,HZ), fill=hill)
def torre(x, b, h):
    d.rectangle(P(x-5, b-h, x+5, b), fill=hill)
    d.polygon(P(x-6,b-h, x-3,b-h-7, x,b-h-15, x+3,b-h-7, x+6,b-h), fill=hill)
    d.rectangle(P(x-1.6, b-h+4, x+1.6, b-h+9), fill=(214,150,76))
d.rectangle(P(478,88,502,116), fill=hill); d.polygon(P(478,88, 490,77, 502,88), fill=hill)
torre(474,116,34); torre(506,116,34)
d.line(P(490,77,490,69), fill=hill, width=S); d.line(P(487.5,72,492.5,72), fill=hill, width=S)

# casario na beira
x = 0
while x < W:
    w = R.uniform(17,32); h = R.uniform(15,33); y = HZ-h; cor = mix((11,22,29), (19,33,40), R.random())
    d.rectangle(P(x, y, x+w, HZ), fill=cor); k = R.random()
    if k < .5: d.polygon(P(x-1.5,y, x+w/2,y-R.uniform(5,9), x+w+1.5,y), fill=cor)
    elif k < .75: d.rectangle(P(x+2,y-4,x+w-2,y), fill=cor); d.ellipse(P(x+w/2-6,y-9,x+w/2+6,y+3), fill=cor)
    for i in range(int(w//8)):
        for j in range(int(h//11)):
            if R.random() < .2:
                wx, wy = x+4+i*8, y+5+j*11
                d.rectangle(P(wx,wy,wx+3,wy+5), fill=(236,170,84)); d.rectangle(P(wx,HZ+3+j*4,wx+3,HZ+5+j*4), fill=(120,96,64))
    x += w + R.choice((0, 0, 1.5))

# reflexo da lua e ondas
for i in range(34):
    y = HZ+2+i*2.3; e = 8+i*1.5
    for _ in range(3):
        cx = MX+R.uniform(-e,e); l = R.uniform(4, 15+i*.5)
        d.line(P(cx-l,y,cx+l,y), fill=mix((236,186,110), (52,62,62), min(1, i/38+R.random()*.35)), width=int(S*1.1))
for _ in range(130):
    x, y = R.uniform(0,W), R.uniform(HZ+4,H); l = R.uniform(5,22)
    d.line(P(x,y,x+l,y), fill=mix((12,28,36), (38,66,74), R.random()), width=S)

pr = (5,10,15)
def coqueiro(x, b, h, t):
    pts = [(x+math.sin(i/12*1.4)*t, b-h*i/12) for i in range(13)]
    for i, (a, q) in enumerate(zip(pts, pts[1:])): d.line(P(*a, *q), fill=pr, width=int(S*(4.4-i*.16)))
    tx, ty = pts[-1]
    for an in (-172,-150,-122,-92,-60,-32,-8,18,198):
        L = R.uniform(34,44); co, se = math.cos(math.radians(an)), math.sin(math.radians(an))
        u = [(tx+co*L*s, ty+se*L*s*.62+26*s*s) for s in [i/14 for i in range(15)]]
        for i, (p, q) in enumerate(zip(u, u[1:])):
            z = 11*math.sin(math.pi*min(1,(i+2)/15))
            d.line(P(*p, *q), fill=pr, width=int(S*1.7))
            d.line(P(*p, p[0]+co*4, p[1]+z), fill=pr, width=int(S*1.5)); d.line(P(*p, p[0]-2, p[1]+z*.8), fill=pr, width=int(S*1.3))
coqueiro(782, 232, 150, -26); coqueiro(812, 236, 112, 14)

# pier com uma figura parada segurando a lanterna
d.polygon(P(430,H, 500,186, 560,186, 560,190, 545,H), fill=pr)
for px in (503,528,556): d.rectangle(P(px-2,176,px+2,206), fill=pr)
fx, fy = 528, 188
d.polygon(P(fx-8,fy-40, fx+8,fy-40, fx+10,fy-14, fx+7,fy, fx+1.5,fy, fx,fy-14, fx-1.5,fy, fx-7,fy, fx-10,fy-14), fill=pr)
d.ellipse(P(fx-5,fy-52,fx+5,fy-39), fill=pr); d.ellipse(P(fx-12,fy-50.5,fx+12,fy-46), fill=pr); d.rounded_rectangle(P(fx-6,fy-56,fx+6,fy-48), 2*S, fill=pr)
d.line(P(fx+8,fy-37,fx+14,fy-20), fill=pr, width=int(S*3.4)); d.line(P(fx+14,fy-20,fx+14,fy-13), fill=pr, width=S)
luz(fx+14, fy-8, 26, (244,170,74), 150); d = ImageDraw.Draw(im)
d.rounded_rectangle(P(fx+11,fy-13,fx+17,fy-4), S, fill=(255,214,130)); d.rectangle(P(fx+10.5,fy-4,fx+17.5,fy-2.5), fill=pr)
# barco
d.polygon(P(640,196, 735,192, 722,209, 655,210), fill=pr); d.line(P(690,193,690,160), fill=pr, width=S*2); d.line(P(690,162,722,192), fill=pr, width=S)

# funde embaixo com a janela e escurece atras do titulo
m = Image.new('L', (1, H)); [m.putpixel((0,y), int(max(0,(y-188)/41)*255)) for y in range(H)]
im.paste(Image.new('RGB', im.size, (9,19,27)), (0,0), m.resize(im.size))
m = Image.new('L', (W, 1)); [m.putpixel((x,0), int(max(0,1-x/470)*170)) for x in range(W)]
im.paste(Image.new('RGB', im.size, (6,13,20)), (0,0), m.resize(im.size))

f = ImageFont.truetype(F, 74*S); d = ImageDraw.Draw(im)
d.text(P(28,44), 'RIBEIRA', font=f, fill=(238,226,200)); d.text(P(28,112), '13', font=f, fill=(226,74,48))
im = im.resize((W*2, H*2), Image.LANCZOS)
n = Image.effect_noise(im.size, 9); im = Image.blend(im, Image.merge('RGB', (n,n,n)), .03)   # grao leve, evita faixas no degrade
im.save(O+'/capa.jpg', quality=93, subsampling=0)

# icone: lua com o 13
Z = 1024; ic = Image.new('RGBA', (Z,Z), (0,0,0,0)); q = ImageDraw.Draw(ic)
q.rounded_rectangle((16,16,Z-16,Z-16), 210, fill=(12,28,38,255)); q.ellipse((120,120,Z-120,Z-120), fill=(244,204,132,255))
q.text((Z/2,Z/2+6), '13', font=ImageFont.truetype(F,560), fill=(176,40,26,255), anchor='mm')
ic.resize((512,512), Image.LANCZOS).save(O+'/icon.ico', sizes=[(s,s) for s in (16,24,32,48,64,128,256)])
