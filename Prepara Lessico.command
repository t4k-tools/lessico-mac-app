#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
/usr/bin/python3 -B strumenti/genera.py
/usr/bin/python3 -B strumenti/verifica.py
/bin/bash strumenti/compila-mac.sh
codesign --verify --strict Lessico.app
echo "Lessico.app e Dizionario.html sono pronti."
