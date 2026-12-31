# Gera ../mods a partir do pacote.json e das fichas ORIGINAIS do jogo (que nao ficam neste projeto).
# Uso: python3 gera.py "<jogo>/SummerCamp/Content/Characters/Counselors"
import sys, json
from mod import patch
from gera_ordem import ORDEM
for c in json.load(open('pacote.json', encoding='utf-8')):
    a, v = c['atributos'], c['vaga']
    assert sum(a.values()) == 35, c['nome'] + ' tem que somar 35'
    patch(f'{sys.argv[1]}/{v}/{v}_Counselor', f"../mods/{c['nome']}/Content/Characters/Counselors/{v}/{v}_Counselor", c['nome'], c['papel'], [a[k] for k in ORDEM], 1)
    if v == 'Stoner':     # a ficha do Mitch mostrava a imagem de desbloqueio do Chad
        from nomes import h1, h2; import struct
        q = f"../mods/{c['nome']}/Content/Characters/Counselors/{v}/{v}_Counselor.uasset"; b = bytearray(open(q, 'rb').read()); k = 0; o = -1
        while (o := b.find(b'Img_CharUnlock_Counselors_Prep', o + 1)) >= 0:
            i = o
            while b[i - 1] != 0: i -= 1
            fim = b.index(b'\0', i); t = bytes(b[i:fim]).replace(b'Counselors_Prep', b'Counselors_Luis'); assert struct.unpack_from('<i', b, i - 4)[0] == len(t) + 1
            assert struct.unpack_from('<2H', b, fim + 1) == (h1(bytes(b[i:fim]).decode()), h2(bytes(b[i:fim]).decode())); b[i:fim] = t; struct.pack_into('<2H', b, fim + 1, h1(t.decode()), h2(t.decode())); k += 1
        assert k >= 2, k; open(q, 'wb').write(b)
