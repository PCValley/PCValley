#!/bin/sh
# Builds PCValley for the PS4 (experimental) and packs it into dist/PCValley-PS4.pkg, for consoles with homebrew
# enabled (such as with GoldHEN). Install the .pkg with GoldHEN's Package Installer, or the PS4's Debug Settings.
#
# Uses the OpenOrbis PS4 toolchain, downloaded once and checked against the checksum below. It also needs from the
# system: clang and lld (any recent version), git, and the .NET SDK 8 or newer, which builds the toolchain's package
# tool from source. The one in the toolchain download needs OpenSSL 1.1, which current systems don't have.
# Usage: tools/package-ps4.sh   (the cache defaults to ~/.cache/pcvalley-ps4)
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
CACHE="${PCVALLEY_CACHE:-$HOME/.cache/pcvalley-ps4}"
BUILD="$CACHE/build"
STAGE="$CACHE/pkg"
OUT="$ROOT/dist/PCValley-PS4.pkg"
mkdir -p "$CACHE" "$ROOT/dist"

# What the PS4 shows and keeps the game under. Homebrew uses made-up IDs: four letters and five digits.
TITLE="PCValley"
TITLE_ID="PCVL00001"
CONTENT_ID="IV0000-${TITLE_ID}_00-PCVALLEY00000000"
APP_VERSION="01.00"

# 1. The toolchain.
TOOLCHAIN_URL=https://github.com/OpenOrbis/OpenOrbis-PS4-Toolchain/releases/download/v0.5.4/toolchain-llvm-18.tar.gz
TOOLCHAIN_SHA=3c7cd5bb593ca74fa1c13fd59f3938dc0fc07985167f7275063019e63abe4526
export OO_PS4_TOOLCHAIN="$CACHE/OpenOrbis/PS4Toolchain"
if ! echo "$TOOLCHAIN_SHA  $CACHE/toolchain.tar.gz" | sha256sum --check --status 2>/dev/null; then
    curl -fsSL -o "$CACHE/toolchain.tar.gz" "$TOOLCHAIN_URL"
    echo "$TOOLCHAIN_SHA  $CACHE/toolchain.tar.gz" | sha256sum --check --quiet
    rm -rf "$CACHE/OpenOrbis"
fi
if [ ! -f "$OO_PS4_TOOLCHAIN/link.x" ]; then
    tar -C "$CACHE" -xzf "$CACHE/toolchain.tar.gz"
fi
TOOLS="$OO_PS4_TOOLCHAIN/bin/linux"

# 2. The package tool (LibOrbisPkg's PkgTool), built for the .NET installed here. The commit is fixed, so the source
# can't change under us.
PKGTOOL_COMMIT=92a4e7f8e5914cb06b52ba3ae6b0675da438a051
PKGTOOL="$CACHE/pkgtool/out/PkgTool.Core.dll"
if [ ! -f "$PKGTOOL" ] || [ "$(cat "$CACHE/pkgtool/commit" 2>/dev/null)" != "$PKGTOOL_COMMIT" ]; then
    rm -rf "$CACHE/pkgtool"
    git clone -q https://github.com/OpenOrbis/LibOrbisPkg "$CACHE/pkgtool/src"
    git -C "$CACHE/pkgtool/src" checkout -q "$PKGTOOL_COMMIT"
    DOTNET_MAJOR=$(dotnet --list-sdks | tail -n 1 | cut -d. -f1)
    sed -i "s#<TargetFramework>net8.0</TargetFramework>#<TargetFramework>net$DOTNET_MAJOR.0</TargetFramework>#" \
        "$CACHE/pkgtool/src/Directory.Build.props"
    DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 dotnet publish -v quiet "$CACHE/pkgtool/src/PkgTool.Core/PkgTool.Core.csproj" \
        -c Release -p:InvariantGlobalization=true -o "$CACHE/pkgtool/out"
    echo "$PKGTOOL_COMMIT" > "$CACHE/pkgtool/commit"
fi
pkgtool() { DOTNET_CLI_TELEMETRY_OPTOUT=1 dotnet "$PKGTOOL" "$@"; }

