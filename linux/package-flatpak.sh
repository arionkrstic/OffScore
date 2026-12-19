#!/usr/bin/env bash
# Package the same tested amd64 payload without installing it or using host APT at runtime.
set -euo pipefail
id=io.github.arionkrstic.OffScore
runtime=org.freedesktop.Platform
branch=26.08
deb=$(realpath "${1:?path to offscore .deb}")
out=$(realpath "${2:?output directory}")
[[ $(dpkg-deb -f "$deb" Package) == offscore && $(dpkg-deb -f "$deb" Architecture) == amd64 && $(uname -m) == x86_64 ]]
tmp=$(mktemp -d); trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
dpkg-deb -x "$deb" payload
flatpak build-init build "$id" "$runtime" "$runtime" "$branch"
f=build/files
mkdir -p "$f/bin" "$f/share/applications" "$f/share/icons/hicolor/scalable/apps" "$f/share/doc"
mv payload/opt/offscore "$f/offscore"
mv payload/usr/share/doc/offscore "$f/share/doc/"
# QtNetwork uses GSSAPI, absent from the Freedesktop runtime. Include its dependency closure and notices.
for lib in libgssapi_krb5.so.2 libkrb5.so.3 libk5crypto.so.3 libkrb5support.so.0 libkeyutils.so.1; do
  cp -L "/usr/lib/x86_64-linux-gnu/$lib" "$f/offscore/lib/"
done
for pkg in libkrb5-3 libkeyutils1; do
  install -Dm644 "/usr/share/doc/$pkg/copyright" "$f/share/doc/$pkg/copyright"
done
python3 - "$f" "$id" <<'PY'
from pathlib import Path
import sys
root=Path(sys.argv[1]); appid=sys.argv[2]
for cmd in ('offscore','offscore-mcp'):
    target=root/'bin'/cmd
    text=(Path('payload/usr/bin')/cmd).read_text().replace('/opt/offscore','/app/offscore').replace('/usr/bin/offscore','/app/bin/offscore')
    target.write_text(text.replace('LD_LIBRARY_PATH="$base/lib"','LD_LIBRARY_PATH="$base/lib:${LD_LIBRARY_PATH:-/app/lib}"')+'\n')
    target.chmod(0o755)
entry=Path('payload/usr/share/applications/OffScore.desktop').read_text()
(root/'share/applications'/(appid+'.desktop')).write_text(entry.replace('/usr/bin/offscore','offscore').replace('Icon=OffScore','Icon='+appid)+'\n')
PY
cp "$f/offscore/share/OffScore.svg" "$f/share/icons/hicolor/scalable/apps/$id.svg"
desktop-file-validate "$f/share/applications/$id.desktop"
flatpak build-finish --command=offscore --share=ipc --socket=wayland --socket=fallback-x11 --socket=pulseaudio --device=dri --filesystem=xdg-documents --filesystem=xdg-music --filesystem=xdg-download build
flatpak build-export repo build stable
flatpak build-bundle --runtime-repo=https://dl.flathub.org/repo/flathub.flatpakrepo repo "$out/OffScore-x86_64.flatpak" "$id" stable
