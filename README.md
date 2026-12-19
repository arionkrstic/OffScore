# OffScore 🌊

**Linux only.** Write, play, and print sheet music without signing in. OffScore is an independent fork of MuseScore Studio 4.7.8. It keeps the notation editor, local playback, and export tools without the online score library, marketplace, or automatic update checks.

## Install

**Linux only · x86-64 (Intel or AMD).** The recommended download is a [Flatpak bundle](https://github.com/arionkrstic/OffScore/releases/download/offscore-v4.7.8-2/OffScore-x86_64.flatpak). It uses a shared Linux runtime instead of depending on your distribution’s versions of Qt, Python, and other libraries. No Mint version check. If the `.deb` reported unmet dependencies, use this instead.

### Copy and paste into a terminal

Run as your regular user. This [installer](linux/install-linux.sh) checks for Flatpak, gets the Freedesktop runtime from Flathub if missing, verifies the bundle, and installs OffScore for your account. If Flatpak is missing, it can install it with APT, DNF, Zypper, or Pacman. Review any system package prompts. On other distributions, install Flatpak first. You need `curl` or `wget` and `sha256sum` to start.

```sh
(
  set -e
  dir=$(mktemp -d)
  trap 'rm -f "$dir/install-linux.sh"; rmdir "$dir"' EXIT
  cd "$dir"
  url=https://github.com/arionkrstic/OffScore/releases/download/offscore-v4.7.8-2/install-linux.sh
  if command -v curl >/dev/null; then curl -fsSL "$url" -o install-linux.sh; else wget -O install-linux.sh "$url"; fi
  echo '25e0d3ec16f166dfafd653eca8113a03824fdd6f3a047e8fbe165116400b8072  install-linux.sh' | sha256sum -c -
  sh install-linux.sh
)
```

Open **OffScore** from the applications menu, or run `flatpak run io.github.arionkrstic.OffScore`. If you just installed Flatpak, you may need to sign out and back in for the menu icon to appear.

Try the [piano score](examples/Piano.mscz) with `flatpak run io.github.arionkrstic.OffScore --piano-example`. Press **Space** to play or pause.

**Alternatives:** [Native `.deb` for Ubuntu 24.04-based systems](linux/MINT.md) · [All release files](https://github.com/arionkrstic/OffScore/releases/latest) · [Build from source](LOCAL.md). The prebuilt downloads are not ARM builds.

## What works offline

- Create scores from templates, open recent files, and save locally.
- Play with the bundled MS Basic sounds, local SoundFonts, or MIDI. With the default ALSA device, OffScore follows the active PipeWire output rate.
- Export PDF, MusicXML, MIDI, and audio.

## Optional MCP control

The Flatpak launches without network access by default. To use the loopback bridge, start the editor with `flatpak run --share=network io.github.arionkrstic.OffScore` and configure a trusted stdio client to run `flatpak run --share=network --command=offscore-mcp io.github.arionkrstic.OffScore`. This enables host networking for those two processes. For the native `.deb`, use `/usr/bin/offscore-mcp`. Open a score and click **Start Bridge** in its MCP panel. The bridge offers 108 tools, including note editing, playback, and score inspection. Click **Stop** when finished.

The broker listens on `127.0.0.1:8766`. Other local processes can reach it. A remote AI client may send score data off your machine; no AI client is needed to use the editor.

[Flatpak permissions and removal](linux/FLATPAK.md) · [Build from source and configure MCP](LOCAL.md) · [License](LICENSE.txt)

OffScore is based on [MuseScore Studio](https://github.com/musescore/MuseScore/tree/v4.7.8) (GPLv3) and integrates [mcp-musescore](https://github.com/ghchen99/mcp-musescore) ([MIT](local-mcp/LICENSE)). It is not an official MuseScore release.
