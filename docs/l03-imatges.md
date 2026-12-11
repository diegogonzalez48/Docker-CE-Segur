# L3 · Imatges i registres

!!! abstract "En 1 minut"
    - Una imatge es baixa d'un **registre** (Docker Hub per defecte) i es compon de **capes**.
    - Una **etiqueta** (`:1.30-alpine`) és un nom que **pot canviar** de contingut. Un **digest**
      (`@sha256:…`) identifica un contingut **exacte i immutable**.
    - Fes servir imatges **oficials o verificades**, amb una versió concreta, i a producció fixades pel digest.

## Anatomia del nom d'una imatge

```text
docker.io / nginxinc / nginx-unprivileged : 1.30-alpine @ sha256:3f5a…
└registre┘  └ espai ┘  └── repositori ──┘  └ etiqueta ┘   └ digest ┘
```

| Exemple | Què vol dir |
| --- | --- |
| `alpine:3.25` | Imatge **oficial** de Docker Hub (`docker.io/library/alpine:3.25`) |
| `nginxinc/nginx-unprivileged:1.30-alpine` | Imatge publicada per l'organització `nginxinc` a Docker Hub |
| `ghcr.io/usuari/app:2.1` | Imatge del registre de GitHub |
| `nginx` (sense etiqueta) | Equival a `nginx:latest`: **evita-ho**, no saps què et baixes |

## Prova-ho 🟢

```bash
docker pull alpine:3.25
docker image ls                              # imatges locals, amb mida
docker image history alpine:3.25             # les capes i com es van crear
docker image inspect alpine:3.25 --format '{{.Os}}/{{.Architecture}} · {{.Size}} bytes'
docker image inspect alpine:3.25 --format '{{index .RepoDigests 0}}'   # el digest
```

Les capes es **comparteixen**: si deu imatges parteixen d'`alpine:3.25`, aquesta capa només és una vegada al disc.

## Etiquetes que es mouen

```text
dilluns     nginx:1.30-alpine ──► sha256:aaa…   (1.30.6)
divendres   nginx:1.30-alpine ──► sha256:bbb…   (1.30.7, amb un pedaç de seguretat)
```

Que una etiqueta es mogui és **bo** (reps pedaços) i **perillós** (algú amb accés al registre pot fer-la apuntar
a una altra cosa). Per això:

| Entorn | Què fixar | Exemple |
| --- | --- | --- |
| Aprendre i fer proves | Branca concreta | `nginxinc/nginx-unprivileged:1.30-alpine` |
| Producció | Branca **i digest** | `nginxinc/nginx-unprivileged:1.30-alpine@sha256:…` |
| Mai | `latest` o sense etiqueta | `nginx` |

Per saber el digest actual d'una etiqueta sense baixar-la:

```bash
docker buildx imagetools inspect nginxinc/nginx-unprivileged:1.30-alpine
```

!!! example "Cas real: l'atac a Trivy (març de 2026)"
    Trivy és un escàner de vulnerabilitats molt popular (el farem servir a la [L10](l10-cadena-subministrament.md)).
    El març de 2026 uns atacants van robar credencials del projecte i van publicar versions **malicioses** que
    robaven secrets: una versió nova, etiquetes antigues de l'*action* de GitHub reescrites perquè apuntessin al
    codi maliciós i imatges contaminades a Docker Hub. Qui feia servir **etiquetes** (fins i tot antigues i
    «de confiança») va executar el codi de l'atacant. Qui tenia les imatges **fixades pel digest** no es va
    veure afectat, segons l'avís oficial del projecte.

    Lliçó: una etiqueta és una promesa; un digest és una prova.

## De qui són les imatges? Fonts de confiança

