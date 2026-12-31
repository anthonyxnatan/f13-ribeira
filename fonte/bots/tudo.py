# refaz o mod "Bots na partida": python3 bots/tudo.py   (precisa dos arquivos originais do jogo, caminho em gm.C)
import os,struct,shutil; from gm import modo; from lobby import lobby; import sim
D=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'mods','Bots na partida','Content'); shutil.rmtree(D,ignore_errors=True)
modo(D+'/Blueprints/Ribeira/RibeiraBots'); lobby(D+'/UI/Lobby/LobbyWidget')
a=b'(Name="HUNT",GameMode="/Script/SummerCamp.SCGameMode_Hunt")'; b=b'(Name="HUNT",GameMode="/Game/Blueprints/Ribeira/RibeiraBots.RibeiraBots_C")'
os.makedirs(D+'/@Config'); open(D+'/@Config/DefaultEngine.ini.remendo','wb').write(b'TXT1'+struct.pack('<i',len(a))+a+b)
