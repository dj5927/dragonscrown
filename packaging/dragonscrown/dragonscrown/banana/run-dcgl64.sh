#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
set -eu
game=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
export SDL_VIDEODRIVER=KMSDRM
if [ -n "${BANANA_DCGL_PRELOAD:-}" ]; then export LD_PRELOAD="$BANANA_DCGL_PRELOAD"; fi
unset BANANA_DCGL_PRELOAD
if [ -n "${BANANA_DRM_LEASE_FD:-}" ] && [ -r /usr/lib/banana/ports/lib/libSDL2-2.0.so.0 ]; then
    export DCGL_SDL64=/usr/lib/banana/ports/lib/libSDL2-2.0.so.0
else
    export DCGL_SDL64=/usr/lib/libSDL2-2.0.so.0
fi
exec "$game/dcgl/dcgl-server" "$@"
