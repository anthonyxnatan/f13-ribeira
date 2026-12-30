# Gera ../mods a partir do pacote.json e das fichas ORIGINAIS do jogo (que nao ficam neste projeto).
# Uso: python3 gera.py "<jogo>/SummerCamp/Content/Characters/Counselors"
import sys, json
from mod import patch
ORDEM = ['Força','Velocidade','Conserto','Resistência','Sorte','Compostura','Furtividade']   # ordem dentro do arquivo do jogo
for c in json.load(open('pacote.json', encoding='utf-8')):
    a, v = c['atributos'], c['vaga']
    assert sum(a.values()) == 35, c['nome'] + ' tem que somar 35'
    patch(f'{sys.argv[1]}/{v}/{v}_Counselor', f"../mods/{c['nome']}/Content/Characters/Counselors/{v}/{v}_Counselor", c['nome'], c['papel'], [a[k] for k in ORDEM], 1)
