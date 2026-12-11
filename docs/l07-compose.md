# L7 · Docker Compose

!!! abstract "En 1 minut"
    En lloc d'escriure ordres `docker run` llarguíssimes, descrius **tota l'aplicació** (serveis, xarxes, volums i
    secrets) en un fitxer **`compose.yaml`** i l'engegues amb `docker compose up`. El fitxer es pot revisar,
    versionar a git i auditar: és **infraestructura com a codi**.

## De `docker run` a `compose.yaml`

=== "Amb docker run"

    ```bash
    docker network create web
    docker run -d --name proxy --network web --restart unless-stopped \
      -p 127.0.0.1:8080:8080 --read-only --tmpfs /tmp --cap-drop ALL \
      --security-opt no-new-privileges:true --memory 128m --pids-limit 100 \
      nginxinc/nginx-unprivileged:1.30-alpine
    ```

=== "Amb Compose"

    ```yaml
    services:
      proxy:
        image: nginxinc/nginx-unprivileged:1.30-alpine
        restart: unless-stopped
        ports: ["127.0.0.1:8080:8080"]
        read_only: true
        tmpfs: [/tmp]
        cap_drop: [ALL]
        security_opt: ["no-new-privileges:true"]
        mem_limit: 128m
        pids_limit: 100
    ```

    Compose crea sol una xarxa per al projecte. No cal la clau `version:`: és obsoleta.

## Les ordres