# 3. The game, as an ELF file, then as the PS4's eboot.bin.
cmake -S "$ROOT" -B "$BUILD" -DCMAKE_BUILD_TYPE=Release -DCMAKE_TOOLCHAIN_FILE="$ROOT/engine/cmake/ps4-openorbis.cmake"
cmake --build "$BUILD" --parallel
rm -rf "$STAGE"
mkdir -p "$STAGE/sce_sys/about" "$STAGE/sce_module"
"$TOOLS/create-fself" -in="$BUILD/pcvalley" -out="$BUILD/pcvalley.oelf" --eboot "$STAGE/eboot.bin" \
    --paid 0x3800000000000011

# 4. What goes in the package: the program, the PS4's system files from the toolchain, the icon and the game folder.
SAMPLE="$OO_PS4_TOOLCHAIN/samples/graphics"
cp "$SAMPLE/sce_sys/about/right.sprx" "$STAGE/sce_sys/about/"
cp "$SAMPLE/sce_module/"*.prx "$STAGE/sce_module/"
cp "$ROOT/packaging/ps4/icon0.png" "$STAGE/sce_sys/icon0.png"
cp -r "$ROOT/game" "$STAGE/game"

SFO="$STAGE/sce_sys/param.sfo"
pkgtool sfo_new "$SFO"
sfo() { pkgtool sfo_setentry "$SFO" "$1" --type "$2" --maxsize "$3" --value "$4" > /dev/null; }
sfo APP_TYPE Integer 4 1
sfo APP_VER Utf8 8 "$APP_VERSION"
sfo ATTRIBUTE Integer 4 0
sfo CATEGORY Utf8 4 gd
sfo CONTENT_ID Utf8 48 "$CONTENT_ID"
sfo DOWNLOAD_DATA_SIZE Integer 4 0
sfo SYSTEM_VER Integer 4 0
sfo TITLE Utf8 128 "$TITLE"
sfo TITLE_ID Utf8 12 "$TITLE_ID"
sfo VERSION Utf8 8 "$APP_VERSION"

# 5. The package. Its project file (.gp4) lists every folder and file. The toolchain's create-gp4 only knows the
# folders of its samples, so it is written here. It goes next to the staging folder, so it doesn't list itself.
cd "$STAGE"
if find . -name '* *' | grep -q .; then echo "A file name has a space in it, which this script can't take." >&2; exit 1; fi
gp4_dirs() {  # the folders inside $1, each with the folders inside it
    for dir in $(find "$1" -mindepth 1 -maxdepth 1 -type d | sort); do
        if find "$dir" -mindepth 1 -maxdepth 1 -type d | grep -q .; then
            echo "$2<dir targ_name=\"$(basename "$dir")\">"
            gp4_dirs "$dir" "$2  "
            echo "$2</dir>"
        else
            echo "$2<dir targ_name=\"$(basename "$dir")\" />"
        fi
    done
}
{
    echo '<?xml version="1.0"?>'
    echo '<psproject fmt="gp4" version="1000">'
    echo '  <volume>'
    echo '    <volume_type>pkg_ps4_app</volume_type>'
    echo '    <volume_id>PS4VOLUME</volume_id>'
    echo "    <volume_ts>$(date -u '+%Y-%m-%d %H:%M:%S')</volume_ts>"
    echo "    <package content_id=\"$CONTENT_ID\" passcode=\"00000000000000000000000000000000\" storage_type=\"digital50\" app_type=\"full\" />"
    echo '    <chunk_info chunk_count="1" scenario_count="1">'
    echo '      <chunks><chunk id="0" layer_no="0" label="Chunk #0" /></chunks>'
    echo '      <scenarios default_id="0"><scenario id="0" type="sp" initial_chunk_count="1" label="Scenario #0">0</scenario></scenarios>'
    echo '    </chunk_info>'
    echo '  </volume>'
    echo '  <files img_no="0">'
    find . -type f | sed 's#^\./##' | sort | while read -r file; do
        echo "    <file targ_path=\"$file\" orig_path=\"pkg/$file\" />"
    done
    echo '  </files>'
    echo '  <rootdir>'
    gp4_dirs . "    "
    echo '  </rootdir>'
    echo '</psproject>'
} > "$CACHE/pkg.gp4"
pkgtool pkg_build "$CACHE/pkg.gp4" "$CACHE" > /dev/null
mv "$CACHE/$CONTENT_ID.pkg" "$OUT"
echo "Packed: $OUT"
