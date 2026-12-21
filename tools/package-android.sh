#!/bin/sh
# Builds PCValley for Android (experimental) and packs it into dist/PCValley-Android.apk, for Android 8 and later on
# 64-bit phones and tablets (and the x86-64 emulator). Install it with: adb install -r dist/PCValley-Android.apk
#
# Needs the Android SDK (in $ANDROID_HOME, or ~/Android/Sdk) with a platform, build-tools and the NDK below, and also a
# JDK, CMake and zip. Gradle isn't used.
#
# Android only updates an app with a package signed by the same key. PCVALLEY_KEYSTORE and PCVALLEY_KEYSTORE_PASS choose
# the key (its alias is "pcvalley"). Without them a test key is made once and kept in the cache.
# Usage: tools/package-android.sh   (the cache defaults to ~/.cache/pcvalley-android)
#        ABIS=x86_64 tools/package-android.sh   (a quicker build for one kind of processor, for testing)
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
CACHE="${PCVALLEY_CACHE:-$HOME/.cache/pcvalley-android}"
SDK="${ANDROID_HOME:-$HOME/Android/Sdk}"
OUT="$ROOT/dist/PCValley-Android.apk"
STAGE="$CACHE/apk"
SRC="$ROOT/packaging/android"

NDK="$SDK/ndk/29.0.14206865"
PLATFORM="$SDK/platforms/android-36/android.jar"
TOOLS="$SDK/build-tools/36.0.0"
ABIS="${ABIS:-arm64-v8a x86_64}"
MIN_SDK=26     # Android 8: the first with AAudio
TARGET_SDK=36  # Android 16
for need in "$NDK" "$PLATFORM" "$TOOLS"; do
    [ -e "$need" ] || { echo "missing: $need (install it with Android's sdkmanager)" >&2; exit 1; }
done

rm -rf "$STAGE"
mkdir -p "$STAGE/lib" "$STAGE/assets" "$STAGE/classes" "$ROOT/dist"

# 1. The game, as a library for each kind of processor.
for abi in $ABIS; do
    cmake -S "$ROOT" -B "$CACHE/build-$abi" -DCMAKE_BUILD_TYPE=Release -DANDROID_ABI=$abi \
        -DCMAKE_TOOLCHAIN_FILE="$NDK/build/cmake/android.toolchain.cmake" -DANDROID_PLATFORM=android-$MIN_SDK \
        -DANDROID_STL=c++_static
    cmake --build "$CACHE/build-$abi" --parallel
    mkdir -p "$STAGE/lib/$abi"
    "$NDK"/toolchains/llvm/prebuilt/*/bin/llvm-strip -o "$STAGE/lib/$abi/libpcvalley.so" "$CACHE/build-$abi/libpcvalley.so"
done

# 2. The game folder, and the list the app unpacks it with (see engine/src/main_android.cpp). The first line changes
# with the contents, so an update is unpacked again.
cp -R "$ROOT/game" "$STAGE/assets/game"
(
    cd "$STAGE/assets/game"
    find . -type f | sed 's#^\./##' | LC_ALL=C sort > "$STAGE/list"
    tr '\n' '\0' < "$STAGE/list" | xargs -0 sha256sum | sha256sum | cut -d' ' -f1
    cat "$STAGE/list"
) > "$STAGE/assets/files.txt"

# 3. The Java part and the manifest. The version code must grow with every release, so it counts commits.
VERSION=$(sed -n 's/^set(PCVALLEY_VERSION "\(.*\)")$/\1/p' "$ROOT/CMakeLists.txt")
CODE=$(git -C "$ROOT" rev-list --count HEAD)
javac -nowarn -Xlint:-options --release 11 -classpath "$PLATFORM" -d "$STAGE/classes" \
    "$SRC/src/io/github/pcvalley/GameActivity.java"
"$TOOLS/d8" --release --min-api $MIN_SDK --lib "$PLATFORM" --output "$STAGE" \
    "$STAGE/classes/io/github/pcvalley/"*.class
"$TOOLS/aapt2" compile --dir "$SRC/res" -o "$STAGE/res.zip"
"$TOOLS/aapt2" link -o "$STAGE/base.apk" -I "$PLATFORM" --manifest "$SRC/AndroidManifest.xml" -A "$STAGE/assets" \
    --min-sdk-version $MIN_SDK --target-sdk-version $TARGET_SDK --version-code "$CODE" --version-name "$VERSION" \
    "$STAGE/res.zip"

# 4. Pack and sign. The libraries are stored as they are (-0), because Android loads them from inside the package.
(cd "$STAGE" && zip -q -X base.apk classes.dex && zip -q -X -0 -r base.apk lib)
"$TOOLS/zipalign" -f -P 16 4 "$STAGE/base.apk" "$STAGE/aligned.apk"
if [ -z "${PCVALLEY_KEYSTORE:-}" ]; then
    PCVALLEY_KEYSTORE="$CACHE/test.keystore"
    PCVALLEY_KEYSTORE_PASS=pcvalley
    if [ ! -f "$PCVALLEY_KEYSTORE" ]; then
        keytool -genkeypair -keystore "$PCVALLEY_KEYSTORE" -storepass pcvalley -alias pcvalley -keyalg RSA \
            -keysize 2048 -validity 10000 -dname "CN=PCValley test build" 2>/dev/null
    fi
fi
export PCVALLEY_KEYSTORE_PASS
"$TOOLS/apksigner" sign --ks "$PCVALLEY_KEYSTORE" --ks-key-alias pcvalley --ks-pass env:PCVALLEY_KEYSTORE_PASS \
    --out "$OUT" "$STAGE/aligned.apk"
rm -f "$OUT.idsig"
echo "Packed: $OUT ($VERSION, version code $CODE)"
