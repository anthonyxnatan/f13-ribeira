import bpy,math,numpy as np
from mathutils import Vector
from skm import SKM
from ver import malha,limpa
def mat(nome,D,N=None,R=None,cor=None,rough=.6,alpha=None,spec=.3):
    m=bpy.data.materials.new(nome); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    try:b.inputs['Specular IOR Level'].default_value=spec
    except KeyError: pass
    def t(p,cs):
        x=n.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(p,check_existing=True); x.image.colorspace_settings.name=cs; return x
    if D: l.new(t(D,'sRGB').outputs[0],b.inputs['Base Color'])
    elif cor: b.inputs['Base Color'].default_value=(*cor,1)
    if N:
        x=t(N,'Non-Color'); s=n.new('ShaderNodeSeparateColor'); c=n.new('ShaderNodeCombineColor'); i=n.new('ShaderNodeMath'); i.operation='SUBTRACT'; i.inputs[0].default_value=1
        l.new(x.outputs[0],s.inputs[0]); l.new(s.outputs[0],c.inputs[0]); l.new(s.outputs[1],i.inputs[1]); l.new(i.outputs[0],c.inputs[1]); l.new(s.outputs[2],c.inputs[2])
        k=n.new('ShaderNodeNormalMap'); l.new(c.outputs[0],k.inputs[1]); l.new(k.outputs[0],b.inputs['Normal'])
    if R:
        s=n.new('ShaderNodeSeparateColor'); l.new(t(R,'Non-Color').outputs[0],s.inputs[0]); l.new(s.outputs[0],b.inputs['Roughness']); l.new(s.outputs[1],b.inputs['Metallic'])
    if alpha: l.new(t(alpha,'Non-Color').outputs[0],b.inputs['Alpha'])
    return m
def poe(nome,L,secs,mats,rot=None):
    T=[];M=[]
    for S in L['sec']:
        if S['mat'] in mats and (secs is None or S['mat'] in secs): t=L['idx'][S['i0']:S['i0']+3*S['nt']].reshape(-1,3); T.append(t); M+=[list(mats).index(S['mat'])]*len(t)
    o=malha(nome,L['pos'],np.concatenate(T),L['uv'][:,0]); 
    for k in mats: o.data.materials.append(mats[k])
    o.data.polygons.foreach_set('material_index',M); return o
def luz(loc,e,tam,cor=(1,1,1),alvo=(0,0,100)):
    d=bpy.data.lights.new('l','AREA'); d.energy=e; d.size=tam; d.color=cor; o=bpy.data.objects.new('l',d); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def foto(saida,alvo,dist,lente,ang=0,elev=0,w=700,h=900,am=48,fundo=(.05,.05,.055)):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=am; s.cycles.use_denoising=True; s.cycles.device='CPU'; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.view_settings.view_transform='Standard'
    if not s.world: s.world=bpy.data.worlds.new('w')
    s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(*fundo,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=1
    c=bpy.data.cameras.new('c'); c.lens=lente; c.clip_end=9999; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); a,e=math.radians(ang),math.radians(elev)
    o.location=Vector(alvo)+dist*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); o.rotation_euler=(Vector(alvo)-o.location).to_track_quat('-Z','Y').to_euler(); s.camera=o; s.render.filepath=saida; bpy.ops.render.render(write_still=True)
def estudio(z=100,k=1):
    luz((-150*k,-220*k,z+130*k),2.2e5*k*k*4,120*k,alvo=(0,0,z)); luz((220*k,-120*k,z+40*k),.7e5*k*k*4,150*k,(.85,.9,1),(0,0,z)); luz((90*k,240*k,z+120*k),1.6e5*k*k*4,90*k,alvo=(0,0,z))
