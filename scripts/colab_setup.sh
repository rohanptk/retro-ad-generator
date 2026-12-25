#!/usr/bin/env bash
# Runs on the Colab machine only (called by scripts/heavy.py). Makes it look like the laptop: same paths, same versions.
#   colab_setup.sh links         small launchers at the laptop's tool paths, so ad scripts run unchanged
#   colab_setup.sh need <tool>   installs a tool the first time a launcher is used
# Versions are the laptop's. Python lists: uv pip freeze of each .venv, in scripts/colab-packages/.
set -euo pipefail
AD=/content/ad; T=/content/tools; mkdir -p $T
CHROME_V=159.0.8154.6; NODE_V=v24.14.1; NODE_SHA=84d38715d449447117d05c3e71acd78daa49d5b1bfa8aacf610303920c3322be
BLENDER=blender-5.2.3-linux-x64; BLENDER_SHA=78486c018b4443efe5e75ab54c290ed8c15abafd249b862c2c9ce2530a918eec   # blender.org's blender-5.2.3.sha256
NTSC_SHA=968fdb21d1d34d53004e7f822d941ba6a93b1cce067e492d2095f071d43567d1                                      # GitHub release 0.9.7

get() { curl -fsSL --retry 5 "$1" -o "$2"; [ -z "${3:-}" ] || echo "$3  $2" | sha256sum -c --quiet; }
apt_get() { ( flock 8; [ -f $T/.apt ] || { apt-get update -qq; touch $T/.apt; }; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "$@" >/dev/null ) 8>$T/.aptlock; }
venv() {  # venv <name> <python> <torch packages>
  uv venv -q --clear --python "$2" $T/$1
  uv pip install -q --python $T/$1/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cu128 "${@:3}"   # brings the Linux-only GPU libraries
  uv pip install -q --python $T/$1/bin/python --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cu128 --no-deps -r $AD/scripts/colab-packages/$1.txt
}
install() {
  case $1 in
    blender) get https://download.blender.org/release/Blender5.2/$BLENDER.tar.xz $T/b.tar.xz $BLENDER_SHA & a=$!
             apt_get libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libice6 libgl1 libegl1; wait $a; tar xf $T/b.tar.xz -C $T; rm $T/b.tar.xz ;;
    tts)     apt_get sox; venv tts 3.12 torch==2.9.1+cu128 torchaudio==2.9.1+cu128 ;;
    hindi)   venv hindi 3.11 torch==2.9.1+cu128 torchaudio==2.9.1+cu128 ;;
    music)   [ -d $AD/tools/music/ACE-Step-1.5 ] || { rm -rf $T/ace; git clone -q https://github.com/ACE-Step/ACE-Step-1.5 $T/ace; git -C $T/ace checkout -q 2e59c9d00d62c86ddb3d3b779203a20663f001f7; mkdir -p $AD/tools/music; mv $T/ace $AD/tools/music/ACE-Step-1.5; }
             venv music 3.12 torch==2.7.1+cu128 torchaudio==2.7.1+cu128 torchvision==0.22.1+cu128 ;;
    node)    get https://nodejs.org/dist/$NODE_V/node-$NODE_V-linux-x64.tar.xz $T/n.tar.xz $NODE_SHA; mkdir -p $T/node; tar xf $T/n.tar.xz -C $T/node --strip-components 1
             get https://storage.googleapis.com/chrome-for-testing-public/$CHROME_V/linux64/chrome-headless-shell-linux64.zip $T/c.zip; unzip -qo $T/c.zip -d $T
             apt_get libnss3 libatk1.0-0t64 libatk-bridge2.0-0t64 libcups2t64 libxkbcommon0 libxcomposite1 libxdamage1 libxrandr2 libgbm1 libasound2t64 libpango-1.0-0 libcairo2
             printf '#!/bin/sh\nexec %s/chrome-headless-shell-linux64/chrome-headless-shell --no-sandbox "$@"\n' $T > $T/chrome; chmod +x $T/chrome
             mkdir -p $AD/tools/hyperframes; PATH=$T/node/bin:$PATH npm i --silent --prefix $AD/tools/hyperframes puppeteer-core@25.19.0 ;;
    ntsc)    get https://github.com/valadaptive/ntsc-rs/releases/download/v0.9.7/ntsc-rs-linux-standalone.zip $T/t.zip $NTSC_SHA; unzip -qo $T/t.zip -d $T/ntsc
             apt_get libgstreamer1.0-0 libgstreamer-plugins-base1.0-0 gstreamer1.0-plugins-base gstreamer1.0-plugins-good gstreamer1.0-plugins-bad gstreamer1.0-plugins-ugly gstreamer1.0-libav
             ln -sf "$(find $T/ntsc -name ntsc-rs-cli -type f | head -1)" $T/ntsc-cli; chmod +x $T/ntsc-cli ;;
  esac
}
launcher() {  # launcher <path> <tool> <line that runs it>
  mkdir -p "$(dirname "$1")"; printf '#!/usr/bin/env bash\nbash %s/scripts/colab_setup.sh need %s || exit 90\n%s\n' $AD $2 "$3" > "$1"; chmod +x "$1"
}

case $1 in
  need) [ -f $T/.$2 ] && exit 0
        ( flock 9; [ -f $T/.$2 ] && exit 0; s=$SECONDS; echo "[colab] installing $2" >&2; install $2; touch $T/.$2; echo "[colab] $2 ready in $((SECONDS - s)) s" >&2 ) 9>$T/.lock-$2 ;;
  links)
    for v in tts music hindi; do for n in python python.exe; do launcher $AD/.venv-$v/Scripts/$n $v "exec $T/$v/bin/python \"\$@\""; done; done
    launcher /usr/local/bin/py tts "case \$1 in -3*) shift;; esac; exec $T/tts/bin/python \"\$@\""
    launcher "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" blender "exec $T/$BLENDER/blender \"\$@\""
    launcher /usr/local/bin/node node "export CHROME=$T/chrome LOCALAPPDATA=/tmp; mkdir -p /tmp/ms-playwright; exec $T/node/bin/node \"\$@\""
    printf '#!/bin/sh\nexit 0\n' > /usr/local/bin/powershell.exe; chmod +x /usr/local/bin/powershell.exe   # ad scripts lower their Windows priority with it
    printf '#!/bin/sh\nfor a; do :; done\nprintf "%%s\\n" "$a"\n' > /usr/local/bin/cygpath; chmod +x /usr/local/bin/cygpath   # paths need no translation here: prints its last argument
    launcher $AD/tools/ntsc-rs/app/ntsc-rs-windows-standalone/bin/ntsc-rs-cli.exe ntsc "exec $T/ntsc-cli \"\$@\"" ;;
esac
