#!/bin/sh
# Builds PCValley for Windows on Linux and packs it into dist/PCValley-Windows.zip.
#
# The compiler is zig, which cross-compiles C++ to Windows and ships its own Windows headers and
# runtime. It is installed with pip into a cache folder, so no system packages are needed.
# Usage: tools/package-windows.sh   (the cache defaults to ~/.cache/pcvalley-windows)
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
CACHE="${PCVALLEY_CACHE:-$HOME/.cache/pcvalley-windows}"
mkdir -p "$CACHE"

if [ ! -x "$CACHE/venv/bin/python" ]; then
    python3 -m venv "$CACHE/venv"
    "$CACHE/venv/bin/pip" install -q ziglang
fi
PY="$CACHE/venv/bin/python"

# Compiler wrappers: CMake calls these like gcc, g++, ar and ranlib.
printf '#!/bin/sh\nexec %s -m ziglang cc -target x86_64-windows-gnu "$@"\n' "$PY" > "$CACHE/zig-cc"
printf '#!/bin/sh\nexec %s -m ziglang c++ -target x86_64-windows-gnu "$@"\n' "$PY" > "$CACHE/zig-cxx"
printf '#!/bin/sh\nexec %s -m ziglang ar "$@"\n' "$PY" > "$CACHE/zig-ar"
printf '#!/bin/sh\nexec %s -m ziglang ranlib "$@"\n' "$PY" > "$CACHE/zig-ranlib"
chmod +x "$CACHE/zig-cc" "$CACHE/zig-cxx" "$CACHE/zig-ar" "$CACHE/zig-ranlib"

cat > "$CACHE/win-toolchain.cmake" <<TOOLCHAIN
set(CMAKE_SYSTEM_NAME Windows)
set(CMAKE_SYSTEM_PROCESSOR x86_64)
set(CMAKE_C_COMPILER "$CACHE/zig-cc")
set(CMAKE_CXX_COMPILER "$CACHE/zig-cxx")
set(CMAKE_AR "$CACHE/zig-ar")
set(CMAKE_RANLIB "$CACHE/zig-ranlib")
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE NEVER)
TOOLCHAIN

# The Linux-only libraries are switched off, so the Windows build can't pick up host copies.
cmake -S "$ROOT" -B "$CACHE/build" \
    -DCMAKE_TOOLCHAIN_FILE="$CACHE/win-toolchain.cmake" \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_DISABLE_FIND_PACKAGE_X11=ON \
    -DCMAKE_DISABLE_FIND_PACKAGE_PNG=ON \
    -DCMAKE_DISABLE_FIND_PACKAGE_PkgConfig=ON
cmake --build "$CACHE/build"

DIST="$ROOT/dist/PCValley-Windows"
rm -rf "$ROOT/dist"
mkdir -p "$DIST"
cp "$CACHE/build/pcvalley.exe" "$DIST/"
cp -r "$ROOT/game" "$DIST/game"
cat > "$DIST/Read me first.txt" <<README
PC Valley - test build

1. Double-click pcvalley.exe to start the game.
   (Windows may say it does not recognise the app. Click "More info", then "Run anyway".)
2. Keep the "game" folder next to pcvalley.exe. The game needs it.

Controls
  Arrow keys   move, and move through menus. Controller sticks and the D-pad do the same.
  E            confirm, talk, interact
  Esc          open the menu, or go back
  F5           save
  F11          fullscreen on and off

Controllers: Xbox-style controllers work. A is E, B is Esc, X is R, Y is F5, LB is Q, Start is Esc.
Plug the controller in before or after starting the game.

Saves and settings are stored in this folder (in "Saves" and "settings.txt").
The black window behind the game is the log. Close it to quit, or send us what it says if
something goes wrong.
README

cd "$ROOT/dist"
zip -qr PCValley-Windows.zip PCValley-Windows
echo "Packed: $ROOT/dist/PCValley-Windows.zip"
