# L1 · Instal·lació segura

!!! abstract "En 1 minut"
    - Instal·la Docker CE **només del repositori oficial de Docker**, mai d'scripts copiats d'internet ni de
      paquets antics de la distribució.
    - **Comprova l'empremta de la clau** que signa els paquets: és la teva garantia que no te'ls han canviat.
    - Deixa les **actualitzacions automàtiques** configurades des del primer dia.

## 1. Treu les versions que fan nosa

Les distribucions porten paquets no oficials (`docker.io`, `podman-docker`…) que xoquen amb els de Docker.

=== "Ubuntu 26.04"

    ```bash
    for p in docker.io docker-compose docker-compose-v2 docker-doc podman-docker containerd runc; do
      sudo apt remove -y "$p" 2>/dev/null
    done
    ```

=== "AlmaLinux 10"

    ```bash
    sudo dnf remove -y docker docker-client docker-client-latest docker-common docker-latest \
      docker-latest-logrotate docker-logrotate docker-engine podman runc
    ```

    Si `dnf` diu que no n'hi ha cap d'instal·lat, perfecte.

## 2. Afegeix el repositori oficial i comprova la clau

=== "Ubuntu 26.04"

    ```bash
    sudo apt update
    sudo apt install -y ca-certificates curl gnupg

    # 1) Baixa la clau pública de Docker a un fitxer propi (no a un anell de claus global)
    sudo install -m 0755 -d /etc/apt/keyrings
    sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
    sudo chmod a+r /etc/apt/keyrings/docker.asc

    # 2) COMPROVA L'EMPREMTA abans de confiar-hi
    gpg --show-keys /etc/apt/keyrings/docker.asc
    ```

    L'empremta ha de ser exactament aquesta (`gpg` la mostra tota junta, sense espais):

    ```text
    9DC8 5822 9FC7 DD38 854A  E2D8 8D81 803C 0EBF CD88
    ```

    ```bash
    # 3) Repositori en format deb822, lligat NOMÉS a aquesta clau (Signed-By)
    sudo tee /etc/apt/sources.list.d/docker.sources > /dev/null <<EOF
    Types: deb
    URIs: https://download.docker.com/linux/ubuntu
    Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
    Components: stable
    Architectures: $(dpkg --print-architecture)
    Signed-By: /etc/apt/keyrings/docker.asc
    EOF
    sudo apt update
    ```

=== "AlmaLinux 10"

    ```bash
    sudo dnf -y install dnf-plugins-core
    sudo dnf config-manager --add-repo https://download.docker.com/linux/alma/docker-ce.repo
    ```

    En la primera instal·lació, `dnf` et demanarà acceptar la clau. **Accepta-la només si l'empremta és:**

    ```text
    060A 61C5 1B55 8A7F 742B 77AA C52F EB6B 621E 9F35
    ```

    Des de Docker 29.10 (novembre de 2026) hi ha paquets específics per a AlmaLinux. En versions anteriors
    calia fer servir el repositori de RHEL o Podman.

!!! danger "🔒 Seguretat: per què tant d'escàndol amb la clau?"
    El gestor de paquets instal·la programari **com a root**. Si un atacant aconsegueix que facis servir una clau o
    un repositori seus, et pot instal·lar el que vulgui. Amb `Signed-By`, la clau de Docker només serveix per al
    repositori de Docker, i no pot signar paquets d'Ubuntu.

    Evita `curl https://get.docker.com | sh` en servidors: executa un script remot com a root sense que el
    llegeixis, i Docker mateix diu que és per a entorns de prova.

## 3. Instal·la, engega i prova

=== "Ubuntu 26.04"

    ```bash
    sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    sudo systemctl status docker --no-pager       # a Ubuntu s'engega sol
    ```

=== "AlmaLinux 10"

    ```bash
    sudo dnf install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    sudo systemctl enable --now docker            # a AlmaLinux cal engegar-lo
    ```

Prova-ho 🟢

```bash
sudo docker run --rm hello-world
sudo docker version
sudo docker compose version
```

Si veus `Hello from Docker!`, el motor funciona: ha baixat una imatge, ha creat un contenidor, l'ha executat i
(gràcies a `--rm`) l'ha esborrat.

| Paquet | Què és |
| --- | --- |
| `docker-ce` | El dimoni `dockerd` |
| `docker-ce-cli` | L'ordre `docker` |
| `containerd.io` | `containerd` i `runc` |
| `docker-buildx-plugin` | `docker build` modern (BuildKit) |
| `docker-compose-plugin` | `docker compose` |

