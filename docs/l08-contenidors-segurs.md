# L8 · Contenidors blindats

!!! abstract "En 1 minut"
    Per defecte Docker ja aïlla bastant (seccomp, AppArmor/SELinux, capacitats reduïdes), però pots fer-ho
    **molt** millor amb sis opcions: **usuari sense root**, **`--cap-drop ALL`**, **`no-new-privileges`**,
    **sistema de fitxers de només lectura**, **límits de recursos** i **res de `--privileged` ni de
    `docker.sock`**. És el principi del **mínim privilegi**.

## L'ordre `docker run` blindada

```bash
docker run -d --name web \
  --user 101:101 \
  --cap-drop ALL \
  --security-opt no-new-privileges:true \
  --read-only --tmpfs /tmp \
  --memory 128m --cpus 0.5 --pids-limit 100 \
  --restart on-failure:5 \
  -p 127.0.0.1:8080:8080 \
  nginxinc/nginx-unprivileged:1.30-alpine
```

| Opció | Què evita |
| --- | --- |
| `--user 101:101` | Executar com a root dins del contenidor (si la imatge ja té `USER`, no cal) |
| `--cap-drop ALL` | Treu **totes** les capacitats de root. Si en cal alguna, afegeix només aquella (`--cap-add NET_BIND_SERVICE`) |
| `--security-opt no-new-privileges:true` | Que un procés guanyi privilegis nous (binaris setuid com `su` o `sudo`, *file capabilities*…) |
| `--read-only --tmpfs /tmp` | Que l'atacant instal·li eines o modifiqui l'aplicació; només pot escriure a la memòria temporal |
| `--memory`, `--cpus`, `--pids-limit` | Que un contenidor desbocat (o atacat) acabi la memòria, la CPU o els processos de l'amfitrió |
| `--restart on-failure:5` | Si falla, es reinicia, però no infinitament |
| `-p 127.0.0.1:8080:8080` | Exposar el servei a tota la xarxa |

## Prova-ho 🟢 · Veure cada protecció en acció

**Usuari i capacitats**

```bash
# Amb les capacitats per defecte, root pot canviar el propietari dels fitxers…
docker run --rm alpine:3.25 sh -c 'touch /f && chown nobody /f && echo "chown permès"'
# …sense capacitats, ni root pot
docker run --rm --cap-drop ALL alpine:3.25 sh -c 'touch /f && chown nobody /f' || echo "chown bloquejat ✔"

# Quines capacitats té el procés 1? (la màscara en hexadecimal)
docker run --rm alpine:3.25 grep CapEff /proc/1/status              # unes quantes
docker run --rm --cap-drop ALL alpine:3.25 grep CapEff /proc/1/status   # 0000000000000000
```

**Només lectura**

```bash
docker run --rm --read-only alpine:3.25 sh -c 'echo x > /etc/hack' || echo "escriptura bloquejada ✔"
docker run --rm --read-only --tmpfs /tmp alpine:3.25 sh -c 'echo x > /tmp/ok && echo "a /tmp sí"'
```

**Límit de processos** (protegeix contra una *fork bomb*)

```bash
docker run --rm --pids-limit 20 alpine:3.25 sh -c 'for i in $(seq 1 50); do sleep 30 & done; wait' 2>&1 | tail -2
# → can't fork: Resource temporarily unavailable ✔ (l'amfitrió no ho nota)
```

**Límit de memòria**

```bash
docker run --rm --memory 32m alpine:3.25 sh -c 'tail /dev/zero' ; echo "codi de sortida: $?"
# → 137: el nucli ha matat el procés per excés de memòria (OOM) dins del seu cgroup
```

## Què et dona Docker per defecte

| Protecció | Per defecte | Com comprovar-ho |
| --- | --- | --- |
| **seccomp** | Perfil que bloqueja unes 40 crides al sistema perilloses | `docker info --format '{{.SecurityOptions}}'` → `name=seccomp,profile=builtin` |
| **AppArmor** (Ubuntu) | Perfil `docker-default` | `docker inspect NOM --format '{{.AppArmorProfile}}'` |
| **SELinux** (AlmaLinux) | Tipus `container_t`, si actives `selinux-enabled` | `ps -eZ | grep container_t` |
| **Capacitats** | Un conjunt reduït (sense `SYS_ADMIN`, `NET_ADMIN`, `SYS_MODULE`…) | `grep CapEff /proc/1/status` dins del contenidor |
| **Usuari** | **root** (si la imatge no diu el contrari) | `docker inspect NOM --format '{{.Config.User}}'` |
| **Límits** | **Cap** | `docker stats` |

Els dos últims són els que has de canviar sempre.