| Ordre | Què fa |
| --- | --- |
| `docker compose up -d` | Crea i engega tot en segon pla |
| `docker compose up -d --wait` | …i espera que tots els serveis estiguin `healthy` |
| `docker compose ps` | Estat dels serveis |
| `docker compose logs -f app` | Registres d'un servei, en directe |
| `docker compose exec app sh` | Entra en un servei |
| `docker compose config` | Mostra el fitxer final, amb les variables resoltes (valida'l!) |
| `docker compose pull` / `build` | Baixa o construeix les imatges |
| `docker compose down` | Atura i esborra contenidors i xarxes (els volums es queden) |
| `docker compose down -v` | …i també els volums (**esborra les dades**) |

## Prova-ho 🟢 · Exemple 03: proxy, app i base de dades

Fitxers a [`exemples/03-compose-segur`](https://github.com/diegogonzalez48/Docker-CE-Segur/tree/main/exemples/03-compose-segur).

```text
 navegador ──► proxy (Nginx, 127.0.0.1:8080)
                 │  xarxa "frontal"
                 ▼
                app (Python) ──── xarxa "interna" (sense sortida) ────► db (PostgreSQL 18)
```

```yaml title="compose.yaml (resum)"
name: segur

x-seguretat: &seguretat                 # (1)!
  security_opt: ["no-new-privileges:true"]
  restart: unless-stopped
  logging:
    driver: local
    options: { max-size: 10m, max-file: "3" }

services:
  proxy:
    <<: *seguretat
    image: nginxinc/nginx-unprivileged:1.30-alpine
    ports: ["127.0.0.1:8080:8080"]      # (2)!
    volumes:
      - ./nginx/default.conf:/etc/nginx/conf.d/default.conf:ro,z
    read_only: true
    tmpfs: [/tmp]
    cap_drop: [ALL]
    mem_limit: 128m
    pids_limit: 100
    networks: [frontal]
    depends_on:
      app: { condition: service_healthy }   # (3)!

  app:
    <<: *seguretat
    build: ../02-app-python
    environment: { DB_HOST: db, DB_PORT: "5432" }
    read_only: true
    tmpfs: [/tmp]
    cap_drop: [ALL]
    networks: [frontal, interna]
    depends_on:
      db: { condition: service_healthy }

  db:
    <<: *seguretat
    image: postgres:18-alpine
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password   # (4)!
    secrets: [db_password]
    volumes: [dades_db:/var/lib/postgresql]
    cap_drop: [ALL]
    cap_add: [CHOWN, DAC_OVERRIDE, FOWNER, SETGID, SETUID]   # (5)!
    networks: [interna]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app -d app"]

networks:
  frontal: {}
  interna: { internal: true }           # (6)!

volumes:
  dades_db: {}

secrets:
  db_password: { file: ./secrets/db_password.txt }
```

1. Un **ancoratge YAML**: les opcions de seguretat comunes s'escriuen una vegada i s'apliquen a tots els serveis
   amb `<<: *seguretat`.
2. Només el proxy publica un port, i només en local.
3. El proxy no s'engega fins que l'app respon al `HEALTHCHECK`, i l'app espera la base de dades.
4. La contrasenya és en un **fitxer secret** muntat a `/run/secrets/`, no en una variable d'entorn.
5. L'script d'inici de PostgreSQL necessita aquestes capacitats per passar de root a l'usuari `postgres`. Totes
   les altres, fora.
6. La base de dades no té sortida a internet i el proxy no hi arriba.

```bash
cd exemples/03-compose-segur
./crea-secret.sh                       # contrasenya aleatòria a secrets/ (ignorada per git)
docker compose config -q && echo OK    # valida el fitxer
docker compose up -d --wait
docker compose ps
curl http://127.0.0.1:8080/salut       # {"estat": "ok", "db": true}
../eines/comprova-contenidor.sh segur-proxy-1 segur-app-1
docker compose down                    # les dades de la BD es queden al volum
```

## Secrets: on posar les contrasenyes

| Mètode | Es veu amb `docker inspect`? | Recomanació |
| --- | --- | --- |
| `environment: PASSWORD=1234` al `compose.yaml` | Sí, i queda a git | ❌ Mai |
| Fitxer `.env` + `${PASSWORD}` | Sí (el valor final és una variable) | ⚠ Només per a valors no secrets; `.env` a `.gitignore` |
| **`secrets:` + `*_FILE`** | **No**: és un fitxer a `/run/secrets/` | ✔ Recomanat |

Moltes imatges oficials (`postgres`, `mariadb`, `mysql`…) accepten la variant `_FILE` de les seves variables.

!!! danger "🔒 Seguretat: el `compose.yaml` és codi, revisa'l com a codi"
    Abans d'executar un `compose.yaml` que t'han passat, busca-hi: `privileged: true`, `network_mode: host`,
    `pid: host`, muntatges de `/var/run/docker.sock` o de `/`, `cap_add: [SYS_ADMIN]` i ports publicats sense IP.
    Qualsevol d'aquestes línies pot donar el control de l'amfitrió.

    ```bash
    docker compose config | grep -nE 'privileged|docker.sock|network_mode: host|pid: host|SYS_ADMIN|published'
    ```

## Errors típics

| Missatge | Causa | Solució |
| --- | --- | --- |
| `secret "db_password" … no such file` | No has creat el fitxer del secret | `./crea-secret.sh` |
| `dependency failed to start: container … is unhealthy` | Un servei no supera el `healthcheck` | `docker compose logs NOM` |
| `version is obsolete` | Fitxer antic amb `version: "3.8"` | Esborra la línia |
| L'app no troba `db` | No comparteixen xarxa | Revisa `networks:` de cada servei |
| La base de dades ha perdut les dades | Has fet `down -v` | Sense `-v` els volums es conserven. Fes còpies! |

## Comprova què has après

??? question "Per què el servei `db` no és a la xarxa `frontal`?"
    Perquè el proxy (la peça exposada) no hi pugui arribar: si algú el compromet, no té camí directe a la base
    de dades.

??? question "Què fa `depends_on` amb `condition: service_healthy`?"
    Espera que el servei del qual depèn superi el seu `healthcheck` abans d'engegar el següent.

??? question "Per què `POSTGRES_PASSWORD_FILE` i no `POSTGRES_PASSWORD`?"
    Perquè la contrasenya no queda en cap variable d'entorn (visible amb `docker inspect` i als registres), sinó
    en un fitxer muntat només dins del contenidor.

## Per saber-ne més

- Docker Docs – [Docker Compose](https://docs.docker.com/compose/)
- Docker Docs – [Compose file reference](https://docs.docker.com/reference/compose-file/)
- Docker Docs – [Secrets in Compose](https://docs.docker.com/compose/how-tos/use-secrets/)
- Docker Docs – [Control startup order](https://docs.docker.com/compose/how-tos/startup-order/)
- Compose Specification – [compose-spec.io](https://compose-spec.io/)
