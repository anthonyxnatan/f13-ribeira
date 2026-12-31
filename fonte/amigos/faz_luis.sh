set -e; cd /home/claude/roinha; export SO="Luis Labunda"
python3 am/luis_arte.py; python3 am/luis_traje.py moldes; python3 am/rosto.py luis 2>&1 | grep -v INFO|tail -1; python3 am/roupas.py luis0 luis1 | tail -2; python3 am/pintar.py luis0 luis1 | tail -2; rm -rf "am/mod/$SO"; python3 am/grava_am.py luis | tail -14; python3 am/retr.py luis 2>&1 | tail -1
R=/home/claude/f13-ribeira/mods; rm -rf "$R/$SO"; mkdir -p "$R/$SO/Content"; cp -r "am/mod/$SO/." "$R/$SO/Content/"
python3 am/extras.py | tail -1; python3 am/cabelo.py | tail -5; rm -f /tmp/face_orig/Luis*; python3 am/pescoco.py | tail -1; python3 am/luis_pos.py; python3 am/luis_traje.py liga; python3 alinha.py "$R/$SO"; cd /home/claude/f13-ribeira/fonte; python3 gera.py /home/claude/roinha/C | tail -1
