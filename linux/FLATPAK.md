# OffScore on Linux

The x86-64 bundle uses `org.freedesktop.Platform//26.08` from Flathub. OffScore itself is distributed through GitHub Releases, not the Flathub catalog. [Install from the README](../README.md#install). Downloading the runtime needs internet access. Launching the editor does not.

The app can access your configured Documents, Downloads and Music directories, display, graphics and audio. Save scores in one of these folders. To work on a different directory, launch with `flatpak run --filesystem="$HOME/Scores" io.github.arionkrstic.OffScore`. Hardware MIDI, external samplers and PipeWire graph monitoring can differ from the native build. See the README for opt-in MCP networking.

Remove the user installation with `flatpak uninstall --user io.github.arionkrstic.OffScore`. This does not remove your scores. The native and Flatpak variants have separate settings. A failed APT installation may still need repair separately.

## Packaging

On the amd64 build host described in [MINT.md](MINT.md), install Flatpak, the Freedesktop Platform 26.08 runtime, libkrb5-3, libgssapi-krb5-2 and libkeyutils1. Run `bash linux/package-flatpak.sh /path/to/offscore_4.7.8-2_amd64.deb /existing/output/directory`. The script extracts the tested payload without installing the Debian package, adds the missing GSSAPI libraries and notices, relocates both launchers and exports a single-file Flatpak. For a new build, update the installer’s bundle hash and the README’s installer hash after verifying the new artifacts.
