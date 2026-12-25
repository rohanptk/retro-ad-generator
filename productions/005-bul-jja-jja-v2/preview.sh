# quick moving previews -> blender/out/preview/<shot>.mp4 and one contact sheet each (every 6th frame): bash preview.sh s1 s2 ...
cd "$(dirname "$0")/blender"; BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; mkdir -p out/preview
declare -A LAST=([s1]=74 [s2]=74 [s3]=59 [s4]=74 [s5]=104 [s6]=59 [s7]=89)
for s in "$@"; do "$BL" -b --python-exit-code 1 -P shots.py -- --shot $s --frames 0-${LAST[$s]} --scale 25 --samples 6 2>&1 | grep -E "[Ee]rror|line [0-9]" | grep -v HIP; [ ${PIPESTATUS[0]} = 0 ] || { echo "Blender failed: $s" >&2; exit 1; }
ffmpeg -v error -y -framerate 30 -i out/$s/%04d.png -filter_complex "color=0x6eb5e8:s=270x480:r=30[b];[b][0]overlay=shortest=1,format=yuv420p,split[a][c];[c]select='not(mod(n,6))',tile=10x2[t]" -map "[a]" out/preview/$s.mp4 -map "[t]" -frames:v 1 -update 1 out/preview/$s.png || { echo "ffmpeg failed: $s" >&2; exit 1; }; rm -r out/$s; echo $s; done
