# test stills, side by side: bash stills.sh s1:30 s4:55 ...   -> blender/out/stills/sheet.png
cd "$(dirname "$0")/blender"; BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; L=(); n=0
for a in "$@"; do s=${a%:*}; k=${a#*:}; "$BL" -b --python-exit-code 1 -P shots.py -- --shot $s --still $k --scale 50 --samples 24 2>&1 | grep -E "FRAME|[Ee]rror|line [0-9]" | grep -v HIP; [ ${PIPESTATUS[0]} = 0 ] || { echo "Blender failed: $s" >&2; exit 1; }; mv out/stills/$s.png out/stills/$s-$k.png; L+=(-i out/stills/$s-$k.png); n=$((n+1)); done
f=""; for ((i=0;i<n;i++)); do f+="color=0x6eb5e8:s=540x960:d=1[b$i];[b$i][$i]overlay=format=auto:shortest=1,format=rgb24[c$i];"; done
for ((i=0;i<n;i++)); do f+="[c$i]"; done; ffmpeg -v error -y "${L[@]}" -filter_complex "${f}xstack=inputs=$n:layout=$(for ((i=0;i<n;i++)); do printf "%s%d_%d" "$([ $i -gt 0 ] && echo "|")" $((i%5*540)) $((i/5*960)); done)" -frames:v 1 out/stills/sheet.png
