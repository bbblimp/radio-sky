#!/usr/bin/env bash
# Linux x86-64, Ubuntu 22.04. Extract dependencies locally without sudo.
set -euo pipefail
cd "$(dirname "$0")/.."
revision=5b28be211280b60d003c11c582568af25a358cd4
src=vendor/seti-boinc
if [[ ! -e "$src" ]]; then
    git init "$src"
    git -C "$src" fetch --depth=1 https://git.code.sf.net/p/seti-boinc/code "$revision"
    git -C "$src" checkout --detach FETCH_HEAD
fi
if [[ $(git -C "$src" rev-parse HEAD) != "$revision" ]] || ! git -C "$src" diff --quiet HEAD -- client db sah_config.h; then
    echo "Expected an unmodified SETI@home checkout at $revision" >&2
    exit 1
fi
mkdir -p vendor/debs vendor/sysroot
while read -r digest path; do
    target="vendor/debs/${path##*/}"
    if [[ ! -f "$target" ]]; then
        curl -fLsS --retry 2 "https://archive.ubuntu.com/ubuntu/$path" -o "$target.part"
        mv "$target.part" "$target"
    fi
    echo "$digest  $target" | sha256sum -c -
    dpkg-deb -x "$target" vendor/sysroot
done <<'PACKAGES'
48574ddea709f9186cb9a909bb6d6ae1380f002e2dddf4ff30c56c0b1d4075cb pool/universe/b/boinc/libboinc-app-dev_7.18.1+dfsg-4_amd64.deb
e559ac061d03aac2208e2a511bc79b4e1255125c2a37c73f0bedeee4a35e3952 pool/universe/b/boinc/libboinc7_7.18.1+dfsg-4_amd64.deb
d8ad9a67c9d0dd018669fe8e94201735cdfa08d8d3567fd1d2f616db3af912a3 pool/universe/b/boinc/libboinc-app7_7.18.1+dfsg-4_amd64.deb
176bf4e4544f06659718aa8c007ff8110fad4ae5c61deae5dd14020dc65dbe24 pool/main/f/fftw3/libfftw3-dev_3.3.8-2ubuntu8_amd64.deb
PACKAGES
make -f scripts/seti.mk -j "${JOBS:-4}"
