#!/bin/sh
# Builds PCValley.app for Intel and Apple Silicon Macs and packs it into dist/PCValley-macOS.zip.
#
# This runs on a Mac only: the window needs Apple's SDK, which comes with Xcode. GitHub Actions runs it on every push.
# Usage: tools/package-macos.sh   (needs CMake and the Xcode command line tools)
set -eu

if [ "$(uname)" != "Darwin" ]; then
    echo "This script needs a Mac. GitHub Actions builds the .app on every push." >&2
    exit 1
fi

ROOT=$(cd "$(dirname "$0")/.." && pwd)
BUILD="$ROOT/build-macos"
DIST="$ROOT/dist/PCValley-macOS"

cmake -S "$ROOT" -B "$BUILD" -DCMAKE_BUILD_TYPE=Release "-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64"
cmake --build "$BUILD" --parallel

rm -rf "$DIST" "$DIST.zip"
mkdir -p "$DIST"
cp -R "$BUILD/PCValley.app" "$DIST/"
APP="$DIST/PCValley.app"

# A signature without a developer account. Apple Silicon Macs refuse an app with none, but it doesn't identify us, so
# macOS still asks the player to confirm the first start.
codesign --force --sign - "$APP"
codesign --verify --strict "$APP"

# The game must not need anything that isn't part of macOS.
if otool -L "$APP/Contents/MacOS/PCValley" | grep -E '^[[:space:]]' | grep -vE '^[[:space:]]+(/usr/lib/|/System/)'; then
    echo "The libraries above are not part of macOS, so the game would not start on other Macs." >&2
    exit 1
fi
lipo "$APP/Contents/MacOS/PCValley" -verify_arch arm64 x86_64

cat > "$DIST/Read me first.txt" <<README
PC Valley - test build

It needs macOS 11 or later, on an Intel or Apple Silicon Mac.

1. Move PCValley to your Applications folder, or leave it here.
2. Open it. macOS blocks it the first time, because we don't have a paid Apple developer account.
   Go to System Settings > Privacy & Security, scroll down and click "Open Anyway".
   On older versions of macOS: right-click PCValley, then click Open.

Controls
  Arrow keys   move, and move through menus. Controller sticks and the D-pad do the same.
  E            confirm, talk, interact
  Esc          open the menu, or go back
  F5           save (Fn+F5 on most Mac keyboards)
  F11          fullscreen on and off (Fn+F11)
  Cmd+Q        quit

Saves and settings are stored in the folder .pcvalley in your home folder.
README

ditto -c -k --keepParent "$DIST" "$DIST.zip"
echo "Packed: $DIST.zip"
