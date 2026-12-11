#!/usr/bin/env bash
# comprova-contenidor.sh — semàfor de seguretat d'un contenidor en marxa.
# Ús: ./comprova-contenidor.sh NOM_O_ID [NOM_O_ID ...]
# Només llegeix (docker inspect): no canvia res.
set -uo pipefail

if [[ $# -eq 0 ]]; then
    echo "Ús: $0 NOM_O_ID [NOM_O_ID ...]" >&2
    exit 2
fi

verd()  { printf '  \e[32m✔\e[0m %s\n' "$*"; }
vermell() { printf '  \e[31m✘\e[0m %s\n' "$*"; FALLADES=$((FALLADES + 1)); }
groc()  { printf '  \e[33m•\e[0m %s\n' "$*"; }

TOTAL=0
for c in "$@"; do
    FALLADES=0
    if ! docker inspect "$c" >/dev/null 2>&1; then
        echo "No trobo el contenidor $c" >&2
        TOTAL=$((TOTAL + 1))
        continue
    fi
    f() { docker inspect --format "$1" "$c"; }

    echo "== $(f '{{.Name}}' | sed 's#^/##')  ($(f '{{.Config.Image}}'))"

    usuari=$(f '{{.Config.User}}')
    if [[ -z "$usuari" || "$usuari" == "root" || "$usuari" == "0" || "$usuari" == 0:* ]]; then
        vermell "S'executa com a root (afegeix USER al Dockerfile o --user)"
    else
        verd "Usuari sense privilegis: $usuari"
    fi

    [[ $(f '{{.HostConfig.Privileged}}') == "true" ]] \
        && vermell "Mode --privileged (accés gairebé total a l'amfitrió)" \
        || verd "No és --privileged"

    caps=$(f '{{.HostConfig.CapDrop}}')
    [[ "$caps" == *ALL* ]] && verd "Capacitats eliminades (cap_drop: ALL)" \
        || vermell "No elimina les capacitats (--cap-drop ALL)"
    afegides=$(f '{{.HostConfig.CapAdd}}')
    [[ "$afegides" != "[]" && "$afegides" != "<no value>" ]] && groc "Capacitats afegides: $afegides"

    [[ $(f '{{.HostConfig.SecurityOpt}}') == *no-new-privileges* ]] \
        && verd "no-new-privileges actiu" \
        || groc "no-new-privileges no és al contenidor (pot venir del daemon.json)"

    [[ $(f '{{.HostConfig.ReadonlyRootfs}}') == "true" ]] \
        && verd "Sistema de fitxers de només lectura" \
        || groc "Sistema de fitxers escrivible (--read-only si és possible)"

    [[ $(f '{{.HostConfig.Memory}}') != "0" ]] && verd "Límit de memòria" || vermell "Sense límit de memòria (--memory)"
    pids=$(f '{{.HostConfig.PidsLimit}}')
    [[ -n "$pids" && "$pids" != "0" && "$pids" != "<no value>" && "$pids" != "-1" ]] \
        && verd "Límit de processos: $pids" || vermell "Sense límit de processos (--pids-limit)"

    if f '{{range .Mounts}}{{.Source}} {{end}}' | grep -q 'docker.sock'; then
        vermell "Té muntat docker.sock (equival a ser root a l'amfitrió)"
    else
        verd "No té accés a docker.sock"
    fi

    [[ $(f '{{.HostConfig.NetworkMode}}') == "host" ]] && vermell "Xarxa host (sense aïllament de xarxa)"
    [[ $(f '{{.HostConfig.PidMode}}') == "host" ]] && vermell "Espai de processos de l'amfitrió (--pid host)"

    ports=$(f '{{range $p, $b := .NetworkSettings.Ports}}{{range $b}}{{.HostIp}}:{{.HostPort}} {{end}}{{end}}')
    for p in $ports; do
        case "$p" in
            127.0.0.1:*|::1:*|\[::1\]:*) verd "Port publicat només en local: $p" ;;
            *) groc "Port publicat a totes les interfícies: $p (el tallafocs de l'amfitrió no el filtra)" ;;
        esac
    done

    echo "   Resultat: $FALLADES problema(es) greu(s)"
    TOTAL=$((TOTAL + FALLADES))
done

exit $(( TOTAL > 0 ? 1 : 0 ))
