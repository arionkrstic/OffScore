#!/bin/bash
# Build without root from a trusted clean install, Qt SDK and uv standalone Python.
set -euo pipefail
umask 022
src=$(dirname "$(dirname "$(realpath "$0")")")
prefix=$(realpath "${1:?install prefix}")
qt=$(realpath "${2:?Qt 6.9.3 gcc_64}")
out=$(realpath "${3:?output directory}")
version=4.7.8-2
v=$prefix/lib/mscore-mcp/.venv
py=$(dirname "$(dirname "$(realpath "$v/bin/python")")")
test -f "$py/lib/libpython3.14.so.1.0"
stage=$(mktemp -d "${TMPDIR:?}/offscore.XXXXXXXX")
root=$stage/pkg
app=$root/opt/offscore
doc=$root/usr/share/doc/offscore
mkdir -p "$app"/{lib,bin,share,python/bin,python/lib,mcp,examples} "$doc" "$root/DEBIAN"
install -m755 "$prefix/bin/mscore" "$app/bin/"
strip --strip-unneeded "$app/bin/mscore"
patchelf --set-rpath '$ORIGIN/../lib' "$app/bin/mscore"
printf '[Paths]\nPrefix=..\nLibraries=lib\nPlugins=plugins\nQmlImports=qml\nTranslations=translations\n' >"$app/bin/qt.conf"
cp -a "$prefix/share/mscore-4.7" "$prefix/share/OffScore.svg" "$app/share/"
cp -L "$qt"/lib/libQt6*.so.6 "$qt"/lib/libicu*.so.73 "$app/lib/"
cp -L "$prefix/lib/local/libxcb-cursor.so.0" "$app/lib/"
rsync -a --exclude=designer --exclude=qmllint --exclude=qmlls --exclude=help --exclude=qmltooling --exclude='*.debug' "$qt"/{plugins,qml,translations} "$app/"
cp "$src/examples/"Piano.{mscz,musicxml} "$app/examples/"
cp "$py/bin/python3.14" "$app/python/bin/"
cp "$py/lib/libpython3.14.so.1.0" "$app/python/lib/"
rsync -a --exclude=__pycache__ --exclude=site-packages --exclude='*.pyc' --exclude=ensurepip "$py/lib/python3.14" "$app/python/lib/"
rsync -a --exclude=__pycache__ --exclude='*.pyc' --exclude=direct_url.json "$v/lib/python3.14/site-packages" "$app/python/lib/python3.14/"
rsync -a --exclude=__pycache__ --exclude='*.pyc' "$src"/local-mcp/{server.py,src,LICENSE,pyproject.toml,uv.lock} "$app/mcp/"
install -Dm755 "$src/linux/offscore" "$root/usr/bin/offscore"
install -Dm755 "$src/linux/offscore-mcp" "$root/usr/bin/offscore-mcp"
install -Dm644 "$src/linux/OffScore.desktop" "$root/usr/share/applications/OffScore.desktop"
install -Dm644 "$app/share/OffScore.svg" "$root/usr/share/icons/hicolor/scalable/apps/OffScore.svg"
desktop-file-validate "$root/usr/share/applications/OffScore.desktop"
cp "$src/LICENSE.txt" "$doc/copyright"
cp "$src/share/sound/"*.md "$src/LOCAL.md" "$src/linux/MINT.md" "$doc/"
cp /usr/share/common-licenses/{GPL-3,LGPL-3} "$doc/"
if [ -d "$py/BUILD/licenses" ]; then cp -r "$py/BUILD/licenses" "$doc/python-licenses"; fi
if [ -d "$qt/sbom" ]; then cp -r "$qt/sbom" "$doc/qt-sbom"; fi
if [ -f "$prefix/lib/local/xcb-copyright" ]; then cp "$prefix/lib/local/xcb-copyright" "$doc/"; fi
# Relocate absolute build paths without shifting compiled string offsets.
python3 - "$app" "$src" "$prefix" "$py" <<'PY'
from pathlib import Path
import sys
app, src, prefix, py = map(Path, sys.argv[1:])
exe = app / 'bin/mscore'
data = exe.read_bytes()
for path, target in [(src, b'/usr/src/offscore'), (prefix, b'/opt/offscore')]:
    old = bytes(path) + b'/'
    if old in data:
        if len(old) <= len(target):
            raise SystemExit('Use a longer absolute source/install path')
        data = data.replace(old, target.ljust(len(old), b'/'))
exe.write_bytes(data)
for config in (app / 'python/lib/python3.14').glob('_sysconfigdata*.py'):
    config.write_bytes(config.read_bytes().replace(bytes(py), b'/opt/offscore/python'))
PY
chmod -R a+rX,go-w "$root"
python3 - "$root" <<'PY'
import pathlib,sys
root=pathlib.Path(sys.argv[1]);
for f in root.rglob('*'):
    if f.is_symlink(): assert not f.readlink().is_absolute() and f.resolve().is_relative_to(root) and f.exists(), f
    assert f.name not in ('.runtime','.env','.git'),f
PY
size=$(du -sk "$root" |cut -f1)
cat >"$root/DEBIAN/control" <<EOF
Package: offscore
Version: $version
Architecture: amd64
Section: sound
Priority: optional
Maintainer: OffScore <studio@localhost>
Installed-Size: $size
Depends: libc6 (>= 2.38), libstdc++6 (>= 13), libgcc-s1, libasound2t64, libdbus-1-3, libegl1, libgl1, libglx0, libopengl0, libfontconfig1, libfreetype6, libglib2.0-0t64, libx11-6, libx11-xcb1, libxkbcommon0, libxkbcommon-x11-0, libxcb1, libxcb-icccm4, libxcb-image0, libxcb-keysyms1, libxcb-randr0, libxcb-render-util0, libxcb-shape0, libxcb-shm0, libxcb-sync1, libxcb-util1, libxcb-xfixes0, libxcb-xkb1, libxcb-render0, libzstd1, zlib1g, libgssapi-krb5-2
Recommends: pipewire-bin, xdg-user-dirs
Description: OffScore local music notation and playback
 Offline notation editor with MS Basic, local MCP tools and a piano example.
EOF
(cd "$root"; find opt usr -type f -print0 | LC_ALL=C sort -z | xargs -0 md5sum > DEBIAN/md5sums)
dpkg-deb --root-owner-group -Zxz -z5 --threads-max=3 --build "$root" "$out/offscore_${version}_amd64.deb"