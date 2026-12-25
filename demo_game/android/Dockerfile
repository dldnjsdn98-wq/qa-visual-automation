# Build Star Tap Quest offline Android APK without installing JDK/Android SDK on the host.
# Build context must be `demo_game/` (see build-apk.ps1).
FROM eclipse-temurin:17-jdk-jammy AS builder

ENV ANDROID_SDK_ROOT=/opt/android-sdk
ENV CMDLINE_TOOLS_URL=https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip
ENV BUILD_TOOLS=34.0.0
ENV PLATFORM=android-34

RUN apt-get update && apt-get install -y --no-install-recommends curl unzip zip ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p ${ANDROID_SDK_ROOT}/cmdline-tools \
    && curl -fsSL "${CMDLINE_TOOLS_URL}" -o /tmp/cmdline-tools.zip \
    && unzip -q /tmp/cmdline-tools.zip -d ${ANDROID_SDK_ROOT}/cmdline-tools \
    && mv ${ANDROID_SDK_ROOT}/cmdline-tools/cmdline-tools ${ANDROID_SDK_ROOT}/cmdline-tools/latest \
    && rm -f /tmp/cmdline-tools.zip

RUN yes | ${ANDROID_SDK_ROOT}/cmdline-tools/latest/bin/sdkmanager --sdk_root=${ANDROID_SDK_ROOT} \
    "platforms;${PLATFORM}" "build-tools;${BUILD_TOOLS}"

WORKDIR /work
COPY android/AndroidManifest.xml /work/AndroidManifest.xml
COPY android/res /work/res
COPY android/src /work/src
COPY index.html style.css game.js /work/assets/www/

RUN set -eux; \
    BT="${ANDROID_SDK_ROOT}/build-tools/${BUILD_TOOLS}"; \
    JAR="${ANDROID_SDK_ROOT}/platforms/${PLATFORM}/android.jar"; \
    mkdir -p /work/build/res /work/build/gen /work/build/classes /work/build/dex /out; \
    "${BT}/aapt2" compile --dir /work/res -o /work/build/res/resources.zip; \
    "${BT}/aapt2" link \
      --manifest /work/AndroidManifest.xml \
      -I "${JAR}" \
      -A /work/assets \
      --java /work/build/gen \
      -o /work/build/unsigned-unaligned.apk \
      /work/build/res/resources.zip; \
    find /work/build/gen /work/src -name "*.java" > /work/build/sources.txt; \
    javac --release 11 -classpath "${JAR}" -d /work/build/classes @/work/build/sources.txt; \
    "${BT}/d8" --min-api 24 --lib "${JAR}" --output /work/build/dex $(find /work/build/classes -name "*.class"); \
    (cd /work/build/dex && zip -q -u /work/build/unsigned-unaligned.apk classes.dex); \
    "${BT}/zipalign" -f -p 4 /work/build/unsigned-unaligned.apk /work/build/unsigned.apk; \
    keytool -genkeypair -v \
      -keystore /work/build/debug.keystore \
      -storepass android -keypass android \
      -alias androiddebugkey \
      -keyalg RSA -keysize 2048 -validity 10000 \
      -dname "CN=QA Visual Demo,O=QAVisual,C=KR"; \
    "${BT}/apksigner" sign \
      --ks /work/build/debug.keystore \
      --ks-key-alias androiddebugkey \
      --ks-pass pass:android \
      --key-pass pass:android \
      --out /out/star-tap-quest.apk \
      /work/build/unsigned.apk; \
    "${BT}/apksigner" verify --verbose /out/star-tap-quest.apk

FROM scratch AS export
COPY --from=builder /out/star-tap-quest.apk /star-tap-quest.apk
