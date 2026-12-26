# Docker CE segur 🐳🔒

Aprèn **Docker CE** de zero, pas a pas, amb exemples que funcionen i amb la **seguretat ficada des del primer
minut**. Tot es fa sobre sistemes LTS: **Ubuntu 26.04 LTS** i **AlmaLinux 10**.

!!! abstract "En 1 minut"
    Docker posa una aplicació i tot el que necessita dins d'una **caixa** (un *contenidor*) que funciona igual a
    qualsevol equip Linux. És ràpid i còmode… i per això mateix és fàcil fer-ho **malament**: un contenidor mal
    configurat pot donar a un atacant el control de tot el servidor. Aquí aprendràs a fer-ho bé de bon
    començament.

## Com funciona aquesta web

Cada lliçó és curta i té sempre les mateixes parts:

| Bloc | Per a què serveix |
| --- | --- |
| **En 1 minut** | La idea principal, sense tecnicismes |
| **Prova-ho** 🟢 | Ordres per copiar i executar (botó de copiar a cada bloc) |
| **🔒 Seguretat** | El que un atacant aprofitaria i com evitar-ho |
| **Errors típics** | Els problemes que es troba tothom, amb la solució |
| **Comprova què has après** | Preguntes curtes amb la resposta amagada |

Quan les ordres canvien entre sistemes, hi ha pestanyes **Ubuntu 26.04** / **AlmaLinux 10**.

## Ruta d'aprenentatge

| Bloc | Lliçó | Aprendràs a… | Temps |
| --- | --- | --- | --- |
| 1 · Primeres passes | [L0 · Què és Docker?](l00-que-es.md) | Entendre imatges, contenidors i en què es diferencien d'una màquina virtual | 20 min |
| | [L1 · Instal·lació segura](l01-installacio.md) | Instal·lar Docker CE del repositori oficial i comprovar-ne la signatura | 30 min |
| | [L2 · Els primers contenidors](l02-primers-contenidors.md) | Engegar, mirar, entrar, aturar i esborrar contenidors | 45 min |
| 2 · Construir | [L3 · Imatges i registres](l03-imatges.md) | Triar imatges fiables, etiquetes i *digests* | 30 min |
| | [L4 · El Dockerfile](l04-dockerfile.md) | Crear les teves imatges, petites i sense root | 60 min |
| | [L5 · Dades](l05-dades.md) | Guardar dades amb volums, muntatges i còpies de seguretat | 40 min |
| | [L6 · Xarxes i ports](l06-xarxes.md) | Connectar contenidors i publicar ports **sense obrir forats** | 45 min |
| | [L7 · Docker Compose](l07-compose.md) | Descriure una aplicació de diversos serveis en un fitxer | 60 min |
| 3 · Ciberseguretat | [L8 · Contenidors blindats](l08-contenidors-segurs.md) | Usuari, capacitats, només lectura, límits, AppArmor/SELinux | 60 min |
| | [L9 · Un dimoni segur](l09-dimoni-segur.md) | `daemon.json`, grup `docker`, mode *rootless* i `userns-remap` | 60 min |
| | [L10 · Cadena de subministrament](l10-cadena-subministrament.md) | Escanejar vulnerabilitats, SBOM, signatures i fixar versions | 60 min |
| | [L11 · Auditoria i monitoratge](l11-auditoria.md) | CIS Docker Benchmark, Docker Bench, registres i `auditd` | 45 min |
| 4 · Practica | [Reptes](reptes.md) | Posar-ho tot en pràctica, amb solucions | — |
| | [Full de referència](xuleta.md) | Totes les ordres en una pàgina | — |

## Què necessites

- Una **màquina virtual** amb Ubuntu Server/Desktop 26.04 LTS o AlmaLinux 10 (2 CPU, 4 GB de RAM, 20 GB de
  disc). Millor una màquina virtual que el teu equip: si t'equivoques, la tornes a crear.
- Un usuari amb `sudo` i connexió a internet.
- Ganes de trencar coses **al teu laboratori** (mai en sistemes d'altri).

## Versions de referència (desembre de 2026)

| Component | Versió | Suport |
| --- | --- | --- |
| Docker CE (Engine) | 29.10 | Branca 29.x, actualitzacions freqüents |
| Docker Compose | v5 (connector `docker compose`) | Mateix format que Compose v2 |
| Ubuntu | 26.04 LTS | Fins al 2031 (estàndard) |
| AlmaLinux | 10 | Fins al 2035 |
| CIS Docker Benchmark | v1.9.0 | Per a Docker 29.x |

!!! tip "Tot el codi és al repositori"
    Els fitxers d'exemple (Dockerfile, `compose.yaml`, `daemon.json` i l'script de comprovació) són a la
    carpeta [`exemples/`](https://github.com/diegogonzalez48/Docker-CE-Segur/tree/main/exemples) i
    es proven automàticament a GitHub cada mes.

!!! note "Llicència i autoria"
    Material docent de Diego González (curs 2026-27), amb llicència [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ca). Les marques són dels seus propietaris.
