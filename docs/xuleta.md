# Full de referència

Totes les ordres importants en una pàgina. Imprimeix-la o tingues-la oberta mentre practiques.

## Contenidors

| Ordre | Què fa |
| --- | --- |
| `docker run -d --name web -p 127.0.0.1:8080:8080 IMATGE` | Engega en segon pla, amb nom i port local |
| `docker run --rm -it alpine:3.25 sh` | Shell d'usar i llençar |
| `docker ps` / `docker ps -a` | En marxa / tots |
| `docker logs -f NOM` | Registres en directe |
| `docker exec -it NOM sh` | Entra dins |
| `docker stop NOM` / `docker start NOM` / `docker restart NOM` | Cicle de vida |
| `docker rm -f NOM` | Atura i esborra |
| `docker inspect NOM --format '{{.Config.User}}'` | Un camp concret de la configuració |
| `docker stats --no-stream` | Consum de recursos |
| `docker top NOM` | Processos del contenidor |
| `docker cp NOM:/ruta ./` | Copia fitxers des d'un contenidor |

## Imatges

| Ordre | Què fa |
| --- | --- |
| `docker pull IMATGE:ETIQUETA` | Baixa |
| `docker image ls` | Llista |
| `docker image history IMATGE` | Capes |
| `docker build --pull -t nom:1.0 .` | Construeix (amb la base actualitzada) |
| `docker build --check .` | Revisa bones pràctiques del Dockerfile |
| `docker buildx imagetools inspect IMATGE` | Digest i plataformes, sense baixar-la |
| `docker tag ORIGEN DESTÍ` / `docker push DESTÍ` | Reetiqueta i puja a un registre |
| `docker save -o f.tar IMATGE` / `docker load -i f.tar` | Exporta / importa |
| `docker image prune -a` | Esborra les que no es fan servir |

## Dades i xarxes

| Ordre | Què fa |
| --- | --- |
| `docker volume create dades` / `ls` / `inspect` / `rm` | Volums |
| `-v dades:/ruta` · `-v /amfitrio:/ruta:ro` · `--tmpfs /tmp` | Volum · bind de només lectura · memòria |
| `docker network create xarxa` | Xarxa pròpia (amb DNS) |
| `docker network create --internal interna` | Sense sortida a internet |
| `docker network connect XARXA NOM` | Afegeix un contenidor a una xarxa |
| `docker port NOM` | Ports publicats |

## Compose

| Ordre | Què fa |
| --- | --- |
| `docker compose config -q` | Valida el `compose.yaml` |
| `docker compose up -d --wait` | Engega i espera que tot estigui `healthy` |
| `docker compose ps` / `logs -f` / `exec SERVEI sh` | Estat / registres / entrar |
| `docker compose up -d --force-recreate` | Torna a crear els contenidors |
| `docker compose down` / `down -v` | Atura (conserva volums) / esborra-ho tot |

## Opcions de seguretat de `docker run`

| Opció | Equivalent a Compose |
| --- | --- |
| `--user 10001:10001` | `user: "10001:10001"` |
| `--cap-drop ALL` / `--cap-add X` | `cap_drop: [ALL]` / `cap_add: [X]` |
| `--security-opt no-new-privileges:true` | `security_opt: ["no-new-privileges:true"]` |
| `--read-only --tmpfs /tmp` | `read_only: true` + `tmpfs: [/tmp]` |
| `--memory 128m --cpus 0.5 --pids-limit 100` | `mem_limit: 128m` · `cpus: 0.5` · `pids_limit: 100` |
| `--restart unless-stopped` | `restart: unless-stopped` |
| `-p 127.0.0.1:8080:8080` | `ports: ["127.0.0.1:8080:8080"]` |
| `--network xarxa` | `networks: [xarxa]` |

**Mai:** `--privileged` · `-v /var/run/docker.sock:…` · `-v /:…` · `--network host` · `--pid host` ·
`--cap-add SYS_ADMIN` · secrets a `-e`.

## Auditoria

| Ordre | Què fa |
| --- | --- |
| `./exemples/eines/comprova-contenidor.sh NOM` | Semàfor de seguretat d'un contenidor |
| `sudo sh docker-bench-security.sh` | Comprovació del CIS Docker Benchmark |
| `trivy image --severity HIGH,CRITICAL IMATGE` | Vulnerabilitats |
| `trivy config .` | Errors de configuració (Dockerfile…) |
| `docker events --filter event=oom` | Esdeveniments en temps real |
| `sudo ausearch -k docker -ts today -i` | Qui ha tocat Docker (amb `auditd`) |
| `docker info --format '{{.SecurityOptions}}'` | seccomp, AppArmor/SELinux, rootless… |
| `sudo dockerd --validate --config-file /etc/docker/daemon.json` | Valida el `daemon.json` |

## Neteja

| Ordre | Què esborra |
| --- | --- |
| `docker container prune` | Contenidors aturats |
| `docker image prune` / `-a` | Imatges penjades / totes les no usades |
| `docker volume prune` | Volums anònims no usats (**compte amb les dades**) |
| `docker system df` | Mostra què ocupa espai |