## 4. Ordres sense `sudo`? Pensa-t'ho

La majoria de tutorials diuen «afegeix-te al grup `docker`». Abans de fer-ho, has de saber això:

!!! danger "🔒 Seguretat: el grup `docker` = root"
    Qui és al grup `docker` pot executar `docker run -v /:/amfitrio ...` i llegir o modificar **qualsevol fitxer
    del servidor**, incloent-hi `/etc/shadow`. És equivalent a donar-li `sudo` sense contrasenya i sense
    registre.

Tens tres opcions:

| Opció | Com | Quan |
| --- | --- | --- |
| **`sudo docker …`** | Res a configurar; queda registrat a `journalctl` | Servidors compartits |
| **Mode *rootless*** | El dimoni s'executa amb el teu usuari ([L9](l09-dimoni-segur.md)) | **Recomanat** per aprendre i per a desenvolupament |
| Grup `docker` | `sudo usermod -aG docker $USER` i tornar a iniciar sessió | Només en una MV personal de laboratori, sabent el risc |

En aquesta web les ordres s'escriuen sense `sudo` per llegibilitat: afegeix-lo si no fas servir el mode
*rootless*.

## 5. Actualitzacions automàtiques

Docker publica pedaços de seguretat sovint. Configura-les ara i no te n'oblidis.

=== "Ubuntu 26.04"

    `unattended-upgrades` només aplica, per defecte, les actualitzacions de seguretat d'Ubuntu. Afegeix-hi el
    repositori de Docker:

    ```bash
    apt-cache policy docker-ce | grep -m1 -o 'o=[^,]*'     # ha de mostrar o=Docker
    echo 'Unattended-Upgrade::Origins-Pattern { "origin=Docker"; };' \
      | sudo tee /etc/apt/apt.conf.d/51docker-unattended
    sudo unattended-upgrade --dry-run --debug 2>&1 | grep -i docker
    ```

=== "AlmaLinux 10"

    ```bash
    sudo dnf install -y dnf-automatic
    sudo sed -i 's/^apply_updates = .*/apply_updates = yes/' /etc/dnf/automatic.conf
    sudo systemctl enable --now dnf-automatic.timer
    systemctl list-timers dnf-automatic.timer
    ```

Quan s'actualitza `docker-ce`, el dimoni es reinicia. Amb l'opció `live-restore` ([L9](l09-dimoni-segur.md)) els
contenidors no s'aturen.

## 6. Un avís sobre el tallafocs

!!! warning "Docker i `ufw` / `firewalld`"
    Els ports que publiques amb `-p` **no passen per les regles d'`ufw`** (ni per les zones habituals de
    `firewalld`): Docker escriu les seves pròpies regles. Un `ufw deny 8080` **no** protegeix un contenidor
    publicat al port 8080. La solució és a la [L6](l06-xarxes.md).

## Errors típics

| Missatge | Causa | Solució |
| --- | --- | --- |
| `permission denied while trying to connect to the Docker daemon socket` | No ets root ni al grup `docker` | Fes servir `sudo` o el mode *rootless* |
| `Cannot connect to the Docker daemon … Is the docker daemon running?` | El servei està aturat | `sudo systemctl enable --now docker` |
| `NO_PUBKEY 7EA0A9C3F273FCD8` en fer `apt update` | Falta la clau o el `Signed-By` apunta malament | Repeteix el pas 2 |
| `package podman-docker conflicts with docker-ce` | Paquets antics | Repeteix el pas 1 |

## Comprova què has après

??? question "Per què posem `Signed-By` al fitxer del repositori?"
    Perquè la clau de Docker només sigui vàlida per al repositori de Docker. Una clau compromesa no podria signar
    paquets que es fessin passar per paquets d'Ubuntu.

??? question "Afegir un usuari al grup `docker` és una bona pràctica en un servidor?"
    No: equival a donar-li root. Millor `sudo` (queda registrat) o el mode *rootless*.

??? question "Quina ordre comprova que tot funciona?"
    `sudo docker run --rm hello-world`.

## Per saber-ne més

- Docker Docs – [Install Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- Docker Docs – [Install Docker Engine on AlmaLinux](https://docs.docker.com/engine/install/almalinux/)
- Docker Docs – [Linux post-installation steps](https://docs.docker.com/engine/install/linux-postinstall/)
- Docker Docs – [Docker Engine release notes](https://docs.docker.com/engine/release-notes/)
- Ubuntu Server – [Automatic updates](https://documentation.ubuntu.com/server/how-to/software/automatic-updates/)
