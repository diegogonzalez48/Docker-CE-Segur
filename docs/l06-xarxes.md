# L6 · Xarxes i ports

!!! abstract "En 1 minut"
    - Crea **xarxes pròpies**: els contenidors s'hi troben **pel nom** (DNS intern) i queden separats dels
      altres.
    - Una xarxa `--internal` **no té sortida** a internet: ideal per a bases de dades.
    - **Publicar un port obre un forat que el tallafocs de l'amfitrió no veu.** Publica només el que calgui i, si
      pots, només a `127.0.0.1` o a una IP concreta.

## Tipus de xarxa

| Controlador | Què fa | Quan |
| --- | --- | --- |
| `bridge` per defecte (`docker0`) | Xarxa privada; **sense DNS** entre contenidors | Proves ràpides. Evita-la per a aplicacions |
| `bridge` **pròpia** | Xarxa privada amb **DNS pel nom del contenidor** | **Sempre** per a aplicacions |
| `bridge` `--internal` | Com l'anterior, però sense sortida ni ports publicats | Bases de dades i serveis interns |
| `host` | El contenidor fa servir la xarxa de l'amfitrió directament | Casos molt concrets; **sense aïllament de xarxa** |
| `none` | Sense xarxa | Feines de càlcul que no necessiten xarxa |

## Prova-ho 🟢 · DNS intern i aïllament

```bash
docker network create botiga                       # xarxa pròpia
docker network create --internal magatzem          # xarxa interna, sense sortida

docker run -d --name db  --network magatzem alpine:3.25 sleep 1d
docker run -d --name app --network botiga   alpine:3.25 sleep 1d
docker network connect magatzem app                # app és a les dues xarxes
docker run -d --name web --network botiga   alpine:3.25 sleep 1d

docker exec web ping -c1 app        # ✔ es troben pel nom (mateixa xarxa)
docker exec app ping -c1 db         # ✔ app és també a "magatzem"
docker exec web ping -c1 db         # ✘ bad address 'db': web no és a "magatzem"
docker exec db  ping -c1 -W2 1.1.1.1   # ✘ la xarxa interna no surt a internet

docker network inspect magatzem --format '{{range .Containers}}{{.Name}} {{end}}'
docker rm -f db app web && docker network rm botiga magatzem
```

Aquesta és la idea de la **segmentació**: si algú compromet `web`, no pot arribar directament a `db`.

```text
          internet
              │  -p 127.0.0.1:8080:8080
         ┌────▼────┐   xarxa "botiga"   ┌─────────┐   xarxa "magatzem" (--internal)   ┌──────┐
         │   web   │ ─────────────────► │   app   │ ────────────────────────────────► │  db  │
         └─────────┘                    └─────────┘                                   └──────┘
```

## Publicar ports

| Opció | Resultat | Recomanació |
| --- | --- | --- |
| `-p 8080:80` | Obert a **totes** les IP de l'amfitrió (IPv4 i IPv6) | Només si el servei ha de ser públic |
| `-p 127.0.0.1:8080:80` | Només des del mateix equip | **Per defecte** en proves i darrere d'un proxy |
| `-p 192.168.150.10:8080:80` | Només per la interfície amb aquesta IP | Servidors amb diverses xarxes |
| `-P` | Tots els ports `EXPOSE` a ports aleatoris | Evita-ho |

```bash
docker port NOM                    # quins ports té publicats un contenidor
ss -tlnp | grep -E '8080|docker'   # què escolta a l'amfitrió
```

## Docker i el tallafocs

!!! danger "🔒 Seguretat: `ufw deny` no et protegeix"
    Docker afegeix les seves regles a la taula `nat` i a la cadena `FORWARD` del nucli. Els paquets cap a un port
    publicat es redirigeixen **abans** d'arribar a les regles d'`ufw` (o de les zones habituals de `firewalld`).
    Resultat: amb `ufw deny 8080` i `docker run -p 8080:80 …`, el port 8080 **continua obert al món**.

    Prova-ho des d'un altre equip del laboratori amb `nmap -p 8080 IP_DEL_SERVIDOR`.

Com controlar-ho, de més simple a més complet:

