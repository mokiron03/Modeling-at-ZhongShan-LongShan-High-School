#!/usr/bin/env bash
# Builds and signs the Longshan campus walkthrough APK without Gradle.
#
# Requirements: JDK 17, Python 3, and an Android SDK with a platform
# (android-34 preferred) and build-tools (34.0.0 preferred, d8 included).
# GitHub Actions installs these automatically; see README.md.
set -euo pipefail
cd "$(dirname "$0")"
LC_ALL=C.UTF-8

ROOT="$PWD"
REPO="$(cd "$ROOT/.." && pwd)"
APP="$ROOT/app/src/main"
BUILD="$ROOT/build"
KS="$ROOT/longshan.keystore"
VERSION_CODE=2
VERSION_NAME=1.1
OUT="$BUILD/Longshan-Campus-v${VERSION_NAME}.apk"

# Locate the Android SDK.
SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}"
if [ -z "$SDK" ]; then
    for candidate in "$HOME/Android/Sdk" "/usr/local/lib/android/sdk" "/opt/android-sdk" "/usr/lib/android-sdk"; do
        if [ -d "$candidate" ]; then
            SDK="$candidate"
            break
        fi
    done
fi
if [ -z "$SDK" ] || [ ! -d "$SDK" ]; then
    echo "Android SDK not found. Set ANDROID_HOME or ANDROID_SDK_ROOT." >&2
    exit 1
fi

# Prefer the documented 34.0.0 tools, otherwise use the newest installed.
BT=""
if [ -d "$SDK/build-tools/34.0.0" ]; then
    BT="$SDK/build-tools/34.0.0"
else
    while IFS= read -r dir; do
        if [ -d "$dir" ]; then
            BT="$dir"
        fi
    done < <(find "$SDK/build-tools" -mindepth 1 -maxdepth 1 -name '[0-9]*' 2>/dev/null | sort -V)
fi
if [ -z "$BT" ]; then
    echo "No Android build-tools found under $SDK/build-tools." >&2
    exit 1
fi

# Prefer android-34, otherwise use the newest platform.
JAR="$SDK/platforms/android-34/android.jar"
if [ ! -f "$JAR" ]; then
    JAR=""
    while IFS= read -r dir; do
        if [ -f "$dir/android.jar" ]; then
            JAR="$dir/android.jar"
        fi
    done < <(find "$SDK/platforms" -mindepth 1 -maxdepth 1 -name 'android-*' 2>/dev/null | sort -V)
fi
if [ -z "$JAR" ] || [ ! -f "$JAR" ]; then
    echo "android.jar not found. Install platform android-34 with sdkmanager." >&2
    exit 1
fi

AAPT2="$BT/aapt2"
AAPT="$BT/aapt"
ZIPALIGN="$BT/zipalign"
[ -x "$ZIPALIGN" ] || ZIPALIGN="$(command -v zipalign || true)"
APKSIGNER="$BT/apksigner"
[ -x "$APKSIGNER" ] || APKSIGNER="$(command -v apksigner || true)"

if [ ! -x "$AAPT2" ]; then
    echo "aapt2 not found in $BT" >&2
    exit 1
fi
if [ -z "$ZIPALIGN" ] || [ ! -x "$ZIPALIGN" ]; then
    echo "zipalign not found" >&2
    exit 1
fi
if [ -z "$APKSIGNER" ] || [ ! -x "$APKSIGNER" ]; then
    echo "apksigner not found" >&2
    exit 1
fi
if ! command -v javac >/dev/null 2>&1; then
    echo "javac not found. Install JDK 17." >&2
    exit 1
fi
if ! command -v python3 >/dev/null 2>&1; then
    echo "python3 not found. Install Python 3." >&2
    exit 1
fi

# D8: build-tools ships it. D8_JAR is an escape hatch for local builds
# (for example, an R8 jar when a distro strips d8 from build-tools).
if [ -x "$BT/d8" ]; then
    D8_CMD=("$BT/d8")
elif [ -n "${D8_JAR:-}" ] && [ -f "$D8_JAR" ]; then
    D8_CMD=(java -cp "$D8_JAR" com.android.tools.r8.D8)
else
    echo "d8 not found. Install build-tools 34.0.0 or set D8_JAR to an r8 jar." >&2
    exit 1
fi

echo "build-tools: $BT"
echo "android.jar: $JAR"
echo "version: $VERSION_NAME ($VERSION_CODE)"

echo "[1/7] generating viewer assets"
python3 "$ROOT/tools/make_html.py"
if [ ! -f "$APP/assets/Longshan.html" ] || [ ! -f "$APP/assets/Longshan.glb" ]; then
    echo "viewer assets are missing after generation" >&2
    exit 1
fi

rm -rf "$BUILD"
mkdir -p "$BUILD/gen" "$BUILD/classes" "$BUILD/dex"

echo "[2/7] compiling resources"
"$AAPT2" compile --dir "$APP/res" -o "$BUILD/res.zip"

echo "[3/7] linking resources, manifest and assets"
"$AAPT2" link \
    -o "$BUILD/base.apk" \
    -I "$JAR" \
    --manifest "$APP/AndroidManifest.xml" \
    --java "$BUILD/gen" \
    --min-sdk-version 24 \
    --target-sdk-version 34 \
    --version-code "$VERSION_CODE" \
    --version-name "$VERSION_NAME" \
    -A "$APP/assets" \
    --auto-add-overlay \
    "$BUILD/res.zip"

echo "[4/7] compiling Java"
find "$APP/java" "$BUILD/gen" -name '*.java' > "$BUILD/sources.txt"
javac -nowarn -encoding UTF-8 -source 8 -target 8 \
    -bootclasspath "$JAR" \
    -d "$BUILD/classes" @"$BUILD/sources.txt"

echo "[5/7] dexing"
find "$BUILD/classes" -name '*.class' > "$BUILD/classfiles.txt"
"${D8_CMD[@]}" --release --lib "$JAR" --min-api 24 \
    --output "$BUILD/dex" @"$BUILD/classfiles.txt"

echo "[6/7] packaging"
cp "$BUILD/base.apk" "$BUILD/unsigned.apk"
python3 - "$BUILD/unsigned.apk" "$BUILD/dex/classes.dex" <<'PY'
import sys, zipfile
apk, dex = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(apk, "a", zipfile.ZIP_DEFLATED) as z:
    z.write(dex, "classes.dex")
with zipfile.ZipFile(apk) as z:
    names = z.namelist()
    assert "classes.dex" in names, names
    assert "AndroidManifest.xml" in names, names
    assert "assets/Longshan.html" in names, names
    assert "assets/Longshan.glb" in names, names
PY
"$ZIPALIGN" -f 4 "$BUILD/unsigned.apk" "$BUILD/aligned.apk"

echo "[7/7] signing"
if [ ! -f "$KS" ]; then
    keytool -genkeypair -keystore "$KS" -storepass android -keypass android \
        -alias longshan -keyalg RSA -keysize 2048 -validity 10000 \
        -storetype PKCS12 \
        -dname "CN=Longshan Campus Viewer,O=Longshan,C=CN" >/dev/null 2>&1
fi
"$APKSIGNER" sign --ks "$KS" --ks-pass pass:android --key-pass pass:android \
    --ks-key-alias longshan --out "$OUT" "$BUILD/aligned.apk"
"$APKSIGNER" verify --verbose "$OUT" | head -20
if [ -x "$AAPT" ]; then
    "$AAPT" dump badging "$OUT" | head -12
fi
ls -lh "$OUT"
echo "APK: $OUT"
