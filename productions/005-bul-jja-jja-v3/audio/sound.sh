D=productions/005-bul-jja-jja-v3; HF_HOME=models .venv-tts/Scripts/python kit/voice.py pick $D 2>&1 | grep -E '^l[0-9]|OVERRUN|rror'; .venv-tts/Scripts/python kit/mix.py $D 2>&1 | tail -5
