#!/bin/bash
# Verifica la destinazione prima del trasferimento e di nuovo sotto lock sul server.
set -euo pipefail
fail() { echo "$*" >&2; exit 1; }
root=/opt/sl.t4k.it
if [[ -n "${1:-}" && "$(hostname -s)" != "$1" ]]; then fail "Server diverso da quello atteso."; fi
command -v flock >/dev/null
docker compose version >/dev/null
docker network inspect web >/dev/null
if [[ -L "$root" || ( -e "$root" && ! -f "$root/.lessico-sl" ) ]]; then
    fail "Cartella già occupata da un’altra installazione. Nessuna modifica."
fi
# Non mostrare configurazioni né etichette di altri servizi.
ids=$(docker ps -aq)
[[ -n "$ids" ]] || fail "Nessun servizio Docker trovato."
labels=$(docker inspect --format '{{.State.Running}} {{json .Config.Labels}}' $ids)
others=$(printf '%s\n' "$labels" | grep -vF '"it.t4k.lessico":"sl.t4k.it"' || true)
if grep -Eiq 'sl[.]t4k[.]it|lessico-sl' <<<"$others"; then
    fail "Nome host o progetto Docker già assegnato. Nessuna modifica."
fi
if [[ ! -f "$root/.lessico-sl" ]] && grep -qF '"it.t4k.lessico":"sl.t4k.it"' <<<"$labels"; then
    fail "Servizio preesistente senza cartella riconosciuta."
fi
grep -Eiq '^true .*\.entrypoints":"[^"]*websecure' <<<"$labels" || fail "Entrypoint websecure non riscontrato."
grep -Eiq '^true .*\.tls\.certresolver":"letsencrypt"' <<<"$labels" || fail "Resolver letsencrypt non riscontrato."
echo "Controllo superato su $(hostname -s)."