1. **No publiquis** el que no calgui. Entre contenidors, fes servir xarxes; no ports.
2. **Publica a una IP concreta** (`127.0.0.1` o la interfície interna) i posa un proxy invers davant.
3. **Filtra a la cadena `DOCKER-USER`**, que Docker crea i no toca mai, i que es consulta abans de les seves
   regles:

=== "Ubuntu 26.04"

    ```bash
    # Només la xarxa de l'aula (192.168.150.0/24) pot arribar als contenidors per la interfície externa
    EXT=$(ip route show default | awk '{print $5; exit}')
    sudo iptables -I DOCKER-USER -i "$EXT" ! -s 192.168.150.0/24 -j DROP
    sudo iptables -L DOCKER-USER -n -v --line-numbers
    ```

    `iptables` a Ubuntu 26.04 és `iptables-nft`: escriu regles nftables compatibles amb Docker. Aquestes regles
    no sobreviuen a un reinici: desa-les amb un servei de systemd que s'executi després de `docker.service` o
    amb `iptables-persistent`.

=== "AlmaLinux 10"

    Docker posa les seves interfícies a la zona de `firewalld` **`docker`** i crea la política
    `docker-forwarding`. Per a regles de filtratge cap als contenidors, també pots fer servir `DOCKER-USER`:

    ```bash
    sudo firewall-cmd --get-active-zones                 # hi veuràs la zona docker
    EXT=$(ip route show default | awk '{print $5; exit}')
    sudo iptables -I DOCKER-USER -i "$EXT" ! -s 192.168.150.0/24 -j DROP
    ```

!!! info "El nou motor de tallafocs amb nftables (experimental)"
    Des de Docker 29 pots fer que Docker escrigui directament regles **nftables** amb
    `"firewall-backend": "nftables"` al `daemon.json`. És **experimental**: amb aquest motor **no hi ha cadena
    `DOCKER-USER`** (les teves regles van en una taula nftables pròpia, amb la prioritat adequada) i Docker no
    activa el reenviament IP per tu. Per a l'aula, continua fent servir el motor per defecte.

!!! warning "No barregis Docker amb regles `nft` fetes a mà"
    La documentació oficial diu que, amb el motor per defecte, Docker només és compatible amb
    `iptables-nft` i `iptables-legacy`, i que les regles creades directament amb `nft` no estan suportades. Si
    el teu servidor fa servir un `nftables.conf` propi (per exemple, a la pràctica de tallafocs), comprova que
    no esborra les taules de Docker (`flush ruleset` les esborra!).

## Errors típics

| Símptoma | Causa | Solució |
| --- | --- | --- |
| `ping: bad address 'db'` | Els contenidors no comparteixen cap xarxa pròpia, o estàs a la `bridge` per defecte | Posa'ls a la mateixa xarxa creada amb `docker network create` |
| El servei respon en local però no des de l'aula | Has publicat a `127.0.0.1` | Publica a la IP de la interfície de l'aula |
| El port és obert encara que `ufw` el bloqueja | Docker no passa per `ufw` | Vegeu l'apartat del tallafocs |
| Els contenidors perden internet després de recarregar el tallafocs | Un `flush ruleset` o `firewall-cmd --reload` ha esborrat les regles de Docker | `sudo systemctl restart docker` |

## Comprova què has après

??? question "Per què és millor una xarxa pròpia que la `bridge` per defecte?"
    Perquè té resolució DNS pel nom del contenidor i separa els teus contenidors dels altres.

??? question "Què impedeix l'opció `--internal`?"
    Que els contenidors de la xarxa surtin a l'exterior i que s'hi publiquin ports: només es parlen entre ells.

??? question "Has bloquejat el port 5432 amb `ufw` i has engegat `postgres` amb `-p 5432:5432`. És accessible des de fora?"
    Sí. Els ports publicats per Docker no passen per les regles d'`ufw`. Treu el `-p`, publica'l a `127.0.0.1`
    o filtra a la cadena `DOCKER-USER`.

## Per saber-ne més

- Docker Docs – [Networking overview](https://docs.docker.com/engine/network/)
- Docker Docs – [Port publishing and mapping](https://docs.docker.com/engine/network/port-publishing/)
- Docker Docs – [Packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/)
- Docker Docs – [Docker with iptables](https://docs.docker.com/engine/network/firewall-iptables/)
- Docker Docs – [Docker with nftables](https://docs.docker.com/engine/network/firewall-nftables/)
