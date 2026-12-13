#!/bin/bash
# Eseguito sul server dalla directory temporanea creata per questa pubblicazione.
set -euo pipefail
exec 8>/opt/.lessico-sl.lock
flock -n 8 || { echo "Altra pubblicazione in corso."; exit 1; }
bash controlla.sh "$@"
sha256sum --quiet -c SHA256SUMS
root=/opt/sl.t4k.it
if [[ ! -e "$root" ]]; then
    mkdir "$root"
    touch "$root/.lessico-sl"
fi
mkdir -p "$root/releases"
version=$(sha256sum SHA256SUMS | cut -c1-20)
next="$root/releases/$version"
if [[ ! -e "$next" ]]; then
    staging=$(mktemp -d "$root/releases/.staging-XXXXXXXX")
    cp -R compose.yaml nginx.conf public SHA256SUMS "$staging/"
    chmod -R u=rwX,go=rX "$staging"
    mv -T "$staging" "$next"
fi
cd "$next"
sha256sum --quiet -c SHA256SUMS
compose() { docker compose --project-name lessico-sl -f "$1/compose.yaml" "${@:2}"; }
compose "$next" config --quiet
compose "$next" run --rm --no-deps --entrypoint nginx dizionario -t
previous=$(readlink -f "$root/current" || true)
if ! compose "$next" up -d --wait --wait-timeout 80; then
    if [[ -f "$previous/compose.yaml" && "$previous" != "$next" ]]; then
        echo "Controllo interno fallito. Ripristino della versione precedente."
        compose "$previous" up -d --wait --wait-timeout 80
    fi
    exit 1
fi
ln -sfnT "$next" "$root/current"
echo "Lessico attivo su Docker. Versione $version."
