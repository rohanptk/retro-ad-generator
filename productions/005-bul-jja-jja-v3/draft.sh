# whole ad, low quality, with sound -> out/draft.mp4: bash scripts/gpu.sh bash draft.sh [shots to redo in 3D ...]
cd "$(dirname "$0")"; BL="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; S=$PWD/blender/out/small
declare -A LAST=([s1]=59 [s2]=44 [s3]=44 [s4]=59 [s5]=44 [s6]=44 [s7]=89 [s8]=44 [s9]=50 [s10]=53)
for s in "$@"; do "$BL" -b --python-exit-code 1 -P blender/shots.py -- --shot $s --frames 0-${LAST[$s]} --scale 40 --samples 8 --out "$(cygpath -m "$S")/$s" 2>&1 | grep -E "[Ee]rror|line [0-9]" | grep -v HIP; [ ${PIPESTATUS[0]} = 0 ] || { echo "Blender failed: $s" >&2; exit 1; }; done
cd ../..; D=productions/005-bul-jja-jja-v3; SEQ_DIR="$(cygpath -m "$S")" node kit/render.mjs $D --workers 4 --scale .5 --out $D/out/draft-silent.mp4 && ffmpeg -v error -y -i $D/out/draft-silent.mp4 -i $D/audio/out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac $D/out/draft.mp4
