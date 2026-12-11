# L0 · Què és Docker?

!!! abstract "En 1 minut"
    - Una **imatge** és una plantilla de només lectura: el sistema de fitxers i la configuració d'una aplicació.
    - Un **contenidor** és una imatge **en marxa**: un procés aïllat de la resta del sistema.
    - Tots els contenidors **comparteixen el nucli** (kernel) de l'amfitrió. Per això són lleugers… i per això
      l'aïllament és més feble que el d'una màquina virtual.

## Una analogia

| Món real | Docker |
| --- | --- |
| La **recepta** d'un pastís | La **imatge** |
| Cada **pastís** que fas amb la recepta | Un **contenidor** |
| El **llibre de receptes** de la biblioteca | Un **registre** (Docker Hub, GHCR…) |
| Escriure la teva recepta | Escriure un **Dockerfile** |
| La cuina que comparteixen tots els pastissos | El **nucli Linux** de l'amfitrió |

D'una mateixa imatge en pots engegar tants contenidors com vulguis, i cada un té els seus canvis. Quan esborres un
contenidor, els seus canvis desapareixen (si no els has guardat en un **volum**, vegeu la [L5](l05-dades.md)).

## Contenidor o màquina virtual?

```text
   MÀQUINES VIRTUALS                         CONTENIDORS
┌──────────┐┌──────────┐            ┌──────────┐┌──────────┐┌──────────┐
│  App A   ││  App B   │            │  App A   ││  App B   ││  App C   │
│ Llibr.   ││ Llibr.   │            │ Llibr.   ││ Llibr.   ││ Llibr.   │
│ SO sencer││ SO sencer│            └──────────┘└──────────┘└──────────┘
│ (nucli)  ││ (nucli)  │            ┌──────────────────────────────────┐
└──────────┘└──────────┘            │   Docker Engine (dockerd)        │
┌──────────────────────┐            ├──────────────────────────────────┤
│ Hipervisor (Proxmox) │            │   SO amfitrió: UN SOL NUCLI      │
└──────────────────────┘            └──────────────────────────────────┘
```

| | Màquina virtual | Contenidor |
| --- | --- | --- |
| Arrencada | Minuts | Segons o menys |
| Mida | Gigabytes | Megabytes |
| Nucli | Propi | **Compartit** amb l'amfitrió |
| Aïllament | Molt fort (maquinari virtual) | Bo, però una fallada del nucli afecta tothom |
| Ús típic | Sistemes sencers, Windows i Linux barrejats | Aplicacions i serveis |

!!! danger "🔒 Seguretat: el nucli compartit"
    Si un atacant aconsegueix **escapar** d'un contenidor, és a l'amfitrió, i des d'allà veu tots els altres
    contenidors. Les lliçons [L8](l08-contenidors-segurs.md) i [L9](l09-dimoni-segur.md) expliquen com fer-ho
    molt difícil. Per a càrregues de confiança molt diferent (per exemple, codi d'alumnes desconeguts), combina
    contenidors **dins** de màquines virtuals.

## Com funciona per dins (sense por)

Docker no és màgia: fa servir funcions del nucli Linux que ja existien.

| Peça del nucli | Què aïlla o limita | Exemple |
| --- | --- | --- |
| **Espais de noms** (*namespaces*) | Què **veu** el procés: processos, xarxa, punts de muntatge, usuaris, nom de l'equip | Dins del contenidor, l'app és el procés 1 |
| **cgroups** | Quant **consumeix**: memòria, CPU, nombre de processos | `--memory 128m` |
| **Capacitats** (*capabilities*) | Quins **poders de root** té | Treure `NET_RAW` impedeix fer *ping* o falsificar paquets |
| **seccomp** | Quines **crides al sistema** pot fer | Bloqueja crides perilloses com `kexec_load` |
| **AppArmor** (Ubuntu) / **SELinux** (AlmaLinux) | A quins **fitxers i recursos** pot accedir | El perfil `docker-default` |

I les peces de programari:

```text
docker (client) ──API──► dockerd (dimoni) ──► containerd ──► runc ──► el teu procés
       tu                   root!                                   (aïllat)
```

- **`docker`**: l'ordre que escrius. Parla amb el dimoni a través d'un *socket* (`/var/run/docker.sock`).
- **`dockerd`**: el dimoni. S'executa com a **root** (excepte en mode *rootless*, [L9](l09-dimoni-segur.md)).
- **`containerd`** i **`runc`**: creen i vigilen els contenidors seguint l'estàndard **OCI**.

## Docker CE, Docker Desktop i Podman

| Producte | Què és | Llicència |
| --- | --- | --- |
| **Docker CE** (Docker Engine) | El motor per a servidors Linux. **És el que fem servir aquí.** | Apache 2.0, lliure i gratuït |
| Docker Desktop | Aplicació d'escriptori (Windows, macOS, Linux) que inclou una MV amb el motor | Gratuït per a educació i petites empreses; de pagament per a les grans |
| Podman | Alternativa de Red Hat, sense dimoni i *rootless* per defecte | Apache 2.0; és el que porta AlmaLinux de sèrie |

Les imatges són **estàndard OCI**: una imatge construïda amb Docker funciona amb Podman i amb Kubernetes.

## Comprova què has après

??? question "Una imatge i un contenidor són el mateix?"
    No. La imatge és la plantilla (només lectura); el contenidor és una instància en marxa d'aquesta plantilla,
    amb una capa pròpia on escriu els canvis.

??? question "Per què un contenidor arrenca molt més ràpid que una màquina virtual?"
    Perquè no arrenca cap sistema operatiu: només inicia un procés aïllat sobre el nucli que ja funciona.

??? question "Quin és el risc principal de compartir el nucli?"
    Que una vulnerabilitat del nucli o una mala configuració (per exemple `--privileged`) permeti escapar del
    contenidor i controlar l'amfitrió i tots els altres contenidors.

??? question "Qui s'executa com a root en una instal·lació normal de Docker CE?"
    El dimoni `dockerd`. Qui pot parlar amb el seu *socket* té, en la pràctica, permisos de root.

## Per saber-ne més

- Docker Docs – [What is Docker?](https://docs.docker.com/get-started/docker-overview/)
- Docker Docs – [What is a container?](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/)
- Open Container Initiative – [Especificacions OCI](https://opencontainers.org/)
