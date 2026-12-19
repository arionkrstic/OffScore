#!/bin/sh
# Run as your normal desktop user. Only the optional host packages need sudo.
set -eu
if [ "$(uname -s):$(uname -m)" != Linux:x86_64 ]; then
    echo 'The OffScore bundle requires x86-64 Linux. See LOCAL.md for source builds.' >&2
    exit 1
fi
if [ "$(id -u)" = 0 ]; then echo 'Run as your desktop user, not root.' >&2; exit 1; fi
if ! command -v flatpak >/dev/null || ! (command -v curl >/dev/null || command -v wget >/dev/null); then
    echo 'Installing Flatpak and a downloader with the system package manager.'
    if command -v apt-get >/dev/null; then
        sudo apt-get update
        sudo apt-get --no-remove install flatpak curl
    elif command -v dnf >/dev/null; then
        sudo dnf install flatpak curl
    elif command -v zypper >/dev/null; then
        sudo zypper install flatpak curl
    elif command -v pacman >/dev/null; then
        sudo pacman -S --needed flatpak curl
    else
        echo 'Install Flatpak and curl or wget using your distribution’s package manager, then retry.' >&2
        exit 1
    fi
fi
id=io.github.arionkrstic.OffScore
runtime=org.freedesktop.Platform//26.08
if ! flatpak --user info "$runtime" >/dev/null 2>&1 && ! flatpak --system info "$runtime" >/dev/null 2>&1; then
    flatpak --user remote-add --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
    flatpak --user install -y flathub "$runtime"
fi
dir=$(mktemp -d)
trap 'rm -f "$dir/OffScore.flatpak"; rmdir "$dir"' EXIT
url=https://github.com/arionkrstic/OffScore/releases/download/offscore-v4.7.8-2/OffScore-x86_64.flatpak
if command -v curl >/dev/null; then
    curl -fL --retry 2 -o "$dir/OffScore.flatpak" "$url"
else
    wget -O "$dir/OffScore.flatpak" "$url"
fi
(cd "$dir" && echo 'c6a7df7d798d049d3c28b45f6860a518535ec45a5d036e9c0759eaffe15ab0f6  OffScore.flatpak' | sha256sum -c -)
flatpak --user install -y --bundle "$dir/OffScore.flatpak"
flatpak --user info --show-ref "$id"
echo "Open OffScore in your applications menu or run: flatpak run $id"
