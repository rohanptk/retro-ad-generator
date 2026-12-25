set -eo pipefail
D=productions/005-bul-jja-jja-v3; rm -rf $D/blender/out/small/s9 $D/blender/out/small/s10
.venv-tts/Scripts/python kit/mix.py $D 2>&1 | tail -2; bash $D/draft.sh s1 s3 s6 s7 s8 s9 s10 | tail -1; .venv-tts/Scripts/python scripts/check_voice.py $D/lines.json $D/out/draft.mp4 2>&1 | grep -v arn | tail -9
