#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
dest="$PWD/Lessico.app/Contents"
cache="${TMPDIR:-/private/tmp}/lessico-cache"
mkdir -p "$dest/MacOS" "$dest/Resources" "$cache"
swiftc -module-cache-path "$cache" -swift-version 5 -parse-as-library -target "$(uname -m)-apple-macos14.0" App/*.swift -lsqlite3 -o "$dest/MacOS/Lessico"
# Una sessione aperta deve poter finire di leggere la vecchia versione di SQLite.
db_tmp=$(mktemp "$dest/Resources/.dizionario.XXXXXX")
trap 'rm -f "$db_tmp"' EXIT
cp dati/dizionario.sqlite "$db_tmp"
chmod 644 "$db_tmp"
mv -f "$db_tmp" "$dest/Resources/dizionario.sqlite"
trap - EXIT
cp App/Lessico.icns fonti/collatinus/LICENSE fonti/perseus/passi.tsv fonti/perseus/Crediti.txt fonti/words/LICENCE.txt fonti/perseus/intestazione.txt "$dest/Resources/"
cat > "$dest/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleIconFile</key><string>Lessico.icns</string>
<key>CFBundleName</key><string>Lessico</string>
<key>CFBundleDisplayName</key><string>Lessico</string>
<key>CFBundleIdentifier</key><string>local.gm.Lessico</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleExecutable</key><string>Lessico</string>
<key>CFBundleDevelopmentRegion</key><string>it</string>
<key>CFBundleVersion</key><string>1</string>
<key>CFBundleShortVersionString</key><string>0.1</string>
<key>LSMinimumSystemVersion</key><string>14.0</string>
<key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST
plutil -lint "$dest/Info.plist"
codesign --force --sign - "$PWD/Lessico.app"
codesign --verify --strict "$PWD/Lessico.app"
