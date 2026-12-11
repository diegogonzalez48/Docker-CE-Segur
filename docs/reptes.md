# Reptes

Set reptes per posar-ho tot en pràctica, de més fàcil a més difícil. Fes-los a la teva màquina virtual de
laboratori. Les solucions estan amagades: intenta-ho abans de mirar-les.

| Repte | Nivell | Lliçons |
| --- | --- | --- |
| [1 · El detectiu](#repte-1-el-detectiu) | ⭐ | L2, L8 |
| [2 · La meva primera imatge](#repte-2-la-meva-primera-imatge) | ⭐ | L4 |
| [3 · Que no es perdi res](#repte-3-que-no-es-perdi-res) | ⭐⭐ | L5 |
| [4 · Segmenta la xarxa](#repte-4-segmenta-la-xarxa) | ⭐⭐ | L6, L7 |
| [5 · Caça de CVE](#repte-5-caca-de-cve) | ⭐⭐ | L3, L10 |
| [6 · El grup perillós](#repte-6-el-grup-perillos) | ⭐⭐⭐ | L9 |
| [7 · Abans i després](#repte-7-abans-i-despres) | ⭐⭐⭐ | L9, L11 |

## Repte 1 · El detectiu

Un company ha engegat la base de dades així. Troba **tots** els problemes de seguretat (n'hi ha almenys set) i
escriu l'ordre correcta.

```bash
docker run -d --privileged --network host \
  -e POSTGRES_PASSWORD=1234 \
  -v /:/backup \
  -v /var/run/docker.sock:/var/run/docker.sock \
  postgres
```

??? success "Solució"
    | Problema | Per què | Correcció |
    | --- | --- | --- |
    | `--privileged` | Accés gairebé total a l'amfitrió | Treure'l |
    | `--network host` | Sense aïllament de xarxa: el 5432 queda obert a tothom | Xarxa pròpia (`--internal` si només hi accedeix l'app) |
    | `POSTGRES_PASSWORD=1234` | Contrasenya feble i visible amb `docker inspect` | Secret en fitxer + `POSTGRES_PASSWORD_FILE` |
    | `-v /:/backup` | Tot el disc de l'amfitrió, en escriptura | Volum amb nom per a les dades |
    | `docker.sock` | Control total de Docker = root | Treure'l |
    | `postgres` sense etiqueta | `latest`: versió desconeguda | `postgres:18-alpine` (i digest a producció) |
    | Sense nom, límits ni `restart` | Difícil de gestionar i sense protecció de recursos | `--name`, `--memory`, `--pids-limit`, `--restart` |

    ```bash
    docker network create --internal dades
    openssl rand -base64 32 > db_password.txt
    sudo chown 70:70 db_password.txt && sudo chmod 400 db_password.txt   # 70 = usuari postgres a Alpine
    docker run -d --name db --network dades --restart unless-stopped \
      --memory 512m --pids-limit 200 \
      --cap-drop ALL --cap-add CHOWN --cap-add DAC_OVERRIDE --cap-add FOWNER --cap-add SETGID --cap-add SETUID \
      --security-opt no-new-privileges:true \
      -e POSTGRES_PASSWORD_FILE=/run/secrets/db_password \
      -v "$PWD/db_password.txt":/run/secrets/db_password:ro \
      -v dades_db:/var/lib/postgresql \
      postgres:18-alpine
    ```

    Amb `docker run` sense Compose el fitxer del secret és un muntatge normal; per això el `compose.yaml` de la
    [L7](l07-compose.md) és més net.

## Repte 2 · La meva primera imatge

Crea una imatge `cv:1.0` que serveixi una pàgina HTML amb el teu nom i aquests requisits:

- [ ] Base `nginxinc/nginx-unprivileged:1.30-alpine`.
- [ ] S'executa sense root i té `HEALTHCHECK`.
- [ ] Funciona amb `--read-only --tmpfs /tmp --cap-drop ALL`.
- [ ] `comprova-contenidor.sh` dona 0 problemes greus.

??? success "Solució"
    És l'[exemple 01](https://github.com/diegogonzalez48/Docker-CE-Segur/tree/main/exemples/01-hola-web) amb el
    teu `index.html`:

    ```bash
    docker build -t cv:1.0 .
    docker run -d --name cv --read-only --tmpfs /tmp --cap-drop ALL \
      --security-opt no-new-privileges:true --memory 64m --pids-limit 50 \
      -p 127.0.0.1:8090:8080 cv:1.0
    sleep 35 && docker ps --filter name=cv          # (healthy)
    ./exemples/eines/comprova-contenidor.sh cv
    ```

## Repte 3 · Que no es perdi res

1. Engega l'[exemple 03](l07-compose.md) i crea una taula amb dades a PostgreSQL.
2. Fes-ne una **còpia lògica** (`pg_dump`) i una còpia del volum.
3. Esborra-ho tot amb `docker compose down -v`.
4. Restaura les dades i demostra que hi són.

??? success "Solució"
    ```bash
    cd exemples/03-compose-segur && ./crea-secret.sh && docker compose up -d --wait
    docker compose exec -T db psql -U app -d app -c "CREATE TABLE notes(t text); INSERT INTO notes VALUES ('hola');"

    docker compose exec -T db pg_dump -U app -d app > copia.sql        # còpia lògica
    docker compose down -v                                             # adeu dades

    docker compose up -d --wait
    docker compose exec -T db psql -U app -d app < copia.sql
    docker compose exec -T db psql -U app -d app -c "SELECT * FROM notes;"   # hola ✔
    ```

    Pregunta extra: on guardaries `copia.sql` per complir la regla 3-2-1?

## Repte 4 · Segmenta la xarxa

Amb l'exemple 03 en marxa, demostra amb ordres que:

1. L'`app` arriba a la `db`.
2. El `proxy` **no** arriba a la `db`.
3. La `db` **no** surt a internet.
4. Des d'un altre equip de l'aula, el port 8080 **no** és accessible.

??? success "Solució"
    ```bash
    curl -s http://127.0.0.1:8080/salut                          # "db": true → l'app hi arriba
    docker compose exec proxy nc -z -w 3 db 5432 || echo "proxy → db bloquejat ✔"
    docker compose exec db sh -c 'wget -q -T 3 -O /dev/null http://example.org' || echo "db → internet bloquejat ✔"
    # Des d'un altre equip:
    nmap -p 8080 IP_DEL_SERVIDOR                                 # filtered/closed ✔ (publicat a 127.0.0.1)
    ```

## Repte 5 · Caça de CVE

Escaneja amb Trivy aquestes imatges i omple la taula (només `HIGH` i `CRITICAL`):

| Imatge | Mida | HIGH | CRITICAL |
| --- | --- | --- | --- |
| `python:3.14` | | | |
| `python:3.14-slim` | | | |
| `python:3.14-alpine` | | | |
| La teva `app:1.0` | | | |

Quina conclusió en treus? Quina imatge triaries per a producció i per què?

??? success "Pista per a la solució"
    ```bash
    for i in python:3.14 python:3.14-slim python:3.14-alpine app:1.0; do
      docker pull -q "$i" 2>/dev/null
      printf '%-22s %8s  ' "$i" "$(docker image inspect "$i" --format '{{.Size}}' | numfmt --to=iec)"
      trivy image --quiet --severity HIGH,CRITICAL --format json "$i" \
        | jq -r '[.Results[]?.Vulnerabilities[]?.Severity] | "HIGH=\(map(select(.=="HIGH"))|length) CRITICAL=\(map(select(.=="CRITICAL"))|length)"'
    done
    ```

    Normalment la imatge completa té moltes més vulnerabilitats que les variants petites. Les xifres canvien
    cada setmana: per això s'ha d'escanejar sovint.

## Repte 6 · El grup perillós

1. Crea l'usuari `becari` i posa'l al grup `docker`.
2. Com a `becari`, aconsegueix **llegir `/etc/shadow`** sense `sudo`.
3. Explica-ho en dues línies a un responsable que no sap què és Docker.
4. Arregla-ho: treu `becari` del grup i configura-li el mode *rootless*. Comprova que el truc ja no funciona.

??? success "Solució"
    ```bash
    sudo useradd -m becari && sudo usermod -aG docker becari
    sudo -iu becari docker run --rm -v /:/h:ro alpine:3.25 head -2 /h/etc/shadow    # 😱

    sudo gpasswd -d becari docker
    # Com a becari, amb sessió pròpia (ssh becari@localhost), segueix la L9 per al mode rootless i després:
    docker run --rm -v /:/h:ro alpine:3.25 head -2 /h/etc/shadow    # Permission denied ✔
    ```

    En mode *rootless* el «root» del contenidor és en realitat l'usuari `becari`, que no pot llegir
    `/etc/shadow`.

## Repte 7 · Abans i després

1. Passa **Docker Bench for Security** a la teva MV i desa'n el resultat.
2. Aplica el `daemon.json` de la [L9](l09-dimoni-segur.md), les regles d'`auditd` de la [L11](l11-auditoria.md)
   i torna a crear els contenidors amb les opcions de la [L8](l08-contenidors-segurs.md).
3. Torna a passar Docker Bench i compara la puntuació.
4. Fes una taula amb els `[WARN]` que queden: per a cadascun, **corregit** o **acceptat (motiu)**.

??? success "Com comparar"
    ```bash
    sudo sh docker-bench-security.sh -l abans.log
    # … aplica els canvis …
    sudo sh docker-bench-security.sh -l despres.log
    grep -c '\[WARN\]' abans.log despres.log
    diff <(grep '\[WARN\]' abans.log) <(grep '\[WARN\]' despres.log)
    ```
