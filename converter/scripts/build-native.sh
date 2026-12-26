#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
PREFIX="$WORK/prefix"
mkdir -p "$PREFIX" "$ROOT/native/arm64-v8a" "$ROOT/native/licenses"
TC="${ANDROID_NDK_ROOT:?}/toolchains/llvm/prebuilt/linux-x86_64/bin"
export CC="$TC/aarch64-linux-android26-clang" CXX="$TC/aarch64-linux-android26-clang++" AR="$TC/llvm-ar" RANLIB="$TC/llvm-ranlib" STRIP="$TC/llvm-strip" NM="$TC/llvm-nm"
export CFLAGS="-O2 -fPIC" CPPFLAGS="-I$PREFIX/include" LDFLAGS="-L$PREFIX/lib" PKG_CONFIG_LIBDIR="$PREFIX/lib/pkgconfig" PKG_CONFIG_PATH="$PREFIX/lib/pkgconfig"
cd "$WORK"
fetch() { curl --fail --location --retry 3 "$1" -o "$2"; tar -xf "$2"; }
fetch https://deb.debian.org/debian/pool/main/l/lame/lame_3.100.orig.tar.gz lame.tar.gz
fetch https://downloads.xiph.org/releases/ogg/libogg-1.3.5.tar.xz ogg.tar.xz
fetch https://downloads.xiph.org/releases/vorbis/libvorbis-1.3.7.tar.xz vorbis.tar.xz
fetch https://downloads.xiph.org/releases/opus/opus-1.5.2.tar.gz opus.tar.gz
fetch https://ffmpeg.org/releases/ffmpeg-7.1.1.tar.xz ffmpeg.tar.xz
for pkg in lame-3.100 libogg-1.3.5 libvorbis-1.3.7 opus-1.5.2; do
  (cd "$pkg"; extra=(); if [[ "$pkg" == lame-* ]]; then extra+=(--disable-frontend --disable-decoder); fi
   ./configure --host=aarch64-linux-android --prefix="$PREFIX" --disable-shared --enable-static "${extra[@]}"
   make -j"$(nproc)"; make install
   for f in COPYING LICENSE; do if [[ -f "$f" ]]; then cp "$f" "$ROOT/native/licenses/$pkg-$f"; fi; done)
done
cd ffmpeg-7.1.1
./configure --prefix="$PREFIX" --target-os=android --arch=aarch64 --enable-cross-compile \
 --cc="$CC" --cxx="$CXX" --ar="$AR" --ranlib="$RANLIB" --strip="$STRIP" --nm="$NM" \
 --disable-shared --enable-static --enable-pic --disable-doc --disable-debug --disable-network \
 --disable-autodetect --disable-ffplay --disable-devices --enable-small --enable-libmp3lame \
 --enable-libopus --enable-libvorbis --enable-zlib --pkg-config-flags=--static \
 --extra-cflags="-I$PREFIX/include -fPIE" --extra-ldflags="-L$PREFIX/lib -pie -Wl,-z,max-page-size=16384"
make -j"$(nproc)" ffmpeg ffprobe
for f in ffmpeg ffprobe; do "$STRIP" "$f"; cp "$f" "$ROOT/native/arm64-v8a/lib$f.so"; done
cp COPYING.LGPLv2.1 COPYING.LGPLv3 LICENSE.md "$ROOT/native/licenses/"
"$TC/llvm-readelf" -h "$ROOT/native/arm64-v8a/libffmpeg.so"
# Supply exact corresponding upstream source and build configuration with artifacts.
mkdir -p "$ROOT/native/source"
cp "$WORK"/*.tar.* "$ROOT/native/source/"
cp ffbuild/config.mak "$ROOT/native/source/ffmpeg-config.mak"
