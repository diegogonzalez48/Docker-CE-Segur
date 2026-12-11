# L9 · Un dimoni segur (i rootless)

!!! abstract "En 1 minut"
    El dimoni `dockerd` s'executa com a **root** i qui li pot parlar mana a tot el servidor. Per protegir-lo:
    **controla qui accedeix al *socket***, **no l'exposis mai per TCP sense TLS**, posa una **línia de base al
    `daemon.json`** i, si pots, fes servir el **mode *rootless*** (el dimoni amb el teu usuari) o
    **`userns-remap`** (el root del contenidor no és el root de l'amfitrió).

## Per què el *socket* és tan delicat

Prova-ho 🟢 **en una màquina virtual de laboratori**, amb un usuari que sigui al grup `docker`:

```bash
id                                                    # … 984(docker)
cat /etc/shadow                                       # Permission denied (correcte)
docker run --rm -v /:/amfitrio:ro alpine:3.25 head -3 /amfitrio/etc/shadow   # 😱 llegit
```

Cap contrasenya ni cap `sudo`: només el grup `docker`. Per això:

- No posis ningú al grup `docker` en servidors compartits (fes servir `sudo` o el mode *rootless*).
- No muntis mai `/var/run/docker.sock` dins d'un contenidor (vegeu la [L8](l08-contenidors-segurs.md)).
- Revisa periòdicament qui hi ha: `getent group docker`.

## Accés remot: només per SSH (o TLS mutu)

!!! danger "🔒 Seguretat: el port 2375"
    `dockerd -H tcp://0.0.0.0:2375` deixa l'API **sense autenticació ni xifratge**: qualsevol que hi arribi crea
    contenidors com a root. Hi ha robots que escanegen internet buscant aquest port per instal·lar miners de
    criptomonedes. **No ho facis mai.**

La manera fàcil i segura és fer servir SSH (amb claus) des del client:

```bash
docker context create servidor --docker "host=ssh://admin@192.168.150.10"
docker context use servidor
docker ps                    # les ordres van al servidor per un túnel SSH
docker context use default
```

Si necessites l'API per xarxa (per exemple, per a una eina de monitoratge), fes servir el port 2376 amb **TLS
mutu** (certificats de servidor i de client signats per la teva CA) i limita'l amb el tallafocs.

## La línia de base: `/etc/docker/daemon.json`

```json title="exemples/daemon/daemon.json"
{
  "live-restore": true,
  "no-new-privileges": true,
  "icc": false,
  "userland-proxy": false,
  "log-driver": "local",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

| Opció | Què fa | Per què |
| --- | --- | --- |
| `live-restore` | Els contenidors continuen funcionant si el dimoni es reinicia o s'actualitza | Pots aplicar pedaços sense aturar serveis |
| `no-new-privileges` | `no-new-privileges` per defecte a **tots** els contenidors | Encara que algú s'oblidi de posar-ho |
| `icc: false` | A la xarxa `bridge` per defecte, els contenidors no es parlen | Obliga a fer servir xarxes pròpies |
| `userland-proxy: false` | Els ports publicats es gestionen al nucli, sense el procés `docker-proxy` | Menys processos amb privilegis |
| `log-driver: local` + límits | Registres comprimits amb rotació | Un contenidor xerraire no omple el disc |

=== "Ubuntu 26.04"

    ```bash
    sudo install -m 644 exemples/daemon/daemon.json /etc/docker/daemon.json
    sudo dockerd --validate --config-file /etc/docker/daemon.json     # configuration OK
    sudo systemctl restart docker
    docker info --format '{{.LiveRestoreEnabled}} {{.SecurityOptions}}'
    ```

=== "AlmaLinux 10"

    Afegeix-hi també `"selinux-enabled": true`, perquè cada contenidor quedi confinat per SELinux:

    ```bash
    sudo dnf install -y jq
    jq '. + {"selinux-enabled": true}' exemples/daemon/daemon.json | sudo tee /etc/docker/daemon.json
    sudo dockerd --validate --config-file /etc/docker/daemon.json
    sudo systemctl restart docker
    docker info --format '{{.SecurityOptions}}'      # ha d'incloure name=selinux
    ```

    Recorda l'opció `:z` als muntatges d'enllaç ([L5](l05-dades.md)).

!!! warning "Els canvis del `daemon.json` afecten els contenidors NOUS"
    `log-driver`, `no-new-privileges`, etc. s'apliquen en crear el contenidor. Torna a crear els que ja tenies
    (`docker compose up -d --force-recreate`).

## `userns-remap`: el root del contenidor no és root

Amb els espais de noms d'usuari, l'UID 0 de dins del contenidor es correspon amb un UID alt i sense privilegis
de l'amfitrió (per exemple, 100000). Si algú escapa, és «ningú».

```bash
# Cal jq (apt/dnf install jq). Afegeix "userns-remap": "default" (Docker crea l'usuari dockremap i els rangs a /etc/subuid)
sudo jq '. + {"userns-remap": "default"}' /etc/docker/daemon.json | sudo tee /etc/docker/daemon.json.nou
sudo mv /etc/docker/daemon.json.nou /etc/docker/daemon.json
sudo systemctl restart docker
grep dockremap /etc/subuid                       # dockremap:100000:65536 (per exemple)

docker run -d --name prova alpine:3.25 sleep 300
docker exec prova id -u                          # 0 dins del contenidor…
ps -o user,pid,cmd -C sleep                      # …100000 a l'amfitrió ✔
docker rm -f prova
```

!!! warning "Abans d'activar-lo"
    - Docker guarda imatges i volums en una carpeta nova (`/var/lib/docker/100000.100000/`): les imatges es
      tornen a baixar i **els volums existents no hi són**.
    - Els muntatges d'enllaç necessiten permisos per a l'UID remapat.
    - Les opcions `--privileged`, `--pid host` i `--network host` necessiten `--userns host` (cosa que ja és un
      bon senyal d'alarma).

## Mode *rootless*: el dimoni sense root

Tot Docker (dimoni i contenidors) s'executa amb **el teu usuari**. Si un atacant escapa del contenidor i fins i
tot del dimoni, només té els teus permisos, no els de root. És la millor opció per a llocs de treball i per
aprendre.

=== "Ubuntu 26.04"

    ```bash
    sudo apt install -y uidmap docker-ce-rootless-extras
    sudo systemctl disable --now docker.service docker.socket   # atura el dimoni de root
    sudo rm -f /var/run/docker.sock
    dockerd-rootless-setuptool.sh install                       # SENSE sudo, amb el teu usuari
    ```

    Ubuntu restringeix els espais de noms d'usuari sense privilegis amb AppArmor. Si l'script ho detecta, et
    mostra les ordres exactes per crear el perfil d'AppArmor de `rootlesskit`: executa-les i torna a llançar
    l'script.

=== "AlmaLinux 10"

    ```bash
    sudo dnf install -y docker-ce-rootless-extras        # newuidmap/newgidmap ja hi són (shadow-utils)
    sudo systemctl disable --now docker.service docker.socket
    sudo rm -f /var/run/docker.sock
    dockerd-rootless-setuptool.sh install                # SENSE sudo
    ```

I després, a tots dos:

```bash
grep "^$USER:" /etc/subuid /etc/subgid          # cal un rang de 65536 UID (useradd el crea)
systemctl --user enable --now docker            # el dimoni com a servei del teu usuari
sudo loginctl enable-linger "$USER"             # que funcioni encara que no tinguis sessió oberta
docker context use rootless                     # l'script crea aquest context
docker info --format '{{.SecurityOptions}}'     # ha d'incloure name=rootless
docker run --rm alpine:3.25 id                  # uid=0 dins… però és el TEU usuari a fora
```

| Limitació del mode *rootless* | Solució |
| --- | --- |
| No pots publicar ports < 1024 | Publica al 8080 i posa un proxy, o `sysctl net.ipv4.ip_unprivileged_port_start=80` |
| Els límits de CPU i memòria necessiten cgroups v2 delegats | Ubuntu 26.04 i AlmaLinux 10 fan servir cgroups v2; segueix la secció *Limiting resources* de la documentació |
| La xarxa és una mica més lenta | Normalment no es nota al laboratori |
| Les dades són a `~/.local/share/docker` | Compta-ho per a les còpies de seguretat |

## Errors típics

| Missatge | Causa | Solució |
| --- | --- | --- |
| `unable to configure the Docker daemon with file /etc/docker/daemon.json` | JSON mal escrit | `sudo dockerd --validate --config-file /etc/docker/daemon.json` |
| El dimoni no arrenca després d'afegir `selinux-enabled` a Ubuntu | Ubuntu fa servir AppArmor, no SELinux | Treu l'opció |
| (rootless) `Cannot connect to the Docker daemon at unix:///var/run/docker.sock` | El client apunta al dimoni de root | `docker context use rootless` |
| (userns) Les imatges i els volums «han desaparegut» | Són a la carpeta antiga | És normal: torna-les a crear o desactiva `userns-remap` |

## Comprova què has après

??? question "Per què publicar l'API de Docker al port 2375 és una invitació als atacants?"
    Perquè no té autenticació ni xifratge: qualsevol que hi arribi pot crear contenidors com a root.

??? question "Què guanyes amb `live-restore`?"
    Pots reiniciar o actualitzar el dimoni sense aturar els contenidors.

??? question "Diferència entre `userns-remap` i el mode *rootless*?"
    Amb `userns-remap` el dimoni continua sent root però el root dels contenidors es mapa a un UID sense
    privilegis. En mode *rootless*, fins i tot el dimoni s'executa amb un usuari normal.

## Per saber-ne més

- Docker Docs – [Docker daemon attack surface](https://docs.docker.com/engine/security/#docker-daemon-attack-surface)
- Docker Docs – [Daemon configuration file](https://docs.docker.com/reference/cli/dockerd/#daemon-configuration-file)
- Docker Docs – [Rootless mode](https://docs.docker.com/engine/security/rootless/)
- Docker Docs – [Isolate containers with a user namespace](https://docs.docker.com/engine/security/userns-remap/)
- Docker Docs – [Protect the Docker daemon socket](https://docs.docker.com/engine/security/protect-access/)
- Docker Docs – [Live restore](https://docs.docker.com/engine/daemon/live-restore/)
