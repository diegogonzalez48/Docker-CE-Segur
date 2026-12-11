# Bibliografia oficial

Totes les referències són fonts primàries (documentació oficial dels projectes o d'organismes de referència),
en anglès. Consultades el desembre de 2026.

## Docker Engine (Docker CE)

| Tema | Referència |
| --- | --- |
| Visió general | [Docker overview](https://docs.docker.com/get-started/docker-overview/) |
| Instal·lació | [Ubuntu](https://docs.docker.com/engine/install/ubuntu/) · [AlmaLinux](https://docs.docker.com/engine/install/almalinux/) · [RHEL](https://docs.docker.com/engine/install/rhel/) · [Post-installation steps](https://docs.docker.com/engine/install/linux-postinstall/) |
| Versions | [Docker Engine release notes](https://docs.docker.com/engine/release-notes/) · [Deprecated features](https://docs.docker.com/engine/deprecated/) |
| Ordres | [Docker CLI reference](https://docs.docker.com/reference/cli/docker/) |
| Dimoni | [dockerd i daemon.json](https://docs.docker.com/reference/cli/dockerd/) · [Live restore](https://docs.docker.com/engine/daemon/live-restore/) |
| Emmagatzematge | [Storage](https://docs.docker.com/engine/storage/) · [Volumes](https://docs.docker.com/engine/storage/volumes/) · [Bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) |
| Xarxa | [Networking](https://docs.docker.com/engine/network/) · [Packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/) · [iptables](https://docs.docker.com/engine/network/firewall-iptables/) · [nftables](https://docs.docker.com/engine/network/firewall-nftables/) |
| Registres | [Configure logging drivers](https://docs.docker.com/engine/logging/configure/) |

## Construcció i Compose

| Tema | Referència |
| --- | --- |
| Dockerfile | [Dockerfile reference](https://docs.docker.com/reference/dockerfile/) · [Best practices](https://docs.docker.com/build/building/best-practices/) · [Multi-stage](https://docs.docker.com/build/building/multi-stage/) · [Build checks](https://docs.docker.com/build/checks/) |
| Secrets i atestacions | [Build secrets](https://docs.docker.com/build/building/secrets/) · [Attestations](https://docs.docker.com/build/metadata/attestations/) |
| Compose | [Docker Compose](https://docs.docker.com/compose/) · [Compose file reference](https://docs.docker.com/reference/compose-file/) · [Secrets](https://docs.docker.com/compose/how-tos/use-secrets/) · [Compose Specification](https://compose-spec.io/) |

## Seguretat de Docker

| Tema | Referència |
| --- | --- |
| Visió general | [Docker Engine security](https://docs.docker.com/engine/security/) |
| Mode *rootless* | [Rootless mode](https://docs.docker.com/engine/security/rootless/) |
| Espais de noms d'usuari | [userns-remap](https://docs.docker.com/engine/security/userns-remap/) |
| Perfils del nucli | [Seccomp](https://docs.docker.com/engine/security/seccomp/) · [AppArmor](https://docs.docker.com/engine/security/apparmor/) |
| Accés al dimoni | [Protect the Docker daemon socket](https://docs.docker.com/engine/security/protect-access/) |
| Imatges de confiança | [Docker Official Images](https://docs.docker.com/docker-hub/image-library/trusted-content/) · [Docker Hardened Images](https://docs.docker.com/dhi/) |
| Signatura | [Retiring Docker Content Trust](https://www.docker.com/blog/retiring-docker-content-trust/) · [Sigstore Cosign](https://docs.sigstore.dev/cosign/signing/signing_with_containers/) · [Notation](https://notaryproject.dev/) |
| Escaneig | [Trivy](https://trivy.dev/latest/docs/) · [Docker Scout](https://docs.docker.com/scout/) |

## Guies i normes de referència

| Organisme | Document |
| --- | --- |
| CIS | [CIS Docker Benchmark v1.9.0](https://www.cisecurity.org/benchmark/docker) (per a Docker 29.x) |
| NIST | [SP 800-190 Application Container Security Guide](https://csrc.nist.gov/pubs/sp/800/190/final) |
| OWASP | [Docker Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html) |
| OpenSSF | [SLSA](https://slsa.dev/) |
| CISA | [SBOM](https://www.cisa.gov/sbom) · [Known Exploited Vulnerabilities](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) |
| OCI | [Open Container Initiative](https://opencontainers.org/) |
| CCN-CERT | [Guies CCN-STIC](https://www.ccn-cert.cni.es/es/guias.html) (seguretat a l'administració pública espanyola) |
| INCIBE-CERT | [Avisos de seguretat](https://www.incibe.es/incibe-cert/alerta-temprana/avisos) |

## Sistemes operatius

| Sistema | Referència |
| --- | --- |
| Ubuntu 26.04 LTS | [Ubuntu Server documentation](https://documentation.ubuntu.com/server/) · [Automatic updates](https://documentation.ubuntu.com/server/how-to/software/automatic-updates/) · [AppArmor](https://documentation.ubuntu.com/server/how-to/security/apparmor/) |
| AlmaLinux 10 | [AlmaLinux Wiki](https://wiki.almalinux.org/) · [Red Hat: Using SELinux (RHEL 10)](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/using_selinux/index) |
| Auditoria | [Docker Bench for Security](https://github.com/docker/docker-bench-security) · [auditd (Linux Audit)](https://github.com/linux-audit/audit-userspace) |

## Casos reals citats

- Aqua Security – [Avís GHSA-69fq-xp46-6x23: compromís de la cadena de subministrament de Trivy (març de 2026)](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)
- Docker – [Free Docker Hardened Images (desembre de 2025)](https://www.docker.com/blog/docker-hardened-images-for-every-developer/)

## Altres webs d'apunts relacionades

- [0374 · Administració de sistemes operatius](https://diegogonzalez48.github.io/0374-Administracio-sistemes-operatius/) (Docker CE a l'A8)
- [C037 · Seguretat en sistemes, xarxes i serveis](https://diegogonzalez48.github.io/C037-Seguretat-sistemes-xarxes-serveis/)
- [C038 · Ciberseguretat i hacking ètic](https://diegogonzalez48.github.io/C038-Ciberseguretat-hacking-etic/)
- [0378 · Seguretat i alta disponibilitat](https://diegogonzalez48.github.io/0378-Seguretat-alta-disponibilitat/)
