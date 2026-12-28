#!/bin/bash
# Pubblica la Rassegna del mattino. Uso: bash rassegna/pubblica.sh <cartella del sito> <AAAA-MM-GG>
# 1) mette la cartella nel ramo "rassegna" (un solo commit, senza storia)
# 2) aggiorna rassegna/edizione.txt su main, che fa ripartire la pubblicazione del sito
set -euo pipefail
SITO=$(cd "$1" && pwd); DATA=$2
cd "$(dirname "$0")/.."
for f in index.html sw.js manifest.webmanifest data/edizioni.json data/storie.json; do [ -s "$SITO/$f" ] || { echo "Manca $f"; exit 1; }; done
python3 - "$SITO" "$DATA" <<'P'
import json,sys,os
s,d=sys.argv[1:];e=json.load(open(s+'/data/edizioni.json'))
assert e and e[0]['data']==d,'La prima edizione non è quella di '+d
json.load(open(s+'/data/storie.json'))
for t in (e[0].get('audio') or {}).get('tracce',{}).values(): assert os.path.getsize(s+'/'+t['file'])>1000,t['file']
P
git config user.name >/dev/null || git config user.name "radar-azioni-bot"
git config user.email >/dev/null || git config user.email "radar-azioni-bot@users.noreply.github.com"
export GIT_INDEX_FILE=$(mktemp -u)
git --work-tree="$SITO" add -A -f "$SITO" 2>/dev/null || (cd "$SITO" && git --git-dir="$OLDPWD/.git" --work-tree=. add -A -f .)
ALBERO=$(git write-tree); rm -f "$GIT_INDEX_FILE"; unset GIT_INDEX_FILE
C=$(git commit-tree "$ALBERO" -m "Rassegna del $DATA")
git push -f origin "$C:refs/heads/rassegna"
echo "$DATA $(date -u +%FT%TZ)" > rassegna/edizione.txt
git add rassegna/edizione.txt && git commit -qm "Rassegna del $DATA"
git pull -q --rebase origin main && git push origin HEAD:main
echo PUBBLICATA
