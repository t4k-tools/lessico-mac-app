#!/bin/bash
# Salva una copia distribuibile della compilazione locale e della versione HTML.
set -euo pipefail
cd "$(dirname "$0")/.."
codesign --verify --strict Lessico.app
cmp dati/dizionario.sqlite Lessico.app/Contents/Resources/dizionario.sqlite
mkdir -p download
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
zip -X -q -r "$temp/Lessico-macOS-arm64.zip" Lessico.app -x '*/.DS_Store' '*/._*'
zip -X -q "$temp/Lessico-offline.zip" Dizionario.html fonti/collatinus/LICENSE fonti/perseus/Crediti.txt fonti/words/LICENCE.txt
unzip -qq "$temp/Lessico-macOS-arm64.zip" -d "$temp"
codesign --verify --strict "$temp/Lessico.app"
unzip -tq "$temp/Lessico-offline.zip"
mv "$temp"/Lessico-*.zip download/
(cd download && shasum -a 256 Lessico-macOS-arm64.zip Lessico-offline.zip >SHA256SUMS)
