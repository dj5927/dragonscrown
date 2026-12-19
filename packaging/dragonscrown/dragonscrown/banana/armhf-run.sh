#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
# Keep 32-bit dependencies process-local. In particular, never mix the
# loader and libc from two different distributions.
lib="$dir/lib32"
loader="$lib/ld-linux-armhf.so.3"
test -x "$loader" || { echo "BananaOS 32-bit loader is missing" >&2; exit 69; }
exec "$loader" --inhibit-cache --library-path "$lib" "$@"
