#!/usr/bin/env bash
# Pictures, tape look, sound -> both final videos. From the project root: bash productions/005-bul-jja-jja-v3/build.sh  (needs the chosen voices and ending-A and the ballad in audio/out/music, and blender/out frames)
set -e
# gentle: low priority, 16 of the 24 threads (0xFFFF00 on the i7-14650HX), one step at a time; final encoding on the GPU
powershell.exe -NoProfile -Command "\$p = Get-Process -Id $(cat /proc/$$/winpid); \$p.PriorityClass = 'BelowNormal'; \$p.ProcessorAffinity = 0xFFFF00"
D=productions/005-bul-jja-jja-v3; O=$D/out
.venv-tts/Scripts/python kit/mix.py $D
node kit/render.mjs $D --workers 4 --out $O/main.mp4
one() {  # one <captions|no-captions> <layer>
  node kit/render.mjs $D --layer $2 --workers 4 --out $O/$1.mov
  py -3.11 kit/tape.py $O/main.mp4 $O/$1-taped.mp4 --subs $O/$1.mov
  ffmpeg -v error -y -i $O/$1-taped.mp4 -i $D/audio/out/mix.wav -map 0:v -map 1:a -c:v h264_nvenc -preset p7 -rc vbr -cq 19 -b:v 0 -maxrate 24M -bufsize 24M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart $O/bul-jja-jja-v3-$1.mp4
}
one captions subs; one no-captions nocaps
