#!/usr/bin/env bash
# Crea una contrasenya aleatòria per a la base de dades, llegible només pel propietari.
set -euo pipefail
cd "$(dirname "$0")"

mkdir -p secrets
chmod 700 secrets
if [[ -s secrets/db_password.txt ]]; then
    echo "El secret ja existeix: no el sobreescric."
    exit 0
fi

umask 077
openssl rand -base64 32 | tr -d '\n' > secrets/db_password.txt
# L'usuari postgres del contenidor (UID 70 a Alpine) ha de poder llegir el fitxer muntat.
chmod 644 secrets/db_password.txt
# AlmaLinux amb SELinux actiu: el contenidor només pot llegir fitxers amb l'etiqueta container_file_t.
if command -v selinuxenabled >/dev/null && selinuxenabled; then
    chcon -t container_file_t secrets/db_password.txt
fi
echo "Secret creat a secrets/db_password.txt (no el pugis mai a git)."
