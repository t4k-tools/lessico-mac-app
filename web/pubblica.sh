#!/bin/bash
# Carica la sola versione web. L'alias e l'eventuale nome atteso del server restano locali.
set -euo pipefail
cd "$(dirname "$0")/.."
host=${1:?Indica il nome del server SSH}
expected=${2:-}
[[ "$host" =~ ^[A-Za-z0-9][A-Za-z0-9._@-]*$ && "$expected" =~ ^[A-Za-z0-9._-]*$ ]] || exit 2
server=(ssh -o StrictHostKeyChecking=yes -o UpdateHostKeys=no -o ForwardAgent=no -o ClearAllForwardings=yes -o ConnectTimeout=10 "$host")
echo "Controllo della destinazione per sl.t4k.it…"
"${server[@]}" "bash -s -- $expected" <web/controlla.sh

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
[[ -s Dizionario.html ]] || python3 -B strumenti/genera.py
python3 -B strumenti/verifica.py
version=$(python3 -B web/prepara.py "$work/public")
cp web/{compose.yaml,nginx.conf,attiva.sh,controlla.sh} "$work/"
(
    cd "$work"
    python3 -B - <<'PY'
from pathlib import Path
import hashlib
files=[Path('compose.yaml'),Path('nginx.conf'),*sorted(Path('public').rglob('*'))]
with open('SHA256SUMS','x') as out:
    for path in files:
        if path.is_file():
            print(hashlib.sha256(path.read_bytes()).hexdigest(),path,sep='  ',file=out)
PY
    COPYFILE_DISABLE=1 tar --no-xattrs -czf pacchetto.tgz public compose.yaml nginx.conf controlla.sh attiva.sh SHA256SUMS
)
printf 'Trasferisco la versione %s...\n' "$version"
remote='set -eu
dir=$(mktemp -d)
trap '\''rm -rf "$dir"'\'' EXIT
cd "$dir"
tar -xzf -
bash attiva.sh'
"${server[@]}" "$remote $expected" <"$work/pacchetto.tgz"

echo "Attendo la risposta HTTPS con certificato attendibile e la nuova versione."
url=https://sl.t4k.it
for attempt in {1..30}; do
    if curl --fail --silent --show-error --compressed --max-time 10 "$url/" -o "$work/home" 2>"$work/errore" &&
       cmp -s "$work/public/index.html" "$work/home"; then
        for path in sw.js manifest.webmanifest offline.js tema.js icone/lessico-180.png icone/lessico-192.png icone/lessico-512.png lessico-*.js; do
            for file in "$work/public"/$path; do
                curl --fail --silent --show-error --compressed --max-time 90 "$url/${file#"$work/public/"}" -o "$work/test"
                cmp "$file" "$work/test"
            done
        done
        echo "Pubblicazione verificata su $url/ . Apri il sito e attendi «Disponibile offline»."
        exit 0
    fi
    sleep 4
done
cat "$work/errore" >&2
echo "Container avviato. HTTPS o contenuto non confermato. Controlla Traefik e il certificato prima di usare il sito." >&2
exit 1
