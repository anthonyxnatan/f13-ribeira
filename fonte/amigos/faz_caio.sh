set -e; cd /home/claude/roinha
python3 am/rosto.py caio 2>&1 | grep -v INFO|tail -1; python3 am/roupas.py caio0 caio1 2>&1 | tail -1; python3 am/pintar.py caio0 caio1 2>&1 | tail -1; python3 am/grava_am.py caio 2>&1 | tail -1; python3 am/retr.py caio 2>&1 | tail -1
R=/home/claude/f13-ribeira/mods; rm -rf "$R/Caio Limpurb/Content"; mkdir -p "$R/Caio Limpurb/Content"; cp -r "am/mod/Caio Limpurb/." "$R/Caio Limpurb/Content/"
python3 am/extras.py | tail -1; cd /home/claude/f13-ribeira/fonte; python3 gera.py /home/claude/roinha/C | tail -1
python3 /home/claude/roinha/am/pescoco.py "Caio Limpurb" | tail -1
python3 /home/claude/roinha/am/cutscene.py | tail -1
python3 /home/claude/roinha/alinha.py /home/claude/f13-ribeira/mods
