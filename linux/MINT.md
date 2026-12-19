# OffScore • optional native Debian package

For the cross-distribution Flatpak, use the [main install instructions](../README.md#install). These notes apply only to the `.deb`.

Double-click the .deb, choose Install Package, and authenticate in Mint. Launch OffScore from the applications menu. No music account or MCP client is required. Mint may use its repositories for missing system libraries. This build targets Ubuntu 24.04-based Mint 22.x, not Mint 21, LMDE, ARM or macOS.

For the included solo piano piece, use the launcher’s Open piano piece action or run `offscore --piano-example`. This creates a new editable copy in Documents. The original is `/opt/offscore/examples/Piano.mscz`. Space toggles playback.

Optional MCP: point a trusted local stdio client at `/usr/bin/offscore-mcp`, open a score and click Start Bridge. Click Stop to disconnect. Local processes can reach the loopback broker while connected. Never enable it for an untrusted client. See LOCAL.md for details. Keep ALSA → System default for automatic PipeWire rate matching.

Remove with Mint's package manager or `sudo apt remove offscore`. Personal scores and settings are not removed.

## Build and notices

Source: OffScore repository, tag `offscore-v4.7.8-2`; provide the matching source archive with the installer. Based on MuseScore Studio 4.7.8 (GPLv3), mcp-musescore (MIT). The Qt 6.9.3 shared libraries are dynamically linked; Qt and ICU notices and Python dependency licenses are retained with their respective runtimes where supplied. See LICENSE.txt, local-mcp/LICENSE and share/sound. No proprietary sample libraries included.

Build on Mint 22 x86-64 per LOCAL.md, using the standalone uv CPython 3.14 distribution. Provide libxcb-cursor.so.0 and its copyright as lib/local/libxcb-cursor.so.0 and lib/local/xcb-copyright in the install prefix. Install patchelf, rsync, desktop-file-utils, binutils, dpkg-dev, and run `bash linux/package-mint.sh /absolute/install /absolute/Qt/6.9.3/gcc_64 /absolute/output`. Use a fresh install prefix; the MCP environment must be the clean locked production environment, not a development venv.