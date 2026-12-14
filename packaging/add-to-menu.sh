#!/bin/sh
# Adds PCValley to the applications menu, with its icon. On Wayland the taskbar shows the game's icon only after this.
#
#   ./add-to-menu.sh            add it, or update it after moving the folder
#   ./add-to-menu.sh --remove   take it out again
#
# With the AppImage, run the AppImage itself with --add-to-menu or --remove-from-menu.
#
# It changes nothing outside your own home folder.
set -eu

DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
ENTRY="$DATA/applications/pcvalley.desktop"
ICON="$DATA/icons/hicolor/256x256/apps/pcvalley.png"

if [ "${1:-}" = "--remove" ]; then
    rm -f "$ENTRY" "$ICON"
    echo "PCValley is no longer in the applications menu."
    exit 0
fi

HERE=$(cd "$(dirname "$0")" && pwd)
# An AppImage sets APPIMAGE to its own path, and unpacks to a folder that is gone after it stops. In the plain download
# the program is next to this script. In the source folder it is in build/.
if [ -n "${APPIMAGE:-}" ] && [ -d "$HERE/../game" ]; then
    ROOT="$HERE/.."
    PROGRAM="$APPIMAGE"
elif [ -x "$HERE/pcvalley" ]; then
    ROOT="$HERE"
    PROGRAM="$HERE/pcvalley"
else
    ROOT=$(dirname "$HERE")
    PROGRAM="$ROOT/build/pcvalley"
fi
if [ ! -x "$PROGRAM" ]; then
    echo "Can't find the game at $PROGRAM. Build it first." >&2
    exit 1
fi

mkdir -p "$(dirname "$ENTRY")" "$(dirname "$ICON")"
cp "$ROOT/game/assets/sprites/icon.png" "$ICON"
# The file is named after the window's app id, which is how the desktop finds it.
cat > "$ENTRY" <<DESKTOP
[Desktop Entry]
Type=Application
Name=PCValley
Comment=Build PCs, sell them, fish on the side
Exec="$PROGRAM"
Icon=pcvalley
Categories=Game;Simulation;
StartupWMClass=pcvalley
DESKTOP
# Desktops notice a new icon when the theme folder changes.
touch "$DATA/icons/hicolor"
echo "PCValley is in the applications menu. Restart the game if it is running."
