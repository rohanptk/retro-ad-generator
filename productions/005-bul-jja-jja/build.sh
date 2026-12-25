#!/usr/bin/env bash
# Pictures, tape look, sound -> both final videos. From the project root: bash productions/005-bul-jja-jja/build.sh  (needs the chosen voices and ending-A in audio/out)
set -e
D=productions/005-bul-jja-jja; O=$D/out
.venv-tts/Scripts/python kit/mix.py $D & m=$!
node kit/render.mjs $D --out $O/main.mp4
one() {  # one <captions|no-captions> <layer>
  node kit/render.mjs $D --layer $2 --out $O/$1.mov
  py -3.11 kit/tape.py $O/main.mp4 $O/$1-taped.mp4 --subs $O/$1.mov
  ffmpeg -v error -y -i $O/$1-taped.mp4 -i $D/audio/out/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 17 -maxrate 24M -bufsize 24M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart $O/bul-jja-jja-$1.mp4
}
wait $m
one captions subs & a=$!; one no-captions nocaps & b=$!
wait $a; wait $b
