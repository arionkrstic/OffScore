#!/bin/bash
# Smoke-test an installed Linux bundle. Never connect to host audio or X11.
set -euo pipefail
prefix=$(realpath "${1:?installed prefix}")
qt=$(realpath "${2:?Qt runtime prefix}")
root=$(dirname "$(dirname "$(realpath "$0")")")
work=$(mktemp -d "${TMPDIR:?}/rate.XXXXXXXX")
cp "$root/demos/Amazing_grace.mscz" "$work/demo.mscz"
mkdir -m700 "$work/run" "$work/home"
timeout 60 bwrap --unshare-all --new-session --die-with-parent --clearenv \
 --ro-bind /usr /usr --ro-bind /etc /etc --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
 --proc /proc --dev /dev --tmpfs /tmp --tmpfs /run --dir /home --ro-bind "$prefix" /opt/app --ro-bind "$qt" "$qt" \
 --bind "$work" /work --chdir /work --setenv PATH /usr/bin:/usr/sbin --setenv HOME /work/home --setenv XDG_RUNTIME_DIR /work/run \
 --setenv XDG_CONFIG_HOME /work/conf --setenv LANG C.UTF-8 --setenv QT_QUICK_BACKEND software --setenv QT_QPA_PLATFORM xcb \
 dbus-run-session -- xvfb-run -a -s '-screen 0 1440x960x24 -nolisten tcp' bash -euc '
mkdir -p conf/KrsticScore; printf "[application]\nhasCompletedFirstLaunchSetup=true\n[io]\nsampleRate=44100\n" >conf/KrsticScore/KrsticScore.ini
pipewire >pw.log 2>&1 & server=$!; sleep 1; kill -0 "$server"
pw-metadata -n settings 0 clock.min-quantum 1024
wireplumber -c main.conf >main.log 2>&1 & wireplumber -c policy.conf >policy.log 2>&1 & sleep 1
pw-cli create-node adapter "{ factory.name=support.null-audio-sink node.name=local-test media.class=Audio/Sink object.linger=true audio.position=[ FL FR ] }"; sleep 1
env -u LD_LIBRARY_PATH "/opt/app/bin/mscore-local" -o /work/current.mscz /work/demo.mscz >convert.log 2>&1; mv current.mscz demo.mscz
env -u LD_LIBRARY_PATH "/opt/app/bin/mscore-local" /work/demo.mscz >app.log 2>&1 & sleep 5
check(){ pw-top -b -n 2 |awk "/^R .*alsa_playback.mscore/{print; if (\$4==$1) ok=1} END{exit !ok}"; }
check 48000
pw-metadata -n settings 0 clock.force-rate 44100; sleep 3; check 44100
pw-metadata -n settings 0 clock.force-rate 48000; sleep 3; check 48000
kill -0 "$server"
' 2>"$work/session.log"
printf 'PASS: 48 → 44.1 → 48 kHz; logs in %s\n' "$work"
