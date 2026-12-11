# L11 · Auditoria i monitoratge

!!! abstract "En 1 minut"
    Configurar bé no n'hi ha prou: cal **comprovar-ho** (auditoria) i **vigilar-ho** (monitoratge). La referència
    és el **CIS Docker Benchmark** (v1.9.0, per a Docker 29.x). L'ajuden **Docker Bench for Security**, el teu
    `comprova-contenidor.sh`, **`auditd`** per saber qui toca Docker i **`docker events`** per veure què passa.

## El CIS Docker Benchmark

El [Center for Internet Security](https://www.cisecurity.org/benchmark/docker) publica guies de configuració
segura consensuades. La del Docker (gratuïta en PDF per a ús no comercial) s'organitza en seccions:

| Secció CIS | Tema | On ho has après |
| --- | --- | --- |
| 1 · Configuració de l'amfitrió | Partició per a `/var/lib/docker`, auditoria dels fitxers de Docker, sistema actualitzat | [L1](l01-installacio.md), aquesta lliçó |
| 2 · Dimoni | `icc`, registres, `live-restore`, `userland-proxy`, `no-new-privileges`, `userns-remap`, TLS | [L9](l09-dimoni-segur.md) |
| 3 · Fitxers del dimoni | Propietat i permisos de `docker.service`, `docker.sock`, `daemon.json`… | Aquesta lliçó |
| 4 · Imatges i construcció | Usuari no root, imatges de confiança, `HEALTHCHECK`, sense secrets, `COPY` en lloc d'`ADD` | [L3](l03-imatges.md), [L4](l04-dockerfile.md), [L10](l10-cadena-subministrament.md) |
| 5 · Execució de contenidors | AppArmor/SELinux, capacitats, sense `--privileged`, només lectura, límits, ports, `docker.sock` | [L5](l05-dades.md)–[L8](l08-contenidors-segurs.md) |
| 6 · Operacions | Inventari d'imatges i contenidors, neteja | [L2](l02-primers-contenidors.md), [L3](l03-imatges.md) |
| 7 · Swarm | Només si fas servir Swarm | — |

## Prova-ho 🟢 · Docker Bench for Security

Script oficial del projecte Docker que comprova automàticament bona part del benchmark:

```bash
git clone --depth 1 https://github.com/docker/docker-bench-security.git
cd docker-bench-security
less docker-bench-security.sh            # llegeix-lo abans d'executar-lo com a root!
sudo sh docker-bench-security.sh -l ~/docker-bench-$(date +%F).log
```

El resultat marca cada control amb `[PASS]`, `[WARN]`, `[INFO]` o `[NOTE]` i dona una puntuació final.

!!! warning "Interpreta, no obeeixis"
    Docker Bench va endarrerit respecte a l'última versió del benchmark i no coneix el teu context. Un `[WARN]`
    no sempre és un problema (per exemple, «no hi ha una partició separada per a `/var/lib/docker`» en una MV de
    laboratori). Per a cada avís: entén-lo, corregeix-lo o **documenta per què l'acceptes**.

Per a contenidors concrets, el semàfor del repositori és més directe:

```bash
./exemples/eines/comprova-contenidor.sh $(docker ps -q)
```

## Permisos dels fitxers de Docker (CIS 3)

```bash
# Han de ser de root i no escrivibles per altres
stat -c '%U:%G %a %n' /etc/docker /etc/docker/daemon.json /var/run/docker.sock 2>/dev/null
systemctl cat docker.service | head -1        # on és el fitxer de la unitat
```

| Fitxer | Esperat |
| --- | --- |
| `/etc/docker` | `root:root 755` |
| `/etc/docker/daemon.json` | `root:root 644` |
| `/var/run/docker.sock` | `root:docker 660` |
| `docker.service`, `docker.socket` | `root:root 644` |

## Qui toca Docker? Regles d'`auditd` (CIS 1.1)

`auditd` registra qui executa o modifica els fitxers de Docker. Molt útil per a la forense.

=== "Ubuntu 26.04"

    ```bash
    sudo apt install -y auditd
    sudo tee /etc/audit/rules.d/docker.rules > /dev/null <<'EOF'
    -w /usr/bin/dockerd -k docker
    -w /usr/bin/containerd -k docker
    -w /usr/bin/runc -k docker
    -w /var/lib/docker -k docker
    -w /etc/docker -k docker
    -w /etc/containerd -k docker
    -w /usr/lib/systemd/system/docker.service -k docker
    -w /usr/lib/systemd/system/docker.socket -k docker
    -w /var/run/docker.sock -k docker
    EOF
    sudo augenrules --load
    ```

=== "AlmaLinux 10"

    ```bash
    sudo dnf install -y audit          # normalment ja hi és
    sudo tee /etc/audit/rules.d/docker.rules > /dev/null <<'EOF'
    -w /usr/bin/dockerd -k docker
    -w /usr/bin/containerd -k docker
    -w /usr/bin/runc -k docker
    -w /var/lib/docker -k docker
    -w /etc/docker -k docker
    -w /etc/containerd -k docker
    -w /usr/lib/systemd/system/docker.service -k docker
    -w /usr/lib/systemd/system/docker.socket -k docker
    -w /var/run/docker.sock -k docker
    EOF
    sudo augenrules --load
    ```

```bash
sudo auditctl -l | grep docker                    # regles carregades
sudo ausearch -k docker -ts today -i | tail -20   # qui ha fet què avui
```

## Vigilar què passa

```bash
docker events --since 1h                                        # creació, inici, mort, OOM… en temps real
docker events --filter event=oom --filter event=die             # només els problemes
docker ps --filter health=unhealthy                             # serveis que no responen
docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.PIDs}}'
journalctl -u docker --since today                              # registre del dimoni
```

Senyals d'alarma que val la pena enviar al SIEM o al monitoratge (Wazuh, Zabbix, Grafana…):

| Esdeveniment | Per què preocupa |
| --- | --- |
| Contenidor creat amb `--privileged`, `docker.sock` o `--pid host` | Possible escapament preparat |
| `exec` en un contenidor de producció | Algú (o alguna cosa) hi ha entrat |
| Procés `oom` repetit o `die` en bucle | Atac de denegació de servei o error |
| Imatge nova que no és al teu registre | Possible imatge no autoritzada |
| Consum de CPU sostingut i inexplicable | Clàssic dels miners de criptomonedes |

## Llista de comprovació final

- [ ] Docker CE instal·lat del repositori oficial, amb la clau verificada i actualitzacions automàtiques.
- [ ] Ningú al grup `docker` en servidors compartits (o mode *rootless*).
- [ ] API no exposada per TCP; accés remot per SSH.
- [ ] `daemon.json` amb la línia de base (i `selinux-enabled` a AlmaLinux).
- [ ] Imatges oficials/verificades, versions fixades, escanejades i reconstruïdes sovint.
- [ ] Contenidors sense root, `cap_drop: ALL`, `no-new-privileges`, només lectura i límits.
- [ ] Res de `--privileged`, `docker.sock`, `host` (xarxa o PID).
- [ ] Ports publicats només on cal i filtrats (`127.0.0.1` o `DOCKER-USER`).
- [ ] Secrets fora d'imatges i variables d'entorn.
- [ ] Còpies de seguretat dels volums **restaurades** almenys una vegada.
- [ ] `auditd` i monitoratge actius; Docker Bench revisat i documentat.

## Comprova què has après

??? question "Què fas amb un `[WARN]` de Docker Bench que no té sentit al teu entorn?"
    Entendre'l, valorar el risc i, si l'acceptes, documentar el motiu (excepció justificada).

??? question "Per què val la pena vigilar els `docker exec` en producció?"
    Perquè en producció ningú hauria d'entrar als contenidors: un `exec` inesperat pot ser un atacant o un canvi
    no autoritzat.

??? question "Quina eina et diu qui ha modificat `/etc/docker/daemon.json` i quan?"
    `auditd`, amb una regla de vigilància (`-w /etc/docker -k docker`) i `ausearch -k docker`.

## Per saber-ne més

- CIS – [CIS Docker Benchmark](https://www.cisecurity.org/benchmark/docker)
- Docker – [Docker Bench for Security](https://github.com/docker/docker-bench-security)
- Docker Docs – [docker system events](https://docs.docker.com/reference/cli/docker/system/events/)
- Docker Docs – [Configure logging drivers](https://docs.docker.com/engine/logging/configure/)
- NIST – [SP 800-190: Application Container Security Guide](https://csrc.nist.gov/pubs/sp/800/190/final)
- Wazuh – [Monitoring Docker](https://documentation.wazuh.com/current/user-manual/capabilities/container-security/use-cases.html)
