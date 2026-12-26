#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
SDK="${ANDROID_HOME:?}"; TOOLS="$SDK/build-tools/35.0.0"; JAR="$SDK/platforms/android-35/android.jar"
mkdir -p build/classes build/dex build/pkg/lib/arm64-v8a build/pkg/assets/licenses dist
"$TOOLS/aapt" package -f -m -J build/classes -M app/src/main/AndroidManifest.xml -S app/src/main/res -I "$JAR"
find app/src/main/java build/classes -name '*.java' > build/java-sources
javac -encoding UTF-8 -source 8 -target 8 -classpath "$JAR" -d build/classes @build/java-sources
find build/classes -name '*.class' > build/class-files
"$TOOLS/d8" --lib "$JAR" --min-api 26 --output build/dex @build/class-files
"$TOOLS/aapt" package -f -F build/unsigned.apk -M app/src/main/AndroidManifest.xml -S app/src/main/res -I "$JAR"
cp native/arm64-v8a/lib*.so build/pkg/lib/arm64-v8a/
cp native/licenses/* build/pkg/assets/licenses/
cp build/dex/classes.dex build/pkg/
(cd build/pkg; zip -q -r -0 ../unsigned.apk classes.dex lib assets)
"$TOOLS/zipalign" -P 16 -f 4 build/unsigned.apk build/aligned.apk
# Stable test signing if a configured key is provided; otherwise runner debug key.
KEY="$HOME/.android/debug.keystore"
mkdir -p "$(dirname "$KEY")"
if [[ ! -f "$KEY" ]]; then keytool -genkeypair -noprompt -keystore "$KEY" -storepass android -keypass android -alias androiddebugkey -keyalg RSA -keysize 2048 -validity 10000 -dname 'CN=Android Debug,O=MHA,C=US'; fi
"$TOOLS/apksigner" sign --ks "$KEY" --ks-pass pass:android --key-pass pass:android --ks-key-alias androiddebugkey --out dist/Music-MHA-Converter-1.0.0-arm64-debug.apk build/aligned.apk
"$TOOLS/apksigner" verify --verbose dist/*.apk
"$TOOLS/aapt" dump badging dist/*.apk
unzip -l dist/*.apk | grep -E 'lib(ffmpeg|ffprobe).so|classes.dex'
sha256sum dist/*.apk > dist/SHA256SUMS.txt
