# L10 · Cadena de subministrament

!!! abstract "En 1 minut"
    La teva imatge és tan segura com **tot** el que porta a dins: la imatge base, els paquets, les llibreries i
    les eines que l'han construïda. Per controlar-ho: **escaneja** les vulnerabilitats, genera un **SBOM** (la
    llista d'ingredients), **signa** les imatges i **verifica-les** abans de fer-les servir, i **reconstrueix**
    sovint per rebre pedaços.

## On pot entrar l'atacant

```text
 codi ──► Dockerfile ──► imatge base ──► paquets ──► construcció (CI) ──► registre ──► servidor
  │           │              │              │               │                │            │
 secrets   ADD d'URL     base vella o    llibreria     eina compromesa   etiqueta      imatge sense
 al git    sense hash    "d'algú"        vulnerable    (cas Trivy)       reescrita     verificar
```

## 1. Escanejar vulnerabilitats amb Trivy

[Trivy](https://trivy.dev/) busca vulnerabilitats conegudes (CVE) als paquets d'una imatge, errors de
configuració als Dockerfile i secrets oblidats.

**Instal·lació verificada** (la mateixa per a Ubuntu i AlmaLinux):

```bash
VERSION=X.Y.Z    # posa-hi la darrera versió de https://github.com/aquasecurity/trivy/releases
BASE=https://github.com/aquasecurity/trivy/releases/download/v${VERSION}
curl -fsSLO "$BASE/trivy_${VERSION}_Linux-64bit.tar.gz"
curl -fsSLO "$BASE/trivy_${VERSION}_checksums.txt"
sha256sum --ignore-missing -c "trivy_${VERSION}_checksums.txt"     # ha de dir: OK
tar xzf "trivy_${VERSION}_Linux-64bit.tar.gz" trivy && sudo install -m 755 trivy /usr/local/bin/
trivy --version
```

!!! example "Recorda el cas Trivy (L3)"
    El març de 2026 el mateix Trivy va patir un atac a la cadena de subministrament. Per això l'instal·lem
    **comprovant el resum** del fitxer, amb una **versió concreta** (mai «la darrera» de manera automàtica), i
    als workflows de CI les *actions* es fixen pel **SHA del commit**, com fan els workflows d'aquest
    repositori.

Prova-ho 🟢

```bash
# Vulnerabilitats greus d'una imatge
trivy image --severity HIGH,CRITICAL nginxinc/nginx-unprivileged:1.30-alpine

# Compara una imatge completa amb la seva variant petita
trivy image --severity HIGH,CRITICAL --quiet python:3.14 | tail -5
trivy image --severity HIGH,CRITICAL --quiet python:3.14-slim | tail -5

# Només les que tenen pedaç disponible (les que pots arreglar ara)
trivy image --ignore-unfixed app:1.0

# Errors de configuració i secrets al teu projecte (Dockerfile inclòs)
trivy config exemples/
trivy fs --scanners secret .

# Per a CI: falla (codi 1) si hi ha alguna vulnerabilitat crítica amb pedaç
trivy image --exit-code 1 --severity CRITICAL --ignore-unfixed app:1.0
```

Com llegir el resultat:

| Columna | Què vol dir | Què fas |
| --- | --- | --- |
| `Library` | El paquet afectat | — |
| `Vulnerability` | L'identificador CVE | Busca'l a [NVD](https://nvd.nist.gov/) o al [catàleg KEV de CISA](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) (si s'explota activament) |
| `Severity` | Gravetat (CVSS) | Prioritza `CRITICAL` i `HIGH` |
| `Fixed Version` | Versió que l'arregla | Si n'hi ha: reconstrueix amb `--pull` o canvia de base |

!!! tip "Alternatives"
    **Docker Scout** (`docker scout quickview`, cal compte de Docker) i **Grype** fan una feina semblant. El
    més important no és l'eina, sinó escanejar **sempre** i **actuar** sobre el que trobes.

## 2. SBOM: la llista d'ingredients

Un **SBOM** (*Software Bill of Materials*) enumera tots els components d'una imatge. Quan surt una vulnerabilitat
nova (com Log4Shell el 2021), et permet saber en minuts quines imatges l'afecten.

```bash
# Amb Trivy, en format estàndard CycloneDX
trivy image --format cyclonedx --output sbom-app.json app:1.0
trivy sbom sbom-app.json                         # escaneja l'SBOM més endavant, sense la imatge

# Amb BuildKit, l'SBOM i la procedència (com i on s'ha construït) s'adjunten a la imatge
docker buildx build --sbom=true --provenance=mode=max -t registre.exemple/app:1.0 --push .
docker buildx imagetools inspect registre.exemple/app:1.0 --format '{{json .SBOM}}'
```

## 3. Signar i verificar imatges amb Cosign

**Docker Content Trust** (`DOCKER_CONTENT_TRUST=1`, basat en Notary v1) està **en retirada** des del juliol
de 2025, i Docker recomana fer servir **Sigstore** o **Notation**. Aquí fem servir **Cosign**, de Sigstore.

Prova-ho 🟢 amb un registre local de laboratori:

```bash
# Un registre privat només a l'equip local
docker run -d --name registre -p 127.0.0.1:5000:5000 --restart unless-stopped registry:3

# Puja-hi la teva imatge
docker tag hola-web:1.0 127.0.0.1:5000/hola-web:1.0
docker push 127.0.0.1:5000/hola-web:1.0
DIGEST=$(docker buildx imagetools inspect 127.0.0.1:5000/hola-web:1.0 --format '{{json .Manifest.Digest}}' | tr -d '"')

# Instal·la cosign (binari verificat: https://github.com/sigstore/cosign/releases) i crea les claus
cosign generate-key-pair                         # cosign.key (privada, amb contrasenya) i cosign.pub

# Signa SEMPRE pel digest, no per l'etiqueta
cosign sign --key cosign.key --tlog-upload=false 127.0.0.1:5000/hola-web@"$DIGEST"

# Verifica abans de desplegar
cosign verify --key cosign.pub --insecure-ignore-tlog=true 127.0.0.1:5000/hola-web@"$DIGEST"
```

En un registre real (GHCR, Docker Hub) pots ometre les opcions `tlog`: la signatura es registra al registre de
transparència públic de Sigstore. Les **Docker Hardened Images** ja vénen signades i amb SBOM.

!!! danger "🔒 Seguretat: la clau privada"
    `cosign.key` és com la clau d'un notari: qui la té pot signar imatges en nom teu. Guarda-la fora del
    repositori, amb contrasenya, i a CI fes servir els secrets de la plataforma o la signatura sense claus
    (*keyless*) amb OIDC.

## 4. Mantenir-ho al dia

| Hàbit | Com |
| --- | --- |
| Reconstruir sovint | `docker build --pull --no-cache` cada setmana, o quan l'escàner trobi pedaços |
| Fixar per digest i deixar que un robot l'actualitzi | Dependabot (`package-ecosystem: docker`) obre una PR quan la mateixa etiqueta rep un digest nou. Aquest repositori ho fa per als exemples |
| Escanejar a cada canvi | Un pas de CI amb `trivy image --exit-code 1 …` |
| Inventari | Etiquetes OCI (`org.opencontainers.image.source`, `.version`) i SBOM de cada imatge |
| Retirar el que no es fa servir | `docker image prune -a` i neteja del registre |

## Errors típics

| Problema | Causa | Solució |
| --- | --- | --- |
| Trivy troba centenars de CVE | Imatge base completa o antiga | Variant `-slim`/`-alpine`/DHI i `--pull` |
| CVE sense `Fixed Version` | Encara no hi ha pedaç | Avalua el risc (s'explota? el paquet es fa servir?), documenta-ho i revisa-ho |
| `cosign verify`: `no signatures found` | Has signat una etiqueta o un digest diferent | Signa i verifica pel mateix digest |
| `server gave HTTP response to HTTPS client` | El registre local no té TLS | Fes servir `127.0.0.1` (Docker hi permet HTTP) o posa-hi TLS |

## Comprova què has après

??? question "Per què s'ha de signar una imatge pel digest i no per l'etiqueta?"
    Perquè l'etiqueta pot apuntar a un altre contingut més endavant; el digest identifica exactament els bytes que
    has signat.

??? question "Per a què serveix un SBOM si ja escaneges les imatges?"
    Per saber què porta cada imatge sense tornar-la a analitzar: quan surt una vulnerabilitat nova, cerques el
    component als SBOM i saps de seguida què està afectat.

??? question "Què va ensenyar l'atac a Trivy del 2026?"
    Que també les eines de seguretat poden quedar compromeses: cal fixar-les per versió i resum/digest, verificar
    el que es baixa i no confiar en etiquetes mòbils.

## Per saber-ne més

- Trivy – [Documentació](https://trivy.dev/latest/docs/)
- Sigstore – [Cosign: signing containers](https://docs.sigstore.dev/cosign/signing/signing_with_containers/)
- Docker – [Retiring Docker Content Trust](https://www.docker.com/blog/retiring-docker-content-trust/)
- Docker Docs – [Build attestations (SBOM i procedència)](https://docs.docker.com/build/metadata/attestations/)
- Docker Docs – [Docker Scout](https://docs.docker.com/scout/)
- OpenSSF – [SLSA: Supply-chain Levels for Software Artifacts](https://slsa.dev/)
- CISA – [Software Bill of Materials (SBOM)](https://www.cisa.gov/sbom)
