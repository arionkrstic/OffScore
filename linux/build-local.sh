#!/usr/bin/env bash
# Run with Qt's gcc_64 prefix in CMAKE_PREFIX_PATH, uv on PATH, and Linux development libraries installed.
set -euo pipefail
root=$(dirname "$(dirname "$(realpath "$0")")")
prefix=$(realpath -m "${1:?choose an empty user-owned install prefix}")
build=${BUILD_DIR:-"$root/../build-local"}
cmake -S "$root" -B "$build" -G Ninja -DCMAKE_INSTALL_PREFIX="$prefix" -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_CXX_FLAGS_RELEASE='-O1 -DNDEBUG' -DCMAKE_C_FLAGS_RELEASE='-O1 -DNDEBUG' \
    -DMUSE_APP_BUILD_MODE=release -DMUSE_ENABLE_UNIT_TESTS=OFF -DMUE_DOWNLOAD_SOUNDFONT=OFF \
    -DMUE_OFFLINE=ON -DMUSE_COMPILE_USE_UNITY=ON -DMUSE_MODULE_MUSESAMPLER=ON \
    -DMUSE_MODULE_AUTOBOT=OFF -DMUE_RUN_LRELEASE=OFF
cmake --build "$build" --parallel "${JOBS:-3}" --target install
install -m755 "$root/linux/mscore-local" "$prefix/bin/mscore-local"
"$root/install-mcp.sh" "$prefix"
