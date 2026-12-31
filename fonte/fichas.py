# Confere se cada amigo tem ficha com o nome e os atributos do pacote.json
import json,os
from ua import A
from mod import tags
from gera_ordem import ORDEM
aqui=os.path.dirname(os.path.abspath(__file__))
for c in json.load(open(aqui+'/pacote.json',encoding='utf-8')):
    p=f"{aqui}/../mods/{c['nome']}/Content/Characters/Counselors/{c['vaga']}/{c['vaga']}_Counselor"
    a=A(p); e=next(e for e in a.exp if e['name'].startswith('Default__') and e['name'].endswith('_Counselor_C'))
    s={ix:a.x[d] for n,ix,t,so,sz,d in tags(a,e) if n=='Stats'}
    assert [s[i] for i in range(7)]==[c['atributos'][k] for k in ORDEM],c['nome']
    assert c['nome'].encode() in a.x and (c['papel'].encode() in a.x or c['papel'].encode('utf-16le') in a.x),c['nome']
    print('ficha',c['nome'],[s[i] for i in range(7)])
    import glob
    assert glob.glob(f"{aqui}/../mods/{c['nome']}/Content/Characters/Counselors/{c['vaga']}/Textures/Body/T_Counselor_*_{c['vaga']}_Body_Mask.uasset"),'sem mascara do corpo: '+c['nome']
    fora=[x for x in a.names if x.startswith('/Game/UI/Lobby/Textures/Img_Lobby_PlayerModel') and '.' not in x and not os.path.exists(f"{aqui}/../mods/{c['nome']}/Content/{x[6:]}.uasset")]; assert not fora,(c['nome'],'miniatura original',fora)
    b=f"{aqui}/../mods/{c['nome']}/Content/Characters/Counselors/{c['vaga']}/"; assert c['vaga'] in ('Shelly','Stoner') or os.path.exists(b+f"Mesh/Skeletal/Counselor_Male_{c['vaga']}.uasset"),'sem o boneco da cutscene: '+c['nome']
