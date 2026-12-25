#!/usr/bin/env bash
# Build both final videos from finished 3D frames and audio/out/mix.wav. Run from the project root.
set -euo pipefail
D=productions/001-adventure; O=$D/out; mkdir -p "$O"
log=$(node $D/comp/render.mjs --out $O/main.mp4); echo "$log"
if grep -q placeholder <<<"$log"; then echo "STOP: some 3D frames are missing"; exit 1; fi
for v in subs nocaps; do
  node $D/comp/render.mjs --layer $v --out $O/$v.mov
  py -3.11 $D/audio/tape.py $O/main.mp4 $O/$v-taped.mp4 --subs $O/$v.mov
done
name() { [ "$1" = subs ] && echo captions || echo no-captions; }
for v in subs nocaps; do
  ffmpeg -v error -y -i $O/$v-taped.mp4 -i $D/audio/out/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -maxrate 24M -bufsize 24M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart "$O/adventure-$(name $v).mp4"
  ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size -of compact "$O/adventure-$(name $v).mp4"
done
