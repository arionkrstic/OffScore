# OffScore 🌊

**Linux only.** Write, play, and print sheet music without signing in. OffScore is an independent fork of MuseScore Studio 4.7.8. It keeps the notation editor, local playback, and export tools without the online score library, marketplace, or automatic update checks.

## Install

**Linux Mint 22.x · 64-bit Intel or AMD.** Press **Ctrl+Alt+T**, copy the entire block below, paste it into Terminal with **Ctrl+Shift+V**, and press **Enter**. This downloads OffScore 4.7.8-2, verifies the installer, and asks APT to install OffScore and its missing dependencies together. You can use it even if double-clicking the `.deb` failed.

```bash
(
  set -e
  . /etc/os-release
  if [ "$ID" != linuxmint ] || [ "${VERSION_ID%%.*}" != 22 ] || [ "$(dpkg --print-architecture)" != amd64 ]; then
    echo "This installer needs Linux Mint 22.x (amd64). Detected: $PRETTY_NAME ($(dpkg --print-architecture))."
    exit 1
  fi
  dir=$(mktemp -d)
  trap 'rm -f "$dir/offscore.deb"; rmdir "$dir"' EXIT
  cd "$dir"
  wget --progress=bar:force:noscroll -O offscore.deb https://github.com/arionkrstic/OffScore/releases/download/offscore-v4.7.8-2/offscore_4.7.8-2_amd64.deb
  echo '296f3ad5a07a48c3ef9d323d18795261a9c2ef6136e839630acd772862d7f487  offscore.deb' | sha256sum -c -
  sudo apt-get update
  sudo apt-get --no-remove --fix-broken install ./offscore.deb
)
```

Enter your password when asked (nothing appears as you type). Review the packages and confirm with **Y**. Open **OffScore** from the applications menu or run `offscore`.

**Still seeing unmet dependencies?** Copy the exact error lines and the output of `lsb_release -ds` and `dpkg --print-architecture`. This build is not for Mint 21 or LMDE. Don't force the install or add repositories from another Ubuntu release.

[Manual download and release files](https://github.com/arionkrstic/OffScore/releases/latest)

Try the [included piano score](examples/Piano.mscz) with `offscore --piano-example`. Press **Space** to play or pause. The command opens a fresh copy so you can edit it freely.

## What works offline

- Create scores from templates, open recent files, and save locally.
- Play with the bundled MS Basic sounds, local SoundFonts, or MIDI. With the default ALSA device, OffScore follows the active PipeWire output rate.
- Export PDF, MusicXML, MIDI, and audio.

## Optional MCP control

Configure a trusted MCP client to launch `/usr/bin/offscore-mcp` over stdio. Open a score and click **Start Bridge** in its MCP panel. The bridge offers 108 tools, including note editing, playback, and score inspection. Click **Stop** when finished.

The broker listens on `127.0.0.1:8766`. Other local processes can reach it. A remote AI client may send score data off your machine; no AI client is needed to use the editor.

[Installation and removal](linux/MINT.md) · [Build from source and configure MCP](LOCAL.md) · [License](LICENSE.txt)

OffScore is based on [MuseScore Studio](https://github.com/musescore/MuseScore/tree/v4.7.8) (GPLv3) and integrates [mcp-musescore](https://github.com/ghchen99/mcp-musescore) ([MIT](local-mcp/LICENSE)). It is not an official MuseScore release.
