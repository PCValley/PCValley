#!/bin/sh
# Builds PCValley for Linux and packs it into one file: dist/PCValley-x86_64.AppImage, or dist/PCValley-aarch64.AppImage
# on 64-bit ARM. It builds for the machine it runs on.
#
# An AppImage only runs on systems whose C library is at least as new as the one it was built with, so build releases on
# an old system. GitHub Actions uses Ubuntu 22.04 for that.
# Usage: tools/package-appimage.sh   (needs the build packages from the README, and internet access the first time)
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
CACHE="${PCVALLEY_CACHE:-$HOME/.cache/pcvalley-appimage}"
BUILD="$CACHE/build"
APPDIR="$CACHE/PCValley.AppDir"
ARCH=$(uname -m)
OUT="$ROOT/dist/PCValley-$ARCH.AppImage"
mkdir -p "$CACHE" "$ROOT/dist"

# Downloads a file once, and stops if it isn't exactly the one named here.
fetch() {
    if ! echo "$3  $2" | sha256sum --check --status 2>/dev/null; then
        curl -fsSL -o "$2" "$1"
        echo "$3  $2" | sha256sum --check --quiet
    fi
}
case "$ARCH" in
    x86_64)
        TOOL_SHA=ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0
        RUNTIME_SHA=2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d ;;
    aarch64)
        TOOL_SHA=f0837e7448a0c1e4e650a93bb3e85802546e60654ef287576f46c71c126a9158
        RUNTIME_SHA=00cbdfcf917cc6c0ff6d3347d59e0ca1f7f45a6df1a428a0d6d8a78664d87444 ;;
    *) echo "No AppImage tools for $ARCH: this script packs for x86_64 and aarch64." >&2; exit 1 ;;
esac
TOOL="$CACHE/appimagetool-$ARCH"
RUNTIME="$CACHE/runtime-$ARCH"
fetch "https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-$ARCH.AppImage" "$TOOL" "$TOOL_SHA"
fetch "https://github.com/AppImage/type2-runtime/releases/download/20251108/runtime-$ARCH" "$RUNTIME" "$RUNTIME_SHA"
chmod +x "$TOOL"

# The C++ library is linked in and the engine reads PNG files itself. What is left (X11, Wayland, xkbcommon and
# PulseAudio's client library) is part of every desktop, and has to match it, so it isn't packed.
STATIC="-static-libstdc++ -static-libgcc"
# The compiler answers with a full path when it has the static library, and with just the name when it doesn't.
if [ "$("${CXX:-g++}" -print-file-name=libstdc++.a)" = "libstdc++.a" ]; then
    echo "The static C++ library is missing (on Fedora: libstdc++-static), so this AppImage is for testing here only."
    STATIC=""
fi
cmake -S "$ROOT" -B "$BUILD" -DCMAKE_BUILD_TYPE=Release -DCMAKE_DISABLE_FIND_PACKAGE_PNG=ON \
    "-DCMAKE_EXE_LINKER_FLAGS=$STATIC"
cmake --build "$BUILD" --parallel

# The program finds the game folder one level above its own.
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin"
cp "$BUILD/pcvalley" "$ROOT/packaging/add-to-menu.sh" "$APPDIR/usr/bin/"
cp -r "$ROOT/game" "$APPDIR/usr/game"
cp "$ROOT/game/assets/sprites/icon.png" "$APPDIR/pcvalley.png"
ln -s pcvalley.png "$APPDIR/.DirIcon"
cat > "$APPDIR/pcvalley.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=PCValley
Comment=Build PCs, sell them, fish on the side
Exec=pcvalley
Icon=pcvalley
Categories=Game;Simulation;
StartupWMClass=pcvalley
DESKTOP
cat > "$APPDIR/AppRun" <<'APPRUN'
#!/bin/sh
# Starts the game. --add-to-menu and --remove-from-menu manage its entry in the applications menu instead.
HERE=$(dirname "$(readlink -f "$0")")
case "${1:-}" in
    --add-to-menu) exec "$HERE/usr/bin/add-to-menu.sh" ;;
    --remove-from-menu) exec "$HERE/usr/bin/add-to-menu.sh" --remove ;;
esac
exec "$HERE/usr/bin/pcvalley" "$@"
APPRUN
chmod +x "$APPDIR/AppRun"

# The tool is an AppImage too. Unpacking itself lets it run where FUSE is missing, such as on GitHub's machines.
rm -f "$OUT"
ARCH="$ARCH" APPIMAGE_EXTRACT_AND_RUN=1 "$TOOL" --no-appstream --runtime-file "$RUNTIME" "$APPDIR" "$OUT"
echo "Packed: $OUT"
