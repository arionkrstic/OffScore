# KrsticScore • Linux

Private derivative of MuseScore Studio **4.7.8**, upstream `musescore/MuseScore` at `f40e076428f6d549a05bb20cba7ac155c449a057`. `upstream-v4.7.8` is the matching source tree with a new root commit, not the full upstream branch history. See `LICENSE.txt` and the individual asset notices. `local-mcp` is the MIT-licensed `ghchen99/mcp-musescore` snapshot at `784f90d3b7cc6d31cc6ac42498c1ee073d19481c` plus local changes; see `local-mcp/LICENSE`.

## Build and use

Use a user-owned prefix, not a system directory. The build needs a C++ toolchain, Ninja, CMake, the libxcb-cursor0 runtime and Linux development headers (see `buildscripts/ci/linux/setup.sh` for package names), Qt 6.9.3 desktop including Qt5Compat, ShaderTools, NetworkAuth, WebSockets and LinguistTools, and `uv` for the locked Python server. Building fetches dependencies. The installed application does not need an internet connection.

```sh
export CMAKE_PREFIX_PATH=/path/to/Qt/6.9.3/gcc_64
export PATH="$CMAKE_PREFIX_PATH/bin:$PATH"
export LD_LIBRARY_PATH="$CMAKE_PREFIX_PATH/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
prefix="$HOME/.local/opt/mscore-local"
bash linux/build-local.sh "$prefix"
"$prefix/bin/mscore-local"
```

The Linux build keeps New, Open, local recents, templates, local saving/export, MIDI, local plug-ins and SoundFonts. MS Basic ships in the installation. The MuseSampler loader is retained for compatible locally installed content. No paid sounds, sample libraries, external sampler engines or licenses are supplied. VST3 support is not enabled in this Linux build. Online catalog, account/publishing flows, update checks, crash uploads, and online lessons are excluded or disabled. This is not an OS network sandbox. Independently installed plug-ins, audio engines and the MCP client are separate trust decisions.

## Automatic playback rate on Linux

When using ALSA → System default on PipeWire, KrsticScore watches the locally linked output using `/usr/bin/pw-dump -N -m` (pipewire-bin). It follows changes after the route settles. A forced graph clock takes precedence; if a virtual sink advertises a rate outside the graph's allowed list, the graph rate wins. The monitor does not change system settings or save the automatic rate. Device changes can briefly interrupt playback while the stream reopens.

The saved sample rate remains the fallback for direct ALSA devices, ambiguous routes, missing PipeWire tools and unsupported rates outside 44100–192000 Hz. To keep a fixed rate, launch with `KRSTICSCORE_FIXED_RATE=1`. Audio export is independent of this GUI-only monitor.

## MCP

Configure your trusted client's **stdio command** to the absolute path of `bin/mscore-mcp` in that prefix, with no arguments. No Python package manager runs at startup. Use one local broker per Linux session; port **127.0.0.1:8766** must be free. The server starts the broker on the first request that needs it. Call `list_musescore_instances`, open a score, and use **Start Bridge** in the MCP panel for that window. Use **Plugins → KrsticScore MCP (multi-score)** to show it manually. Select the returned instance ID with `select_musescore_instance` before editing. **Stop** disconnects the window; closing the panel alone does not. Do not connect private scores to a remote AI provider if they must stay local. Local processes on the same computer are not isolated from the loopback broker.

`local-tests/tools.txt` pins the full upstream tool list. `install-mcp.sh` runs the stdio discovery test. For server-only updates rerun `./install-mcp.sh "$prefix"`. Do not run the upstream Windows installer. For smoke testing use a disposable account or sandbox and a copy of a score; never use real scores for write tests.