=== "Ubuntu 26.04 · AppArmor"

    ```bash
    sudo aa-status | grep -A3 docker-default
    docker run --rm alpine:3.25 cat /proc/self/attr/current     # docker-default (enforce)
    ```

    Pots escriure perfils AppArmor propis i aplicar-los amb `--security-opt apparmor=NOM_DEL_PERFIL`.

=== "AlmaLinux 10 · SELinux"

    ```bash
    getenforce                                                  # Enforcing
    docker info --format '{{.SecurityOptions}}'                 # ha d'incloure name=selinux
    docker run -d --name prova alpine:3.25 sleep 300
    ps -eZ | grep -m1 container_t                               # system_u:system_r:container_t:s0:c123,c456
    docker rm -f prova
    ```

    Cada contenidor rep una categoria MCS diferent (`c123,c456`): encara que dos contenidors escapin, no es poden
    llegir els fitxers l'un a l'altre.

## Les opcions que obren la porta de l'amfitrió

!!! danger "🔒 Seguretat: la llista negra"
    | Opció | Què regala a un atacant |
    | --- | --- |
    | `--privileged` | Totes les capacitats, tots els dispositius (`/dev/sda`…), sense seccomp ni AppArmor: pot muntar el disc de l'amfitrió |
    | `-v /var/run/docker.sock:/var/run/docker.sock` | Control total de Docker → root a l'amfitrió |
    | `--cap-add SYS_ADMIN` | Gairebé com `--privileged` (muntar sistemes de fitxers, etc.) |
    | `--pid host` | Veu i pot enviar senyals als processos de l'amfitrió |
    | `--network host` | Escolta i veu tota la xarxa de l'amfitrió, sense aïllament |
    | `--security-opt seccomp=unconfined` / `apparmor=unconfined` | Desactiva capes de protecció |
    | `--device /dev/…` | Accés directe a maquinari |

    Si una aplicació et «demana» alguna d'aquestes opcions, pregunta't per què i busca una alternativa. A
    [C038](https://diegogonzalez48.github.io/C038-Ciberseguretat-hacking-etic/) es practica com un atacant
    n'abusa per escapar del contenidor (sempre dins del laboratori).

## El semàfor: `comprova-contenidor.sh`

Al repositori hi ha un script que revisa un contenidor en marxa i et diu què falla:

```bash
./exemples/eines/comprova-contenidor.sh web
```

```text
== web  (nginxinc/nginx-unprivileged:1.30-alpine)
  ✔ Usuari sense privilegis: 101:101
  ✔ No és --privileged
  ✔ Capacitats eliminades (cap_drop: ALL)
  ✔ no-new-privileges actiu
  ✔ Sistema de fitxers de només lectura
  ✔ Límit de memòria
  ✔ Límit de processos: 100
  ✔ No té accés a docker.sock
  ✔ Port publicat només en local: 127.0.0.1:8080
   Resultat: 0 problema(es) greu(s)
```

## Errors típics en blindar

| Missatge | Causa | Solució |
| --- | --- | --- |
| `Read-only file system` al registre de l'app | L'app escriu fora de `/tmp` | Afegeix un `--tmpfs` o un volum per a aquella ruta concreta |
| `bind() to 0.0.0.0:80 failed (13: Permission denied)` | Sense root ni `NET_BIND_SERVICE` no pots escoltar ports < 1024 | Fes servir un port ≥ 1024 (8080) dins del contenidor |
| `operation not permitted` en engegar | L'script d'inici necessita alguna capacitat (`chown`, `setuid`…) | Afegeix **només** aquella amb `--cap-add` |
| El contenidor es reinicia sense parar amb codi 137 | Massa poca memòria | Puja el `--memory` mirant `docker stats` |

## Comprova què has après

??? question "Quines dues proteccions NO estan activades per defecte i les has d'afegir sempre?"
    Executar sense root (si la imatge no ho fa) i els límits de recursos (memòria, CPU, processos).

??? question "Per què `--privileged` és tan perillós?"
    Perquè dona totes les capacitats i l'accés a tots els dispositius i desactiva seccomp i AppArmor: des de
    dins es pot muntar el disc de l'amfitrió.

??? question "Què passa amb `--pids-limit 20` si un procés intenta crear-ne 50?"
    A partir del vintè, `fork` falla; l'amfitrió i els altres contenidors no en pateixen.

## Per saber-ne més

- Docker Docs – [Docker Engine security](https://docs.docker.com/engine/security/)
- Docker Docs – [Seccomp security profiles](https://docs.docker.com/engine/security/seccomp/)
- Docker Docs – [AppArmor security profiles](https://docs.docker.com/engine/security/apparmor/)
- Docker Docs – [Resource constraints](https://docs.docker.com/engine/containers/resource_constraints/)
- OWASP – [Docker Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html)
- Red Hat – [Using SELinux with containers (RHEL 10)](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/html/using_selinux/index)
