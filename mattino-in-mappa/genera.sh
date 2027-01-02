#!/bin/bash
# Uso: bash genera.sh giornata.json uscita.mp4        video completo (circa 3-4 minuti)
#      bash genera.sh giornata.json prova.jpg          solo un foglio di fotogrammi da controllare (circa 40 secondi)
# VOCE=nicola bash genera.sh ...                       voce con licenza adatta alla pubblicazione
set -euo pipefail; G=$(realpath "$1"); mkdir -p "$(dirname "$2")"; U=$(realpath -m "$2"); cd "$(dirname "$0")"; L=lavoro; mkdir -p $L
python3 controlla.py "$G"
F=$( (cat "$G" voce.py; echo "${VOCE:-giuseppe}") | sha256sum | cut -c1-16)
[ "$(cat $L/voce.ok 2>/dev/null)" = "$F" ] || { rm -f $L/voce.ok; python3 voce.py "$G" $L; echo "$F" > $L/voce.ok; }
python3 regia.py "$G" $L
python3 mappe.py $L & M=$!; python3 audio.py $L & A=$!; wait $M; wait $A
foglio(){ ffmpeg -v error -y -i $L/p/%02d.jpg -vf "scale=360:-1,tile=6x$(( ($(ls $L/p | wc -l)+5)/6 ))" -frames:v 1 "$1"; }
# tre istanti per notizia più apertura e chiusura
I=$(python3 -c "
import json;R=json.load(open('$L/regia.json'))
for s in R['scene']: print(*[round(s['t0']+s['dur']*k,2) for k in ((.28,.52,.8) if s.get('titolo') else (.6,))])")
if [[ "$U" == *.jpg ]]; then node rendi.js prova $L $I; foglio "$U"; echo "FOGLIO $U"; exit; fi
node rendi.js tutto $L; for i in 0 1 2 3; do echo "file s$i.mp4"; done > $L/l.txt
ffmpeg -v error -y -f concat -i $L/l.txt -i $L/audio.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 160k -shortest -movflags +faststart "$U"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$U"; echo "VIDEO $U — voce $(python3 -c "import json;print(json.load(open('$L/voce.json'))['voce'])")"