| Tipus | Com el reconeixes | Confiança |
| --- | --- | --- |
| **Docker Official Images** | Sense espai de noms (`alpine`, `python`, `postgres`) i insígnia *Docker Official Image* | Alta: revisades i reconstruïdes quan hi ha pedaços |
| **Verified Publisher** | Insígnia de l'empresa (per exemple `nginxinc`, `bitnami`) | Alta: l'editor està verificat |
| **Docker Hardened Images (DHI)** | Registre `dhi.io`; mínimes, amb SBOM i signatura | Molt alta; gratuïtes i Apache 2.0 des de desembre de 2025 (cal compte de Docker) |
| Imatges d'usuaris | `usuari/qualsevol-cosa` | **Revisa-les**: poden contenir de tot, fins i tot miners de criptomonedes |

!!! danger "🔒 Seguretat: abans de fer `docker pull` d'una imatge desconeguda"
    1. Qui la publica? Té insígnia oficial o verificada?
    2. Té un Dockerfile públic i un repositori de codi actiu?
    3. Quan es va actualitzar per última vegada? Una imatge de fa dos anys té vulnerabilitats segur.
    4. Escaneja-la abans d'usar-la ([L10](l10-cadena-subministrament.md)).

## Variants: com més petita, millor

| Variant | Exemple | Mida aproximada | Comentari |
| --- | --- | --- | --- |
| Completa | `python:3.14` | ~1 GB | Moltes eines: còmoda però amb molta superfície d'atac |
| `-slim` | `python:3.14-slim` | ~120 MB | Debian mínim. **Bon punt de partida** |
| `-alpine` | `python:3.14-alpine` | ~50 MB | Molt petita; fa servir *musl*, alguna llibreria pot fallar |
| *Distroless* / DHI | — | Mínima | Sense shell ni gestor de paquets: el que menys ataca |

Menys paquets → menys vulnerabilitats → menys pedaços → menys feina.

## Treballar sense internet (laboratori)

```bash
docker save -o alpine-3.25.tar alpine:3.25       # exporta la imatge a un fitxer
sha256sum alpine-3.25.tar > alpine-3.25.tar.sha256
# … copia els dos fitxers a l'altre equip …
sha256sum -c alpine-3.25.tar.sha256 && docker load -i alpine-3.25.tar
```

## Endreça

```bash
docker image rm alpine:3.25        # esborra una imatge (si cap contenidor la fa servir)
docker image prune                 # esborra les imatges sense etiqueta («penjades»)
docker image prune -a              # esborra totes les que no fa servir cap contenidor
```

## Errors típics

| Missatge | Causa | Solució |
| --- | --- | --- |
| `manifest unknown` / `not found` | L'etiqueta no existeix | Comprova-la a la pàgina de la imatge a Docker Hub |
| `toomanyrequests: You have reached your pull rate limit` | Límit de baixades anònimes de Docker Hub | `docker login` o un registre mirall a l'aula |
| `no matching manifest for linux/arm64` | La imatge no existeix per a la teva arquitectura | Busca una imatge multiarquitectura |
| `conflict: unable to remove … image is being used` | Un contenidor (potser aturat) la fa servir | `docker ps -a` i esborra'l abans |

## Comprova què has après

??? question "Per què `nginx:latest` és una mala idea en un servidor?"
    Perquè no saps quina versió tens ni quan canviarà: una actualització pot trencar el servei o introduir canvis
    que no has revisat.

??? question "Què protegeix un digest que no protegeix una etiqueta?"
    El digest és el resum criptogràfic del contingut: si algú canvia la imatge, el digest canvia i Docker no la
    acceptarà. Una etiqueta es pot reassignar a un altre contingut.

??? question "Què guanyes fent servir una imatge `-slim` en lloc de la completa?"
    Menys paquets instal·lats: menys mida, menys vulnerabilitats i menys eines per a un atacant.

## Per saber-ne més

- Docker Docs – [What is an image?](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-an-image/)
- Docker Docs – [Docker Official Images](https://docs.docker.com/docker-hub/image-library/trusted-content/)
- Docker Docs – [Docker Hardened Images](https://docs.docker.com/dhi/)
- Docker Docs – [docker buildx imagetools](https://docs.docker.com/reference/cli/docker/buildx/imagetools/)
- Aqua Security – [Avís de seguretat de Trivy GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)
