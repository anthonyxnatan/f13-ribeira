import bpy,sys,numpy as np,math
from mathutils import Vector
from skm import SKM
def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def malha(nome,pos,tri,uv=None,mats=None,cor=None):
    me=bpy.data.meshes.new(nome); p=pos.copy(); p[:,1]*=-1            # UE (mao esquerda) -> Blender
    me.from_pydata(p.tolist(),[],tri.tolist())
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if uv is not None:
        l=me.uv_layers.new(name='UV'); u=uv[tri.ravel()].copy(); u[:,1]=1-u[:,1]; l.data.foreach_set('uv',u.ravel())
    o=bpy.data.objects.new(nome,me); bpy.context.collection.objects.link(o)
    if mats is not None: 
        for c in cor: 
            m=bpy.data.materials.new(nome); m.diffuse_color=(*c,1); me.materials.append(m)
        me.polygons.foreach_set('material_index',mats)
    return o
PAL=[(.75,.6,.5),(.3,.4,.7),(.3,.3,.3),(.7,.3,.3),(.3,.6,.4),(.9,.9,.9),(.2,.5,.6),(.8,.7,.2)]
def carrega(p,sel=None):
    m=SKM(p); L=m.lods[0]; T=[];M=[]
    for S in L['sec']:
        if sel and S['mat'] not in sel: continue
        t=L['idx'][S['i0']:S['i0']+3*S['nt']].reshape(-1,3); T.append(t); M+= [S['mat']]*len(t)
    return malha(p.split('/')[-1],L['pos'],np.concatenate(T),L['uv'][:,0],M,PAL)
def cena(w,h,alvo,dist,orto,ang=0,saida='o.png',workbench=True):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=orto; c.clip_end=5000; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o)
    a=math.radians(ang); o.location=Vector(alvo)+Vector((math.sin(a)*dist,-math.cos(a)*dist,0)); o.rotation_euler=(math.pi/2,0,a); s.camera=o
    s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.color_type='MATERIAL'; s.display.shading.show_cavity=True; s.render.film_transparent=False
    s.render.filepath=saida; bpy.ops.render.render(write_still=True)
