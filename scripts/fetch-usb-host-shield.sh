#!/usr/bin/env sh
# Fetch USB Host Shield Library 2.0 at the exact commit this firmware was
# built against, and apply patches/usb_host_library.patch.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
LIB="$ROOT/lib/USB_Host_Shield_2.0"
COMMIT=cd87628af4a693eeafe1bf04486cf86ba01d29b8

if [ ! -d "$LIB/.git" ]; then
    mkdir -p "$ROOT/lib"
    git clone https://github.com/felis/USB_Host_Shield_2.0 "$LIB"
    git -C "$LIB" checkout "$COMMIT"
fi

if ! git -C "$LIB" apply --reverse --check "$ROOT/patches/usb_host_library.patch" 2>/dev/null; then
    git -C "$LIB" apply "$ROOT/patches/usb_host_library.patch"
fi

echo "USB Host Shield Library ready at $LIB"