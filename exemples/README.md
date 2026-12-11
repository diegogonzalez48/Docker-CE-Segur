# Exemples executables

Tots els exemples funcionen a **Ubuntu 26.04 LTS** i **AlmaLinux 10** amb Docker CE 29, i el workflow
[*Prova els exemples*](../.github/workflows/exemples.yml) els construeix i els engega a GitHub cada mes.

| Carpeta | Què hi aprens | Lliçó |
| --- | --- | --- |
| [`01-hola-web`](01-hola-web/) | La primera imatge: una web estàtica amb Nginx sense root | L4 |
| [`02-app-python`](02-app-python/) | Dockerfile amb usuari propi, `HEALTHCHECK` i `.dockerignore` | L4 |
| [`03-compose-segur`](03-compose-segur/) | Proxy + app + base de dades amb xarxes separades, secrets i límits | L7, L8 |
| [`daemon`](daemon/) | `daemon.json` amb la línia de base de seguretat | L9 |
| [`eines/comprova-contenidor.sh`](eines/comprova-contenidor.sh) | Semàfor de seguretat d'un contenidor en marxa | L8, L11 |

```bash
git clone https://github.com/diegogonzalez48/Docker-CE-Segur.git
cd Docker-CE-Segur/exemples

# 01 · web estàtica
docker build -t hola-web:1.0 01-hola-web
docker run -d --name web --read-only --tmpfs /tmp --cap-drop ALL \
  --security-opt no-new-privileges:true --memory 64m --pids-limit 50 \
  -p 127.0.0.1:8081:8080 hola-web:1.0
curl http://127.0.0.1:8081/
./eines/comprova-contenidor.sh web

# 03 · tres serveis
cd 03-compose-segur && ./crea-secret.sh && docker compose up -d --wait
curl http://127.0.0.1:8080/salut
docker compose down -v
```
