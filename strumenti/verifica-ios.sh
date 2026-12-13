#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -z "${DEVELOPER_DIR:-}" && -d /Applications/Xcode.app/Contents/Developer ]]; then
    export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
fi
if ! xcrun --sdk iphonesimulator --show-sdk-path >/dev/null 2>&1; then
    echo "Manca l'SDK per il simulatore iOS. Completa la configurazione di Xcode." >&2
    exit 1
fi
xcodebuild -project Lessico.xcodeproj -scheme Lessico -configuration Debug \
    -destination 'generic/platform=iOS Simulator' \
    -derivedDataPath "${TMPDIR:-/private/tmp}/LessicoDerived" CODE_SIGNING_ALLOWED=NO build
