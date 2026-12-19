#!/usr/bin/env bash
# Install the pinned server alongside the MuseScore prefix; no package resolution at runtime.
set -euo pipefail
umask 077
cd "$(dirname "$(realpath "$0")")"
prefix=$(realpath -m "${1:?pass the same user-owned prefix as CMAKE_INSTALL_PREFIX}")
mkdir -p "$prefix/lib/mscore-mcp" "$prefix/bin"
cp -R local-mcp/{server.py,src,LICENSE,pyproject.toml,uv.lock} "$prefix/lib/mscore-mcp/"
uv sync --directory "$prefix/lib/mscore-mcp" --frozen --no-dev
install -m755 linux/mscore-mcp "$prefix/bin/mscore-mcp"
"$prefix/lib/mscore-mcp/.venv/bin/python" local-tests/catalog.py "$prefix/bin/mscore-mcp"
