# L2 · Els primers contenidors

!!! abstract "En 1 minut"
    Amb sis ordres ja pots fer gairebé tot: `docker run` (engegar), `docker ps` (veure), `docker logs` (llegir),
    `docker exec` (entrar), `docker stop` (aturar) i `docker rm` (esborrar). I un hàbit de seguretat: publica els
    ports **a `127.0.0.1`** mentre fas proves.

## El cicle de vida d'un contenidor

```text
             docker create            docker start
  imatge ──────────────────► creat ─────────────────► en marxa ◄──┐
                                                          │       │ docker start /
                                         docker stop      │       │ docker restart
                                                          ▼       │
                                                        aturat ───┘
                                                          │
                                                docker rm ▼
                                                      esborrat
```

`docker run` = `docker create` + `docker start`, tot d'una.

## Prova-ho 🟢 · Un servidor web en 10 segons

```bash
docker run -d --name web -p 127.0.0.1:8080:8080 nginxinc/nginx-unprivileged:1.30-alpine
```

| Part | Significat |
| --- | --- |
| `-d` | En segon pla (*detached*): et torna el terminal |
| `--name web` | Un nom fàcil de recordar (si no, Docker n'inventa un) |
| `-p 127.0.0.1:8080:8080` | Port **8080 de l'amfitrió, només en local** → port 8080 del contenidor |
| `nginxinc/nginx-unprivileged:1.30-alpine` | Imatge Nginx (branca estable 1.30) que **no s'executa com a root** |

```bash
curl http://127.0.0.1:8080        # la pàgina de benvinguda d'Nginx
docker ps                         # contenidors en marxa
docker logs web                   # el que ha escrit el procés (registre d'accés)
docker logs -f web                # en directe (Ctrl+C per sortir)
docker top web                    # processos de dins, vistos des de fora
docker stats --no-stream          # consum de CPU i memòria
```

## Entrar dins d'un contenidor

```bash
docker exec -it web sh            # obre una shell DINS del contenidor
  whoami                          # → nginx (no root!)
  cat /etc/os-release             # → Alpine Linux: el "sistema" de dins és el de la imatge
  ps                              # només veus els processos del contenidor
  exit
```

`-i` manté l'entrada oberta i `-t` crea un terminal. Sense `-it` pots executar una ordre sola:
`docker exec web nginx -v`.

!!! tip "Les imatges petites no porten eines"
    Moltes imatges no tenen `bash`, `curl` ni `ps`. És bo per a la seguretat (un atacant no té eines a mà). Per
    depurar, fes servir les eines de l'amfitrió (`docker logs`, `docker inspect`, `docker cp`).

## Aturar, tornar a engegar i esborrar

```bash
docker stop web                   # envia SIGTERM; si en 10 s no s'atura, SIGKILL
docker ps -a                      # -a: també els aturats
docker start web
docker restart web
docker rm -f web                  # -f: atura i esborra d'una vegada
```

Per a proves ràpides, `--rm` esborra el contenidor tot sol quan acaba:

```bash
docker run --rm -it alpine:3.25 sh        # una shell d'usar i llençar
docker run --rm alpine:3.25 cat /etc/alpine-release
```

## Mirar-ho tot: `docker inspect`

`docker inspect` mostra **tota** la configuració en JSON. Amb `--format` en treus el que vulguis:

```bash
docker run -d --name web -p 127.0.0.1:8080:8080 nginxinc/nginx-unprivileged:1.30-alpine
docker inspect web --format '{{.Config.User}}'                 # amb quin usuari corre
docker inspect web --format '{{.HostConfig.Privileged}}'       # false, si us plau
docker inspect web --format '{{json .NetworkSettings.Ports}}'  # ports publicats
docker inspect web --format '{{.State.Status}} des de {{.State.StartedAt}}'
```

## Variables d'entorn i reinici automàtic

```bash
docker run -d --name hola -e MISSATGE="Bon dia" alpine:3.25 \
  sh -c 'while true; do echo "$MISSATGE"; sleep 5; done'
docker logs hola
docker rm -f hola

# Que es torni a engegar si cau o si es reinicia el servidor (però no si l'atures tu)
docker run -d --name web2 --restart unless-stopped -p 127.0.0.1:8081:8080 nginxinc/nginx-unprivileged:1.30-alpine
```

!!! danger "🔒 Seguretat: tres hàbits des del primer dia"
    1. **Publica a `127.0.0.1`** (`-p 127.0.0.1:8080:8080`) llevat que el servei hagi de ser accessible des de la
       xarxa. Amb `-p 8080:8080` el port queda obert a **totes** les interfícies, i el tallafocs `ufw` no el
       filtra ([L6](l06-xarxes.md)).
    2. **No posis contrasenyes a `-e`**: es veuen amb `docker inspect` i a l'historial de la shell. Fes servir
       secrets ([L7](l07-compose.md)).
    3. **Prefereix imatges que no s'executin com a root** (com la `nginx-unprivileged`) i comprova-ho amb
       `docker inspect --format '{{.Config.User}}'`.

## Endreça

```bash
docker rm -f web web2 2>/dev/null
docker container prune            # esborra tots els contenidors aturats (pregunta abans)
docker system df                  # quant d'espai ocupen imatges, contenidors i volums
```

## Errors típics

| Missatge | Causa | Solució |
| --- | --- | --- |
| `Conflict. The container name "/web" is already in use` | Ja hi ha un contenidor (potser aturat) amb aquest nom | `docker rm -f web` o un altre nom |
| `Bind for 127.0.0.1:8080 failed: port is already allocated` | El port de l'amfitrió ja és ocupat | Un altre port: `-p 127.0.0.1:8082:8080` |
| El contenidor s'atura de seguida | El procés principal acaba (els contenidors viuen el que viu el procés 1) | `docker logs NOM` per veure per què |
| `exec: "bash": executable file not found` | La imatge no té `bash` | Prova `sh` |

## Comprova què has après

??? question "Quina diferència hi ha entre `-p 8080:80` i `-p 127.0.0.1:8080:80`?"
    El primer publica el port a totes les interfícies (accessible des de la xarxa); el segon només des del mateix
    equip.

??? question "Per què un contenidor amb `docker run alpine:3.25` s'atura immediatament?"
    Perquè el procés per defecte d'Alpine és una shell sense terminal: acaba de seguida, i el contenidor viu
    només mentre viu el seu procés principal.

??? question "Com saps amb quin usuari s'executa un contenidor?"
    `docker inspect NOM --format '{{.Config.User}}'` (buit vol dir root) o `docker exec NOM id`.

## Per saber-ne més

- Docker Docs – [Running containers](https://docs.docker.com/engine/containers/run/)
- Docker Docs – [docker container run](https://docs.docker.com/reference/cli/docker/container/run/)
- Docker Docs – [Format command and log output](https://docs.docker.com/engine/cli/formatting/)
