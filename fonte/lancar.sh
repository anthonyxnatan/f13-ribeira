#!/bin/bash
# Prepara uma versao nova: ./lancar.sh 1.3.0  (depois: git add -A, commit e push)
set -e; cd "$(dirname "$0")"; V=$1; [[ $V =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
python3 build.py "$V" ../Ribeira13-Setup.exe
C=$(mktemp -d); cp "$(find /usr/lib/mono -name Mono.Cecil.dll | head -1)" "$C"; mcs confere.cs -r:"$C/Mono.Cecil.dll" -out:"$C/c.exe"
mono "$C/c.exe" ../Ribeira13-Setup.exe | tee "$C/r"; grep -q " 0 faltando" "$C/r"     # tudo tem que existir no .NET do Windows
cp ../Ribeira13-Setup.exe "../Ribeira13-$V.exe"
echo "$V Ribeira13-$V.exe $(sha256sum "../Ribeira13-$V.exe" | cut -d' ' -f1)" > ../versao.txt; cat ../versao.txt
