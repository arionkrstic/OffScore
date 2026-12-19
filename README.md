# OffScore 🌊

**Linux only.** Write, play, and print sheet music without signing in. OffScore is an independent fork of MuseScore Studio 4.7.8. It keeps the notation editor, local playback, and export tools without the online score library, marketplace, or automatic update checks.

## Install

[Download the latest `.deb`](https://github.com/arionkrstic/OffScore/releases/latest) for **Linux Mint 22.x on 64-bit Intel or AMD**. Double-click the file, choose **Install Package**, then open **OffScore** from the applications menu. Mint may need to download missing system libraries during installation.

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
