import numpy as np
from PIL import Image
from ai_edge_litert.interpreter import Interpreter
b=open('/home/claude/roinha/fm/package/face_mesh_solution_packed_assets.data','rb').read()[2495952:3737848]
I=Interpreter(model_content=b); I.allocate_tensors(); inp=I.get_input_details()[0]; out=I.get_output_details()
def marcos(im,cx,cy,l,ang=0,it=3):
    """468 pontos (px da imagem, z na mesma escala). Refina o recorte."""
    im=im.convert('RGB')
    for k in range(it):
        c=im.transform((192,192),Image.QUAD,(cx-l/2,cy-l/2,cx-l/2,cy+l/2,cx+l/2,cy+l/2,cx+l/2,cy-l/2),Image.BICUBIC)
        I.set_tensor(inp['index'],(np.asarray(c,'f4')/255)[None]); I.invoke()
        r=[I.get_tensor(o['index']) for o in out]; p=[x for x in r if x.size==1404][0].reshape(468,3); s=[float(x.ravel()[0]) for x in r if x.size==1]
        q=p*l/192; q[:,0]+=cx-l/2; q[:,1]+=cy-l/2
        mn,mx=q[:,:2].min(0),q[:,:2].max(0); cx,cy=(mn+mx)/2; l=(mx-mn).max()*1.5
    return q,s
